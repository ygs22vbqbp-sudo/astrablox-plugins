---
name: astrablox-obby-round-matchmaking
description: Scalable Roblox Obby, Minigame, and Matchmaking loops: anti-skip stage checkpoints, instant respawn, intermission/map voting/team rounds, spectator cameras, and resilient TeleportAsync matchmaking.
---

# Obby Checkpoints, Round Loops & Multi-Place Matchmaking

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-obby-round-matchmaking`.

## When to Use
Use this skill whenever the user asks about: **obby, platformer, checkpoint, round, intermission, voting, minigame, matchmaking, teleport, lobby, spectate**.

## Production Engineering Rules
- Prevent obby stage-skipping exploits on the server by verifying touched checkpoint `stage == currentStage + 1` (or distance proximity) before advancing leaderstats and saving progress.
- Run round state machines (`WaitingForPlayers` -> `Intermission` -> `MapVoting` -> `LoadingMap` -> `InRound` -> `RoundEnd`) on a single authoritative server loop broadcasting clean countdown & phase attributes to all clients.
- Support clean lobby-to-match teleports using `TeleportService:TeleportAsync(placeId, players, teleportOptions)` wrapped in retry backoff (`TeleportInitFailed`) and `ReserveServer()` for private match instances.
- Provide instant spectator cycling (`Prev`/`Next` alive player camera) for eliminated players and zero-wait checkpoint respawn in obbies.
- Clean up dynamically loaded round maps and hazard loops completely between rounds to guarantee zero memory growth across 100+ rounds.

## Standard Execution Workflow
1. Build `RoundManager` or `CheckpointService` with authoritative state attributes and map lifecycle cleanup.
2. Implement voting/queue lobby pads, team balancing, and TeleportAsync retry wrapper.
3. Build top-bar round timer/status HUD, map voting cards, and spectator controls.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
