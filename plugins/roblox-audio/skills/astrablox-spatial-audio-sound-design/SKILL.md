---
name: astrablox-spatial-audio-sound-design
description: AAA Roblox audio & juice: SoundGroup master mixing, pooled 3-layer impact SFX with pitch randomization, adaptive combat/explore music crossfades, 3D reverb zones, and trauma camera shake.
---

# Spatial Audio, Adaptive Music & Game Feel Juice

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-spatial-audio-sound-design`.

## When to Use
Use this skill whenever the user asks about: **audio, sound, sfx, music, reverb, juice, camera shake, game feel, footstep, hit sound**.

## Production Engineering Rules
- Route all sounds through organized `SoundService` `SoundGroup`s (`Master`, `Music`, `SFX`, `Ambience`, `UI`) so players can control Music/SFX volumes cleanly in Settings.
- Never play flat identical SFX repeatedly: randomize `PlaybackSpeed` (`0.92-1.08`), layer transient + body + tail on heavy impacts, and pool temporary 3D spatial sounds cleanly.
- Implement adaptive music crossfading via `TweenService` between Explore, Combat, Boss, and Victory stems on shared beat/volume ramps.
- Apply subtle 3D spatial rolloff (`RollOffMode.InverseTapered`, realistic `RollOffMinDistance`/`MaxDistance`) and zone-based `SoundService.AmbientReverb` shifts (Cave, Hall, Outdoors).
- Combine impact audio with trauma-squared camera shake and brief hit-flash so every hit feels heavy and responsive.

## Standard Execution Workflow
1. Set up `SoundGroup` hierarchy and `AudioRegistry` module mapping semantic keys to verified audio IDs.
2. Build client `AudioController` supporting pooled 3D one-shots, pitch jitter, and smooth music state crossfades.
3. Wire user volume sliders persisted in settings.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
