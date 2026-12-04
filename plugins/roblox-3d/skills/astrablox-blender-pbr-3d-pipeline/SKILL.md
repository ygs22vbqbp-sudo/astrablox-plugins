---
name: astrablox-blender-pbr-3d-pipeline
description: Create game-ready sculpted Blender PBR models, weapons, buildings, vehicles, props, and creatures with clean topology, UV maps, SurfaceAppearance textures, exact Roblox stud scale, exact model-match verification, and zero placeholder blocks.
---

# Blender PBR 3D Modeling & SurfaceAppearance Pipeline

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-blender-pbr-3d-pipeline`.

## When to Use
Use this skill whenever the user asks about: **blender, 3d model, mesh, pbr, surfaceappearance, weapon, sword, prop, sculpt, fbx, glb, texture, vehicle, building, mansion, skyscraper**.

## Exact Model-Match & Anti-Placeholder Gate (MANDATORY)
- **Insert ONLY the exact model requested**: Before inserting any Toolbox, Vault, or generated asset into Workspace, verify that its name, visual silhouette, art style (realistic vs. stylized), and bounding-box dimensions in studs actually match the user's request.
- **Reject mismatched or blocky assets immediately**: NEVER substitute a loosely related Toolbox model or fall back to raw un-beveled `Instance.new("Part")` boxes/cylinders when realistic or Blender models are requested. Generate the exact bespoke Blender mesh instead.
- **Exact Real-World Roblox Stud Proportions (`1 stud = 0.28m`)**:
  - Human / NPC: `5.5` studs tall
  - Doorway: `6 × 9` studs | Single building floor: `12–14` studs tall
  - Standard car / vehicle: `7–8` studs wide × `5–6` studs tall × `14–17` studs long
  - Road lane: `12–14` studs wide | Sidewalk: `8–10` studs wide (`0.5` stud curb)
  - Palm / street tree: `18–28` studs tall | Streetlight: `18–22` studs tall
  - Luxury mansion: `70–110` studs wide × `32–45` studs tall
  - Skyscraper: `55–90` studs footprint × `140–280` studs tall

## Production Engineering Rules
- Build true multi-part, beveled, sculpted geometry in Blender with crisp silhouettes, bevel modifiers (`1–2` segments + Weighted Normal / Harden Normals), clean normals, and smart UV unwrapping — never crude unsmoothed primitives.
- Bake or author full PBR channels (`ColorMap`, `NormalMap`, `RoughnessMap`, `MetalnessMap`) mapped cleanly to Roblox `SurfaceAppearance` (`AlphaMode.Overlay` or `Opaque`).
- Place object pivot strictly at bottom-center (`Y = 0`) for ground props/buildings/vehicles or at palm grip origin for handheld weapons, with applied transforms (`Ctrl+A` Location/Rotation/Scale).
- Respect Roblox MeshPart triangle budgets for fast export & 60 FPS performance: props `1k–4k` tris, weapons `2k–6k` tris, vehicles/hero landmarks `8k–18k` tris (strictly `<= 20,000` tris per MeshPart).
- **Speed Optimization**: Share PBR trim sheets / reusable material node groups across modular kits, instance repeated assets (trees, lamps, parked cars, window bays) via `Clone()` + CFrame placement instead of regenerating identical meshes, and batch independent Blender builds across parallel sub-agents.

## Standard Execution Workflow
1. Confirm exact requested subject, realistic stud dimensions, silhouette landmarks, and PBR material breakdown.
2. Generate Blender Python (`bpy`) script building separated named sub-meshes with bevels, weighted normals, UV projection, and PBR shaders.
3. Export clean GLB/FBX + thumbnail preview, verify non-zero bounding box and visual match against the prompt, then import into Roblox Studio with grounded pivot (`Y = surface_y`) and appropriate `CollisionFidelity`.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Verified exact model match, realistic Roblox stud scale, grounded pivots (zero floating/buried meshes), clean Explorer organization, and 60 FPS readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
