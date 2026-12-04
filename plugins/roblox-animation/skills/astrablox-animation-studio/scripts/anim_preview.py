# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Preview a Roblox animation spec: a blocky R15/R6 character posed by the same joint maths Roblox uses.

    python anim_preview.py presets/SwordSlash1.json --out previews/        # key poses (PNG) + clip (GIF)
    python anim_preview.py presets/*.json --gallery all.png --out previews/   # one pose of each animation

Each frame shows two views: front three-quarter and side (from the character's right). The thin line traces the
right hand (orange) and left hand (cyan) through the whole animation, so arcs, snaps and wobbles are easy to see.
Markers (Hit, Cast...) are labelled on the frames where they fire. Grid squares on the floor are 2 studs.
It is a blocky stand-in: real avatars have different proportions and meshes, so check the final look in Studio.
"""
import argparse, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from animlib import Anim, _box_corners

COLORS = {"Head": (222, 186, 140), "UpperTorso": (64, 112, 182), "LowerTorso": (52, 92, 160), "Torso": (64, 112, 182),
          "Arm": (222, 186, 140), "Hand": (222, 186, 140), "Leg": (46, 58, 80), "Foot": (34, 40, 54)}
FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
LIGHT = np.array([0.45, 0.8, 0.4]) / np.linalg.norm([0.45, 0.8, 0.4])


def color_of(part):
    for k in ("Head", "UpperTorso", "LowerTorso", "Hand", "Foot"):
        if k in part: return COLORS[k]
    if part == "Torso": return COLORS["Torso"]
    if "Arm" in part: return COLORS["Arm"]
    return COLORS["Leg"]


class View:
    def __init__(self, forward, W, H, scale, center):
        f = np.asarray(forward, float); f /= np.linalg.norm(f)
        r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        self.f, self.r, self.u, self.W, self.H, self.s, self.c = f, r, u, W, H, scale, np.asarray(center, float)

    def p(self, x):
        d = np.asarray(x) - self.c
        return np.stack([self.W / 2 + (d @ self.r) * self.s, self.H * 0.56 - (d @ self.u) * self.s], -1)

    def depth(self, x): return np.asarray(x) @ self.f


def font(n):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()


def draw_view(img, view, world, rig, trails, ground_off):
    d = ImageDraw.Draw(img, "RGBA")
    # floor grid (2 studs) and a soft shadow under the body
    for k in range(-6, 7):
        for a, b in (((k * 2, 0, -12), (k * 2, 0, 12)), ((-12, 0, k * 2), (12, 0, k * 2))):
            pa, pb = view.p(np.array(a, float) + ground_off), view.p(np.array(b, float) + ground_off)
            d.line([tuple(pa), tuple(pb)], fill=(150, 168, 196, 40 if k else 70), width=1)
    cx = np.mean([c for _, c in world.values()], axis=0)
    sh = [view.p(np.array([cx[0] + math.cos(a) * 1.6, 0, cx[2] + math.sin(a) * 1.0])) for a in np.linspace(0, 2 * math.pi, 24)]
    d.polygon([tuple(x) for x in sh], fill=(0, 0, 0, 60))
    faces = []
    for part, (R, c) in world.items():
        cs = _box_corners(R, c, rig.by[part]["size"])
        base = np.array(color_of(part), float)
        if "Right" in part: base = np.minimum(base * 1.08 + 6, 255)
        for f in FACES:
            pts = cs[list(f)]
            n = np.cross(pts[1] - pts[0], pts[3] - pts[0]); n /= np.linalg.norm(n) + 1e-9
            if n @ view.f > 0: continue                        # facing away
            shade = 0.45 + 0.55 * max(0.0, float(n @ LIGHT))
            faces.append((view.depth(pts.mean(0)), [tuple(x) for x in view.p(pts)], tuple(int(v) for v in np.clip(base * shade, 0, 255))))
    for _, poly, col in sorted(faces, key=lambda f: -f[0]):
        d.polygon(poly, fill=col, outline=(20, 24, 32))
    for pts, col in trails:
        if len(pts) > 1: d.line([tuple(x) for x in view.p(np.array(pts))], fill=col, width=1)


def frame_image(anim, t, W, H, scale, trails_world, label=None, marks=()):
    rig = anim.rig
    root = anim.root_at(t)
    world = rig.fk(anim.sample(t), root)
    img = Image.new("RGB", (W * 2, H), (18, 22, 30))
    bg = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H; c = tuple(int(a * (1 - k) + b * k) for a, b in zip((40, 48, 64), (16, 19, 26)))
        bg.line([(0, y), (W * 2, y)], fill=c)
    center = np.array([0, 2.7, 0]) + (root[1] if root else 0)
    for i, fwd in enumerate(((-0.62, -0.22, 1.0), (-1.0, -0.12, 0.0))):
        sub = Image.new("RGB", (W, H)); sub.paste(img.crop((i * W, 0, i * W + W, H)))
        v = View(fwd, W, H, scale, center)
        draw_view(sub, v, world, rig, trails_world, np.zeros(3))
        img.paste(sub, (i * W, 0))
    d = ImageDraw.Draw(img)
    d.line([(W, 0), (W, H)], fill=(10, 12, 16), width=2)
    d.text((10, 8), f"{t:.2f} s" + (f"  {label}" if label else ""), fill=(225, 232, 244), font=font(13))
    d.text((W + 10, 8), "side", fill=(140, 150, 168), font=font(12))
    for i, m in enumerate(marks):
        d.rounded_rectangle([10, 30 + i * 22, 22 + d.textlength(m, font=font(12)), 48 + i * 22], 6, fill=(255, 160, 60))
        d.text((16, 32 + i * 22), m, fill=(20, 16, 10), font=font(12))
    return img


def hand_trails(anim, fps=60):
    rig = anim.rig; ts = np.linspace(0, anim.length, max(2, int(anim.length * fps) + 1))
    hands = [p for p in ("RightHand", "LeftHand") if p in rig.by] or ["Right Arm", "Left Arm"]
    tr = {h: [] for h in hands}
    for t in ts:
        w = rig.fk(anim.sample(t), anim.root_at(t))
        for h in hands:
            R, c = w[h]
            tip = c + R @ np.array([0, -rig.by[h]["size"][1] / 2, 0])
            tr[h].append(tip)
    cols = [(255, 160, 60, 150), (90, 210, 255, 130)]
    return [(tr[h], cols[i]) for i, h in enumerate(hands)]


def render(spec_path, rig=None, mirror=False, W=300, H=300, scale=None):
    anim = Anim(json.load(open(spec_path)), rig, mirror)
    scale = scale or H / 7.2
    trails = hand_trails(anim)
    return anim, trails, scale


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("specs", nargs="+"); ap.add_argument("--out", default="anim_preview"); ap.add_argument("--rig", choices=["R15", "R6"])
    ap.add_argument("--mirror", action="store_true"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--size", type=int, default=300)
    ap.add_argument("--gallery"); ap.add_argument("--no-gif", action="store_true")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); S = a.size
    if a.gallery:
        tiles = []
        for sp in a.specs:
            anim, trails, scale = render(sp, a.rig, a.mirror, S, S)
            hero = anim.spec.get("hero_t")
            if hero is None:
                mk = [t for t, _, _, _, ms, _ in anim.keys if ms]
                hero = mk[0] if mk else anim.keys[len(anim.keys) // 2][0]
            tiles.append((anim.name, frame_image(anim, hero, S, S, scale, trails), anim))
        cols = 2; rows = math.ceil(len(tiles) / cols); head = 26
        sheet = Image.new("RGB", (cols * 2 * S, rows * (S + head)), (12, 14, 19)); d = ImageDraw.Draw(sheet)
        for k, (n, im, anim) in enumerate(tiles):
            r_, c_ = divmod(k, cols); x, y = c_ * 2 * S, r_ * (S + head)
            d.text((x + 10, y + 5), n, fill=(235, 240, 250), font=font(14))
            d.text((x + 18 + d.textlength(n, font=font(14)), y + 8), f"{anim.length:g} s  {'loop' if anim.loop else ''}  {anim.priority}", fill=(130, 140, 158), font=font(11))
            sheet.paste(im, (x, y + head))
        p = a.gallery if os.path.dirname(a.gallery) else os.path.join(a.out, a.gallery); sheet.save(p); print(json.dumps({"gallery": p})); return
    anim, trails, scale = render(a.specs[0], a.rig, a.mirror, S, S)
    out = {}
    # key poses strip: every keyframe (up to 8), labelled, with markers
    keys = anim.keys if len(anim.keys) <= 8 else [anim.keys[int(i * (len(anim.keys) - 1) / 7)] for i in range(8)]
    frames = [frame_image(anim, t, S, S, scale, trails, label, [m["name"] for m in ms]) for t, _, _, _, ms, label in keys]
    cols = 2 if len(frames) <= 4 else 3 if len(frames) <= 6 else 4
    rows = math.ceil(len(frames) / cols); head = 40
    sheet = Image.new("RGB", (cols * 2 * S, rows * S + head), (12, 14, 19)); d = ImageDraw.Draw(sheet)
    d.text((12, 9), anim.name, fill=(235, 240, 250), font=font(18))
    d.text((24 + d.textlength(anim.name, font=font(18)), 13), f"{anim.rig.kind}  ·  {anim.length:g} s  ·  {'loops' if anim.loop else 'one shot'}  ·  {anim.priority} priority  ·  key poses",
           fill=(140, 150, 168), font=font(12))
    for i, im in enumerate(frames):
        r_, c_ = divmod(i, cols); sheet.paste(im, (c_ * 2 * S, head + r_ * S))
    p = os.path.join(a.out, f"{anim.name}.poses.png"); sheet.save(p); out["poses"] = p
    if not a.no_gif:
        n = max(2, int(anim.length * a.fps) + 1) * (2 if anim.loop else 1)
        imgs = []
        for i in range(n):
            t = (i / a.fps) % anim.length if anim.loop else min(i / a.fps, anim.length)
            mk = [m["name"] for kt, _, _, _, ms, _ in anim.keys for m in ms if abs(kt - t) < 0.5 / a.fps + 1e-6]
            imgs.append(frame_image(anim, t, S, S, scale, trails, None, mk).convert("P", palette=Image.Palette.ADAPTIVE, colors=160))
        hold = [] if anim.loop else [imgs[-1]] * int(a.fps * 0.5)
        p = os.path.join(a.out, f"{anim.name}.gif")
        imgs[0].save(p, save_all=True, append_images=imgs[1:] + hold, duration=int(1000 / a.fps), loop=0, disposal=2); out["gif"] = p
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
