---
name: astrablox-fps-tps-shooter-ballistics
description: Complete Roblox FPS/TPS gunplay: camera-bound viewmodel arms with spring sway/recoil, server-validated raycast/projectile ballistics, spread bloom, headshot multipliers, multi-stage reloads, and kill feed.
---

# FPS / TPS Arena Shooter & Ballistics Framework

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-fps-tps-shooter-ballistics`.

## When to Use
Use this skill whenever the user asks about: **fps, tps, gun, shooter, weapon, viewmodel, recoil, raycast, bullet, reload, ammo, sniper**.

## Production Engineering Rules
- Render first-person viewmodels locally in `CurrentCamera` updated on `RunService.RenderStepped` with critically-damped spring physics for mouse-look lag, walking bob, ADS interpolation, and recoil kickback.
- Fire tracers, muzzle flash, brass ejection, and gun audio instantaneously on the client for zero-latency feel, while the server validates fire rate, ammo count, reload state, muzzle origin proximity, and raycast hit confirmation.
- Apply headshot/limb multipliers cleanly on the server by checking `hitPart.Name == 'Head'`, distance falloff curves, and wallbang/LOS raycasts.
- Implement explicit magazine + reserve ammo state with cancellable multi-stage reloads and clean weapon-equip switching.
- Broadcast hit markers, damage numbers, and kill feed events cleanly to clients with cross-platform touch/gamepad fire & ADS buttons.

## Standard Execution Workflow
1. Create `WeaponConfig` table with RPM, damage, headshot multiplier, spread/recoil springs, mag size, and reload time.
2. Build server-authoritative `WeaponServer` managing ammo, fire-rate cooldowns, raycast validation, and damage.
3. Build `ViewmodelController` and `WeaponClient` for responsive camera-bound springs, tracers, crosshair bloom, and HUD ammo display.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
