---
name: astrablox-procedural-dungeons-waves
description: Deterministic procedural dungeon stitching (BSP/room doorway sockets, locked loot rooms, enemy spawners) and scalable Tower Defense systems (surface placement, path waypoints, First/Last/Strongest targeting, upgrade trees).
---

# Procedural Dungeon Generation & Tower Defense Waves

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-procedural-dungeons-waves`.

## When to Use
Use this skill whenever the user asks about: **dungeon, procedural, roguelike, tower defense, td, wave, spawner, placement, upgrade branch**.

## Production Engineering Rules
- Generate procedural dungeons via seeded `Random.new(seed)` room-socket stitching (`ConnectorA -> ConnectorB` CFrame alignment) with overlap bounding-box rejection so rooms NEVER intersect and every room is guaranteed reachable.
- For Tower Defense, move enemies along lightweight mathematical waypoint interpolation on the server (emitting compact snapshots to clients who render animated models/VFX smoothly) to handle 200+ enemies at 60 FPS with zero Humanoid lag!
- Support full TD targeting priority modes (`First`, `Last`, `Strongest`, `Closest`), pending-damage reservation to prevent overkill waste, range preview rings, and dual upgrade branches.
- Drive wave pacing with declarative wave tables (enemy composition, spawn interval, boss waves, skip-wave bonus votes) and clean win/defeat reward payouts.

## Standard Execution Workflow
1. Build deterministic `DungeonGenerator` or `WaveDirector` + `TowerService` on the server.
2. Implement client-side smooth enemy interpolation, projectile VFX, and tower placement/upgrade inspector UI.
3. Verify zero overlapping rooms, zero stuck enemies, and clean match reset.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
