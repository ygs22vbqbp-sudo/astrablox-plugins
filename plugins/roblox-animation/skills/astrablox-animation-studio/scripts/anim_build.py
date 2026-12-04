# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Build a Roblox animation from a spec: a KeyframeSequence (.rbxmx) plus the code to add, test and use it.

    python anim_build.py presets/SwordSlash1.json --out out/ [--rig R6] [--mirror]

Writes, for an animation named SwordSlash1:
  out/SwordSlash1.rbxmx         KeyframeSequence (Keyframes > Pose tree > KeyframeMarkers). Studio: right-click
                                ServerStorage > Insert from File, then right-click it > Save to Roblox to publish.
  out/SwordSlash1.build.luau    The same KeyframeSequence built by code, in ServerStorage.AstraBloxAnimations. Run it
                                with the Roblox Studio MCP (execute_luau) or the command bar. Never replaces: adds _2.
  out/SwordSlash1.demo.luau     A test Script: spawns an R15 (or R6) dummy and plays the animation on a loop in a
                                play test, printing every marker it reaches. Uses KeyframeSequenceProvider, so it
                                works in Studio without uploading anything.
  out/SwordSlash1.report.json   Length, keyframes, markers and the quality checks (joint limits, snaps, loop seam,
                                floor, stride vs move speed).
