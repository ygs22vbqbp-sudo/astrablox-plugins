---
name: astrablox-vfx-studio
description: Make production Roblox visual effects as real Studio-ready files, not descriptions. Explosions, fireballs, lightning, sword slashes, portals, auras, heals, ice, water, poison, beams, teleports and weather become a .rbxmx model (ParticleEmitters, Beams, lights, camera shake, a play module), a build script for the Roblox Studio MCP, generated PNG textures and a preview image. Use for any Roblox VFX, spell, impact, aura, particle or weather request, including "make it purple" or "make it bigger" variants.
---

# AstraBlox VFX Studio

Every effect is one JSON spec. `vfx_build.py` turns it into real Roblox instances, `vfx_preview.py` shows how it
moves, `vfx_textures.py` makes the textures, and `check_luau.py` type-checks every script against Roblox's API.
18 tested presets cover the common requests; new effects are new specs, never hand-placed parts.

## Rules

- **Real files only.** Hand over the `.rbxmx`, the build script and the preview. Never present a description or a
  preview as if it were the effect.
- **Never overwrite.** Write new files into a new output folder. The build script adds effects to
  `ReplicatedStorage.VFX` and renames itself `_2`, `_3` if the name is taken. Before running anything in the user's
  open Studio place, say what it will add and get a yes.
- **Say what is a placeholder.** Until textures are uploaded, effects use Roblox's built-in particle textures and
  flipbooks are off. The build report lists every placeholder; repeat that list to the user.
- **Check before handing over.** Run the preview and look at it, run `check_luau.py` (0 errors), and read the report's
  warnings (particle budget, high rates).

## Workflow

1. **Read the request**: what it is (hit, cast, aura, weather), where it plays (on a character, at a point, between
   two points), how long, its style (anime, realistic, cartoon, dark, holy) and its colour.
2. **Start from the closest preset** (table below), or write a spec (`references/spec-format.md`). Effects are built
   in layers: anticipation, impact, follow-through and dissipation (`references/vfx-craft.md`).
3. **Variants without editing**: `--recolor "#hex"` moves every tinted colour to a new hue (white-hot cores and grey
   smoke stay); `--scale 2` scales sizes, speeds, offsets and light ranges together; `--name` names the variant.
4. **Preview and look**:
   `python scripts/vfx_preview.py presets/Explosion.json --out out/` writes `Explosion.preview.png` (6 frames) and
   `Explosion.gif`; add `--mp4` for a video. Grid squares are 4 studs and the grey figure is a 5-stud R15 character.
   For several effects: `--gallery all.png`. Fix timing, size or colour in the spec and preview again.
5. **Build**: `python scripts/vfx_build.py presets/Explosion.json --out out/ [--textures textures.json]` writes
   `Explosion.rbxmx`, `Explosion.build.luau`, `Explosion.demo.luau` and `Explosion.report.json`.
6. **Check**: `python scripts/check_luau.py out/*.rbxmx out/*.luau` must report 0 errors.
7. **Textures** (for the full look): `python scripts/vfx_textures.py textures/ --sheet` makes 18 textures (glow,
   spark, star, impact, ring, slash, rune circle, swirl, lightning, trail, energy, droplet, snowflake, smoke, plus
   fire, smoke and explosion flipbooks). The user uploads them (Studio: Asset Manager > Bulk Import, or Open Cloud
   with their own key), then puts the ids in `textures.json` (`{"glow": "rbxassetid://123"}`), and you build again.
8. **Into Studio**, one of:
   - Insert from File: right-click ReplicatedStorage > Insert from File > the `.rbxmx`.
   - Roblox Studio MCP: with permission, run `<Name>.build.luau` through `execute_luau`.
   - Command bar: paste the build script.
9. **Play test**: put `<Name>.demo.luau` in a Script in ServerScriptService and press Play (it plays every 3 s in
   front of the spawn). With the Studio MCP: start play, capture the screen, read the console, stop. Report what you
   saw, not what you expected.

## Playing effects in a game

```lua
local VFXPlayer = require(ReplicatedStorage.VFX.Explosion.VFXPlayer)
VFXPlayer.play(ReplicatedStorage.VFX.Explosion, CFrame.new(0, 5, 0))       -- at a point (rotated by the CFrame)
local aura = VFXPlayer.play(ReplicatedStorage.VFX.BuffAura, character.HumanoidRootPart)  -- follows a part
aura:Stop()                                                                  -- looping effects run until stopped
```

