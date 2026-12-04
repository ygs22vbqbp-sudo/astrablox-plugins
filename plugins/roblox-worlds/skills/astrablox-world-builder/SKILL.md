---
name: astrablox-world-builder
description: Generate whole Roblox open-world maps as real Terrain, not descriptions: fantasy kingdom maps, tropical island and archipelago maps, snowy mountain maps, desert maps, volcano island maps and green plains, with mountains, valleys, rivers, lakes, sea and biomes, plus castles, villages, camps, ruins, towers, dungeon entrances and harbors on level ground, joined by roads and bridges, with trees, rocks, waypoints and a spawn. Writes one Studio build script (Terrain:WriteVoxels), an optional lighting script, a map image, a 3D view and quality checks. Use for any map, world, terrain, island, biome or level layout request.
---

# AstraBlox World Builder

A world is a short JSON spec: style, size, seed and the places you want. `world_build.py` generates the terrain
(noise, ridged mountains, domain warp, hydraulic and thermal erosion, rivers, lakes), paints biomes, finds level
sites for the places, levels them, routes roads between them (A* that avoids steep ground and water, with bridges),
grades the road beds, scatters vegetation, and writes a Luau script that builds all of it in Studio.

## Rules

- **Never wipe someone's map.** The build script reads the area first and stops if any terrain is there, unless the
  user sets `OVERWRITE_TERRAIN = true` at the top of the script themselves. It never deletes parts; it adds a new
  folder `Workspace.AstraBloxWorld.<Name>` (or `<Name>_2`). Before running it in the user's place, say what it will
  add and where (`--center` moves the map) and get a yes.
- **Blockouts are blockouts.** Places, trees and bridges are made from parts so the layout is playable at once. Say
  so. To use real models, the user puts them in `ServerStorage.AstraBloxAssets` (named `House`, `Tree`, `Pine`,
  `Palm`, `Rock`, `Cactus`...) and the script clones those instead.
- **Read the report.** Places that did not fit, unconnected places and steep roads are listed in `issues`. Fix them
  (another seed, a bigger map, fewer places) or tell the user.

## Workflow

1. **Read the request**: genre and mood (fantasy, survival, racing, adventure), size, what places the game needs,
   and how players move (on foot, vehicles, flying). Match it to a style.
2. **Spec**: start from a preset or write one (`references/world-spec.md`).
3. **Generate**: `python scripts/world_build.py presets/Kingdom.json --out out/` (options: `--seed`, `--size`,
   `--style`, `--name`, `--center x,z`). It takes seconds.
4. **Look**: open `<Name>.map.png` (biomes, hillshade, rivers, roads, places) and `<Name>.view.png` (3D). Try a few
   seeds and pick the best; seeds are repeatable.
5. **Check**: `<Name>.report.json`, then `python scripts/check_luau.py out/*.luau` (0 errors).
6. **Build in Studio** (Edit mode, not Play), with permission: run `<Name>.build.luau` through the Roblox Studio MCP
   (`execute_luau`) or paste it into the command bar. Optionally run `<Name>.lighting.luau` for the style's sky and
   atmosphere (it prints the old values first).
7. **Verify in Studio**: with the Studio MCP, take a screenshot from above and at the spawn, read the console line
   `[AstraBlox World] Built ...`, start Play and walk the spawn area. Report what you saw.
8. **Level design next**: each place is a Model with a `Kind` attribute and a `Waypoint` part: hook quests, NPC paths
   (PathfindingService), teleports and spawns to those.

## Styles and presets

| Style | Looks like | Preset |
|---|---|---|
| fantasy | Rolling hills, a mountain range, rivers to the sea | Kingdom (512, castle, village, camp, ruins, dungeon, harbor) |
| alpine | Tall snowy peaks, deep valleys, cold forests | Frostpeak (768) |
| desert | Dunes, mesas, one oasis river | Sunscorch (768) |
| plains | Gentle green land for farming or simulators | Meadowlands (512) |
| island | One island in the sea | Skyhaven (768) |
| archipelago | Several islands, lagoons, causeways | Tropica (1024) |
| volcanic | A volcano island with a crater | Ashfall (768; the crater road is steep, the report says so) |

Places: `castle`, `village`, `camp`, `ruins`, `tower`, `dungeon`, `harbor` (always on the coast), `outpost`.

## Performance and sizes

- Map size 256 to 2048 studs; the terrain is written in 4-stud voxels in 32 x 32 chunks. The build script grows with
  the map (about 140 KB at 512, 470 KB at 1024); very large maps may be faster to paste into the command bar.
- Turn on `Workspace.StreamingEnabled` for maps over 1024 studs.
- The report estimates the part count; keep it under about 4000 for phones (fewer plants, or your own models).

## What it does and does not do

| Works here | Needs the user or a connected app | Not covered |
|---|---|---|
| Terrain, biomes, water, roads, bridges, place blockouts, vegetation, lighting script, map, 3D view, checks, Luau type check | Running it in their place (Studio MCP or command bar, with permission); real building models (their assets, or the roblox-3d-model-maker skill); detailed interiors | Caves and overhangs inside the terrain (heightmaps have one surface: dungeons are entrances), city street grids (see roblox-procedural-city-urban-builder) |

The map and 3D view are approximate: Studio's terrain materials, grass and water look richer.

## Files

- `scripts/world_build.py`: spec to build script, lighting script, report, map and view.
- `scripts/terrain.py`: heightmaps, erosion, rivers, biomes, place sites, roads, vegetation.
- `scripts/world_preview.py`: map and 3D view.
- `scripts/check_luau.py`: Luau type check with Roblox definitions.
- `presets/*.json`: the seven worlds above.
- `references/world-spec.md`: every spec key.
- `references/world-design.md`: layout, pacing and Roblox terrain rules.

## In an AstraBlox project

These scripts can't run inside an AstraBlox project (Studio Web), because `apply_changes` builds instances and scripts but runs no Python. Use the design rules in `references/world-design.md` to lay out
terrain and places directly, keep places on level ground and connected, and point the person to Roblox Studio (or run the
scripts locally) for the full generator and checks.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
