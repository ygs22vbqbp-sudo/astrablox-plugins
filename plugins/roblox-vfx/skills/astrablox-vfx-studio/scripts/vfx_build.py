# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Build a Roblox VFX package from an effect spec (JSON): a real effect model plus the code to play it.

    python vfx_build.py presets/fireball.json --out out/ [--textures textures.json]

Writes, for an effect named Fireball:
  out/Fireball.rbxmx         Model "Fireball" with Root (anchored, invisible, no collision) + Attachments,
                             ParticleEmitters, Beams, Trails, lights, mesh parts, a Timeline module and VFXPlayer.
                             Studio: right-click ReplicatedStorage > Insert from File.
  out/Fireball.build.luau    The same model built by code: run it with the Roblox Studio MCP (execute_luau) or the
                             command bar. Puts it in ReplicatedStorage.VFX and never replaces an existing effect.
  out/Fireball.demo.luau     A test Script: plays the effect in front of the spawn every few seconds.
  out/Fireball.report.json   Layers, particle budget, textures used (and which are placeholders), warnings.

Textures: textures.json maps texture names (from vfx_textures.py) to uploaded ids, e.g.
  {"glow": "rbxassetid://123", "fire_flipbook": "rbxassetid://456"}
Missing ones fall back to Roblox's built-in particle textures (and lose their flipbook), and the report says so.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rbxmx import Inst, V3, V2, C3, C3u8, CF, NS, CS, NR, Enum, Content, Ref, Source, write

BUILTIN = {   # Roblox's own particle textures, always available (no flipbooks)
    "smoke": "rbxasset://textures/particles/smoke_main.dds",
    "fire": "rbxasset://textures/particles/fire_main.dds",
    "sparkle": "rbxasset://textures/particles/sparkles_main.dds",
}
FALLBACK = {"glow": "sparkle", "soft_dot": "sparkle", "spark": "sparkle", "star": "sparkle", "impact": "sparkle", "ring": "sparkle",
            "slash": "sparkle", "rune_circle": "sparkle", "swirl": "sparkle", "lightning": "sparkle", "trail": "sparkle", "energy": "smoke",
            "droplet": "sparkle", "snowflake": "sparkle", "smoke_soft": "smoke", "smoke_flipbook": "smoke", "fire_flipbook": "fire",
            "explosion_flipbook": "fire"}
FLIPBOOK_TEX = {"smoke_flipbook", "fire_flipbook", "explosion_flipbook"}
PARTICLE_BUDGET = 400          # live particles for one effect; more than that hurts phones


def seq_num(v, default):
    if v is None: v = default
    if isinstance(v, (int, float)): return NS(v)
    return NS([tuple(k) for k in v])


def seq_col(v, default="#ffffff"):
    if v is None: v = default
    if isinstance(v, str): return CS(v)
    return CS([(k[0], k[1]) for k in v])


def rng(v, default):
    v = default if v is None else v
    return NR(v, v) if isinstance(v, (int, float)) else NR(v[0], v[1])


