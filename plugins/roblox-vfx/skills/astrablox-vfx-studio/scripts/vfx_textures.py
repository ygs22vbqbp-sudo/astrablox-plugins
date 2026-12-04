# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Generate production VFX textures for Roblox ParticleEmitters, Beams and Trails (PNG with alpha). Only numpy needed.

Textures are white/greyscale so the emitter's Color sequence tints them (one texture serves fire, magic, ice...).
Flipbooks are 4x4 grids (16 frames) for ParticleEmitter.FlipbookLayout = Grid4x4.

    python vfx_textures.py out_dir [--size 512] [--only glow,smoke_flipbook] [--seed 7]
    python vfx_textures.py out_dir --sheet        # also writes _sheet.png, every texture on a dark background

Then upload the PNGs (Studio Asset Manager > Bulk Import, or Open Cloud) and put the rbxassetid:// ids in
textures.json for vfx_build.py.
"""
import argparse, math, os, struct, sys, zlib
import numpy as np


# ---------------------------------------------------------------------------------------------------------------
def save_png(path, rgba):
    """rgba: float array (h, w, 4) in 0..1, top row first."""
    a = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return path


def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1          # -1..1, y down


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def value_noise(n, cells, rng, tile=True):
    g = rng.random((cells + 1, cells + 1)).astype(np.float32)
    if tile: g[-1, :] = g[0, :]; g[:, -1] = g[:, 0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * cells
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = smooth(x - x0), smooth(y - y0)
    x1, y1 = np.minimum(x0 + 1, cells), np.minimum(y0 + 1, cells)
    a = g[y0, x0] * (1 - fx) + g[y0, x1] * fx
    b = g[y1, x0] * (1 - fx) + g[y1, x1] * fx
    return a * (1 - fy) + b * fy


def fbm(n, rng, base=4, octaves=5, gain=0.5):
    out = np.zeros((n, n), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += value_noise(n, base * 2 ** o, rng) * amp; tot += amp; amp *= gain
    return out / tot


def warp_sample(img, dx, dy):
    """Sample img at pixel + (dx, dy) (in pixels), wrapping."""
    n = img.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    xs = (x + dx).astype(int) % n; ys = (y + dy).astype(int) % n
    return img[ys, xs]


def white(alpha, tint=(1, 1, 1)):
    return np.dstack([np.full_like(alpha, tint[0]), np.full_like(alpha, tint[1]), np.full_like(alpha, tint[2]), np.clip(alpha, 0, 1)])


# ---------------------------------------------------------------------------------------------------------------
# textures
# ---------------------------------------------------------------------------------------------------------------
def glow(n, rng):                        # soft round glow: cores, orbs, flashes, light blooms
    x, y = grid(n); r = np.sqrt(x * x + y * y)
    return white(np.exp(-(r * 2.6) ** 2) * 0.85 + np.exp(-(r * 7) ** 2) * 0.6 * (r < 1))


def soft_dot(n, rng):                    # small, harder dot: sparks seen from afar, dust, fireflies
    x, y = grid(n); r = np.sqrt(x * x + y * y)
    return white(smooth((0.55 - r) / 0.35))


def spark(n, rng):                       # stretched streak: use Orientation VelocityParallel
    x, y = grid(n)
    a = np.exp(-(x * 5.5) ** 2) * np.exp(-(y * 1.15) ** 4) + np.exp(-(x * 16) ** 2) * np.exp(-(y * 1.6) ** 2)
    return white(np.clip(a, 0, 1))


def star(n, rng):                        # 4-point twinkle: magic, pickups, sparkles
    x, y = grid(n); r = np.sqrt(x * x + y * y) + 1e-6
    rays = np.exp(-(x * 30) ** 2) * np.exp(-(y * 1.3) ** 2) + np.exp(-(y * 30) ** 2) * np.exp(-(x * 1.3) ** 2)
    diag = (np.exp(-((x - y) * 20) ** 2) + np.exp(-((x + y) * 20) ** 2)) * np.exp(-(r * 2.6) ** 2) * 0.45
    return white(np.clip(rays + diag + np.exp(-(r * 6) ** 2), 0, 1))


def impact(n, rng):                      # starburst flash for hits and explosions
    x, y = grid(n); r = np.sqrt(x * x + y * y) + 1e-6; th = np.arctan2(y, x)
    k = rng.integers(14, 20); jit = rng.random(64)
    rays = np.zeros_like(r)
    for i in range(k):
        a = 2 * math.pi * i / k + jit[i] * 0.3
        d = np.abs(np.angle(np.exp(1j * (th - a))))
        rays += np.exp(-(d / (0.035 + 0.02 * jit[i + 20])) ** 2) * np.exp(-(r / (0.55 + 0.4 * jit[i + 40])) ** 2)
    return white(np.clip(rays * 0.9 + np.exp(-(r * 3.2) ** 2), 0, 1))


def ring(n, rng):                        # shockwave ring: grow Size, fade Transparency, Orientation VelocityPerpendicular
    x, y = grid(n); r = np.sqrt(x * x + y * y)
    a = np.exp(-((r - 0.78) / 0.07) ** 2) + 0.35 * np.exp(-((r - 0.7) / 0.16) ** 2)
    return white(np.clip(a, 0, 1) * (r < 1))


def slash(n, rng):                       # crescent for sword slashes (particle or decal on a slash mesh)
    x, y = grid(n); r = np.sqrt(x * x + y * y); th = np.arctan2(-y, x)
    band = np.exp(-((r - 0.72) / (0.11 * smooth((th + 0.2) / 1.6) + 0.015)) ** 2)
    taper = smooth((th + 0.35) / 0.5) * smooth((2.9 - th) / 0.9)
    streak = 0.65 + 0.35 * fbm(n, rng, 12, 3)
    return white(np.clip(band * taper * streak * 1.25, 0, 1) * (th > -0.5))


def rune_circle(n, rng):                 # magic circle: rings, ticks and glyphs, for spell floors and summons
    x, y = grid(n); r = np.sqrt(x * x + y * y); th = np.arctan2(y, x)
    a = np.zeros_like(r)
    for rr, w in ((0.94, 0.012), (0.86, 0.008), (0.6, 0.01), (0.52, 0.006), (0.2, 0.01)):
        a += np.exp(-((r - rr) / w) ** 2)
    ticks = (np.abs(np.sin(th * 36)) > 0.92) & (r > 0.86) & (r < 0.94); a += ticks * 0.9
    # glyphs: blocky random strokes in the band between 0.62 and 0.84
    k = 18
    for i in range(k):
        a0 = 2 * math.pi * i / k
        lr = (r - 0.73) / 0.09; la = np.angle(np.exp(1j * (th - a0))) * 0.73 / 0.09
        m = (np.abs(lr) < 1) & (np.abs(la) < 0.8)
        bits = rng.integers(0, 2, 6)
        g = np.zeros_like(r)
        if bits[0]: g += np.abs(lr) < 0.12
        if bits[1]: g += np.abs(la) < 0.12
        if bits[2]: g += np.abs(lr - la) < 0.15
        if bits[3]: g += np.abs(lr + la) < 0.15
        if bits[4]: g += (np.abs(lr - 0.7) < 0.12)
        if bits[5]: g += (np.abs(la + 0.6) < 0.12)
        a += m * np.clip(g, 0, 1)
    # inner star
    for i in range(6):
        ang = math.pi / 3 * i
        d = np.abs(x * math.sin(ang) - y * math.cos(ang))
        a += np.exp(-(d / 0.008) ** 2) * (r < 0.6) * (r > 0.2) * 0.8
    return white(np.clip(a, 0, 1) * (r < 1))


def swirl(n, rng):                       # spiral for portals, vortexes, charging
    x, y = grid(n); r = np.sqrt(x * x + y * y) + 1e-6; th = np.arctan2(y, x)
    arms = 0.5 + 0.5 * np.cos(3 * th + r * 9)
    a = arms ** 3 * smooth((1 - r) / 0.5) * smooth(r / 0.15) + np.exp(-(r * 5) ** 2) * 0.6
    return white(np.clip(a, 0, 1))


def lightning(n, rng):                   # beam texture: jagged bolt along X, tiles horizontally (TextureMode Wrap)
    h = n // 2; w = n
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.zeros((h, w), np.float32)
    for bolt, width, bright in ((0, 1.6, 1.0), (1, 0.8, 0.6), (2, 0.8, 0.45)):
        pts = np.cumsum(rng.normal(0, 1, w // 8 + 1)); pts -= np.linspace(pts[0], pts[-1], len(pts))   # ends meet so it tiles
        path = np.interp(np.arange(w), np.linspace(0, w, len(pts)), pts) * (h * 0.07) + h / 2 + (bolt - 1) * h * 0.05
        d = np.abs(yy - path[None, :])
        a += np.exp(-(d / (width * n / 256)) ** 2) * bright + np.exp(-(d / (width * 5 * n / 256)) ** 2) * 0.35 * bright
    return white(np.clip(a, 0, 1))


def trail(n, rng):                       # trail / beam gradient with streaks (fades along X)
    h = n // 4; w = n
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - np.abs(yy / h * 2 - 1)
    streak = 0.55 + 0.45 * value_noise(w, 32, rng)[:h, :]
    a = smooth(v / 0.6) * smooth(1 - xx / w) * streak
    return white(np.clip(a * 1.2, 0, 1))


def energy(n, rng):                      # wispy energy blob: auras, souls, magic trails
    nz = fbm(n, rng, 3, 5); x, y = grid(n); r = np.sqrt(x * x + y * y)
    a = smooth((nz - 0.35) / 0.4) * smooth((1 - r) / 0.6)
    return white(np.clip(a * 1.1 + np.exp(-(r * 3) ** 2) * 0.4, 0, 1))


def droplet(n, rng):                     # water droplet / rain streak
    x, y = grid(n)
    a = np.exp(-(x * 4.5) ** 2) * smooth((0.9 - np.abs(y)) / 0.6) * (0.6 + 0.4 * (-y + 1) / 2)
    return white(np.clip(a, 0, 1))


def snowflake(n, rng):                   # snow: soft flake with a hint of arms
    x, y = grid(n); r = np.sqrt(x * x + y * y) + 1e-6; th = np.arctan2(y, x)
    a = np.exp(-(r * 2.2) ** 2) * (0.7 + 0.3 * np.cos(6 * th) ** 8)
    return white(np.clip(a * 1.2, 0, 1))


def smoke_soft(n, rng):                  # single soft smoke puff
    nz = fbm(n, rng, 3, 6); x, y = grid(n); r = np.sqrt(x * x + y * y)
    return white(np.clip(smooth((0.95 - r) / 0.7) * (0.35 + 0.65 * nz) ** 1.4 * 1.3, 0, 1))


def _flipbook(n, frame_fn, rng):
    f = n // 4; sheet = np.zeros((n, n, 4), np.float32)
    for i in range(16):
        r, c = divmod(i, 4)
        sheet[r * f:(r + 1) * f, c * f:(c + 1) * f] = frame_fn(f, i / 15, rng)
    return sheet


def smoke_flipbook(n, rng):              # 16 frames: a dense puff that billows, grows and thins out
    seed = int(rng.integers(1 << 30))
    def frame(f, t, _):
        body = fbm(f, np.random.default_rng(seed), 3, 6); wob = fbm(f, np.random.default_rng(seed + 1), 4, 4)
        body = warp_sample(body, (wob - 0.5) * f * 0.3 * t, (wob - 0.5) * f * 0.3 * t - t * f * 0.05)
        x, y = grid(f); r = np.sqrt(x * x + (y + 0.08 * t) ** 2)
        rad = 0.55 + 0.38 * t
        a = smooth((1 - r / rad) / 0.55) * (0.45 + 1.1 * (body - 0.5)) * 1.6
        return white(np.clip(a, 0, 1) * (1 - 0.7 * t ** 1.5))
    return _flipbook(n, frame, rng)


def fire_flipbook(n, rng):               # 16 frames: flickering flame tongues that loop; tint with a hot Color sequence
    seed = int(rng.integers(1 << 30))
    def frame(f, t, _):
        nz = fbm(f, np.random.default_rng(seed), 5, 5)
        det = fbm(f, np.random.default_rng(seed + 7), 10, 3)
        yy, xx = np.mgrid[0:f, 0:f]
        rows = ((yy * 0.5 + t * f) % f).astype(int)                  # stretched upward and scrolling: one loop over 16 frames
        cols = ((xx + (det[rows, xx] - 0.5) * f * 0.12) % f).astype(int)
        tongues = nz[rows, cols]
        x, y = grid(f); v = (y + 1) / 2                                # 0 at the top, 1 at the bottom
        width = 0.1 + 0.6 * v ** 0.7
        body = smooth((width - np.abs(x)) / 0.35) * smooth((1 - v) / 0.3)
        height = v - 0.95 * (1 - tongues) + 0.25                        # noise eats the flame from the top down
        a = smooth((height - 0.05) / 0.3) * body
        a = a + 0.25 * smooth((v - 0.55) / 0.3) * body                 # a steadier glowing base
        return white(np.clip(a * 1.15, 0, 1))
    return _flipbook(n, frame, rng)


def explosion_flipbook(n, rng):          # 16 frames: bright fireball core that breaks up into smoke
    seed = rng.integers(1 << 30)
    def frame(f, t, _):
        nz = fbm(f, np.random.default_rng(seed), 3, 6)
        x, y = grid(f); r = np.sqrt(x * x + y * y)
        rad = 0.3 + 0.62 * smooth(t / 0.4) + 0.08 * t
        edge = rad + (nz - 0.5) * 0.35
        a = smooth((edge - r) / 0.18) * (1 - smooth((nz - 1 + t * 0.95) / 0.2) * smooth((t - 0.35) / 0.3))
        return white(np.clip(a * (1.1 - 0.4 * t), 0, 1))
    return _flipbook(n, frame, rng)


TEXTURES = {"glow": glow, "soft_dot": soft_dot, "spark": spark, "star": star, "impact": impact, "ring": ring, "slash": slash,
            "rune_circle": rune_circle, "swirl": swirl, "lightning": lightning, "trail": trail, "energy": energy, "droplet": droplet,
            "snowflake": snowflake, "smoke_soft": smoke_soft, "smoke_flipbook": smoke_flipbook, "fire_flipbook": fire_flipbook,
            "explosion_flipbook": explosion_flipbook}
FLIPBOOKS = {"smoke_flipbook", "fire_flipbook", "explosion_flipbook"}


def generate(out, names=None, size=512, seed=7):
    os.makedirs(out, exist_ok=True); made = {}
    for i, name in enumerate(names or TEXTURES):
        n = size * 2 if name in FLIPBOOKS else size                 # flipbooks: 4x4 frames of size/2
        rng = np.random.default_rng(seed + i * 101)
        made[name] = save_png(os.path.join(out, name + ".png"), TEXTURES[name](n, rng))
    return made


def sheet(made, path, cell=192):
    names = list(made); cols = 6; rows = math.ceil(len(names) / cols)
    out = np.zeros((rows * cell, cols * cell, 4), np.float32); out[..., 3] = 1; out[..., :3] = (0.06, 0.06, 0.09)
    for i, n in enumerate(names):
        img = TEXTURES[n]((cell * 2 if n in FLIPBOOKS else cell), np.random.default_rng(7 + i * 101))
        if n in FLIPBOOKS: img = img[::2, ::2]
        h, w = img.shape[:2]; r, c = divmod(i, cols)
        y0, x0 = r * cell + (cell - h) // 2, c * cell + (cell - w) // 2
        a = img[..., 3:4]; tint = np.array([1.0, 0.75, 0.35]) if "fire" in n or "explosion" in n else np.array([0.6, 0.85, 1.0])
        out[y0:y0 + h, x0:x0 + w, :3] = out[y0:y0 + h, x0:x0 + w, :3] * (1 - a) + tint * a
    return save_png(path, out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--size", type=int, default=512)
    p.add_argument("--only", default=""); p.add_argument("--seed", type=int, default=7); p.add_argument("--sheet", action="store_true")
    a = p.parse_args()
    names = [s for s in a.only.split(",") if s] or None
    bad = [s for s in (names or []) if s not in TEXTURES]
    if bad: sys.exit(f"Unknown textures {bad}. Available: {', '.join(TEXTURES)}")
    made = generate(a.out, names, a.size, a.seed)
    if a.sheet: made_sheet = sheet(made, os.path.join(a.out, "_sheet.png")); print("sheet", made_sheet)
    for k, v in made.items(): print(k, v)
