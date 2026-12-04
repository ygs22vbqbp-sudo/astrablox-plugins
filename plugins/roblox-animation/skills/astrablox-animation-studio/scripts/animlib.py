# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Animation spec -> keyframes, sampling (the same interpolation Roblox uses) and quality checks."""
import json, math
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from rigs import Rig, euler, to_euler

EASE_STYLES = ("Linear", "Constant", "Elastic", "Cubic", "Bounce", "CubicV2")
EASE_DIRS = ("In", "Out", "InOut")


def ease(style, direction, t):
    """Roblox PoseEasingStyle curves. The easing on a keyframe shapes the motion from it to the next keyframe."""
    t = min(max(t, 0.0), 1.0)
    if style == "Linear": return t
    if style == "Constant": return 0.0
    def e_in(x):
        if style in ("Cubic", "CubicV2"): return x ** 3
        if style == "Elastic": return 0 if x in (0, 1) else -(2 ** (10 * x - 10)) * math.sin((x * 10 - 10.75) * 2 * math.pi / 3)
        if style == "Bounce": return 1 - _bounce_out(1 - x)
        return x
    if direction == "In": return e_in(t)
    if direction == "Out": return 1 - e_in(1 - t)
    return e_in(2 * t) / 2 if t < 0.5 else 1 - e_in(2 - 2 * t) / 2


def _bounce_out(x):
    n, d = 7.5625, 2.75
    if x < 1 / d: return n * x * x
    if x < 2 / d: x -= 1.5 / d; return n * x * x + 0.75
    if x < 2.5 / d: x -= 2.25 / d; return n * x * x + 0.9375
    x -= 2.625 / d; return n * x * x + 0.984375


def mirror_name(n):
    return n.replace("Left", "\0").replace("Right", "Left").replace("\0", "Right")


