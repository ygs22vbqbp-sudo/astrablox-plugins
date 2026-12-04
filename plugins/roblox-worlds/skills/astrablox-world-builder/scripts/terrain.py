# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""World generation: heightmap, erosion, rivers, biomes, places, roads and vegetation (numpy only)."""
import heapq, math
import numpy as np

# ---------------------------------------------------------------------------------------------------------------
# noise
def _lerp_grid(g, n, cells):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * cells
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    x1, y1 = np.minimum(x0 + 1, cells), np.minimum(y0 + 1, cells)
    a = g[y0, x0] * (1 - fx) + g[y0, x1] * fx
    b = g[y1, x0] * (1 - fx) + g[y1, x1] * fx
    return a * (1 - fy) + b * fy


def fbm(n, rng, base=3, octaves=6, gain=0.5):
    out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        out += _lerp_grid(rng.random((cells + 1, cells + 1)).astype(np.float32), n, cells) * amp
        tot += amp; amp *= gain
    return out / tot


def ridged(n, rng, base=3, octaves=5):
    out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        v = _lerp_grid(rng.random((base * 2 ** o + 1,) * 2).astype(np.float32), n, base * 2 ** o)
        out += (1 - np.abs(v * 2 - 1)) ** 2 * amp; tot += amp; amp *= 0.5
    return out / tot


def warp(h, rng, strength):
    n = h.shape[0]
    dx, dy = (fbm(n, rng, 2, 4) - 0.5) * strength * n, (fbm(n, rng, 2, 4) - 0.5) * strength * n
    y, x = np.mgrid[0:n, 0:n]
    return h[np.clip((y + dy).astype(int), 0, n - 1), np.clip((x + dx).astype(int), 0, n - 1)]


def blur(a, r=1):
    if r <= 0: return a
    k = 2 * r + 1; p = np.pad(a, r, mode="edge"); out = np.zeros_like(a)
    for dy in range(k):
        for dx in range(k): out += p[dy:dy + a.shape[0], dx:dx + a.shape[1]]
    return out / (k * k)


# ---------------------------------------------------------------------------------------------------------------
STYLES = {
    # height (studs), mountain share, sea level (0..1 of height), island falloff, warp, moisture bias, temperature bias
    "fantasy": dict(lapse=0.8, snowcap=True, height=150, mountains=0.55, sea=0.18, island=0.0, warp=0.12, moist=0.1, temp=0.0),
    "island": dict(lapse=0.3, snowcap=False, height=120, mountains=0.45, sea=0.2, island=1.0, warp=0.15, moist=0.15, temp=0.25),
    "alpine": dict(lapse=1.0, snowcap=True, height=230, mountains=0.85, sea=0.08, island=0.0, warp=0.08, moist=0.05, temp=-0.35),
    "desert": dict(lapse=0.3, snowcap=False, height=110, mountains=0.35, sea=0.04, island=0.0, warp=0.2, moist=-0.5, temp=0.5),
    "plains": dict(lapse=0.25, snowcap=False, height=70, mountains=0.15, sea=0.10, island=0.0, warp=0.1, moist=0.05, temp=0.05),
    "archipelago": dict(lapse=0.25, snowcap=False, height=100, mountains=0.4, sea=0.34, island=0.6, warp=0.25, moist=0.2, temp=0.3),
    "volcanic": dict(lapse=0.35, snowcap=False, height=190, mountains=0.75, sea=0.1, island=0.7, warp=0.1, moist=0.05, temp=0.3),
}


def height_for(style, n, cell=4.0):
    """Peak height for this map size: steepness stays similar from 256 to 2048 studs."""
    return STYLES[style]["height"] * min(1.15, max(0.45, (n * cell / 1024) ** 0.5))


