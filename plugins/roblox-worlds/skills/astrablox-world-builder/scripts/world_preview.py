# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Map and 3D view of a generated world (PIL + numpy). Approximate: Studio's terrain shading and water look different."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import terrain as T

PALETTE = {"water": (46, 96, 150), "beach": (222, 205, 150), "grass": (106, 156, 76), "forest": (62, 118, 62), "jungle": (48, 120, 66),
           "desert": (214, 186, 128), "savanna": (170, 160, 90), "swamp": (88, 100, 70), "tundra": (140, 140, 118), "snow": (236, 240, 246),
           "rock": (120, 116, 110), "volcanic": (70, 60, 58)}
ROAD, PLAZA = (178, 156, 118), (190, 182, 168)
PLACE_COL = {"castle": (230, 80, 70), "village": (250, 200, 90), "camp": (255, 150, 60), "ruins": (200, 170, 120), "tower": (160, 140, 255),
             "dungeon": (150, 80, 200), "harbor": (90, 200, 230), "outpost": (240, 240, 240)}


def font(n):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()


def colors(W):
    h, sea = W["h"], W["sea"]
    rgb = np.zeros(h.shape + (3,), np.float32)
    for i, name in enumerate(T.BIOMES): rgb[W["biome"] == i] = PALETTE[name]
    gy, gx = np.gradient(h, W["cell"])
    light = np.array([-0.6, -0.6, 0.55]); light /= np.linalg.norm(light)
    nrm = np.dstack([-gx, -gy, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    shade = np.clip(nrm @ light, 0, 1) * 0.75 + 0.35
    rgb *= shade[..., None]
    wet = (W["water"] > h + 0.2)
    depth = np.clip((W["water"] - h) / 30, 0, 1)
    water_rgb = np.array([70, 140, 190]) * (1 - depth[..., None]) + np.array([28, 62, 110]) * depth[..., None]
    rgb = np.where(wet[..., None], rgb * 0.25 + water_rgb * 0.75, rgb)
    rgb = np.where(W["road"][..., None] & ~wet[..., None], np.array(ROAD) * shade[..., None], rgb)
    return np.clip(rgb, 0, 255)


def map_png(W, path, px=720):
    rgb = colors(W)
    img = Image.fromarray(rgb.astype(np.uint8)).resize((px, px), Image.Resampling.NEAREST if W["n"] >= px else Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(img); k = px / W["n"]
    for kind, y, x, rc in W["sites"]:
        cx, cy, r = (x + 0.5) * k, (y + 0.5) * k, rc * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=PLACE_COL[kind], width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=PLACE_COL[kind])
        d.text((cx + r + 4, cy - 8), kind, fill=(255, 255, 255), font=font(13), stroke_width=2, stroke_fill=(0, 0, 0))
    for kind, y, x in W["veg"]:
        cx, cy = (x + 0.5) * k, (y + 0.5) * k
        d.point((cx, cy), fill=(30, 70, 35) if kind != "rock" else (90, 90, 90))
    # scale bar and title
    studs = 100 if W["size"] <= 600 else 250
    bar = studs / W["size"] * px
    d.rectangle([14, px - 26, 14 + bar, px - 20], fill=(255, 255, 255))
    d.text((14, px - 46), f"{studs} studs", fill=(255, 255, 255), font=font(12), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((14, 10), f'{W["name"]}  ·  {W["style"]}  ·  {W["size"]} x {W["size"]} studs  ·  seed {W["seed"]}', fill=(255, 255, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0))
    img.save(path); return path


def view_png(W, path, width=960, height=540):
    """Voxel-space style render: march from near to far for every screen column, drawing what is not yet hidden."""
    h, n, cell = W["h"], W["n"], W["cell"]
    surf = np.maximum(h, W["water"])
    rgb = colors(W)
    wet = W["water"] > h + 0.2
    out = np.zeros((height, width, 3), np.float32)
    sky_top, sky_bot = np.array([96, 140, 196]), np.array([196, 214, 232])
    for y in range(height): out[y] = sky_top + (sky_bot - sky_top) * min(1, y / (height * 0.6))
    ybuf = np.full(width, height, np.float32)
    H = max(float(surf.max()), 40)
    cam = np.array([n * 0.5, n * 1.18])                        # south of the map, looking north
    cam_h = H * 1.35 / cell + n * 0.22
    fov = 1.0; horizon = height * 0.18; scale = height * 0.9
    cols = np.arange(width)
    dirx = (cols / width - 0.5) * 2 * fov
    for dist in np.concatenate([np.linspace(2, n * 0.3, 260), np.linspace(n * 0.3, n * 2.3, 520)]):
        sx = cam[0] + dirx * dist; sy = cam[1] - dist
        ok = (sx >= 0) & (sx < n - 1) & (sy >= 0) & (sy < n - 1)
        if not ok.any(): continue
        ix = np.clip(sx.astype(int), 0, n - 1); iy = np.clip(int(sy), 0, n - 1)
        hh = surf[iy, ix] / cell
        ys = (cam_h - hh) / dist * scale + horizon
        draw = ok & (ys < ybuf)
        if not draw.any(): continue
        c = rgb[iy, ix]
        fog = min(1.0, dist / (n * 2.0)) ** 1.4
        c = c * (1 - fog) + np.array([186, 204, 224]) * fog
        for col in np.nonzero(draw)[0]:
            y0 = int(max(ys[col], 0)); y1 = int(ybuf[col])
            if y1 > y0: out[y0:y1, col] = c[col]
        ybuf = np.where(draw, np.maximum(ys, 0), ybuf)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for kind, y, x, rc in W["sites"]:                         # label places where they appear
        dist = cam[1] - (y + 0.5)
        if dist <= 2: continue
        sxp = ((x + 0.5 - cam[0]) / dist / (2 * fov) + 0.5) * width
        syp = (cam_h - (h[y, x] / cell + 10)) / dist * scale + horizon
        if 0 <= sxp < width and 0 <= syp < height:
            d.line([(sxp, syp), (sxp, syp + 14)], fill=PLACE_COL[kind], width=2)
            d.text((sxp + 4, syp - 14), kind, fill=(255, 255, 255), font=font(13), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((12, 10), f'{W["name"]}: 3D view (approximate)', fill=(255, 255, 255), font=font(14), stroke_width=2, stroke_fill=(0, 0, 0))
    img.save(path); return path