class Anim:
    """Resolved animation: for every joint, its keyed (time, R_body, p_body, easing) in time order."""
    def __init__(self, spec, rig=None, mirror=False):
        self.spec = spec
        self.rig = Rig(rig or spec.get("rig", "R15"))
        self.name = spec["name"] + ("Mirror" if mirror and not spec.get("mirror_name") else "")
        if mirror and spec.get("mirror_name"): self.name = spec["mirror_name"]
        keys = sorted(spec["keys"], key=lambda k: k["t"])
        self.length = float(spec.get("length", keys[-1]["t"]))
        self.loop = bool(spec.get("loop", False))
        self.priority = spec.get("priority", "Action")
        self.move_speed = float(spec.get("move_speed", 0))
        base = spec.get("base", {})
        self.unknown = set(); self.flattened = False
        self.keys = []                                 # [(t, {part: (R, p)}, style, dir, markers, label)]
        for k in keys:
            pose = {}
            for raw, v in {**({} if k.get("no_base") else base), **k.get("pose", {})}.items():
                n = mirror_name(raw) if mirror else raw
                part = self.rig.name(n)
                if part is None: self.unknown.add(raw); continue
                rot = v.get("rot", [0, 0, 0]) if isinstance(v, dict) else v
                pos = v.get("pos", [0, 0, 0]) if isinstance(v, dict) else [0, 0, 0]
                if mirror: rot = [rot[0], -rot[1], -rot[2]]; pos = [-pos[0], pos[1], pos[2]]
                R = euler(rot)
                if part in pose:                       # R6: an R15 torso/limb pair folds into one part
                    R = pose[part][0] @ R; pos = list(np.asarray(pose[part][1]) + np.asarray(pos))
                pose[part] = (R, np.asarray(pos, float))
            if self.rig.kind == "R6" and "Torso" in pose and pose["Torso"][1][1] < 0:
                R_, p_ = pose["Torso"]; pose["Torso"] = (R_, np.array([p_[0], 0.0, p_[2]])); self.flattened = True
            plant = k.get("plant", spec.get("plant_feet", False))
            if self.rig.kind == "R15" and plant:
                sides = ("Left", "Right") if plant is True else tuple(plant)
                if mirror: sides = tuple(mirror_name(x) for x in sides)
                feet = {mirror_name(s_) if mirror else s_: ([-v[0], *v[1:]] if mirror else v) for s_, v in {**spec.get("feet", {}), **k.get("feet", {})}.items()}
                self._plant(pose, feet, sides)
            m = k.get("marker")
            markers = [] if not m else [m] if isinstance(m, (str, dict)) else list(m)
            markers = [{"name": x, "value": ""} if isinstance(x, str) else {"name": x["name"], "value": str(x.get("value", ""))} for x in markers]
            self.keys.append((float(k["t"]), pose, k.get("ease", spec.get("ease", "CubicV2")), k.get("dir", spec.get("dir", "InOut")), markers, k.get("label", "")))
        for _, _, st, dr, _, _ in self.keys:
            if st not in EASE_STYLES: raise SystemExit(f"Unknown ease {st}; use one of {EASE_STYLES}")
            if dr not in EASE_DIRS: raise SystemExit(f"Unknown ease direction {dr}; use In, Out or InOut")
        self.tracks = {}
        for t, pose, st, dr, _, _ in self.keys:
            for part, (R, p) in pose.items():
                self.tracks.setdefault(part, []).append((t, R, p, st, dr))
        root = spec.get("root_motion")                 # preview only: whole-body travel, e.g. {"keys": [[t, [x,y,z], yaw]]}
        self.root_motion = root

    def _plant(self, pose, feet, sides=("Left", "Right")):
        """Keep the feet on the floor: solve hip, knee and ankle so each ankle lands on its target and the sole stays flat.
        feet = {"Left": [dx, dz] or [dx, dz, lift], "Right": ...} moves a foot from its rest spot (studs)."""
        rig = self.rig; I = np.eye(3)
        w = rig.fk({k: v for k, v in pose.items() if k == "LowerTorso"})
        R_lt, _ = w["LowerTorso"]
        hc = np.array(rig.hrp[0], float)
        lt = rig.by["LowerTorso"]
        lt_piv = hc + (lt["pivot"] - hc) + pose.get("LowerTorso", (I, np.zeros(3)))[1]
        yaw = math.atan2(R_lt[0, 2], R_lt[2, 2])
        Ryaw = np.array([[math.cos(yaw), 0, math.sin(yaw)], [0, 1, 0], [-math.sin(yaw), 0, math.cos(yaw)]])
        fwd = Ryaw @ np.array([0, 0, -1.0])
        for side in sides:
            ul, ll, ft = rig.by[side + "UpperLeg"], rig.by[side + "LowerLeg"], rig.by[side + "Foot"]
            hip = lt_piv + R_lt @ (ul["pivot"] - lt["pivot"])
            L1 = np.linalg.norm(ul["pivot"] - ll["pivot"]); L2 = np.linalg.norm(ll["pivot"] - ft["pivot"])
            off = feet.get(side, [0, 0])
            target = ft["pivot"] + np.array([off[0], off[2] if len(off) > 2 else 0.0, off[1]])
            d_vec = target - hip; d = np.linalg.norm(d_vec)
            d = min(max(d, abs(L1 - L2) + 1e-3), L1 + L2 - 1e-4)
            u = d_vec / np.linalg.norm(d_vec)
            pole = fwd - (fwd @ u) * u; pole /= np.linalg.norm(pole) + 1e-9
            a_hip = math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
            thigh = u * math.cos(a_hip) + pole * math.sin(a_hip)
            knee = hip + thigh * L1
            shin = (hip + u * d - knee); shin /= np.linalg.norm(shin)
            def frame(down, front):
                y = -down; z = -(front - (front @ down) * down); z /= np.linalg.norm(z); x = np.cross(y, z)
                return np.stack([x, y, z], 1)
            R_ul = frame(thigh, fwd); R_ll = frame(shin, fwd); R_ft = Ryaw
            pose[side + "UpperLeg"] = (R_lt.T @ R_ul, np.zeros(3))
            pose[side + "LowerLeg"] = (R_ul.T @ R_ll, np.zeros(3))
            pose[side + "Foot"] = (R_ll.T @ R_ft, np.zeros(3))

    def sample(self, t):
        """Body-space pose {part: (R, p)} at time t, interpolated like Roblox (slerp + the keyframe's easing)."""
        out = {}
        for part, tr in self.tracks.items():
            if t <= tr[0][0]: out[part] = (tr[0][1], tr[0][2]); continue
            if t >= tr[-1][0]: out[part] = (tr[-1][1], tr[-1][2]); continue
            for (t0, R0, p0, st, dr), (t1, R1, p1, _, _) in zip(tr, tr[1:]):
                if t0 <= t <= t1:
                    a = ease(st, dr, (t - t0) / max(t1 - t0, 1e-6))
                    q = Slerp([0, 1], Rotation.from_matrix([R0, R1]))([a]).as_matrix()[0]
                    out[part] = (q, p0 + (p1 - p0) * a); break
        return out

    def root_at(self, t):
        if not self.root_motion: return None
        ks = self.root_motion["keys"]
        ts = [k[0] for k in ks]
        pos = np.array([np.interp(t, ts, [k[1][i] for k in ks]) for i in range(3)])
        yaw = np.interp(t, ts, [k[2] if len(k) > 2 else 0 for k in ks])
        return euler([0, yaw, 0]), pos


# ---------------------------------------------------------------------------------------------------------------
def _box_corners(R, c, size):
    h = np.asarray(size) / 2
    corners = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * h
    return corners @ R.T + c