def heightmap(n, style, seed, cell=4.0):
    """Heights in studs on an n x n grid."""
    S = STYLES[style]; rng = np.random.default_rng(seed)
    base = fbm(n, rng, 3, 6)
    mount = ridged(n, rng, 2, 5)
    mask = np.clip((fbm(n, rng, 2, 3) - 0.35) * 2.2, 0, 1)                 # where the mountain ranges are
    h = base * (1 - S["mountains"]) + mount * mask * S["mountains"] * 1.4
    h = warp(h, rng, S["warp"])
    if S["island"] > 0:
        y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
        r = np.sqrt(x * x + y * y)
        if style == "archipelago":
            fall = np.clip(1.3 - r * 0.9, 0, 1) * np.clip((fbm(n, rng, 3, 4) - 0.4) * 4.5, 0, 1)
        else:
            fall = np.clip(1.12 - r, 0, 1) ** 0.75
        h = h * (1 - S["island"]) + h * fall * S["island"] + (fall - 0.5) * 0.15 * S["island"]
    if style == "volcanic":
        y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
        r = np.sqrt(x * x + y * y); h = h * 0.6 + np.exp(-(r / 0.35) ** 2) * 0.55 - np.exp(-(r / 0.06) ** 2) * 0.25
    h = (h - h.min()) / (h.max() - h.min() + 1e-9)
    return h * height_for(style, n, cell)


def thermal_erosion(h, cell, talus_deg=38, iters=40):
    """Slopes steeper than the talus angle shed material downhill: rounder hills, scree at cliff feet."""
    t = math.tan(math.radians(talus_deg)) * cell
    for _ in range(iters):
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nb = np.roll(np.roll(h, dy, 0), dx, 1)
            d = h - nb
            move = np.where(d > t, (d - t) * 0.25, 0)
            h = h - move + np.roll(np.roll(move, -dy, 0), -dx, 1)
    return h


def hydraulic_erosion(h, rng, drops=40000, cell=4.0):
    """Particle erosion: drops roll downhill, carve gullies and drop sediment in valleys."""
    n = h.shape[0]; h = h.copy()
    inertia, capacity, deposit, erode, evap, gravity, life = 0.05, 6.0, 0.25, 0.25, 0.02, 9.0, 40
    for _ in range(drops):
        x, y = rng.uniform(1, n - 2), rng.uniform(1, n - 2)
        dx = dy = 0.0; speed = 1.0; water = 1.0; sed = 0.0
        for _ in range(life):
            ix, iy = int(x), int(y)
            if ix < 1 or iy < 1 or ix >= n - 2 or iy >= n - 2: break
            fx, fy = x - ix, y - iy
            h00, h10, h01, h11 = h[iy, ix], h[iy, ix + 1], h[iy + 1, ix], h[iy + 1, ix + 1]
            gx = (h10 - h00) * (1 - fy) + (h11 - h01) * fy; gy = (h01 - h00) * (1 - fx) + (h11 - h10) * fx
            dx = dx * inertia - gx * (1 - inertia); dy = dy * inertia - gy * (1 - inertia)
            l = math.hypot(dx, dy)
            if l < 1e-6: break
            dx /= l; dy /= l
            nx, ny = x + dx, y + dy
            if nx < 1 or ny < 1 or nx >= n - 2 or ny >= n - 2: break
            hold = h00 * (1 - fx) * (1 - fy) + h10 * fx * (1 - fy) + h01 * (1 - fx) * fy + h11 * fx * fy
            jx, jy = int(nx), int(ny); gx2, gy2 = nx - jx, ny - jy
            hnew = (h[jy, jx] * (1 - gx2) * (1 - gy2) + h[jy, jx + 1] * gx2 * (1 - gy2) + h[jy + 1, jx] * (1 - gx2) * gy2 + h[jy + 1, jx + 1] * gx2 * gy2)
            dh = hnew - hold
            cap = max(-dh, 0.01) * speed * water * capacity / cell
            if sed > cap or dh > 0:
                amt = min(dh, sed) if dh > 0 else (sed - cap) * deposit
                sed -= amt
                h[iy, ix] += amt * (1 - fx) * (1 - fy); h[iy, ix + 1] += amt * fx * (1 - fy); h[iy + 1, ix] += amt * (1 - fx) * fy; h[iy + 1, ix + 1] += amt * fx * fy
            else:
                amt = min((cap - sed) * erode, -dh)
                sed += amt
                h[iy, ix] -= amt * (1 - fx) * (1 - fy); h[iy, ix + 1] -= amt * fx * (1 - fy); h[iy + 1, ix] -= amt * (1 - fx) * fy; h[iy + 1, ix + 1] -= amt * fx * fy
            speed = math.sqrt(max(speed * speed + dh * -gravity / cell, 0.01)); water *= (1 - evap); x, y = nx, ny
    return h


