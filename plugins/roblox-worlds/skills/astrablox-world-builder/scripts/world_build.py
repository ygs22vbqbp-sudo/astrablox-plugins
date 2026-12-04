# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Generate an open world from a spec and write everything needed to build it in Roblox Studio.

    python world_build.py presets/Kingdom.json --out out/ [--seed 12] [--size 768] [--style alpine]

Writes, for a world named Kingdom:
  out/Kingdom.build.luau     Builds it in Studio (Roblox Studio MCP execute_luau, or the command bar): smooth Terrain
                             with Terrain:WriteVoxels (heights, biome materials, rivers, lakes, sea, roads), then a
                             Workspace.AstraBloxWorld.Kingdom folder with a blockout model for every place (castle,
                             village...), bridges, trees, rocks, waypoints and a SpawnLocation. It stops if the area
                             already has terrain, unless you set OVERWRITE_TERRAIN = true at the top. It never deletes
                             anything else.
  out/Kingdom.lighting.luau  Optional sky, atmosphere and lighting for the style (prints the old values first).
  out/Kingdom.report.json    Sizes, places, road network, part and voxel counts and the quality checks.
  out/Kingdom.map.png        Top-down map: biomes, hillshade, rivers, roads, places, spawn.
  out/Kingdom.view.png       A 3D view of the terrain (approximate, not a Studio render).
