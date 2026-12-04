---
name: astrablox-ultimate-map-generation
description: End-to-end Roblox map, city, open-world, island, dungeon, and biome generator with phased big-prompt decomposition, spatial coordinate registry, exact model-match verification, Blender PBR/Meshy/Tripo engine locking, terrain grounding, and StreamingEnabled optimization.
---

# Ultimate Roblox Map & Open-World Generation

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-ultimate-map-generation`.

## When to Use
Use this skill whenever the user asks about: **map, world, city, town, village, castle, island, lobby, arena, hub, biome, open world, landscape, district, gta, miami, highway**.

## Big-Prompt & Multi-District Decomposition Protocol (CRITICAL)
When a user asks for a large multi-district or multi-system world (e.g., open-world city with skyscrapers, beaches, mansions, highways, NPCs, vehicles, weather, minimap):
1. **Extract & Pin Hard Negative Constraints First**: If the user forbids procedural generation, basic block buildings, low-poly models, repetitive layouts, or placeholder assets, obey that strictly across EVERY phase — NEVER spawn raw `Instance.new("Part")` box skyscrapers or unrelated Toolbox models.
2. **Phase 0 — Backup (when requested)**: Clone the existing map into `ServerStorage.MapBackups.<Timestamp>` before clearing or replacing Workspace geometry.
3. **Phase 1 — Shared Spatial Coordinate Registry**: Before building any district, write a compact coordinate blueprint (exact X/Z bounds per district, sea level `Y = 0`, road deck height, highway spine splines, bridge anchors, spawn coordinates). Pass this exact registry to every sub-agent so districts, roads, bridges, and interiors connect seamlessly without overlap.
4. **Phase 2 — Build & Polish District by District**: Never attempt to generate an entire massive open world in one giant script. Complete one district/zone at a time (e.g., Downtown Skyscrapers → Beachfront & Mansions → Highways/Bridges → Suburbs/Shopping → Airport/Industrial → Swamps/Countryside), verifying grounded placement and visual quality after each district.
5. **Phase 3 — Parallel Asset Fan-Out for Speed**: Generate independent modular kits (hero buildings, palm trees, street furniture, realistic vehicles, interior props) in parallel sub-agents and reuse them via `Clone()` + varied CFrame/color/trim transforms so builds finish fast while staying non-repetitive.
6. **Phase 4 — Systems Integration & Visual QA**: Wire traffic, driving physics, human NPC routines, dynamic weather/day-night, audio ambience, and minimap/GPS to the exact Spatial Coordinate Registry, then inspect street-level screenshots and playtest.

## Exact Model-Match & Placement Rules
- **Verify every inserted model**: Check asset name, style, and stud bounding box BEFORE placing. Reject mismatched Toolbox items or primitive blocks immediately and generate the exact model using the user's locked 3D engine (Blender PBR, Meshy, or Tripo).
- **Ground every model cleanly**: Raycast or compute exact terrain/road surface height so every building, tree, pole, vehicle, and NPC rests cleanly at `Y = surface_y` (zero floating or half-buried assets).
- **Exact Roblox Stud Proportions**: Player = `5.5` studs, doorway = `6×9` studs, road lane = `12–16` studs, sidewalk = `8–10` studs (`0.5` stud curb), single floor = `12–14` studs, car = `7×5×15` studs.
- **Clean Workspace Hierarchy**: Organize into `Workspace.Map.TerrainProps`, `Workspace.Map.Districts.<DistrictName>`, `Workspace.Map.Roads`, `Workspace.Map.Landmarks`, `Workspace.Map.Vehicles`, `Workspace.Map.NPCs`, `Workspace.Map.Lighting`, `Workspace.Map.Spawns`.
- **Streaming & 60 FPS Optimization**: Enable `Workspace.StreamingEnabled = true` (`StreamingMinRadius = 128`, `StreamingTargetRadius = 512`), set `ModelStreamingMode = Enum.ModelStreamingMode.Atomic` on hero landmarks, use `CollisionFidelity.PreciseConvexDecomposition` only for walkable interiors/arches, `Box`/`Hull` for exterior buildings/props, and disable `CanCollide`/`CastShadow` on small foliage/clutter.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, vehicle, and NPC state.
- Zero blocky placeholder buildings, zero mismatched models, zero floating parts, verified SpawnLocation clearance, and 60 FPS StreamingEnabled readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