class Builder:
    def __init__(self, spec, textures):
        self.spec, self.textures = spec, textures
        self.events, self.warnings, self.tex_used, self.placeholders = [], [], {}, []
        self.live = 0.0

    def tex(self, name):
        if not name: return "", False
        if name.startswith("rbxasset"): return name, True
        if name in self.textures: self.tex_used[name] = self.textures[name]; return self.textures[name], True
        fb = BUILTIN[FALLBACK.get(name, "sparkle")]
        if name not in self.placeholders: self.placeholders.append(name)
        return fb, False

    def ev(self, t, kind, path=None, **kw):
        e = {"t": round(float(t), 4), "kind": kind}
        if path: e["path"] = path
        e.update(kw); self.events.append(e)

    def windows(self, layer, path):
        if layer.get("always"):        # on from the start until the handle is stopped (auras, weather, portals)
            self.ev(layer.get("start", 0), "enable", path, value=True)
        for w in layer.get("enabled", []):
            self.ev(w[0], "enable", path, value=True); self.ev(w[1], "enable", path, value=False)
        for b in layer.get("burst", []):
            self.ev(b[0], "emit", path, count=int(b[1]))
        for tw in layer.get("tweens", []):
            self.ev(tw["t"], "tween", path, dur=tw.get("dur", 0.3), style=tw.get("ease", "Quad"), dir=tw.get("dir", "Out"), props=tw["props"])

    def particles(self, L, att, path):
        url, ok = self.tex(L.get("texture", "glow"))
        fb = L.get("flipbook")
        props = dict(
            Enabled=False, Rate=float(L.get("rate", 0)), Lifetime=rng(L.get("lifetime"), [0.5, 1]), Speed=rng(L.get("speed"), [1, 3]),
            SpreadAngle=V2(*L.get("spread", [180, 180])), Size=seq_num(L.get("size"), [[0, 1], [1, 0]]),
            Transparency=seq_num(L.get("transparency"), [[0, 0], [0.7, 0.2], [1, 1]]), Color=seq_col(L.get("color")),
            LightEmission=float(L.get("light_emission", 1)), LightInfluence=float(L.get("light_influence", 0)), Brightness=float(L.get("brightness", 1)),
            ZOffset=float(L.get("zoffset", 0)), Drag=float(L.get("drag", 0)), Acceleration=V3(*L.get("acceleration", [0, 0, 0])),
            Rotation=rng(L.get("rotation"), [0, 360]), RotSpeed=rng(L.get("rot_speed"), [-30, 30]), LockedToPart=bool(L.get("locked", False)),
            Shape=Enum("ParticleEmitterShape", L.get("shape", "Box")), ShapeStyle=Enum("ParticleEmitterShapeStyle", L.get("shape_style", "Volume")),
            ShapeInOut=Enum("ParticleEmitterShapeInOut", L.get("shape_in_out", "Outward")), EmissionDirection=Enum("NormalId", L.get("direction", "Top")),
            Orientation=Enum("ParticleOrientation", L.get("orientation", "FacingCamera")), Texture=Content(url), TimeScale=float(L.get("time_scale", 1)),
            VelocityInheritance=float(L.get("inherit", 0)))
        if L.get("squash"): props["Squash"] = seq_num(L["squash"], 0)
        if fb and ok and L.get("texture") in FLIPBOOK_TEX:
            props.update(FlipbookLayout=Enum("ParticleFlipbookLayout", fb.get("layout", "Grid4x4")), FlipbookMode=Enum("ParticleFlipbookMode", fb.get("mode", "OneShot")),
                         FlipbookFramerate=rng(fb.get("fps"), [16, 24]), FlipbookStartRandom=bool(fb.get("start_random", False)))
        elif fb:
            self.warnings.append(f"{L['name']}: flipbook off until {L.get('texture')} is uploaded (textures.json)")
        att.add(Inst("ParticleEmitter", L["name"], **props))
        self.windows(L, path)
        life = rng(L.get("lifetime"), [0.5, 1]).v[1]
        live = sum(b[1] for b in L.get("burst", [])) + float(L.get("rate", 0)) * life
        self.live += live
        if L.get("rate", 0) > 300 and not L.get("area"): self.warnings.append(f"{L['name']}: Rate {L['rate']} is very high; use bursts or fewer, bigger particles")

    def beam(self, L, root, atts, path):
        a0, a1 = atts.get(L["from"]), atts.get(L["to"])
        if not a0 or not a1: raise SystemExit(f"Beam {L['name']}: attachments {L['from']} / {L['to']} not defined in 'attachments'")
        url, _ = self.tex(L.get("texture", "lightning"))
        w = L.get("width", [1, 1])
        root.add(Inst("Beam", L["name"], Enabled=False, Attachment0=Ref(a0), Attachment1=Ref(a1), Texture=Content(url), Color=seq_col(L.get("color")),
                      Transparency=seq_num(L.get("transparency"), 0), Width0=float(w[0]), Width1=float(w[1]), FaceCamera=bool(L.get("face_camera", True)),
                      Segments=int(L.get("segments", 10)), CurveSize0=float(L.get("curve", [0, 0])[0]), CurveSize1=float(L.get("curve", [0, 0])[1]),
                      LightEmission=float(L.get("light_emission", 1)), LightInfluence=float(L.get("light_influence", 0)), Brightness=float(L.get("brightness", 1)),
                      TextureMode=Enum("TextureMode", L.get("texture_mode", "Wrap")), TextureLength=float(L.get("texture_length", 4)),
                      TextureSpeed=float(L.get("texture_speed", 1)), ZOffset=float(L.get("zoffset", 0))))
        self.windows(L, path)

    def trail(self, L, root, atts, path):
        a0, a1 = atts.get(L["from"]), atts.get(L["to"])
        if not a0 or not a1: raise SystemExit(f"Trail {L['name']}: attachments {L['from']} / {L['to']} not defined")
        url, _ = self.tex(L.get("texture", "trail"))
        root.add(Inst("Trail", L["name"], Enabled=False, Attachment0=Ref(a0), Attachment1=Ref(a1), Texture=Content(url), Color=seq_col(L.get("color")),
                      Transparency=seq_num(L.get("transparency"), [[0, 0], [1, 1]]), Lifetime=float(L.get("lifetime", 0.3)),
                      WidthScale=seq_num(L.get("width_scale"), [[0, 1], [1, 0]]), FaceCamera=bool(L.get("face_camera", True)), MinLength=float(L.get("min_length", 0.05)),
                      LightEmission=float(L.get("light_emission", 1)), LightInfluence=float(L.get("light_influence", 0)), Brightness=float(L.get("brightness", 1)),
                      TextureMode=Enum("TextureMode", L.get("texture_mode", "Stretch"))))
        self.windows(L, path)

    def light(self, L, root, path):
        kind = L.get("kind", "PointLight")
        props = dict(Enabled=True, Brightness=float(L.get("keys", [[0, 0]])[0][1]), Color=C3(L.get("color", "#ffffff")), Range=float(L.get("range", 12)), Shadows=bool(L.get("shadows", False)))
        if kind == "SpotLight": props["Angle"] = float(L.get("angle", 60))
        root.add(Inst(kind, L["name"], **props))
        keys = L.get("keys", [])
        for (t0, b0), (t1, b1) in zip(keys, keys[1:]):
            self.ev(t0, "tween", path, dur=t1 - t0, style=L.get("ease", "Quad"), dir="Out", props={"Brightness": b1})

    def mesh(self, L, model, path):
        shape = L.get("shape", "ball")
        size = L.get("size", [1, 1, 1]); pos = L.get("offset", [0, 0, 0]); rot = L.get("rotation", [0, 0, 0])
        common = dict(Anchored=True, CanCollide=False, CanQuery=False, CanTouch=False, CastShadow=False, size=V3(*size), CFrame=CF(pos, rot),
                      Transparency=float(L.get("transparency", 1)), Color3uint8=C3u8(L.get("color", "#ffffff")), Material=Enum("Material", L.get("material", "Neon")))
        mesh_id = L.get("mesh_id") or self.textures.get(L.get("mesh", ""), "")
        if shape == "meshpart" and mesh_id:
            p = Inst("MeshPart", L["name"], MeshId=Content(mesh_id), **common)
            tex = L.get("texture_id") or self.textures.get(L.get("mesh_texture", ""), "")
            if tex: p.set(TextureID=Content(tex))
            self.tex_used[L.get("mesh", L["name"])] = mesh_id
        else:
            if shape == "meshpart":   # mesh not uploaded yet: stand-in primitive, said in the report
                shape = L.get("fallback_shape", "ball")
                if L.get("mesh", L["name"]) not in self.placeholders: self.placeholders.append(L.get("mesh", L["name"]))
                self.warnings.append(f"{L['name']}: mesh {L.get('mesh', '?')} not uploaded yet, using a {shape} stand-in")
            p = Inst("Part", L["name"], shape=Enum("PartType", {"ball": "Ball", "cylinder": "Cylinder", "block": "Block"}[shape]), **common)
        model.add(p)
        for k in L.get("keys", []):
            props = {}
            if "size" in k: props["Size"] = ("Vector3", k["size"])
            if "transparency" in k: props["Transparency"] = float(k["transparency"])
            if "color" in k: props["Color"] = ("Color3", k["color"])
            if k.get("dur", 0) <= 0: self.ev(k["t"], "set", path, props=props)
            else: self.ev(k["t"], "tween", path, dur=k["dur"], style=k.get("ease", "Quad"), dir=k.get("dir", "Out"), props=props)

    def build(self):
        S = self.spec; name = S["name"]
        model = Inst("Model", name)
        root = model.add(Inst("Part", "Root", Anchored=True, CanCollide=False, CanQuery=False, CanTouch=False, CastShadow=False, Transparency=1.0,
                              size=V3(1, 1, 1), CFrame=CF((0, 0, 0)), Locked=True))
        model.set(PrimaryPart=Ref(root))
        atts = {n: root.add(Inst("Attachment", n, CFrame=CF(tuple(p[:3]), tuple(p[3:6]) if len(p) > 3 else (0, 0, 0)))) for n, p in S.get("attachments", {"Core": [0, 0, 0]}).items()}
        areas = {}
        for L in S["layers"]:
            t = L["type"]
            if t == "particles" and L.get("area"):
                # Emitters inside an Attachment emit from a point; Shape (Box, Sphere, Cylinder, Disc) only works on a part,
                # scaled to its size. Area emitters get their own invisible part.
                pn = L.get("area_name", L["name"] + "Area")
                if pn not in areas:
                    areas[pn] = model.add(Inst("Part", pn, Anchored=True, CanCollide=False, CanQuery=False, CanTouch=False, CastShadow=False,
                                               Transparency=1.0, size=V3(*L["area"]), Locked=True,
                                               CFrame=CF(tuple(L.get("offset", (0, 0, 0))), tuple(L.get("area_rotation", (0, 0, 0))))))
                self.particles(L, areas[pn], f"{pn}.{L['name']}")
            elif t == "particles":
                an = L.get("attachment", "Core")
                if an not in atts: atts[an] = root.add(Inst("Attachment", an, CFrame=CF(tuple(L.get("offset", (0, 0, 0))))))
                self.particles(L, atts[an], f"Root.{an}.{L['name']}")
            elif t == "beam": self.beam(L, root, atts, f"Root.{L['name']}")
            elif t == "trail": self.trail(L, root, atts, f"Root.{L['name']}")
            elif t == "light": self.light(L, root, f"Root.{L['name']}")
            elif t == "mesh": self.mesh(L, model, L["name"])
            elif t == "shake": self.ev(L["t"], "shake", magnitude=float(L.get("magnitude", 0.5)), dur=float(L.get("duration", 0.4)))
            elif t == "sound": self.ev(L["t"], "sound", id=L["id"], volume=float(L.get("volume", 0.7)), speed=float(L.get("speed", 1)))
            else: raise SystemExit(f"Unknown layer type {t}")
        self.events.sort(key=lambda e: e["t"])
        dur = float(S.get("duration", max([e["t"] for e in self.events] + [1])))
        linger = max([rng(L.get("lifetime"), [0.5, 1]).v[1] for L in S["layers"] if L["type"] == "particles"] + [0.5]) + 0.2
        model.add(Inst("ModuleScript", "Timeline", Source=Source(timeline_luau(dur, bool(S.get("loop", False)), linger, self.events))))
        model.add(Inst("ModuleScript", "VFXPlayer", Source=Source(open(os.path.join(HERE, "VFXPlayer.luau")).read())))
        if self.live > PARTICLE_BUDGET: self.warnings.append(f"About {int(self.live)} particles alive at the peak; aim for under {PARTICLE_BUDGET} (phones)")
        return model, dur


