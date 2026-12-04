# roblox-3d

Custom 3D models for Roblox made in Blender: clean meshes, PBR textures and the right stud scale.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-3d@astrablox
```

## Skills

- **astrablox-blender-pbr-3d-pipeline**: Create game-ready sculpted Blender PBR models, weapons, buildings, vehicles, props, and creatures with clean topology, UV maps, SurfaceAppearance textures, exact Roblox stud scale, exact model-match verification, and zero placeholder blocks.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-3d:astrablox-blender-pbr-3d-pipeline`. Skills that come with scripts need Python 3 on your computer.