"""
import argparse, base64, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import terrain as T

MATS = ["Grass", "LeafyGrass", "Sand", "Ground", "Mud", "Snow", "Rock", "Slate", "Basalt", "Cobblestone", "Pavement", "Sandstone", "Glacier"]


def generate(spec, seed=None, size=None, style=None):
    style = style or spec.get("style", "fantasy"); seed = int(seed if seed is not None else spec.get("seed", 1))
    size = int(size or spec.get("size", 512)); cell = 4.0; size = int(round(size / 8) * 8); n = int(size / cell)   # Terrain voxels are 4 studs
    if style not in T.STYLES: raise SystemExit(f"style must be one of {', '.join(T.STYLES)}")
    rng = np.random.default_rng(seed)
    h = T.heightmap(n, style, seed, cell)
    H = T.height_for(style, n, cell); sea = H * T.STYLES[style]["sea"]
    if spec.get("erosion", True):
        h = T.hydraulic_erosion(h, np.random.default_rng(seed + 1), drops=int(n * n * 0.9), cell=cell)
        h = T.thermal_erosion(h, cell, 40, 20)
    slope = T.slope_deg(h, cell)
    river, lakes, rpaths = T.rivers(h, sea, int(spec.get("rivers", 2)), np.random.default_rng(seed + 2), cell)
    h = T.carve_water(h, river, lakes, sea)
    slope = T.slope_deg(h, cell)
    b = T.biomes(h, sea, slope, river, style, np.random.default_rng(seed + 3))
    sites = T.place_sites(h, sea, slope, b, river, spec.get("places", ["village", "castle", "camp"]), cell, np.random.default_rng(seed + 4))
    h = T.flatten(h, sites, sea)
    slope = T.slope_deg(h, cell)
    road, rpaths2, bridge_cells = T.roads(h, sea, slope, river, sites, cell)
    h = T.grade_roads(h, rpaths2, sea, sites)
    slope = T.slope_deg(h, cell)
    water_surface = np.zeros_like(h)
    water_surface[h < sea] = sea
    wet = (river | lakes) & (h >= sea)
    water_surface[wet] = np.maximum(h[wet] + 2.2, water_surface[wet])
    water_surface[road & ~(river | lakes | (h < sea))] = 0
    # surface material per cell
    mat = np.zeros(h.shape, np.uint8)
    for i, name in enumerate(T.BIOMES):
        mat[b == i] = MATS.index(T.MATERIAL[name]) if T.MATERIAL[name] in MATS else 0
    mat[(river | lakes) & (h >= sea)] = MATS.index("Ground")
    mat[(slope > 46) & (b != T.BIOMES.index("water"))] = MATS.index("Slate")
    yy, xx = np.mgrid[0:n, 0:n]
    for kind, y, x, rc in sites:
        mat[np.hypot(yy - y, xx - x) <= rc * 0.55] = MATS.index("Pavement" if kind in ("castle", "village", "harbor") else "Ground")
    mat[road & ~((river | lakes) | (h < sea))] = MATS.index("Cobblestone")
    blocked = road | river | lakes | (h <= sea)
    for kind, y, x, rc in sites: blocked |= np.hypot(yy - y, xx - x) <= rc * 1.3
    veg = T.scatter(h, sea, slope, b, blocked, cell, np.random.default_rng(seed + 5), int(spec.get("vegetation", 500)))
    return dict(requested=len(spec.get("places", ["village", "castle", "camp"])), name=spec["name"], style=style, seed=seed, size=size, cell=cell, n=n, h=h, sea=sea, slope=slope, biome=b, mat=mat,
                water=water_surface, river=river, lakes=lakes, road=road, road_paths=rpaths2, bridges=bridge_cells, sites=sites, veg=veg)


# ---------------------------------------------------------------------------------------------------------------
def world_xz(W, y, x):
    s = W["cell"]; half = W["size"] / 2
    return x * s - half + s / 2, y * s - half + s / 2


def bridge_segments(W):
    """Group bridge cells along each road into straight spans (start, end) in studs."""
    segs = []
    water = (W["h"] <= W["sea"]) | W["river"] | W["lakes"]
    for path in W["road_paths"]:
        run = []
        for y, x in path + [(-1, -1)]:
            if y >= 0 and water[y, x]: run.append((y, x)); continue
            if len(run) >= 1:
                y0, x0 = run[0]; y1, x1 = run[-1]
                a = world_xz(W, y0, x0); bpt = world_xz(W, y1, x1)
                deck = max(float(W["water"][y0, x0]), float(W["water"][y1, x1]), float(W["sea"])) + 1.5
                d = math.hypot(bpt[0] - a[0], bpt[1] - a[1]) + W["cell"] * 3
                segs.append(dict(x=(a[0] + bpt[0]) / 2, z=(a[1] + bpt[1]) / 2, y=deck, length=d, yaw=math.degrees(math.atan2(bpt[0] - a[0], bpt[1] - a[1]))))
            run = []
    return segs


def b64(arr): return base64.b64encode(arr.tobytes()).decode()


LUAU = r'''--!strict
-- AstraBlox World Builder: builds "__NAME__" (__SIZE__ x __SIZE__ studs, __STYLE__ style, seed __SEED__).
-- Run with the Roblox Studio MCP (execute_luau) or paste into the command bar, in Edit mode (not during Play).
-- 1) Terrain: heights, biome materials, rivers, lakes, sea and roads, written with Terrain:WriteVoxels.
--    It STOPS if any terrain already exists in the area, unless you set OVERWRITE_TERRAIN to true below.
-- 2) Workspace.AstraBloxWorld.__NAME__: blockout places, bridges, vegetation, waypoints and a SpawnLocation.
--    An existing folder with that name is kept; the new one is named __NAME___2, __NAME___3...
local OVERWRITE_TERRAIN = false
local CENTER = Vector3.new(__CX__, 0, __CZ__)          -- where the middle of the map goes

local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")
local terrain = Workspace.Terrain
local N, CELL, BASE = __N__, __CELL__, -12
local MATS = { __MATLIST__ }

local B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local LOOKUP: { [number]: number } = {}
for i = 1, 64 do LOOKUP[string.byte(B64, i)] = i - 1 end
local function decode(s: string): buffer
	local len = #s
	local pad = (string.sub(s, -2) == "==" and 2) or (string.sub(s, -1) == "=" and 1) or 0
	local out = buffer.create(len // 4 * 3 - pad)
	local o = 0
	for i = 1, len, 4 do
		local a, b, c, d = string.byte(s, i, i + 3)
		local n = bit32.bor(bit32.lshift(LOOKUP[a], 18), bit32.lshift(LOOKUP[b], 12), bit32.lshift(LOOKUP[c] or 0, 6), LOOKUP[d] or 0)
		if o < buffer.len(out) then buffer.writeu8(out, o, bit32.extract(n, 16, 8)) end
		if o + 1 < buffer.len(out) then buffer.writeu8(out, o + 1, bit32.extract(n, 8, 8)) end
		if o + 2 < buffer.len(out) then buffer.writeu8(out, o + 2, bit32.extract(n, 0, 8)) end
		o += 3
	end
	return out
end

local HEIGHT = decode("__H__")      -- uint16 per cell, quarter studs
local WATER = decode("__W__")       -- uint16 per cell, water surface in quarter studs (0 = none)
local MAT = decode("__M__")         -- uint8 per cell, index into MATS
local function cellData(x: number, z: number): (number, number, number)
	local i = z * N + x
	return buffer.readu16(HEIGHT, i * 2) / 4, buffer.readu16(WATER, i * 2) / 4, buffer.readu8(MAT, i) + 1
end

local origin = Vector3.new(math.floor((CENTER.X - N * CELL / 2) / 4) * 4, 0, math.floor((CENTER.Z - N * CELL / 2) / 4) * 4)
local maxH = 0
for i = 0, N * N - 1 do maxH = math.max(maxH, buffer.readu16(HEIGHT, i * 2) / 4, buffer.readu16(WATER, i * 2) / 4) end
local LAYERS = math.ceil((maxH - BASE) / 4) + 1
local CHUNK = 32

local function regionFor(cx: number, cz: number, w: number, d: number): Region3
	local a = origin + Vector3.new(cx * CELL, BASE, cz * CELL)
	return Region3.new(a, a + Vector3.new(w * CELL, LAYERS * 4, d * CELL)):ExpandToGrid(4)
end

if not OVERWRITE_TERRAIN then
	for cz = 0, N - 1, CHUNK do
		for cx = 0, N - 1, CHUNK do
			local _, occ = terrain:ReadVoxels(regionFor(cx, cz, math.min(CHUNK, N - cx), math.min(CHUNK, N - cz)), 4)
			for _, plane in occ do for _, row in plane do for _, v in row do
				if v > 0 then
					error("[AstraBlox World] Terrain already exists where " .. "__NAME__" .. " would go. Nothing was changed. Move CENTER, clear the area yourself, or set OVERWRITE_TERRAIN = true.")
				end
			end end end
		end
		task.wait()
	end
end

local ROCK = Enum.Material.Rock
local WATERM = Enum.Material.Water
local AIR = Enum.Material.Air
local voxels = 0
for cz = 0, N - 1, CHUNK do
	for cx = 0, N - 1, CHUNK do
		local w, d = math.min(CHUNK, N - cx), math.min(CHUNK, N - cz)
		local mats: { { { Enum.Material } } } = {}
		local occs: { { { number } } } = {}
		for ix = 1, w do
			local mx: { { Enum.Material } }, ox: { { number } } = {}, {}
			mats[ix], occs[ix] = mx, ox
			for iy = 1, LAYERS do mx[iy], ox[iy] = table.create(d, AIR), table.create(d, 0) end
			for iz = 1, d do
				local top, water, m = cellData(cx + ix - 1, cz + iz - 1)
				local surface = MATS[m]
				for iy = 1, LAYERS do
					local y0 = BASE + (iy - 1) * 4
					if y0 + 4 <= top then
						mx[iy][iz] = if top - y0 > 10 then ROCK else surface
						ox[iy][iz] = 1
					elseif y0 < top then
						mx[iy][iz] = surface
						ox[iy][iz] = math.max((top - y0) / 4, 0.08)
					elseif water > 0 and y0 < water then
						mx[iy][iz] = WATERM
						ox[iy][iz] = math.min((water - y0) / 4, 1)
					end
				end
			end
		end
		terrain:WriteVoxels(regionFor(cx, cz, w, d), 4, mats, occs)
		voxels += w * d * LAYERS
	end
	task.wait()
end

-- Places, bridges, vegetation -----------------------------------------------------------------------------------
local root = Workspace:FindFirstChild("AstraBloxWorld")
if not root then
	local f = Instance.new("Folder")
	f.Name = "AstraBloxWorld"
	f.Parent = Workspace
	root = f
end
assert(root)
local wanted, name, n = "__NAME__", "__NAME__", 1
while root:FindFirstChild(name) do n += 1; name = wanted .. "_" .. n end
local world = Instance.new("Folder")
world.Name = name
local parts = 0

local ASSETS = ServerStorage:FindFirstChild("AstraBloxAssets")   -- optional: your own models named Tree, Pine, Rock, House...
local function asset(kind: string): Model?
	local m = ASSETS and ASSETS:FindFirstChild(kind)
	return if m and m:IsA("Model") then m else nil
end

local function part(parent: Instance, size: Vector3, cf: CFrame, material: Enum.Material, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Material = material
	p.Color = color
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = parent
	parts += 1
	return p
end

local function wedge(parent: Instance, size: Vector3, cf: CFrame, material: Enum.Material, color: Color3)
	local w = Instance.new("WedgePart")
	w.Anchored = true
	w.Size = size
	w.CFrame = cf
	w.Material = material
	w.Color = color
	w.Parent = parent
	parts += 1
end

local STONE, WOOD, ROOF, CLOTH = Color3.fromRGB(150, 146, 138), Color3.fromRGB(120, 84, 52), Color3.fromRGB(150, 60, 45), Color3.fromRGB(205, 190, 150)

local function house(parent: Instance, cf: CFrame, w: number, d: number)
	local own = asset("House")
	if own then
		local c = own:Clone(); c:PivotTo(cf); c.Parent = parent; return
	end
	part(parent, Vector3.new(w, 9, d), cf * CFrame.new(0, 4.5, 0), Enum.Material.WoodPlanks, WOOD)
	wedge(parent, Vector3.new(w + 1, 5, d / 2 + 0.5), cf * CFrame.new(0, 11.5, d / 4), Enum.Material.Slate, ROOF)
	wedge(parent, Vector3.new(w + 1, 5, d / 2 + 0.5), cf * CFrame.new(0, 11.5, -d / 4) * CFrame.Angles(0, math.pi, 0), Enum.Material.Slate, ROOF)
	part(parent, Vector3.new(3, 6, 0.4), cf * CFrame.new(0, 3, -d / 2 - 0.2), Enum.Material.Wood, Color3.fromRGB(80, 55, 35))
end

local function tower(parent: Instance, cf: CFrame, r: number, height: number)
	part(parent, Vector3.new(height, r * 2, r * 2), cf * CFrame.new(0, height / 2, 0) * CFrame.Angles(0, 0, math.pi / 2), Enum.Material.Cobblestone, STONE, Enum.PartType.Cylinder)
	for i = 0, 7 do
		local a = i / 8 * math.pi * 2
		part(parent, Vector3.new(2, 3, 2), cf * CFrame.new(math.cos(a) * (r - 1), height + 1.5, math.sin(a) * (r - 1)), Enum.Material.Cobblestone, STONE)
	end
end

local function wall(parent: Instance, a: Vector3, b: Vector3, height: number)
	local mid, len = (a + b) / 2, (b - a).Magnitude
	part(parent, Vector3.new(4, height, len), CFrame.lookAt(mid + Vector3.new(0, height / 2, 0), b + Vector3.new(0, height / 2, 0)), Enum.Material.Cobblestone, STONE)
end

local function marker(model: Model, kind: string, at: Vector3)
	model:SetAttribute("Kind", kind)
	local a = Instance.new("Attachment")
	a.Name = "Waypoint"
	local anchor = part(model, Vector3.new(1, 1, 1), CFrame.new(at + Vector3.new(0, 0.5, 0)), Enum.Material.SmoothPlastic, Color3.new(1, 1, 1))
	anchor.Name = "Waypoint"
	anchor.Transparency = 1
	anchor.CanCollide = false
	anchor.CanQuery = false
	a.Parent = anchor
end

local BUILDERS: { [string]: (Model, Vector3, number, number) -> () } = {
	castle = function(m, c, r, seed)
		local s = r * 0.55
		local corners = { c + Vector3.new(-s, 0, -s), c + Vector3.new(s, 0, -s), c + Vector3.new(s, 0, s), c + Vector3.new(-s, 0, s) }
		for i = 1, 4 do
			wall(m, corners[i], corners[i % 4 + 1], 14)
			tower(m, CFrame.new(corners[i]), 5, 22)
		end
		tower(m, CFrame.new(c), 8, 34)
		part(m, Vector3.new(8, 10, 1), CFrame.new(c + Vector3.new(0, 5, -s - 2.2)), Enum.Material.WoodPlanks, WOOD)
	end,
	village = function(m, c, r, seed)
		local rnd = Random.new(seed)
		for i = 0, 6 do
			local a = i / 7 * math.pi * 2 + rnd:NextNumber(-0.2, 0.2)
			local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * r * rnd:NextNumber(0.45, 0.75)
			house(m, CFrame.lookAt(p, c), rnd:NextInteger(12, 16), rnd:NextInteger(10, 14))
		end
		part(m, Vector3.new(2, 6, 6), CFrame.new(c + Vector3.new(0, 1, 0)) * CFrame.Angles(0, 0, math.pi / 2), Enum.Material.Cobblestone, STONE, Enum.PartType.Cylinder)
	end,
	camp = function(m, c, r, seed)
		for i = 0, 3 do
			local a = i / 4 * math.pi * 2
			local cf = CFrame.lookAt(c + Vector3.new(math.cos(a), 0, math.sin(a)) * r * 0.6, c)
			wedge(m, Vector3.new(8, 6, 5), cf * CFrame.new(0, 3, 2.5), Enum.Material.Fabric, CLOTH)
			wedge(m, Vector3.new(8, 6, 5), cf * CFrame.new(0, 3, -2.5) * CFrame.Angles(0, math.pi, 0), Enum.Material.Fabric, CLOTH)
		end
		local fire = part(m, Vector3.new(3, 1, 3), CFrame.new(c + Vector3.new(0, 0.5, 0)), Enum.Material.Wood, WOOD)
		local light = Instance.new("PointLight"); light.Color = Color3.fromRGB(255, 160, 80); light.Range = 18; light.Brightness = 2; light.Parent = fire
		local smoke = Instance.new("Fire"); smoke.Size = 4; smoke.Parent = fire
	end,
	ruins = function(m, c, r, seed)
		local rnd = Random.new(seed)
		for i = 0, 9 do
			local a = i / 10 * math.pi * 2
			local h = rnd:NextNumber(3, 16)
			part(m, Vector3.new(3, h, 3), CFrame.new(c + Vector3.new(math.cos(a), 0, math.sin(a)) * r * 0.6 + Vector3.new(0, h / 2, 0)) * CFrame.Angles(rnd:NextNumber(-0.1, 0.1), 0, rnd:NextNumber(-0.1, 0.1)), Enum.Material.Sandstone, Color3.fromRGB(190, 175, 140))
		end
	end,
	tower = function(m, c, r, seed) tower(m, CFrame.new(c), 6, 40) end,
	dungeon = function(m, c, r, seed)
		part(m, Vector3.new(4, 14, 4), CFrame.new(c + Vector3.new(-7, 7, 0)), Enum.Material.Slate, STONE)
		part(m, Vector3.new(4, 14, 4), CFrame.new(c + Vector3.new(7, 7, 0)), Enum.Material.Slate, STONE)
		part(m, Vector3.new(18, 4, 5), CFrame.new(c + Vector3.new(0, 16, 0)), Enum.Material.Slate, STONE)
		local door = part(m, Vector3.new(10, 12, 1), CFrame.new(c + Vector3.new(0, 6, 1)), Enum.Material.SmoothPlastic, Color3.new(0, 0, 0))
		door.Name = "Entrance"
	end,
	harbor = function(m, c, r, seed)
		for i = 0, 2 do
			part(m, Vector3.new(6, 1, 30), CFrame.new(c + Vector3.new(-10 + i * 10, 1, 0)), Enum.Material.WoodPlanks, WOOD)
		end
		house(m, CFrame.new(c + Vector3.new(0, 0, r * 0.6)), 14, 12)
	end,
	outpost = function(m, c, r, seed)
		tower(m, CFrame.new(c), 4, 20)
		house(m, CFrame.new(c + Vector3.new(9, 0, 0)), 10, 10)
	end,
}

local spawned = false
local SITES: { { kind: string, x: number, y: number, z: number, r: number } } = { __SITES__ }
for i, site in SITES do
	local model = Instance.new("Model")
	model.Name = string.format("%s_%d", site.kind:sub(1, 1):upper() .. site.kind:sub(2), i)
	local c = origin + Vector3.new(site.x, site.y, site.z)
	BUILDERS[site.kind](model, c, site.r, i)
	marker(model, site.kind, c)
	model.Parent = world
	if not spawned and (site.kind == "village" or site.kind == "camp" or site.kind == "harbor") then
		local s = Instance.new("SpawnLocation")
		s.Anchored = true; s.Size = Vector3.new(8, 1, 8); s.CFrame = CFrame.new(c + Vector3.new(0, 0.5, 0)); s.Transparency = 0.5; s.Parent = world
		spawned = true
	end
end

local bridges = Instance.new("Folder"); bridges.Name = "Bridges"; bridges.Parent = world
local BRIDGES: { { x: number, y: number, z: number, len: number, yaw: number } } = { __BRIDGES__ }
for _, b in BRIDGES do
	local cf = CFrame.new(origin + Vector3.new(b.x, b.y, b.z)) * CFrame.Angles(0, math.rad(b.yaw), 0)
	part(bridges, Vector3.new(10, 1, b.len), cf, Enum.Material.WoodPlanks, WOOD)
	part(bridges, Vector3.new(0.6, 3, b.len), cf * CFrame.new(-5, 1.5, 0), Enum.Material.Wood, WOOD)
	part(bridges, Vector3.new(0.6, 3, b.len), cf * CFrame.new(5, 1.5, 0), Enum.Material.Wood, WOOD)
end

local veg = Instance.new("Folder"); veg.Name = "Vegetation"; veg.Parent = world
local LEAF: { [string]: Color3 } = { tree = Color3.fromRGB(70, 130, 60), pine = Color3.fromRGB(40, 90, 60), palm = Color3.fromRGB(90, 150, 60), acacia = Color3.fromRGB(120, 140, 60) }
local rnd = Random.new(__SEED__)
local PLANTS: { { k: string, x: number, y: number, z: number } } = { __VEG__ }
for _, v in PLANTS do
	local p = origin + Vector3.new(v.x, v.y, v.z)
	local kind = v.k
	local own = asset(kind:sub(1, 1):upper() .. kind:sub(2))
	local yaw = CFrame.Angles(0, rnd:NextNumber(0, math.pi * 2), 0)
	if own then
		local c = own:Clone(); c:PivotTo(CFrame.new(p) * yaw); c.Parent = veg
	elseif kind == "rock" then
		local s = rnd:NextNumber(3, 7)
		part(veg, Vector3.new(s, s * 0.7, s * 1.1), CFrame.new(p) * yaw, Enum.Material.Rock, Color3.fromRGB(120, 118, 112))
	elseif kind == "cactus" then
		part(veg, Vector3.new(7, 2, 2), CFrame.new(p + Vector3.new(0, 3.5, 0)) * CFrame.Angles(0, 0, math.pi / 2), Enum.Material.Grass, Color3.fromRGB(80, 130, 70), Enum.PartType.Cylinder)
	elseif kind == "pine" then
		local h = rnd:NextNumber(14, 22)
		part(veg, Vector3.new(h * 0.35, 1.4, 1.4), CFrame.new(p + Vector3.new(0, h * 0.17, 0)) * CFrame.Angles(0, 0, math.pi / 2), Enum.Material.Wood, WOOD, Enum.PartType.Cylinder)
		wedge(veg, Vector3.new(h * 0.45, h * 0.75, h * 0.45), CFrame.new(p + Vector3.new(0, h * 0.62, 0)) * yaw, Enum.Material.Grass, LEAF.pine)
	elseif kind == "deadtree" then
		part(veg, Vector3.new(12, 1.4, 1.4), CFrame.new(p + Vector3.new(0, 6, 0)) * CFrame.Angles(0, 0, math.pi / 2 + rnd:NextNumber(-0.2, 0.2)), Enum.Material.Wood, Color3.fromRGB(70, 60, 50), Enum.PartType.Cylinder)
	else
		local h = rnd:NextNumber(10, 16)
		part(veg, Vector3.new(h * 0.6, 1.6, 1.6), CFrame.new(p + Vector3.new(0, h * 0.3, 0)) * CFrame.Angles(0, 0, math.pi / 2), Enum.Material.Wood, WOOD, Enum.PartType.Cylinder)
		local s = h * 0.55
		part(veg, Vector3.new(s, s * 0.85, s), CFrame.new(p + Vector3.new(0, h * 0.72, 0)), Enum.Material.Grass, LEAF[kind] or LEAF.tree, Enum.PartType.Ball)
	end
end

world.Parent = root
print(string.format("[AstraBlox World] Built %s: %d voxels written, %d parts in Workspace.AstraBloxWorld.%s", name, voxels, parts, name))
'''

LIGHTING = {
    "fantasy": dict(ClockTime=15.2, Brightness=2.4, Ambient=(70, 72, 80), OutdoorAmbient=(128, 128, 136), Density=0.3, Haze=1.2, AtmColor=(199, 210, 226), Decay=(106, 112, 125), Glare=0.2),
    "island": dict(ClockTime=13.5, Brightness=3.0, Ambient=(80, 80, 85), OutdoorAmbient=(140, 140, 140), Density=0.25, Haze=0.8, AtmColor=(200, 225, 240), Decay=(120, 150, 170), Glare=0.4),
    "alpine": dict(ClockTime=10.5, Brightness=2.8, Ambient=(80, 85, 95), OutdoorAmbient=(140, 145, 160), Density=0.35, Haze=1.6, AtmColor=(215, 225, 240), Decay=(140, 150, 175), Glare=0.3),
    "desert": dict(ClockTime=12.0, Brightness=3.4, Ambient=(95, 85, 70), OutdoorAmbient=(160, 145, 120), Density=0.32, Haze=2.2, AtmColor=(240, 220, 185), Decay=(190, 150, 110), Glare=0.6),
    "plains": dict(ClockTime=16.5, Brightness=2.6, Ambient=(75, 75, 80), OutdoorAmbient=(135, 130, 125), Density=0.28, Haze=1.0, AtmColor=(225, 215, 200), Decay=(150, 130, 110), Glare=0.3),
    "archipelago": dict(ClockTime=14.0, Brightness=3.0, Ambient=(80, 85, 90), OutdoorAmbient=(140, 150, 155), Density=0.22, Haze=0.9, AtmColor=(195, 225, 245), Decay=(110, 150, 180), Glare=0.5),
    "volcanic": dict(ClockTime=18.2, Brightness=1.8, Ambient=(80, 55, 45), OutdoorAmbient=(120, 90, 80), Density=0.45, Haze=2.6, AtmColor=(200, 140, 110), Decay=(120, 60, 40), Glare=0.2),
}


def lighting_luau(W):
    L = LIGHTING[W["style"]]
    c = lambda t: f"Color3.fromRGB({t[0]}, {t[1]}, {t[2]})"
    return f'''--!strict
-- AstraBlox World Builder: {W["style"]} sky and atmosphere for "{W["name"]}". Optional. Prints the old values first so
-- you can put them back. Run in the command bar or with the Studio MCP.
local Lighting = game:GetService("Lighting")
print(string.format("[AstraBlox World] Old lighting: ClockTime %.2f, Brightness %.2f", Lighting.ClockTime, Lighting.Brightness))
Lighting.ClockTime = {L["ClockTime"]}
Lighting.Brightness = {L["Brightness"]}
Lighting.Ambient = {c(L["Ambient"])}
Lighting.OutdoorAmbient = {c(L["OutdoorAmbient"])}
Lighting.EnvironmentDiffuseScale = 1
Lighting.EnvironmentSpecularScale = 1
local existing = Lighting:FindFirstChildOfClass("Atmosphere")
if existing then
	print(string.format("[AstraBlox World] Old atmosphere: Density %.2f, Haze %.2f", existing.Density, existing.Haze))
end
local atmosphere: Atmosphere = existing or Instance.new("Atmosphere")
atmosphere.Parent = Lighting
atmosphere.Density = {L["Density"]}
atmosphere.Haze = {L["Haze"]}
atmosphere.Glare = {L["Glare"]}
atmosphere.Color = {c(L["AtmColor"])}
atmosphere.Decay = {c(L["Decay"])}
print("[AstraBlox World] Applied the {W["style"]} lighting")
'''


def build_luau(W, center=(0, 0)):
    n, cell = W["n"], W["cell"]
    hq = np.clip(np.round(W["h"] * 4), 0, 65535).astype("<u2")
    wq = np.clip(np.round(W["water"] * 4), 0, 65535).astype("<u2")
    mq = W["mat"].astype(np.uint8)
    sites = []
    for kind, y, x, rc in W["sites"]:
        sx, sz = x * cell + cell / 2, y * cell + cell / 2
        sites.append(f'{{ kind = "{kind}", x = {sx:g}, y = {float(W["h"][y, x]):.2f}, z = {sz:g}, r = {rc * cell:g} }}')
    half = W["size"] / 2
    bridges = [f'{{ x = {b["x"] + half:.1f}, y = {b["y"]:.1f}, z = {b["z"] + half:.1f}, len = {b["length"]:.1f}, yaw = {b["yaw"]:.1f} }}' for b in bridge_segments(W)]
    veg = [f'{{ k = "{k}", x = {x * cell + cell / 2:g}, y = {float(W["h"][y, x]) - 0.4:.1f}, z = {y * cell + cell / 2:g} }}' for k, y, x in W["veg"]]
    s = LUAU
    for k, v in {"__NAME__": W["name"], "__SIZE__": str(W["size"]), "__STYLE__": W["style"], "__SEED__": str(W["seed"]),
                 "__CX__": f"{center[0]:g}", "__CZ__": f"{center[1]:g}", "__N__": str(n), "__CELL__": f"{cell:g}",
                 "__MATLIST__": ", ".join(f"Enum.Material.{m}" for m in MATS),
                 "__H__": b64(hq), "__W__": b64(wq), "__M__": b64(mq),
                 "__SITES__": ", ".join(sites), "__BRIDGES__": ", ".join(bridges), "__VEG__": ", ".join(veg)}.items():
        s = s.replace(k, v)
    return s


# ---------------------------------------------------------------------------------------------------------------
def report(W):
    h, sea, cell = W["h"], W["sea"], W["cell"]
    issues = []
    yy, xx = np.mgrid[0:W["n"], 0:W["n"]]
    places = []
    for kind, y, x, rc in W["sites"]:
        m = np.hypot(yy - y, xx - x) <= rc
        flat = float(np.percentile(W["slope"][m], 90)); lvl = float(h[y, x])
        places.append(dict(kind=kind, x=round(x * cell - W["size"] / 2), z=round(y * cell - W["size"] / 2), height=round(lvl, 1), slope_p90=round(flat, 1)))
        if lvl <= sea + 1: issues.append(f"{kind} sits at the waterline")
        if flat > 12: issues.append(f"{kind} ground is uneven (90% of it under {round(flat)} degrees)")
    asked = W.get("requested", len(W["sites"]))
    if len(W["sites"]) < asked:
        issues.append(f"Only {len(W['sites'])} of {asked} places fit (not enough flat, dry, separate ground); try a bigger map, another seed or fewer places")
    want = len(W["sites"]) - 1
    links = len(W["road_paths"])
    if links < want: issues.append(f"Only {links} of {want} road links found; some places are not connected by road")
    grades = []
    for path in W["road_paths"]:
        hs = np.array([h[y, x] for y, x in path]); d = np.hypot(np.diff([p[0] for p in path]), np.diff([p[1] for p in path])) * cell
        g = np.abs(np.diff(hs)) / np.maximum(d, 1e-6)
        if len(g): grades.append(float(np.percentile(g, 95)))
    if grades and max(grades) > 0.6: issues.append(f"Steepest road stretch is a {round(max(grades) * 100)}% grade; characters may struggle (max slope 89 degrees, but anything over 60% looks wrong)")
    veg_bad = sum(1 for _, y, x in W["veg"] if W["road"][y, x] or h[y, x] <= sea)
    if veg_bad: issues.append(f"{veg_bad} plants landed on roads or water")
    n_parts_est = sum({"castle": 40, "village": 30, "camp": 12, "ruins": 10, "tower": 9, "dungeon": 4, "harbor": 8, "outpost": 14}[k] for k, *_ in W["sites"]) \
        + len(bridge_segments(W)) * 3 + sum(1 if k in ("rock", "cactus", "deadtree") else 2 for k, *_ in W["veg"])
    if n_parts_est > 4000: issues.append(f"About {n_parts_est} parts; use your own models (ServerStorage.AstraBloxAssets) or fewer plants for phones")
    water = float(((h <= sea) | W["river"] | W["lakes"]).mean())
    return dict(name=W["name"], style=W["style"], seed=W["seed"], size_studs=W["size"], cell_studs=cell, grid=W["n"],
                height_range=[round(float(h.min()), 1), round(float(h.max()), 1)], sea_level=round(sea, 1), water_share=round(water, 3),
                biomes={T.BIOMES[i]: round(float((W["biome"] == i).mean()), 3) for i in range(len(T.BIOMES)) if (W["biome"] == i).any()},
                places=places, road_links=links, bridges=len(bridge_segments(W)), rivers=int(W["river"].any()), plants=len(W["veg"]),
                parts_estimate=n_parts_est, streaming="Turn on Workspace.StreamingEnabled for maps over 1024 studs; StreamingTargetRadius 512 to 1024.",
                issues=issues)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--out", default="world_out"); ap.add_argument("--seed", type=int); ap.add_argument("--size", type=int)
    ap.add_argument("--style"); ap.add_argument("--name"); ap.add_argument("--center", default="0,0", help="map centre in studs, x,z")
    ap.add_argument("--no-preview", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    if a.name: spec["name"] = a.name
    W = generate(spec, a.seed, a.size, a.style)
    os.makedirs(a.out, exist_ok=True); name = W["name"]
    cx, cz = (float(v) for v in a.center.split(","))
    files = {}
    p = os.path.join(a.out, f"{name}.build.luau"); open(p, "w").write(build_luau(W, (cx, cz))); files["build"] = p
    p = os.path.join(a.out, f"{name}.lighting.luau"); open(p, "w").write(lighting_luau(W)); files["lighting"] = p
    if not a.no_preview:
        import world_preview
        files["map"] = world_preview.map_png(W, os.path.join(a.out, f"{name}.map.png"))
        files["view"] = world_preview.view_png(W, os.path.join(a.out, f"{name}.view.png"))
    r = report(W); r["files"] = {k: os.path.basename(v) for k, v in files.items()}
    r["build_script_kb"] = round(os.path.getsize(files["build"]) / 1024)
    json.dump(r, open(os.path.join(a.out, f"{name}.report.json"), "w"), indent=2)
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main()