# ---------------------------------------------------------------------------------------------------------------
# Luau output
# ---------------------------------------------------------------------------------------------------------------
def lua_val(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(round(float(v), 5)) if isinstance(v, float) else str(v)
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, tuple) and v[0] == "Vector3": return f"Vector3.new({', '.join(lua_val(float(x)) for x in v[1])})"
    if isinstance(v, tuple) and v[0] == "Color3": return lua_color(v[1])
    if isinstance(v, dict): return "{ " + ", ".join(f"{k} = {lua_val(x)}" for k, x in v.items()) + " }"
    if isinstance(v, list): return "{ " + ", ".join(lua_val(x) for x in v) + " }"
    raise TypeError(v)


def lua_color(c):
    c3 = C3(c) if isinstance(c, str) else C3(*c)
    return f"Color3.new({', '.join(repr(round(x, 4)) for x in c3.v)})"


def timeline_luau(dur, loop, linger, events):
    lines = ["-- Generated by AstraBlox VFX Studio. Times in seconds from the start of the effect.", "return {",
             f"\tduration = {round(dur, 4)},", f"\tloop = {lua_val(loop)},", f"\tlinger = {round(linger, 3)},", "\tevents = {"]
    for e in events:
        lines.append("\t\t" + lua_val(e) + ",")
    lines += ["\t},", "}", ""]
    return "\n".join(lines)