Play effects on clients: the server fires a RemoteEvent with the effect name and CFrame, and each client calls
`VFXPlayer.play`. That keeps the server light and every player sees smooth particles. Camera shake only runs on
clients. Weather (Rain, Snow, Fog) should follow the camera: play it on an invisible anchored part that a client
script moves to the camera each frame.

## Presets

| Effect | Length | What it is |
|---|---|---|
| Fireball | 1.4 s | Bright core, licking flames, sparks, smoke, heat flash, small shake |
| Explosion | 2.0 s | White flash, rolling fireball, embers, smoke column, shockwave, hard shake |
| LightningStrike | 1.2 s | Bolt from the sky with three flickers, ground impact, sparks, smoke, thunder shake |
| SwordSlash | 0.6 s | Bright arc, afterglow, sparks thrown forward, short flash |
| GroundSlam | 1.4 s | Impact flash, rocks thrown up, outward dust wave, shockwave, big shake |
| IceBurst | 1.4 s | Snowflakes and ice shards, frosty mist, cold flash |
| WaterSplash | 1.2 s | Droplets thrown up and falling, spray, two ripples |
| Heal | 1.8 s | Green ground ring, rising sparkles and stars, warm glow |
| Teleport | 1.5 s | Rising energy column, ring at the feet, pop flash |
| UltimateBeam | 2.6 s | 0.4 s charge, 80-stud beam with a white core, impact blast, long shake |
| Portal | loops | Spinning vortex, bright rim, motes pulled in, steady glow |
| MagicCircle | loops | Two counter-rotating rune rings on the ground, rising sparks |
| BuffAura | loops | Turning ground rune, energy wisps rising around the character |
| PoisonCloud | loops | Rolling green smoke, bubbles, sickly glow |
| SoulWisps | loops | Ghostly wisps drifting in a haunted spot |
| Rain | loops | 50-stud area of rain; play it on a part that follows the camera |
| Snow | loops | 50-stud area of snowfall |
| Fog | loops | Low rolling ground fog; pair it with Atmosphere.Density |

Styles come from the spec, not from a switch: anime effects use hard-edged shapes (slash, impact, ring), bright
cores and white-to-colour ramps; realistic effects lean on smoke and fire flipbooks with `light_influence` 1;
cartoon effects use fewer, bigger particles and saturated colours. `references/vfx-craft.md` has recipes for each.

## What each tool does and does not do

| Works here | Needs a connected app or the user | Not possible on Roblox |
|---|---|---|
| Build .rbxmx and build scripts, type-check Luau, generate textures, preview | Uploading textures (user, Asset Manager or their Open Cloud key); running in Studio (Studio MCP, with permission); custom meshes for mesh layers (make them with the roblox-3d-model-maker skill, then upload) | Custom shaders, true fluid or cloth simulation, more than one material per mesh |

The preview is an approximate simulation drawn with the real textures. Roblox's bloom, lighting and some emitter
details differ, so the final word is a Studio play test.

## Files

- `scripts/vfx_build.py`: spec to `.rbxmx` + build, demo and report files. `--recolor`, `--scale`, `--name`, `--textures`.
- `scripts/vfx_preview.py`: spec to preview strip, GIF, MP4 or gallery.
- `scripts/vfx_textures.py`: generates the textures (numpy only).
- `scripts/check_luau.py`: Luau type check with Roblox definitions (downloads luau-lsp the first time).
- `scripts/VFXPlayer.luau`: the play module packed into every effect.
- `scripts/rbxmx.py`, `scripts/roblox_enums.json`: Roblox XML writer and enum values.
- `presets/*.json`: the 18 effects above.
- `references/spec-format.md`: every spec key.
- `references/vfx-craft.md`: timing, layering, colour and performance rules, style recipes, Roblox emitter details.

## In an AstraBlox project

These scripts can't run inside an AstraBlox project (Studio Web), because `apply_changes` builds instances and scripts but runs no Python. Build the effect directly: create the same layers as ParticleEmitters, Beams, PointLights and Attachments with the values from the matching preset and the rules in `references/vfx-craft.md`, put area emitters in invisible anchored parts, and say which textures are Roblox built-ins until the user uploads the generated ones. For the full pipeline (textures, preview, .rbxmx, type check), run the scripts locally and install the result in Roblox Studio.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
