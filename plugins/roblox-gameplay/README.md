# roblox-gameplay

Roblox gameplay: melee combat, guns, NPCs and bosses, and vehicles.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-gameplay@astrablox
```

## Skills

- **astrablox-melee-combat-battlegrounds**: High-craft Roblox melee & battlegrounds combat: M1 4-5 hit combos, directional air/ground dashes, parry & perfect-block windows, hyperarmor/poise, ragdoll recovery, hit-stop, knockback, and ultimate cutscenes.
- **astrablox-fps-tps-shooter-ballistics**: Complete Roblox FPS/TPS gunplay: camera-bound viewmodel arms with spring sway/recoil, server-validated raycast/projectile ballistics, spread bloom, headshot multipliers, multi-stage reloads, and kill feed.
- **astrablox-npc-pathfinding-boss-ai**: Scalable Roblox enemies, companions, and multi-phase bosses: PathfindingService with blocked-path recovery, LOS perception, finite state machines, AoE ground telegraphs, and performance pooling.
- **astrablox-vehicles-physics-constraints**: High-speed raycast/constraint cars with drift curves, aircraft/boats with wave buoyancy, and fluid custom character movement (air dash, wall-run, ledge mantle, slide cancel, double jump).

Skills load by themselves when the work matches, or call one by name, for example `/roblox-gameplay:astrablox-melee-combat-battlegrounds`. Skills that come with scripts need Python 3 on your computer.