NAME_MAP = {"size": "Size", "shape": "Shape", "Color3uint8": "Color"}


def luau_value(v, refs):
    from rbxmx import V3 as _V3
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, V3): return f"Vector3.new({', '.join(repr(float(x)) for x in v.v)})"
    if isinstance(v, V2): return f"Vector2.new({', '.join(repr(float(x)) for x in v.v)})"
    if isinstance(v, C3u8) or isinstance(v, C3): return f"Color3.new({', '.join(repr(round(x, 4)) for x in v.v)})"
    if isinstance(v, CF): return "CFrame.new(" + ", ".join(repr(round(float(x), 5)) for x in list(v.p) + [v.m[i][j] for i in range(3) for j in range(3)]) + ")"
    if isinstance(v, NS): return "NumberSequence.new({" + ", ".join(f"NumberSequenceKeypoint.new({t}, {val}, {e})" for t, val, e in v.k) + "})"
    if isinstance(v, CS): return "ColorSequence.new({" + ", ".join(f"ColorSequenceKeypoint.new({t}, Color3.new({round(c[0], 4)}, {round(c[1], 4)}, {round(c[2], 4)}))" for t, c in v.k) + "})"
    if isinstance(v, NR): return f"NumberRange.new({v.v[0]}, {v.v[1]})"
    if isinstance(v, Enum): return f"Enum.{v.enum}.{v.item}"
    if isinstance(v, Content): return json.dumps(v.url)
    if isinstance(v, Ref): return refs[v.inst.ref] if v.inst else "nil"
    if isinstance(v, Source): return "[==[" + v.code + "]==]"
    raise TypeError(type(v))


