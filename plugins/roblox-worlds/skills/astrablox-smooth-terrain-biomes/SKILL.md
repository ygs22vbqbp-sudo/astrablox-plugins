---
name: astrablox-smooth-terrain-biomes
description: Master Roblox Smooth Terrain sculpting (mountains, coastlines, rivers, caves, waterfalls), biome color palettes, MaterialVariant PBR textures, wind-swaying foliage, and natural scatter budgets.
---

# Smooth Terrain Sculpting & Multi-Biome Environment Art

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-smooth-terrain-biomes`.

## When to Use
Use this skill whenever the user asks about: **terrain, mountain, river, ocean, beach, forest, desert, snow, volcano, cave, biome, foliage, trees**.

## Production Engineering Rules
- Sculpt Smooth Terrain in layered passes: broad elevation hills (`FillBall`/`FillRegion`), carved riverbeds & coastlines (`Water` material at consistent sea level), cliff faces (`Rock`/`Basalt`/`Slate`), and top-layer biome paint (`Grass`, `Sand`, `Snow`, `Mud`, `CrackedLava`).
- Shift color temperature deliberately across biomes: warm golden highlights for plains/deserts, cool slate-blue shadows for alpine/tundra, saturated emerald canopies with dappled warm sunbeams for forests.
- Scatter foliage in natural organic clusters (3-5 props per cluster around rocks/roots) with random Y yaw (`0-360 deg`) and slight scale variance (`0.85x-1.20x`) instead of uniform grids.
- Enable `Workspace.Terrain.Decoration = true` for crisp animated grass blades, and configure `Workspace.GlobalWind` so trees and clouds feel alive.
- Keep draw calls low with shared MaterialVariants and `StreamingEnabled` atomic model groups for large worlds.

## Standard Execution Workflow
1. Define sea level, peak heights, and biome transition coordinates.
2. Generate Smooth Terrain shapes and paint natural slope-based rock/grass transitions.
3. Scatter grounded rock, tree, cliff, and water-edge asset clusters with randomized rotation/scale.
4. Tune Atmosphere Haze/Density and WaterWaveSize/WaterReflectance to unify horizon depth.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
