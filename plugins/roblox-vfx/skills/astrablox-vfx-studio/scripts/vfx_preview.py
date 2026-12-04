# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Preview an AstraBlox VFX spec without Roblox: an approximate particle simulation drawn with the real textures.

    python vfx_preview.py presets/Explosion.json --out previews/            # strip of 6 frames (PNG) + clip (GIF)
    python vfx_preview.py presets/Explosion.json --out previews/ --mp4      # also an MP4 (needs ffmpeg)
    python vfx_preview.py presets/Fireball.json --recolor "#7a3cff" --name VoidBall --out previews/

What it is: a stand-in that follows the same spec as vfx_build.py (bursts, rates, enable windows, speeds, spread,
emitter shapes, drag, acceleration, size/colour/transparency curves, rotation, squash, flipbooks, beams, lights and
camera shake), so timing, shape, colour and scale can be judged in seconds, before anything is uploaded.
What it is not: a Studio render. Roblox's bloom, scene lighting, depth sorting and some emitter details differ.
The final check is always a play test in Studio.

Grid squares on the ground are 4 x 4 studs. The grey figure is a 5-stud R15 character for scale.
"""
import argparse, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vfx_textures
from vfx_build import restyle, FLIPBOOK_TEX

NORMAL = {"Top": (0, 1, 0), "Bottom": (0, -1, 0), "Front": (0, 0, -1), "Back": (0, 0, 1), "Right": (1, 0, 0), "Left": (-1, 0, 0)}
FB_GRID = {"Grid2x2": 2, "Grid4x4": 4, "Grid8x8": 8}


# ---------------------------------------------------------------------------------------------------------------
# curves
def num_seq(v, default):
    v = default if v is None else v
    if isinstance(v, (int, float)): return lambda x, c=float(v): np.full(np.shape(x), c) if np.ndim(x) else c
    t = [k[0] for k in v]; y = [k[1] for k in v]
    return lambda x: np.interp(x, t, y)


def hex_rgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def col_seq(v):
    v = "#ffffff" if v is None else v
    if isinstance(v, str): c = hex_rgb(v); return lambda x: np.broadcast_to(c, np.shape(x) + (3,)) if np.ndim(x) else c
    t = [k[0] for k in v]; cs = np.array([hex_rgb(k[1]) for k in v])
    return lambda x: np.stack([np.interp(x, t, cs[:, i]) for i in range(3)], -1)


def rng_of(v, default):
    v = default if v is None else v
    return (float(v), float(v)) if isinstance(v, (int, float)) else (float(v[0]), float(v[1]))


def keys_at(keys, t):
    if not keys: return 0.0
    ts = [k[0] for k in keys]; vs = [k[1] for k in keys]
    return float(np.interp(t, ts, vs))


def rot(axis, ang):
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis) + 1e-9
    x, y, z = axis; c, s = math.cos(ang), math.sin(ang); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def basis(d):
    d = np.asarray(d, float); d /= np.linalg.norm(d) + 1e-9
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(d, a); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    return d, e1, e2


# ---------------------------------------------------------------------------------------------------------------
# simulation
class Emitter:
    def __init__(self, L, origin, rng):
        self.L, self.rng = L, rng
        self.origin = np.array(origin, float)
        self.dir = np.array(NORMAL[L.get("direction", "Top")], float)
        self.spread = [math.radians(a) for a in L.get("spread", [180, 180])]
        self.area = np.array(L["area"], float) if L.get("area") else None
        self.shape = L.get("shape", "Box") if self.area is not None else "Point"
        self.style, self.inout = L.get("shape_style", "Volume"), L.get("shape_in_out", "Outward")
        self.life, self.speed = rng_of(L.get("lifetime"), [0.5, 1]), rng_of(L.get("speed"), [1, 3])
        self.rot0, self.rots = rng_of(L.get("rotation"), [0, 360]), rng_of(L.get("rot_speed"), [-30, 30])
        self.size, self.trans = num_seq(L.get("size"), [[0, 1], [1, 0]]), num_seq(L.get("transparency"), [[0, 0], [0.7, 0.2], [1, 1]])
        self.squash = num_seq(L.get("squash"), 0) if L.get("squash") else None
        self.color = col_seq(L.get("color"))
        self.acc = np.array(L.get("acceleration", [0, 0, 0]), float)
        self.drag = float(L.get("drag", 0))
        self.le, self.bright = float(L.get("light_emission", 1)), float(L.get("brightness", 1))
        self.infl = float(L.get("light_influence", 0))
        self.orient = L.get("orientation", "FacingCamera")
        fb = L.get("flipbook")
        self.fb = (fb, FB_GRID.get(fb.get("layout", "Grid4x4"), 4), rng_of(fb.get("fps"), [16, 24])) if fb and L.get("texture") in FLIPBOOK_TEX else None
        self.rate, self.acc_n = float(L.get("rate", 0)), 0.0
        self.windows = [tuple(w) for w in L.get("enabled", [])]
        if L.get("always"): self.windows.append((L.get("start", 0), 1e9))
        self.bursts = [tuple(b) for b in L.get("burst", [])]
        self.p = {k: [] for k in ("pos", "vel", "age", "life", "rot", "rots", "fbfps", "fb0")}
        self.zoff = float(L.get("zoffset", 0))

    def spawn_one(self):
        r = self.rng; d = self.dir
        if self.shape == "Point":
            pos = self.origin.copy(); base = d
        else:
            half = self.area / 2
            if self.shape == "Box":
                pos = self.origin + (r.uniform(-1, 1, 3) * half)
                if self.style == "Surface": pos = pos - d * (d @ (pos - self.origin)) + d * (np.abs(d) @ half)
                base = d
            elif self.shape == "Sphere":
                v = r.normal(size=3); v /= np.linalg.norm(v)
                if self.style == "Volume": v *= r.uniform() ** (1 / 3)
                pos = self.origin + v * half; base = v / (np.linalg.norm(v) + 1e-9)
            else:                                            # Cylinder / Disc: axis along EmissionDirection
                ax, e1, e2 = basis(d); a = r.uniform(0, 2 * math.pi)
                rad = 1.0 if self.style == "Surface" else math.sqrt(r.uniform())
                radial = e1 * math.cos(a) + e2 * math.sin(a)
                h = 0.0 if self.shape == "Disc" else r.uniform(-1, 1)
                pos = self.origin + radial * rad * (np.abs(radial) @ half) + ax * h * (np.abs(ax) @ half)
                base = radial
            sign = -1 if self.inout == "Inward" else (r.choice([-1, 1]) if self.inout == "InAndOut" else 1)
            base = base * sign
        dd, e1, e2 = basis(base)
        ax_, ay_ = r.uniform(-self.spread[0], self.spread[0]), r.uniform(-self.spread[1], self.spread[1])
        v = rot(e2, ay_) @ (rot(e1, ax_) @ dd)
        P = self.p
        P["pos"].append(pos); P["vel"].append(v * r.uniform(*self.speed)); P["age"].append(0.0); P["life"].append(r.uniform(*self.life))
        P["rot"].append(math.radians(r.uniform(*self.rot0))); P["rots"].append(math.radians(r.uniform(*self.rots)))
        P["fbfps"].append(r.uniform(*self.fb[2]) if self.fb else 0); P["fb0"].append(r.integers(0, 64) if self.fb and self.fb[0].get("start_random") else 0)

    def step(self, t, dt):
        n = 0
        for bt, count in self.bursts:
            if t - dt < bt <= t or (bt == 0 and t == 0): n += int(count)
        if self.rate and any(w0 <= t < w1 for w0, w1 in self.windows):
            self.acc_n += self.rate * dt; k = int(self.acc_n); self.acc_n -= k; n += k
        for _ in range(n): self.spawn_one()
        P = self.p
        if not P["pos"]: return
        pos, vel = np.array(P["pos"]), np.array(P["vel"])
        vel = vel + self.acc * dt
        if self.drag: vel *= 2 ** (-self.drag * dt)
        pos = pos + vel * dt
        age = np.array(P["age"]) + dt; rots = np.array(P["rots"]); r_ = np.array(P["rot"]) + rots * dt
        alive = age < np.array(P["life"])
        for k, arr in (("pos", pos), ("vel", vel), ("age", age), ("rot", r_)): P[k] = list(arr[alive])
        for k in ("life", "rots", "fbfps", "fb0"): P[k] = list(np.array(P[k])[alive])

    def state(self):
        P = self.p
        if not P["pos"]: return None
        age, life = np.array(P["age"]), np.array(P["life"]); x = np.clip(age / life, 0, 1)
        return dict(pos=np.array(P["pos"]), vel=np.array(P["vel"]), x=x, age=age, rot=np.array(P["rot"]), size=self.size(x), trans=self.trans(x),
                    color=self.color(x), squash=self.squash(x) if self.squash else None, fbfps=np.array(P["fbfps"]), fb0=np.array(P["fb0"]))


def simulate(spec, fps, seed=3):
    rng = np.random.default_rng(seed)
    atts = {n: np.array(p[:3], float) for n, p in spec.get("attachments", {"Core": [0, 0, 0]}).items()}
    ems = []
    for L in spec["layers"]:
        if L["type"] != "particles": continue
        if L.get("area"): origin = L.get("offset", [0, 0, 0])
        else:
            an = L.get("attachment", "Core")
            if an not in atts: atts[an] = np.array(L.get("offset", [0, 0, 0]), float)
            origin = atts[an]
        ems.append(Emitter(L, origin, rng))
    dur = float(spec.get("duration", 1.5))
    longest = max([e.life[1] for e in ems] + [0.5])
    loop = bool(spec.get("loop"))
    warm = min(longest, 12) if loop else 0.0
    show = max(dur, 2.0) if loop else min(dur + longest * 0.6, dur + 2.5)
    dt = 1 / fps; frames = []
    T = warm + show; t = 0.0; i = 0
    while t <= T + 1e-6:
        tl = (t % dur) if loop else t                     # timeline time (loops repeat their schedule)
        for e in ems:
            e.step(tl if not loop else t, dt) if not loop else _loop_step(e, t, dt, dur)
        if t >= warm - 1e-6:
            frames.append(dict(t=t - warm, tl=tl, parts=[(e, e.state()) for e in ems]))
        i += 1; t = i * dt
    return frames, atts, dur, loop


def _loop_step(e, t, dt, dur):
    # bursts repeat every cycle; rate windows use time within the cycle
    tl = t % dur
    saved = e.bursts
    e.bursts = [(b[0], b[1]) for b in saved]
    n = 0
    for bt, count in saved:
        if (tl - dt < bt <= tl) or (bt == 0 and tl < dt): n += int(count)
    e.bursts = []
    e.step(tl, dt)
    e.bursts = saved
    for _ in range(n): e.spawn_one()


# ---------------------------------------------------------------------------------------------------------------
# drawing
class Cam:
    def __init__(self, yaw=-32, pitch=22):
        Ry = rot((0, 1, 0), math.radians(yaw)); Rx = rot((1, 0, 0), math.radians(pitch))
        self.R = Rx @ Ry                                   # world -> view
        self.view = self.R.T @ np.array([0, 0, -1.0])      # direction the camera looks, in world space
        self.right, self.up = self.R.T @ np.array([1.0, 0, 0]), self.R.T @ np.array([0, 1.0, 0])
        self.scale, self.cx, self.cy, self.shake = 10.0, 0.0, 0.0, np.zeros(2)

    def to_view(self, p): return np.asarray(p) @ self.R.T
    def px(self, p):
        v = self.to_view(p); return np.stack([self.cx + (v[..., 0] + self.shake[0]) * self.scale, self.cy - (v[..., 1] + self.shake[1]) * self.scale], -1)
    def lin(self, d):
        v = np.asarray(d) @ self.R.T; return np.stack([v[..., 0] * self.scale, -v[..., 1] * self.scale], -1)


def load_textures(cache):
    if not os.path.isdir(cache) or len([f for f in os.listdir(cache) if f.endswith(".png")]) < len(vfx_textures.TEXTURES):
        vfx_textures.generate(cache, size=128)
    tex = {}
    for n in vfx_textures.TEXTURES:
        a = np.asarray(Image.open(os.path.join(cache, n + ".png")).convert("RGBA"), np.float32) / 255
        tex[n] = a
    return tex


def sample(img, u, v, wrap_u=False):
    h, w = img.shape[:2]
    x = u * (w - 1); y = v * (h - 1)
    if wrap_u: x = np.mod(x, w - 1)
    x0 = np.clip(np.floor(x).astype(int), 0, w - 1); y0 = np.clip(np.floor(y).astype(int), 0, h - 1)
    x1 = np.clip(x0 + 1, 0, w - 1); y1 = np.clip(y0 + 1, 0, h - 1); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) + img[y0, x1] * fx) * (1 - fy) + (img[y1, x0] * (1 - fx) + img[y1, x1] * fx) * fy


def draw_quad(canvas, c2, PA, PB, img, color, alpha, le, bright, u_rep=1.0, u_off=0.0, wrap=False, color_fn=None):
    """Composite img mapped onto the parallelogram c2 +- PA +- PB (2D pixels). PA spans texture u, PB texture v (up)."""
    H, W = canvas.shape[:2]
    M = np.array([[PA[0], PB[0]], [PA[1], PB[1]]])
    det = np.linalg.det(M)
    if abs(det) < 0.25 or alpha <= 0.003: return
    ext = np.abs(PA) + np.abs(PB)
    x0, x1 = int(max(0, math.floor(c2[0] - ext[0]))), int(min(W, math.ceil(c2[0] + ext[0]) + 1))
    y0, y1 = int(max(0, math.floor(c2[1] - ext[1]))), int(min(H, math.ceil(c2[1] + ext[1]) + 1))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    Mi = np.linalg.inv(M)
    dx, dy = xx - c2[0], yy - c2[1]
    s = Mi[0, 0] * dx + Mi[0, 1] * dy; t = Mi[1, 0] * dx + Mi[1, 1] * dy
    inside = (np.abs(s) <= 1) & (np.abs(t) <= 1)
    if not inside.any(): return
    u = (s + 1) / 2 * u_rep + u_off; v = (1 - t) / 2
    texel = sample(img, np.clip(u, 0, 1) if not wrap else u, np.clip(v, 0, 1), wrap_u=wrap)
    a = texel[..., 3] * inside * alpha
    lum = texel[..., :3]
    col = color_fn((s + 1) / 2) if color_fn else np.asarray(color)[None, None, :]
    rgb = lum * col
    region = canvas[y0:y1, x0:x1]
    region *= (1 - (a * (1 - le)))[..., None]
    region += rgb * (a * (1 - le))[..., None] + rgb * (a * le * bright * 0.55)[..., None]


def tonemap(x):
    k = 0.78
    over = np.maximum(x - k, 0)
    return np.where(x < k, x, k + (1 - k) * (1 - np.exp(-over / (1 - k))))


def background(W, H, cam, center, span):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H; c = tuple(int(a * (1 - k) + b * k) for a, b in zip((44, 52, 70), (17, 20, 27)))
        d.line([(0, y), (W, y)], fill=c)
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(over)
    R = max(16, int(span * 0.9 / 4 + 2) * 4)
    gx, gz = round(center[0] / 4) * 4, round(center[2] / 4) * 4
    for k in range(-R, R + 1, 4):
        for a, b in (((gx + k, 0, gz - R), (gx + k, 0, gz + R)), ((gx - R, 0, gz + k), (gx + R, 0, gz + k))):
            p, q = cam.px(np.array(a, float)), cam.px(np.array(b, float))
            g.line([tuple(p), tuple(q)], fill=(150, 170, 200, 34 if k else 60), width=1)
    img.paste(over, (0, 0), over)
    return np.asarray(img, np.float32) / 255


def draw_dummy(canvas, cam, at):
    """A 5-stud R15-sized figure for scale (legs 2, torso 2, head 1), drawn first so effects sit over it."""
    H, W = canvas.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = cam.scale; c = cam.px(np.asarray(at, float))
    body = np.zeros((H, W), bool)
    for x, y, w, h in ((-0.5, 1.0, 0.95, 2.0), (0.5, 1.0, 0.95, 2.0), (0, 3.0, 2.0, 2.0), (-1.5, 3.05, 0.9, 1.95), (1.5, 3.05, 0.9, 1.95)):
        cx, cy = c[0] + x * k, c[1] - y * k
        body |= (np.abs(xx - cx) <= w * k / 2) & (np.abs(yy - cy) <= h * k / 2)
    body |= ((xx - c[0]) ** 2 + (yy - (c[1] - 4.55 * k)) ** 2) <= (0.58 * k) ** 2
    canvas[body] = canvas[body] * 0.45 + np.array([0.36, 0.39, 0.45]) * 0.55


def render_frame(frame, spec, cam, tex, bg, dummy_at):
    canvas = bg.copy()
    if dummy_at is not None: draw_dummy(canvas, cam, dummy_at)
    tl = frame["tl"]
    H, W = canvas.shape[:2]
    # lights: glow on the ground and in the air around the light
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for L in spec["layers"]:
        if L["type"] != "light": continue
        b = keys_at(L.get("keys"), tl)
        if b <= 0.01: continue
        at = np.array(spec.get("attachments", {}).get(L.get("attachment", "Core"), [0, 0, 0])[:3], float)
        c = cam.px(at); r = L.get("range", 12) * cam.scale * 0.5
        g = np.exp(-(((xx - c[0]) / r) ** 2 + ((yy - c[1]) / (r * 0.75)) ** 2) * 1.6) * min(b, 12) / 12 * 0.32
        canvas += g[..., None] * hex_rgb(L.get("color", "#ffffff"))[None, None, :]
    # gather sprites and beams, sort back to front
    items = []
    for e, st in frame["parts"]:
        if st is None: continue
        v = cam.to_view(st["pos"])
        for i in range(len(st["pos"])):
            items.append((v[i, 2] - e.zoff * 0.5, "p", e, st, i))
    att = {n: np.array(p[:3], float) for n, p in spec.get("attachments", {"Core": [0, 0, 0]}).items()}
    for L in spec["layers"]:
        if L["type"] != "beam": continue
        on = any(w0 <= tl < w1 for w0, w1 in L.get("enabled", [])) or L.get("always")
        if on and L["from"] in att and L["to"] in att:
            mid = (att[L["from"]] + att[L["to"]]) / 2
            items.append((cam.to_view(mid)[2], "b", L, None, None))
    items.sort(key=lambda it: it[0])                      # farther first (view z is negative ahead)
    for _, kind, a, st, i in items:
        if kind == "b":
            L = a; p0, p1 = att[L["from"]], att[L["to"]]
            w0, w1 = L.get("width", [1, 1]); axis = p1 - p0; length = np.linalg.norm(axis)
            side = np.cross(axis, cam.view); side /= np.linalg.norm(side) + 1e-9
            c2 = cam.px((p0 + p1) / 2); PA = cam.lin(axis / 2); PB = cam.lin(side * (w0 + w1) / 4)
            name = L.get("texture", "lightning"); img = tex.get(name, tex["glow"])
            mode = L.get("texture_mode", "Wrap"); rep = max(length / float(L.get("texture_length", 4)), 1) if mode == "Wrap" else 1.0
            tr = L.get("transparency", 0); tr = tr if isinstance(tr, (int, float)) else np.mean([k[1] for k in tr])
            draw_quad(canvas, c2, PA, PB, img, None, 1 - tr, float(L.get("light_emission", 1)), float(L.get("brightness", 1)),
                      u_rep=rep, u_off=-tl * float(L.get("texture_speed", 1)) / max(float(L.get("texture_length", 4)), 0.1), wrap=mode == "Wrap",
                      color_fn=col_seq(L.get("color")))
            continue
        e = a; s = st["size"][i]
        if s <= 0.01: continue
        alpha = 1 - float(st["trans"][i])
        name = e.L.get("texture", "glow"); img = tex.get(name, tex["glow"])
        if e.fb:
            _, g, _ = e.fb; nfr = g * g; f = int(st["age"][i] * st["fbfps"][i]) + int(st["fb0"][i])
            mode = e.fb[0].get("mode", "OneShot")
            f = min(f, nfr - 1) if mode == "OneShot" else (f % nfr if mode == "Loop" else (f % (2 * nfr - 2) if mode == "PingPong" else f % nfr))
            if mode == "PingPong" and f >= nfr: f = 2 * nfr - 2 - f
            h, w = img.shape[:2]; fh, fw = h // g, w // g; r_, c_ = divmod(f, g)
            img = img[r_ * fh:(r_ + 1) * fh, c_ * fw:(c_ + 1) * fw]
        sq = st["squash"][i] if st["squash"] is not None else 0.0
        hw, hh = s / 2 / (1 + max(sq, 0) * 0.5), s / 2 * (1 + sq)
        vel = st["vel"][i]
        if e.orient == "VelocityParallel" and np.linalg.norm(vel) > 1e-4:
            up = vel / np.linalg.norm(vel); right = np.cross(up, cam.view); right /= np.linalg.norm(right) + 1e-9
            A, B = right * hw, up * hh
        elif e.orient == "VelocityPerpendicular" and np.linalg.norm(vel) > 1e-6:
            n_, e1, e2 = basis(vel); ang = st["rot"][i]
            A = (e1 * math.cos(ang) + e2 * math.sin(ang)) * hw; B = (-e1 * math.sin(ang) + e2 * math.cos(ang)) * hh
        else:
            ang = st["rot"][i] if e.orient != "VelocityParallel" else 0.0
            A = (cam.right * math.cos(ang) + cam.up * math.sin(ang)) * hw; B = (-cam.right * math.sin(ang) + cam.up * math.cos(ang)) * hh
        col = st["color"][i]
        if e.infl > 0: col = col * (1 - e.infl) + e.infl * np.clip(col * 1.35 + 0.16, 0, 1)
        draw_quad(canvas, cam.px(st["pos"][i]), cam.lin(A), cam.lin(B), img, col, alpha, e.le, e.bright)
    return np.clip(tonemap(canvas), 0, 1)


def fit_camera(frames, spec, cam, W, H):
    """Frame what a viewer notices: every particle counts by its size and opacity, so a few stray embers do not shrink the shot."""
    pts, wts = [], []
    for fr in frames[:: max(1, len(frames) // 50)]:
        for e, st in fr["parts"]:
            if st is None: continue
            w = np.clip(st["size"], 0, None) * np.clip(1 - st["trans"], 0, 1)
            for p, s, ww in zip(st["pos"], st["size"], w):
                if ww > 0.02:
                    for off in (np.zeros(3), cam.right * s / 2, -cam.right * s / 2, cam.up * s / 2, -cam.up * s / 2):
                        pts.append(p + off); wts.append(ww)
    for L in spec["layers"]:
        if L["type"] == "beam":
            A = spec.get("attachments", {})
            for k in (L["from"], L["to"]):
                if k in A: pts.append(np.array(A[k][:3], float)); wts.append(max(wts + [1.0]) * 2)
    pts.append(np.zeros(3)); wts.append(1.0); pts.append(np.array([0, 5.0, 0])); wts.append(1.0)
    P, w = np.array(pts), np.array(wts)
    v = cam.to_view(P)

    def wpct(x, q):
        o = np.argsort(x); c = np.cumsum(w[o]); c /= c[-1]
        return float(np.interp(q, c, x[o]))
    lo = np.array([wpct(v[:, 0], 0.04), wpct(v[:, 1], 0.04)]); hi = np.array([wpct(v[:, 0], 0.96), wpct(v[:, 1], 0.96)])
    pad = float(np.average([max(s, 0) for s in np.sqrt(w)], weights=None)) + 2
    span = max(hi[0] - lo[0], hi[1] - lo[1], 6)
    cam.scale = min(W * 0.8 / max(hi[0] - lo[0] + pad, 6), H * 0.75 / max(hi[1] - lo[1] + pad, 6))
    mid = (lo + hi) / 2
    cam.cx, cam.cy = W / 2 - mid[0] * cam.scale, H / 2 + mid[1] * cam.scale
    center = np.average(P, axis=0, weights=w)
    return center, span


def shake_at(spec, tl, rng):
    for L in spec["layers"]:
        if L["type"] == "shake" and L["t"] <= tl < L["t"] + L.get("duration", 0.4):
            k = 1 - (tl - L["t"]) / L.get("duration", 0.4); m = L.get("magnitude", 0.5) * k * k * 0.35
            return rng.uniform(-m, m, 2)
    return np.zeros(2)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(f): return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def render_spec(spec, W, H, fps, tex, dummy_ok=True):
    frames, atts, dur, loop = simulate(spec, fps)
    cam = Cam()
    weather = any(L.get("area") and max(L["area"]) >= 40 for L in spec["layers"])
    if weather:                                   # a player stands inside rain, snow or fog: show a 28-stud window at head height
        cam.scale = W / 28; cam.cx, cam.cy = W / 2, H / 2 + 6 * cam.scale; center, span = np.array([0, 6.0, 0]), 28
    else:
        center, span = fit_camera(frames, spec, cam, W, H)
    bg = background(W, H, cam, center, span)
    on_body = not any(L.get("area") and L["area"][0] >= 40 for L in spec["layers"])
    dummy = np.array([center[0], 0, center[2]]) + np.array([-max(span * 0.35, 4), 0, 3]) if dummy_ok and on_body else None
    weight = [sum(float(np.sum(np.clip(st["size"], 0, None) * np.clip(1 - st["trans"], 0, 1))) for _, st in fr["parts"] if st is not None)
              + sum(keys_at(L.get("keys"), fr["tl"]) for L in spec["layers"] if L["type"] == "light")
              + sum(4.0 for L in spec["layers"] if L["type"] == "beam" and any(w0 <= fr["tl"] < w1 for w0, w1 in L.get("enabled", []))) for fr in frames]
    rng = np.random.default_rng(1); imgs = []
    for fr in frames:
        cam.shake = shake_at(spec, fr["tl"], rng)
        imgs.append(Image.fromarray((render_frame(fr, spec, cam, tex, bg, dummy) * 255 + 0.5).astype(np.uint8)))
    return frames, imgs, weight, dur, loop


def hero_index(frames, weight, loop, fps, spec=None):
    if loop or not any(weight): return len(frames) // 2
    beams = [w for L in (spec or {}).get("layers", []) if L["type"] == "beam" for w in L.get("enabled", [])]
    if beams:
        t0, t1 = beams[0]; t = t0 + min(0.35 * (t1 - t0), 0.4)
        return min(len(frames) - 1, int(round(t * fps)))
    pk = int(np.argmax(weight)); return min(len(frames) - 1, pk + int(0.08 * fps))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("specs", nargs="+"); ap.add_argument("--out", default="vfx_preview")
    ap.add_argument("--frames", type=int, default=6); ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--size", default="480x300"); ap.add_argument("--mp4", action="store_true"); ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--gallery", help="write one image with a single frame of every effect given, e.g. --gallery all_effects.png")
    ap.add_argument("--recolor"); ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--name")
    ap.add_argument("--textures", default=os.path.expanduser("~/.astrablox/vfx_preview_textures"))
    ap.add_argument("--no-dummy", action="store_true")
    a = ap.parse_args()
    W, H = (int(x) for x in a.size.lower().split("x"))
    tex = load_textures(a.textures)
    os.makedirs(a.out, exist_ok=True)
    if a.gallery:
        tiles = []
        for path in a.specs:
            spec = restyle(json.load(open(path)), a.recolor, a.scale, None)
            frames, imgs, weight, dur, loop = render_spec(spec, W, H, a.fps, tex, not a.no_dummy)
            tiles.append((spec["name"], imgs[hero_index(frames, weight, loop, a.fps, spec)], loop))
        cols = 3; rows = math.ceil(len(tiles) / cols); head = 30
        sheet = Image.new("RGB", (cols * W, rows * (H + head)), (12, 14, 19)); d = ImageDraw.Draw(sheet)
        for k, (n, im, loop) in enumerate(tiles):
            r_, c_ = divmod(k, cols); x, y = c_ * W, r_ * (H + head)
            d.text((x + 10, y + 7), n, fill=(235, 240, 250), font=font(15))
            d.text((x + 16 + d.textlength(n, font=font(15)), y + 10), "loops" if loop else "one shot", fill=(130, 140, 158), font=font(11))
            sheet.paste(im, (x, y + head))
        p = a.gallery if os.path.dirname(a.gallery) else os.path.join(a.out, a.gallery)
        sheet.save(p); print(json.dumps({"gallery": p})); return
    spec = restyle(json.load(open(a.specs[0])), a.recolor, a.scale, a.name)
    frames, imgs, weight, dur, loop = render_spec(spec, W, H, a.fps, tex, not a.no_dummy)
    name = spec["name"]; out = {}
    if not a.no_gif:
        p = os.path.join(a.out, f"{name}.gif")
        pal = [im.convert("P", palette=Image.Palette.ADAPTIVE, colors=200) for im in imgs]
        pal[0].save(p, save_all=True, append_images=pal[1:], duration=int(1000 / a.fps), loop=0, optimize=False, disposal=2)
        out["gif"] = p
    if a.mp4:
        import subprocess, tempfile
        tmp = tempfile.mkdtemp()
        for i, im in enumerate(imgs): im.save(os.path.join(tmp, f"f{i:04d}.png"))
        p = os.path.join(a.out, f"{name}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(tmp, "f%04d.png"), "-c:v", "libx264",
                        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-crf", "20", p], check=True)
        out["mp4"] = p
    n = min(a.frames, len(imgs))
    if loop: picks = [int(i * (len(imgs) - 1) / max(n - 1, 1)) for i in range(n)]
    else:
        peak = max(weight) or 1
        end = max([i for i, w in enumerate(weight) if w > 0.06 * peak] + [0])
        Te = frames[end]["t"]
        picks = sorted({min(end, int(round(((i / max(n - 1, 1)) ** 1.5 * Te + 0.04) * a.fps))) for i in range(n)})
    cols = 3 if n > 4 else n; rows = math.ceil(len(picks) / cols)
    head = 46; sheet = Image.new("RGB", (cols * W, rows * H + head), (12, 14, 19)); d = ImageDraw.Draw(sheet)
    d.text((14, 10), name, fill=(235, 240, 250), font=font(20))
    d.text((14 + d.textlength(name, font=font(20)) + 14, 15), ("loops until stopped" if loop else f"{dur:g} s effect") + "   ·   grid 4 studs   ·   approximate preview, not a Studio render",
           fill=(140, 150, 168), font=font(13))
    for k, idx in enumerate(picks):
        r_, c_ = divmod(k, cols); sheet.paste(imgs[idx], (c_ * W, head + r_ * H))
        d.text((c_ * W + 10, head + r_ * H + 8), f"{frames[idx]['t']:.2f} s", fill=(220, 228, 240), font=font(13))
    p = os.path.join(a.out, f"{name}.preview.png"); sheet.save(p); out["strip"] = p
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