def build_luau(model):
    """Luau that creates the model in ReplicatedStorage.VFX (never replaces an existing effect)."""
    out = ["-- Generated by AstraBlox VFX Studio: creates the effect in ReplicatedStorage.VFX.",
           "-- Run with the Roblox Studio MCP (execute_luau) or paste into the command bar.",
           "local ReplicatedStorage = game:GetService(\"ReplicatedStorage\")",
           "local folder = ReplicatedStorage:FindFirstChild(\"VFX\") or Instance.new(\"Folder\")",
           "folder.Name = \"VFX\"", "folder.Parent = ReplicatedStorage"]
    refs, order, deferred = {}, [], []
    def walk(inst, parent_var):
        var = f"i{len(order) + 1}"; refs[inst.ref] = var; order.append((inst, var, parent_var))
        for c in inst.children: walk(c, var)
    walk(model, None)
    for inst, var, parent_var in order:
        out.append(f"local {var} = Instance.new(\"{inst.cls}\")")
        for n, v in inst.props.items():
            if isinstance(v, Ref): deferred.append((var, NAME_MAP.get(n, n), v)); continue
            out.append(f"{var}.{NAME_MAP.get(n, n)} = {luau_value(v, refs)}")
        if parent_var: out.append(f"{var}.Parent = {parent_var}")
    for var, n, v in deferred:
        out.append(f"{var}.{n} = {luau_value(v, refs)}")
    top = refs[model.ref]
    out += [f"local wanted = {top}.Name", "local name, n = wanted, 1",
            "while folder:FindFirstChild(name) do n += 1; name = wanted .. \"_\" .. n end",
            f"{top}.Name = name", f"{top}.Parent = folder",
            "print(\"[AstraBlox VFX] Added ReplicatedStorage.VFX.\" .. name)"]
    return "\n".join(out) + "\n"


def demo_luau(name):
    return f'''-- Test for the {name} effect: put this Script in ServerScriptService and press Play.
-- It plays the effect 12 studs in front of the first SpawnLocation every 3 seconds.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local effect = ReplicatedStorage:WaitForChild("VFX"):WaitForChild("{name}") :: Model
local VFXPlayer = require(effect:WaitForChild("VFXPlayer") :: ModuleScript) :: any
local spawnPart = Workspace:FindFirstChildWhichIsA("SpawnLocation", true)
local origin = if spawnPart then spawnPart.CFrame * CFrame.new(0, 4, -12) else CFrame.new(0, 5, -12)
while true do
	VFXPlayer.play(effect, origin)
	task.wait(3)
end
'''


def _hex_hsv(h):
    import colorsys
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return colorsys.rgb_to_hsv(r, g, b)