def check(anim, fps=60):
    """Quality checks. Returns a dict for the report."""
    rig = anim.rig; n = max(2, int(round(anim.length * fps)) + 1)
    ts = np.linspace(0, anim.length, n)
    poses = [anim.sample(t) for t in ts]
    issues, info = [], {}
    # joint limits. Ball joints (shoulders, hips, root) are judged by how far the limb swings from rest, because
    # X-Y-Z angles flip near 180 degrees (an arm straight overhead is fine). Hinges and small joints use X-Y-Z ranges.
    SWING = {"UpperArm": 190, "UpperLeg": 135, "Left Arm": 190, "Right Arm": 190, "Left Leg": 135, "Right Leg": 135}
    worst = {}
    for t, pose in zip(ts, poses):
        for part, (R, _) in pose.items():
            ball = next((v for k, v in SWING.items() if k in part), None)
            if ball:
                down = R @ np.array([0, -1.0, 0])
                swing = np.degrees(np.arccos(np.clip(-down[1], -1, 1)))
                over = swing - ball
                back = np.degrees(np.arctan2(down[2], -down[1])) if "Leg" in part else 0
                if "Leg" in part and back > 50: over = max(over, back - 50)
                if over > 10 and over > worst.get((part, 9), (0,))[0]: worst[(part, 9)] = (over, round(float(t), 2), round(float(max(swing, back))))
                continue
            lim = rig.limits.get(part)
            if not lim or part in ("LowerTorso", "Torso"): continue
            e = to_euler(R)
            for ax, (lo, hi) in enumerate(lim):
                over = max(lo - e[ax], e[ax] - hi, 0)
                if over > 12 and over > worst.get((part, ax), (0,))[0]: worst[(part, ax)] = (over, round(float(t), 2), round(float(e[ax])))
    for (part, ax), (over, t, val) in sorted(worst.items(), key=lambda kv: -kv[1][0])[:6]:
        what = "swings" if ax == 9 else f"{'XYZ'[ax]} rotation reaches"
        issues.append(f"{part} {what} {val} degrees at {t} s, {round(over)} past a natural range")
    # snaps: angular speed between samples
    fast = {}
    for (t0, p0), (t1, p1) in zip(zip(ts, poses), zip(ts[1:], poses[1:])):
        for part in p0:
            if part not in p1: continue
            ang = np.degrees(np.linalg.norm(Rotation.from_matrix(p0[part][0].T @ p1[part][0]).as_rotvec())) * fps
            if ang > fast.get(part, (0,))[0]: fast[part] = (ang, round(float(t0), 2))
    info["fastest_joint"] = max(([p, round(v[0]), v[1]] for p, v in fast.items()), key=lambda x: x[1], default=None)
    for part, (v, t) in fast.items():
        if v > 3600: issues.append(f"{part} moves {round(v)} degrees per second near {t} s: fine for a strike smear, but check it does not read as a pop (add an in-between key or a longer strike)")
    # loop seam
    if anim.loop:
        a, b = anim.sample(0), anim.sample(anim.length)
        for part in a:
            d = np.degrees(np.linalg.norm(Rotation.from_matrix(a[part][0].T @ b[part][0]).as_rotvec()))
            if d > 2 or np.linalg.norm(a[part][1] - b[part][1]) > 0.02:
                issues.append(f"Loop seam: {part} differs by {round(d, 1)} degrees between the first and last frame")
    # ground: lowest point and feet
    feet = [p for p in rig.parts if "Foot" in p or p in ("Left Leg", "Right Leg")]
    lows, foot_tracks = [], {f: [] for f in feet}
    for t, pose in zip(ts, poses):
        w = rig.fk(pose)
        lows.append(min(_box_corners(R, c, rig.by[p]["size"])[:, 1].min() for p, (R, c) in w.items()))
        for f in feet:
            R, c = w[f]; cs = _box_corners(R, c, rig.by[f]["size"]); foot_tracks[f].append((cs[:, 1].min(), c[2]))
    lows = np.array(lows)
    info["lowest_point_studs"] = round(float(lows.min()), 2)
    if lows.min() < -0.25 and not anim.spec.get("allow_below_ground"):
        issues.append(f"A body part goes {round(-float(lows.min()), 2)} studs below the floor at {round(float(ts[int(lows.argmin())]), 2)} s; lower LowerTorso (pos y) less or bend the knees more")
    # locomotion: does the stride match the move speed? (feet planted should travel backward at move_speed)
    if anim.move_speed > 0 and anim.loop:
        speeds = []
        names = list(foot_tracks)
        Y = {f: np.array([a for a, _ in foot_tracks[f]]) for f in names}
        for f in names:
            y = Y[f]; z = np.array([b for _, b in foot_tracks[f]]); other = np.min([Y[g] for g in names if g != f], axis=0)
            planted = (y <= other + 0.03) & (y <= y.min() + 0.35)          # the lower foot carries the body
            dz = np.gradient(z, ts)
            if planted.sum() > 2: speeds.append(float(np.median(dz[planted])))
        if speeds:
            s = float(np.mean(speeds)); info["stride_speed_studs_per_s"] = round(s, 2)
            if s <= 0.2:
                issues.append("Planted feet do not move backward: the character will slide. Swing the stance leg backward while its foot is down")
            else:
                k = anim.move_speed / s
                info["play_speed_for_move_speed"] = round(k, 2)
                if abs(k - 1) > 0.15:
                    issues.append(f"Stride carries {round(s, 1)} studs/s but move_speed is {anim.move_speed}: play it at {round(k, 2)}x "
                                  f"(AnimationTrack:AdjustSpeed) or lengthen the stride, or feet will slide")
    return {"issues": issues, "info": info}
