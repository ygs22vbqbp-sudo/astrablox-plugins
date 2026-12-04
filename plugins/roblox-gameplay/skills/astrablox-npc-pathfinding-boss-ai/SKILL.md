---
name: astrablox-npc-pathfinding-boss-ai
description: Scalable Roblox enemies, companions, and multi-phase bosses: PathfindingService with blocked-path recovery, LOS perception, finite state machines, AoE ground telegraphs, and performance pooling.
---

# Intelligent NPC AI, Pathfinding & Multi-Phase Boss Raids

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-npc-pathfinding-boss-ai`.

## When to Use
Use this skill whenever the user asks about: **npc, enemy, boss, raid, pathfinding, ai, mob, zombie, companion, guard, monster**.

## Production Engineering Rules
- Set network ownership of server-controlled NPC root parts explicitly (`rootPart:SetNetworkOwner(nil)`) so exploiters cannot hijack NPC movement or freeze enemies.
- Use `PathfindingService:CreatePath({ AgentRadius, AgentHeight, AgentCanJump, Costs })` with asynchronous `ComputeAsync`, `path.Blocked` recovery, and direct-chase fallback when unobstructed within short range.
- Structure enemy behavior as a clean Finite State Machine (`Idle` -> `Patrol` -> `Alert` -> `Chase` -> `Telegraph` -> `Attack` -> `Stagger` -> `Dead`) with clear visual & audio attack telegraphs (glowing ground AoE decals/rings before damage lands).
- For multi-phase bosses, trigger phase transitions at HP thresholds (70%, 35%) with brief invulnerability, new attack patterns, arena hazards, and boss health bar HUD synchronization.
- Scale to 30+ enemies smoothly by staggering path recomputes (`0.3-0.6s` jittered intervals) and disabling unnecessary Humanoid states (`Climbing`, `Swimming`, `FallingDown`).

## Standard Execution Workflow
1. Create `EnemyConfig` stats, perception range, attack telegraph durations, and loot drops.
2. Implement server-side `NPCManager` + modular FSM controller + boss phase scheduler.
3. Connect client-side telegraph VFX, hit flashes, and boss health bar UI.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