def _hsv_hex(hh, s, v):
    import colorsys
    return "#" + "".join(f"{round(c * 255):02x}" for c in colorsys.hsv_to_rgb(hh % 1, min(max(s, 0), 1), min(max(v, 0), 1)))


def restyle(spec, recolor=None, scale=1.0, name=None):
    """Variant of an effect: recolor moves every tinted colour to the target hue (whites and greys stay),
    scale multiplies sizes, speeds, offsets and light ranges together so the motion keeps its shape."""
    S = json.loads(json.dumps(spec))
    if name: S["name"] = name
    if recolor:
        th, ts, _ = _hex_hsv(recolor)
        base = None
        for L in S["layers"]:                    # the most saturated colour defines the effect's hue
            for c in _colors(L):
                h, s, v = _hex_hsv(c)
                if s > 0.25 and (base is None or s > base[1]): base = (h, s)
        shift = (th - base[0]) if base else 0
        def rc(c):
            h, s, v = _hex_hsv(c)
            if s < 0.12: return c                              # white-hot cores and grey smoke keep their look
            return _hsv_hex(h + shift, s if ts > 0.05 else s * 0.1, v)
        for L in S["layers"]:
            for k in ("color",):
                if isinstance(L.get(k), str): L[k] = rc(L[k])
                elif isinstance(L.get(k), list): L[k] = [[t, rc(c)] for t, c in L[k]]
            for kk in L.get("keys", []):
                if isinstance(kk, dict) and isinstance(kk.get("color"), str): kk["color"] = rc(kk["color"])
    if scale != 1:
        k = float(scale)
        S["attachments"] = {n: [x * k for x in p[:3]] + list(p[3:]) for n, p in S.get("attachments", {"Core": [0, 0, 0]}).items()}
        for L in S["layers"]:
            if "size" in L:
                L["size"] = (L["size"] * k if isinstance(L["size"], (int, float)) else
                             [[t, v * k] for t, v in L["size"]] if L["type"] != "mesh" else [v * k for v in L["size"]])
            for key in ("speed", "acceleration", "offset", "width"):
                if key in L: L[key] = [v * k for v in L[key]] if isinstance(L[key], list) else L[key] * k
            if "range" in L: L["range"] = L["range"] * k
            if L["type"] == "shake": L["magnitude"] = L.get("magnitude", 0.5) * min(k, 2)
            for kk in L.get("keys", []):
                if isinstance(kk, dict) and "size" in kk: kk["size"] = [v * k for v in kk["size"]]
    return S


def _colors(L):
    c = L.get("color")
    out = [c] if isinstance(c, str) else [x[1] for x in c] if isinstance(c, list) else []
    out += [kk["color"] for kk in L.get("keys", []) if isinstance(kk, dict) and isinstance(kk.get("color"), str)]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out", default="vfx_out"); ap.add_argument("--textures", default=None)
    ap.add_argument("--recolor", help="target colour, e.g. #7a3cff turns the fireball into a purple one")
    ap.add_argument("--scale", type=float, default=1.0, help="size multiplier (sizes, speeds, ranges together)")
    ap.add_argument("--name", help="new effect name for a variant")
    a = ap.parse_args()
    spec = restyle(json.load(open(a.spec)), a.recolor, a.scale, a.name)
    textures = json.load(open(a.textures)) if a.textures and os.path.exists(a.textures) else {}
    os.makedirs(a.out, exist_ok=True)
    b = Builder(spec, textures)
    model, dur = b.build()
    name = spec["name"]
    files = {"rbxmx": write(os.path.join(a.out, name + ".rbxmx"), [model])}
    for kind, text in (("build", build_luau(model)), ("demo", demo_luau(name))):
        p = os.path.join(a.out, f"{name}.{kind}.luau"); open(p, "w").write(text); files[kind] = p
    report = {"name": name, "duration": dur, "loop": bool(spec.get("loop")), "layers": [{"type": L["type"], "name": L.get("name", L["type"])} for L in spec["layers"]],
              "events": len(b.events), "peak_particles_estimate": int(b.live), "textures_uploaded": b.tex_used, "textures_placeholder": b.placeholders,
              "warnings": b.warnings, "files": {k: os.path.basename(v) for k, v in files.items()}}
    json.dump(report, open(os.path.join(a.out, name + ".report.json"), "w"), indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
