---
name: astrablox-rpg-quests-dialogue-cutscenes
description: Deep Roblox Action RPG systems: classes & STR/DEX/INT stats, rarity loot scaling, stateful quest chains with 3D waypoints, over-the-shoulder NPC dialogue with typewriter voice blips, and synced cutscenes.
---

# Action RPG Progression, Quests & Cinematic Cutscenes

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-rpg-quests-dialogue-cutscenes`.

## When to Use
Use this skill whenever the user asks about: **rpg, quest, dialogue, cutscene, story, level, xp, skill tree, inventory, loot, class, npc talk**.

## Production Engineering Rules
- Drive quests with declarative server-tracked objective state machines (`Talk`, `Kill`, `Collect`, `ReachZone`) persisted in player DataStore so progress never resets on rejoin.
- Frame NPC conversations with smooth over-the-shoulder `Camera.CameraType = Scriptable` CFrame tweens, typewriter text reveal with pitched voice blips, branching choice buttons, and clean camera restoration on exit.
- Sync multiplayer cutscenes using `workspace:GetServerTimeNow()` start timestamps with smooth letterbox bars, FOV sweeps, late-joiner skip safety, and an optional Skip Vote button.
- Guide players effortlessly with 3D world-space `BillboardGui` objective markers + optional ground path beam.
- Scale item rarity (`Common` -> `Mythic`) cleanly through centralized stat tables validated on equip/unequip.

## Standard Execution Workflow
1. Author `QuestConfig` and `DialogueTree` data modules in `ReplicatedStorage`.
2. Implement server `QuestService` and `RPGStatsService` hooked into combat/loot events.
3. Build client `DialogueController`, `CutsceneCamera`, and quest tracker HUD.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
