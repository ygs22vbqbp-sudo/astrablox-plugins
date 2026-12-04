# roblox-worlds

Roblox maps and worlds: terrain, biomes, whole worlds with paths, zones and landmarks.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-worlds@astrablox
```

## Skills

- **astrablox-world-builder**: Generate whole Roblox open-world maps as real Terrain, not descriptions: fantasy kingdom maps, tropical island and archipelago maps, snowy mountain maps, desert maps, volcano island maps and green plains, with mountains, valleys, rivers, lakes, sea and biomes, plus castles, villages, camps, ruins, towers, dungeon entrances and harbors on level ground, joined by roads and bridges, with trees, rocks, waypoints and a spawn. Writes one Studio build script (Terrain:WriteVoxels), an optional lighting script, a map image, a 3D view and quality checks. Use for any map, world, terrain, island, biome or level layout request.
- **astrablox-ultimate-map-generation**: End-to-end Roblox map, city, open-world, island, dungeon, and biome generator with phased big-prompt decomposition, spatial coordinate registry, exact model-match verification, Blender PBR/Meshy/Tripo engine locking, terrain grounding, and StreamingEnabled optimization.
- **astrablox-smooth-terrain-biomes**: Master Roblox Smooth Terrain sculpting (mountains, coastlines, rivers, caves, waterfalls), biome color palettes, MaterialVariant PBR textures, wind-swaying foliage, and natural scatter budgets.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-worlds:astrablox-world-builder`. Skills that come with scripts need Python 3 on your computer.