def slope_deg(h, cell):
    gy, gx = np.gradient(h, cell)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


# ---------------------------------------------------------------------------------------------------------------
def rivers(h, sea, count, rng, cell):
    """Rivers flow from high springs down the steepest path to the sea (or a basin, which becomes a lake)."""
    n = h.shape[0]; river = np.zeros_like(h, bool); lakes = np.zeros_like(h, bool); paths = []
    hi = np.argwhere((h > np.percentile(h, 70)) & (h < np.percentile(h, 97)))
    if len(hi) == 0: return river, lakes, paths
    tries = 0
    while len(paths) < count and tries < count * 20:
        tries += 1
        y, x = hi[rng.integers(len(hi))]
        if any(np.hypot(p[0][0] - y, p[0][1] - x) < n * 0.2 for p in paths): continue
        path = [(y, x)]; seen = {(y, x)}
        for _ in range(n * 4):
            if h[y, x] <= sea: break
            best = None
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (dy or dx) and 0 <= yy < n and 0 <= xx < n and (yy, xx) not in seen:
                        if best is None or h[yy, xx] < h[best]: best = (yy, xx)
            if best is None: break
            if h[best] >= h[y, x]:                                   # a basin: carve through its rim a little, else end in a lake
                if h[best] - h[y, x] < 2.5: h[best] = h[y, x] - 0.05
                else:
                    r = 4; yy_, xx_ = np.ogrid[-r:r + 1, -r:r + 1]; disc = yy_ ** 2 + xx_ ** 2 <= r * r
                    sub = lakes[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]
                    sub |= disc[r - (y - max(0, y - r)):r - (y - max(0, y - r)) + sub.shape[0], r - (x - max(0, x - r)):r - (x - max(0, x - r)) + sub.shape[1]]; break
            y, x = best; path.append((y, x)); seen.add((y, x))
        if len(path) > n * 0.25: paths.append(path)
    for path in paths:
        for i, (y, x) in enumerate(path):
            w = 1 + int(2.5 * i / len(path))                             # widen downstream
            river[max(0, y - w):y + w + 1, max(0, x - w):x + w + 1] = True
    return river, lakes, paths


def carve_water(h, river, lakes, sea):
    """Rivers sit 2-3 studs below their banks; lakes are flat."""
    bank = blur(h, 2)
    h = np.where(river, np.minimum(h, bank - 3.0), h)
    h = np.where(lakes, np.minimum(h, bank - 4.0), h)
    return blur(h, 1) * 0.5 + h * 0.5


# ---------------------------------------------------------------------------------------------------------------
BIOMES = ["water", "beach", "grass", "forest", "jungle", "desert", "savanna", "swamp", "tundra", "snow", "rock", "volcanic"]
MATERIAL = {"water": "Sand", "beach": "Sand", "grass": "Grass", "forest": "LeafyGrass", "jungle": "LeafyGrass", "desert": "Sand",
            "savanna": "Ground", "swamp": "Mud", "tundra": "Ground", "snow": "Snow", "rock": "Rock", "volcanic": "Basalt", "road": "Cobblestone",
            "riverbed": "Ground", "cliff": "Slate", "plaza": "Pavement"}


def biomes(h, sea, slope, river, style, rng):
    S = STYLES[style]; n = h.shape[0]; H = height_for(style, n)
    dist_water = blur((h <= sea + 1).astype(np.float32) + river, 6)
    moist = np.clip(fbm(n, rng, 2, 4) + S["moist"] + dist_water * 0.6, 0, 1.6)
    temp = np.clip(fbm(n, rng, 2, 3) * 0.6 + 0.5 + S["temp"] - (h / H) * S["lapse"], -1, 1.5)
    b = np.full(h.shape, BIOMES.index("grass"), np.uint8)
    def put(m, name): b[m] = BIOMES.index(name)
    put(moist > 0.75, "forest")
    put((moist > 0.95) & (temp > 0.75), "jungle")
    put((moist < 0.42) & (temp > 0.6), "desert")
    put((moist >= 0.42) & (moist < 0.55) & (temp > 0.75), "savanna")
    put((moist > 1.05) & (h < sea + 6) & (slope < 6), "swamp")
    put(temp < 0.25, "tundra")
    put((temp < 0.05) | ((h > H * 0.82) & S["snowcap"]), "snow")
    put(slope > 38, "rock")
    if style == "volcanic": put((h > H * 0.62) & (slope > 12), "volcanic")
    put((h <= sea + 2.5) & (h > sea - 3) & (slope < 14), "beach")
    put(h <= sea, "water")
    return b


