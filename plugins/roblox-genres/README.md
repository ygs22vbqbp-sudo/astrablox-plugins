# roblox-genres

Roblox game loops by genre: obby, tycoon and simulator, horror and survival, RPG, roleplay, dungeons and tower defense.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-genres@astrablox
```

## Skills

- **astrablox-obby-round-matchmaking**: Scalable Roblox Obby, Minigame, and Matchmaking loops: anti-skip stage checkpoints, instant respawn, intermission/map voting/team rounds, spectator cameras, and resilient TeleportAsync matchmaking.
- **astrablox-tycoon-simulator-economy**: Complete Roblox Tycoon & Pet/Egg Simulator architecture: automatic plot claiming, droppers/conveyors, weighted RNG egg hatching, client spring pet followers, equip-best, fusion, offline earnings, and rebirth scaling.
- **astrablox-horror-survival-crafting**: Atmospheric Roblox horror & survival-craft systems: harvestable trees/ore nodes, tool tiers/durability, crafting recipes, grid-snapped building placement with ghost previews, hunger/thirst, and stalker chase AI.
- **astrablox-rpg-quests-dialogue-cutscenes**: Deep Roblox Action RPG systems: classes & STR/DEX/INT stats, rarity loot scaling, stateful quest chains with 3D waypoints, over-the-shoulder NPC dialogue with typewriter voice blips, and synced cutscenes.
- **astrablox-social-roleplay-housing**: Complete Roblox Roleplay & Social experiences: shift jobs with paychecks, claimable/customizable player houses, vehicle spawners, interactive roleplay tools, safe trading escrow, and modern TextChatService commands/tags.
- **astrablox-procedural-dungeons-waves**: Deterministic procedural dungeon stitching (BSP/room doorway sockets, locked loot rooms, enemy spawners) and scalable Tower Defense systems (surface placement, path waypoints, First/Last/Strongest targeting, upgrade trees).

Skills load by themselves when the work matches, or call one by name, for example `/roblox-genres:astrablox-obby-round-matchmaking`. Skills that come with scripts need Python 3 on your computer.
