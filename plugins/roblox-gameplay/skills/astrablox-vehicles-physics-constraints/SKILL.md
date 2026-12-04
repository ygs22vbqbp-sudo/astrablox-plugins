---
name: astrablox-vehicles-physics-constraints
description: High-speed raycast/constraint cars with drift curves, aircraft/boats with wave buoyancy, and fluid custom character movement (air dash, wall-run, ledge mantle, slide cancel, double jump).
---

# Vehicles, Naval Buoyancy & Custom Character Physics

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-vehicles-physics-constraints`.

## When to Use
Use this skill whenever the user asks about: **vehicle, car, driving, racing, drift, boat, ship, plane, physics, wall run, mantle, slide, double jump**.

## Production Engineering Rules
- Use modern Mover Constraints (`LinearVelocity`, `AngularVelocity`, `AlignPosition`, `AlignOrientation`, `VectorForce`, `SpringConstraint`, `HingeConstraint`) — never legacy `BodyMover` classes.
- For arcade/sim cars, build a raycast suspension chassis (4 corner downward raycasts applying Hooke's law spring+damper forces + lateral tire grip/drift slip curve) for ultra-smooth 60 FPS driving with zero wheel-snagging.
- Transfer vehicle `SetNetworkOwner(driverPlayer)` cleanly when seated and reset to `nil` on exit, with server speed/teleport bounds checking.
- For custom parkour movement (double jump, wall-run, ledge mantle, slide), run responsive physics on the client with crisp camera FOV/tilt feedback while the server validates cooldowns and stamina.
- For naval ships, sample a deterministic shared wave height function `getWaveY(x, z, workspace:GetServerTimeNow())` across multiple hull buoyancy points so client water and server ship motion stay synced.

## Standard Execution Workflow
1. Configure vehicle/movement tuning constants (top speed, acceleration, grip, suspension stiffness, drift factor).
2. Rig chassis parts with consistent Massless decorative trim and low center of gravity.
3. Wire VehicleSeat/Input controls, engine audio pitch modulation, drift skid/dust VFX, and speedometer HUD.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