# ---------------------------------------------------------------------------------------------------------------
PLACE_KINDS = {   # footprint radius (studs), max slope (deg), preferred biomes, near water
    "castle": dict(r=44, slope=14, prefer=("grass", "rock", "forest", "savanna", "tundra"), high=True),
    "village": dict(r=40, slope=10, prefer=("grass", "forest", "savanna", "beach"), water=True),
    "camp": dict(r=18, slope=12, prefer=("forest", "grass", "desert", "tundra", "jungle")),
    "ruins": dict(r=24, slope=16, prefer=("desert", "jungle", "grass", "forest", "swamp")),
    "tower": dict(r=12, slope=18, prefer=("rock", "grass", "tundra", "snow"), high=True),
    "dungeon": dict(r=16, slope=26, prefer=("rock", "forest", "snow", "volcanic")),
    "harbor": dict(r=26, slope=10, prefer=("beach", "grass"), coast=True),
    "outpost": dict(r=14, slope=14, prefer=("savanna", "desert", "tundra", "grass")),
}


def place_sites(h, sea, slope, b, river, kinds, cell, rng):
    """Pick a flat, dry, well spaced site for each requested place. Returns [(kind, y, x, radius_cells)]."""
    n = h.shape[0]; chosen = []
    coast = blur((h <= sea).astype(np.float32), 4)
    water_near = blur(((h <= sea) | river).astype(np.float32), 10)
    for kind in kinds:
        K = PLACE_KINDS[kind]; rc = max(2, int(K["r"] / cell))
        mean_slope = blur(slope, max(1, rc // 2))
        ok = (h > sea + 3) & (mean_slope < K["slope"]) & ~blur(river.astype(np.float32), rc).astype(bool)
        edge = rc + 4; ok[:edge] = ok[-edge:] = False; ok[:, :edge] = ok[:, -edge:] = False
        score = np.where(ok, 1.0, -1e9) - mean_slope / 30
        score += np.isin(b, [BIOMES.index(x) for x in K["prefer"]]) * 0.8
        if K.get("high"): score += (h / h.max()) * 0.8
        if K.get("water"): score += water_near * 0.8
        if K.get("coast"):
            near = blur((h <= sea).astype(np.float32), rc + 3)
            score = np.where((near > 0.04) & (near < 0.55), score + 2.0, -1e9)
        for _, y, x, r in chosen:                                   # keep places apart
            yy, xx = np.mgrid[0:n, 0:n]
            d = np.hypot(yy - y, xx - x)
            score -= (d < (r + rc) * 2.2) * 50 + np.clip(1 - d / (n * 0.35), 0, 1) * 0.6
        score += rng.random(score.shape) * 0.15
        y, x = np.unravel_index(np.argmax(score), score.shape)
        if score[y, x] > -1e8: chosen.append((kind, int(y), int(x), rc))
    return chosen


def flatten(h, sites, sea):
    """Level each place to its mean height with a smooth rim, so buildings sit on the ground."""
    n = h.shape[0]; yy, xx = np.mgrid[0:n, 0:n]
    for kind, y, x, rc in sites:
        d = np.hypot(yy - y, xx - x)
        inner = d <= rc; rim = (d > rc) & (d <= rc * 1.8)
        level = max(float(np.median(h[inner])), sea + 3)
        h = np.where(inner, level, h)
        t = np.clip((d - rc) / (rc * 0.8), 0, 1); t = t * t * (3 - 2 * t)
        h = np.where(rim, level * (1 - t) + h * t, h)
    return h


def roads(h, sea, slope, river, sites, cell):
    """Connect the places with roads (minimum spanning tree, then A* that avoids steep ground and water).
    Returns (road mask, [path], [bridge cells])."""
    n = h.shape[0]
    if len(sites) < 2: return np.zeros_like(h, bool), [], []
    pts = [(y, x) for _, y, x, _ in sites]
    edges = sorted((math.hypot(a[0] - b[0], a[1] - b[1]), i, j) for i, a in enumerate(pts) for j, b in enumerate(pts) if i < j)
    parent = list(range(len(pts)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    links = []
    for d, i, j in edges:
        if find(i) != find(j): parent[find(i)] = find(j); links.append((i, j))
    water = (h <= sea) | river
    cost = 1 + (slope / 8) ** 2 + np.where(water, 40, 0) + np.where(slope > 30, 200, 0)
    mask = np.zeros_like(h, bool); paths = []; bridges = []
    for i, j in links:
        path = _astar(cost, h, pts[i], pts[j])
        if not path: continue
        paths.append(path)
        for y, x in path:
            mask[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
            if water[y, x]: bridges.append((y, x))
    return mask, paths, bridges


def _astar(cost, h, a, b):
    n = cost.shape[0]; openq = [(0, a)]; came = {a: None}; g = {a: 0.0}
    while openq:
        _, cur = heapq.heappop(openq)
        if cur == b: break
        y, x = cur
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            yy, xx = y + dy, x + dx
            if not (0 <= yy < n and 0 <= xx < n): continue
            rise = abs(h[yy, xx] - h[y, x]) / (math.hypot(dy, dx) * 4.0)
            step = math.hypot(dy, dx) * (cost[yy, xx] + rise * 3 + (rise / 0.35) ** 4 * 4)
            ng = g[cur] + step
            if ng < g.get((yy, xx), 1e18):
                g[(yy, xx)] = ng; came[(yy, xx)] = cur
                heapq.heappush(openq, (ng + math.hypot(b[0] - yy, b[1] - xx), (yy, xx)))
    if b not in came: return []
    path = [b]
    while came[path[-1]] is not None: path.append(came[path[-1]])
    return path[::-1]


def grade_roads(h, paths, sea, sites=()):
    """Smooth the road bed along each path so the grade stays walkable. Places keep their level ground."""
    n = h.shape[0]; keep = np.zeros_like(h, bool); yy, xx = np.mgrid[0:n, 0:n]
    for _, sy, sx, rc in sites: keep |= np.hypot(yy - sy, xx - sx) <= rc * 1.1
    for path in paths:
        hs = np.array([h[y, x] for y, x in path]); k = 7
        sm = np.convolve(np.pad(hs, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
        for (y, x), v in zip(path, sm):
            v = max(v, sea + 1.0)
            if keep[y, x]: continue
            blk = h[max(0, y - 1):y + 2, max(0, x - 1):x + 2]
            blk[~keep[max(0, y - 1):y + 2, max(0, x - 1):x + 2]] = v
    return h


def scatter(h, sea, slope, b, blocked, cell, rng, budget):
    """Poisson-disc-like vegetation and rocks by biome. Returns [(kind, y, x)]."""
    n = h.shape[0]
    density = {"forest": ("tree", 0.12), "jungle": ("palm", 0.12), "grass": ("tree", 0.02), "savanna": ("acacia", 0.015),
               "desert": ("cactus", 0.01), "tundra": ("pine", 0.04), "snow": ("pine", 0.02), "swamp": ("deadtree", 0.05),
               "beach": ("palm", 0.015), "rock": ("rock", 0.03), "volcanic": ("rock", 0.02)}
    out = []; taken = np.zeros_like(blocked)
    cand = rng.permutation(n * n)
    for idx in cand:
        if len(out) >= budget: break
        y, x = divmod(int(idx), n)
        if blocked[y, x] or taken[y, x] or h[y, x] <= sea + 0.5 or slope[y, x] > 32: continue
        name = BIOMES[b[y, x]]
        if name not in density: continue
        kind, p = density[name]
        if rng.random() > p * 4: continue
        if kind != "rock" and rng.random() < 0.12: kind = "rock"
        out.append((kind, y, x)); taken[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True
    return out
