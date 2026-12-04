---
name: astrablox-horror-survival-crafting
description: Atmospheric Roblox horror & survival-craft systems: harvestable trees/ore nodes, tool tiers/durability, crafting recipes, grid-snapped building placement with ghost previews, hunger/thirst, and stalker chase AI.
---

# Horror, Survival & Grid Base-Building Systems

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-horror-survival-crafting`.

## When to Use
Use this skill whenever the user asks about: **horror, survival, crafting, building, base, grid placement, harvest, tree chop, mining, hunger, flashlight, chase**.

## Production Engineering Rules
- For grid-snapped base building, render a translucent green/red client ghost preview aligned to grid studs + surface normal, and re-validate placement bounds, overlap (`GetPartsInPart`), distance, and material cost strictly on the server.
- Design harvestable resource nodes (trees, rocks, ore veins) with health attributes, directional hit wobble tweens, tier checks (axe/pickaxe power), item drop bursts, and automatic respawn timers.
- In horror games, build tension through darkness contrast (`Brightness <= 0.6`, volumetric flashlight `SpotLight`), directional spatial audio cues, stamina-limited sprinting, interactive doors/lockers, and stalker AI with sight + sound detection.
- Keep survival meters (Hunger, Thirst, Warmth, Stamina) server-ticked at calm 1-second intervals with clear diegetic low-state warnings.

## Standard Execution Workflow
1. Define `RecipeConfig`, `ResourceNodeConfig`, and `BuildPieceConfig` in `ReplicatedStorage`.
2. Implement server-authoritative harvesting, crafting, placement, and survival tick services.
3. Build client ghost-placement controller, radial/grid crafting UI, and horror atmosphere controller.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
