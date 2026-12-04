---
name: astrablox-melee-combat-battlegrounds
description: High-craft Roblox melee & battlegrounds combat: M1 4-5 hit combos, directional air/ground dashes, parry & perfect-block windows, hyperarmor/poise, ragdoll recovery, hit-stop, knockback, and ultimate cutscenes.
---

# AAA Melee Combat, Combos & Anime Battlegrounds Engine

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-melee-combat-battlegrounds`.

## When to Use
Use this skill whenever the user asks about: **combat, melee, sword, combo, battlegrounds, anime, parry, block, dash, knockback, hitbox, fighting**.

## Production Engineering Rules
- Drive melee hit detection with spatial overlap queries (`Workspace:GetPartBoundsInBox` / `Spherecast` / attachment sweep rays) — NEVER rely on buggy `BasePart.Touched` for sword swings.
- Separate combat state cleanly via server-replicated Attributes/Tags (`Attacking`, `Blocking`, `ParryWindow`, `Stunned`, `Hyperarmor`, `Ragdolled`, `IFrames`) so abilities interrupt and combo deterministically.
- Implement crisp hit-feel on the client upon server `HitConfirmed`: 40-75ms hit-stop animation speed freeze, directional trauma camera shake, 3-layer impact SFX with pitch jitter, hit-flash `Highlight`, and spark/slash VFX.
- Support 4-way directional dashes with brief invulnerability frames, stamina/cooldown budgeting, and server velocity/distance sanity validation.
- Sync hit windows with Animation Markers (`Hit`, `HitFinisher`) so visual weapon arcs match damage timing identically.

## Standard Execution Workflow
1. Build shared `CombatConfig` defining M1 combo timing, damage, stun, knockback, parry window, and hitbox dimensions.
2. Build `CombatServer` validating combo state, cooldowns, spatial hitboxes, blocking/parry reflection, and ragdoll/damage.
3. Build `CombatClient` handling buffered input, `Animator` tracks, VFX/SFX/hit-stop juice, and directional dash movement.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