"""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rbxmx import Inst, CF, Enum, write
from animlib import Anim, check

PRIORITIES = ("Idle", "Movement", "Action", "Action2", "Action3", "Action4", "Core")


def keyframes(anim):
    """[(time, label, {part: (Rjoint, pjoint, style, dir)}, markers)] in joint space."""
    out = []
    for t, pose, st, dr, markers, label in anim.keys:
        jp = {}
        for part, (R, p) in pose.items():
            Rj, pj = anim.rig.to_joint(part, R, p)
            jp[part] = (Rj, pj, st, dr)
        out.append((t, label, jp, markers))
    return out


def build_instances(anim):
    rig = anim.rig
    kfs = Inst("KeyframeSequence", anim.name, Loop=anim.loop, Priority=Enum("AnimationPriority", anim.priority),
               AuthoredHipHeight=float(2.0 if rig.kind == "R15" else 0.0))
    children = {}
    for j in rig.joints: children.setdefault(j["parent"], []).append(j["part"])
    for t, label, jp, markers in keyframes(anim):
        kf = kfs.add(Inst("Keyframe", label or "Keyframe", Time=float(round(t, 4))))
        def add(parent_inst, part):
            if part in jp:
                Rj, pj, st, dr = jp[part]
                p = Inst("Pose", part, CFrame=CF(tuple(float(x) for x in pj), matrix=Rj.tolist()), Weight=1.0,
                         EasingStyle=Enum("PoseEasingStyle", st), EasingDirection=Enum("PoseEasingDirection", dr))
            else:                                   # structural parent, not keyed here
                p = Inst("Pose", part, CFrame=CF((0, 0, 0)), Weight=0.0,
                         EasingStyle=Enum("PoseEasingStyle", "Linear"), EasingDirection=Enum("PoseEasingDirection", "In"))
            for c in children.get(part, []):
                if _subtree_keyed(c, children, jp): add(p, c)
            parent_inst.add(p)
        add(kf, "HumanoidRootPart")
        for m in markers:
            kf.add(Inst("KeyframeMarker", m["name"], Value=m["value"]))
    return kfs


def _subtree_keyed(part, children, jp):
    return part in jp or any(_subtree_keyed(c, children, jp) for c in children.get(part, []))


def _cf(Rj, pj):
    nums = [*pj, *Rj.reshape(-1)]
    return "CFrame.new(" + ", ".join(f"{round(float(x), 5):g}" for x in nums) + ")"


def build_luau(anim):
    rig = anim.rig
    children = {}
    for j in rig.joints: children.setdefault(j["parent"], []).append(j["part"])
    L = ["--!strict", f"-- AstraBlox Animation Studio: builds the KeyframeSequence \"{anim.name}\" in ServerStorage.AstraBloxAnimations.",
         "-- Run with the Roblox Studio MCP (execute_luau) or paste into the command bar. Never replaces an existing one.",
         'local ServerStorage = game:GetService("ServerStorage")',
         'local folder: Instance? = ServerStorage:FindFirstChild("AstraBloxAnimations")',
         'if not folder then', '\tlocal f = Instance.new("Folder")', '\tf.Name = "AstraBloxAnimations"', "\tf.Parent = ServerStorage", "\tfolder = f", "end",
         "assert(folder)",
         'local kfs = Instance.new("KeyframeSequence")', f"kfs.Loop = {'true' if anim.loop else 'false'}",
         f"kfs.Priority = Enum.AnimationPriority.{anim.priority}",
         "local function pose(parent: Instance, name: string, cf: CFrame, weight: number, style: Enum.PoseEasingStyle, dir: Enum.PoseEasingDirection): Pose",
         '\tlocal p = Instance.new("Pose")', "\tp.Name = name", "\tp.CFrame = cf", "\tp.Weight = weight", "\tp.EasingStyle = style",
         "\tp.EasingDirection = dir", "\tp.Parent = parent", "\treturn p", "end",
]
    if any(ms for _, _, _, _, ms, _ in anim.keys):
        L += ["local function marker(kf: Keyframe, name: string, value: string)",
              '\tlocal m = Instance.new("KeyframeMarker")', "\tm.Name = name", "\tm.Value = value", "\tm.Parent = kf", "end"]
    for i, (t, label, jp, markers) in enumerate(keyframes(anim)):
        L += [f'local k{i} = Instance.new("Keyframe")', f'k{i}.Name = "{label or "Keyframe"}"', f"k{i}.Time = {round(t, 4):g}", f"k{i}.Parent = kfs"]
        def emit(parent_var, part, depth):
            kids = [c for c in children.get(part, []) if _subtree_keyed(c, children, jp)]
            var = f"p{i}_{depth}_{len(L)}"
            head = f"local {var} = " if kids else ""
            if part in jp:
                Rj, pj, st, dr = jp[part]
                L.append(f'{head}pose({parent_var}, "{part}", {_cf(Rj, pj)}, 1, Enum.PoseEasingStyle.{st}, Enum.PoseEasingDirection.{dr})')
            else:
                L.append(f'{head}pose({parent_var}, "{part}", CFrame.identity, 0, Enum.PoseEasingStyle.Linear, Enum.PoseEasingDirection.In)')
            for c in kids: emit(var, c, depth + 1)
        emit(f"k{i}", "HumanoidRootPart", 0)
        for m in markers: L.append(f'marker(k{i}, {json.dumps(m["name"])}, {json.dumps(m["value"])})')
    L += [f'local wanted = "{anim.name}"', "local name, n = wanted, 1",
          'while folder:FindFirstChild(name) do n += 1; name = wanted .. "_" .. n end',
          "kfs.Name = name", "kfs.Parent = folder",
          'print("[AstraBlox Animation] Added ServerStorage.AstraBloxAnimations." .. name .. " (right-click it > Save to Roblox to publish)")']
    return "\n".join(L) + "\n"


def demo_luau(anim):
    rig_enum = "R15" if anim.rig.kind == "R15" else "R6"
    names = sorted({m["name"] for _, _, _, _, ms, _ in anim.keys for m in ms})
    marker_lines = "\n".join(f'track:GetMarkerReachedSignal({json.dumps(n)}):Connect(function(value: string)\n\tprint("[{anim.name}] marker {n}", value)\nend)' for n in names)
    return f'''--!strict
-- Test for the animation {anim.name}: put this Script in ServerScriptService and press Play.
-- It spawns a {rig_enum} dummy 10 studs in front of the spawn and plays the animation every {round(anim.length + 1, 2)} s.
-- KeyframeSequenceProvider makes a temporary id that only works in Studio; publish the KeyframeSequence for live games.
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local kfs = ServerStorage:WaitForChild("AstraBloxAnimations"):WaitForChild("{anim.name}") :: KeyframeSequence
local animationId = KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)

local dummy = Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.{rig_enum})
dummy.Name = "{anim.name}Dummy"
local spawnPart = Workspace:FindFirstChildWhichIsA("SpawnLocation", true)
local origin = if spawnPart then spawnPart.CFrame * CFrame.new(0, 4, -10) else CFrame.new(0, 5, -10)
dummy:PivotTo(origin * CFrame.Angles(0, math.pi, 0))
dummy.Parent = Workspace
local root = dummy:WaitForChild("HumanoidRootPart") :: BasePart
root.Anchored = true
local humanoid = dummy:FindFirstChildOfClass("Humanoid") :: Humanoid
local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator")
animator.Parent = humanoid

local animation = Instance.new("Animation")
animation.AnimationId = animationId
local track = (animator :: Animator):LoadAnimation(animation)
{marker_lines}
while dummy.Parent do
	track:Play()
	task.wait({round(anim.length + 1, 2)})
	{"track:Stop()" if anim.loop else ""}
end
'''


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out", default="anim_out")
    ap.add_argument("--rig", choices=["R15", "R6"]); ap.add_argument("--mirror", action="store_true", help="left/right mirrored copy (left-handed version)")
    ap.add_argument("--name")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    if a.name: spec = {**spec, "name": a.name}
    anim = Anim(spec, a.rig, a.mirror)
    if anim.priority not in PRIORITIES: raise SystemExit(f"priority must be one of {PRIORITIES}")
    os.makedirs(a.out, exist_ok=True)
    files = {"rbxmx": write(os.path.join(a.out, anim.name + ".rbxmx"), [build_instances(anim)])}
    for kind, text in (("build", build_luau(anim)), ("demo", demo_luau(anim))):
        p = os.path.join(a.out, f"{anim.name}.{kind}.luau"); open(p, "w").write(text); files[kind] = p
    q = check(anim)
    if anim.unknown:
        folded = {"LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot"}
        if anim.rig.kind == "R6" and anim.unknown <= folded:
            q["info"]["r6_note"] = "R6 has no elbows, knees, hands or feet: those keys were skipped"
        else:
            q["issues"].insert(0, f"Ignored joints not on a {anim.rig.kind} rig: {', '.join(sorted(anim.unknown))}")
    if anim.flattened: q["info"]["r6_crouch"] = "R6 legs cannot bend, so crouch drops were removed to keep the feet on the floor"
    report = {"name": anim.name, "rig": anim.rig.kind, "length": anim.length, "loop": anim.loop, "priority": anim.priority,
              "keyframes": len(anim.keys), "markers": [[round(t, 3), m["name"]] for t, _, _, _, ms, _ in anim.keys for m in ms],
              "issues": q["issues"], "info": q["info"], "files": {k: os.path.basename(v) for k, v in files.items()}}
    json.dump(report, open(os.path.join(a.out, anim.name + ".report.json"), "w"), indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
