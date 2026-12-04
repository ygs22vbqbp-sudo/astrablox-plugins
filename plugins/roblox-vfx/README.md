# roblox-vfx

Roblox VFX and lighting: particles, beams, magic, explosions, weather and lighting looks, with ready presets.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-vfx@astrablox
```

## Skills

- **astrablox-vfx-studio**: Make production Roblox visual effects as real Studio-ready files, not descriptions. Explosions, fireballs, lightning, sword slashes, portals, auras, heals, ice, water, poison, beams, teleports and weather become a .rbxmx model (ParticleEmitters, Beams, lights, camera shake, a play module), a build script for the Roblox Studio MCP, generated PNG textures and a preview image. Use for any Roblox VFX, spell, impact, aura, particle or weather request, including "make it purple" or "make it bigger" variants.
- **astrablox-vfx-particles-lighting**: Next-gen Roblox VFX & studio lighting: 16-frame flipbook ParticleEmitters, mesh slashes, expanding shockwaves, Trails, Beams, Highlights, Future Lighting, Sky, Atmosphere, Bloom, and weather.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-vfx:astrablox-vfx-studio`. Skills that come with scripts need Python 3 on your computer.
