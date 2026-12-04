---
name: astrablox-vfx-particles-lighting
description: Next-gen Roblox VFX & studio lighting: 16-frame flipbook ParticleEmitters, mesh slashes, expanding shockwaves, Trails, Beams, Highlights, Future Lighting, Sky, Atmosphere, Bloom, and weather.
---

# AAA VFX, Flipbook Particles & Future Lighting Atmosphere

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-vfx-particles-lighting`.

## When to Use
Use this skill whenever the user asks about: **vfx, particles, lighting, atmosphere, bloom, trail, slash, explosion, aura, weather, rain, skybox, shader**.

## Production Engineering Rules
- Trigger all cosmetic VFX on the Client (via lightweight server broadcast events) so server CPU/network bandwidth stays clean and visual response is crisp at 60 FPS.
- Layer combat/magic VFX in 3 distinct reads: 1) Sharp high-brightness core flash/ring (`LightEmission = 1`), 2) Directional energy arcs/trails/flipbook smoke, 3) Lingering embers/sparks + brief PointLight pulse.
- Pool and reuse VFX attachments/emitters or call `Emit(count)` with deterministic `Debris`/cleanup timers — never leak active `ParticleEmitter`s or `PointLight`s.
- Configure `Lighting.Technology = Enum.LightingTechnology.Future` (or `ShadowMap` for low-end stylized) with balanced `Atmosphere` (`Density`, `Offset`, `Glare`, `Haze`), `ColorCorrectionEffect`, and subtle `BloomEffect` (`Threshold >= 1.1`, never blown-out white wash).
- Keep neon emissives purposeful as focal accents against darker matte surfaces so silhouettes stay legible.

## Standard Execution Workflow
1. Create modular `VFXClient` module with typed effect triggers (`Slash`, `Impact`, `Aura`, `Shockwave`, `Beam`).
2. Tune `Lighting`, `Sky`, `Atmosphere`, `SunRays`, `Bloom`, and `ColorCorrection` to match biome/genre palette.
3. Verify frame time impact on high-density combat bursts and cap active particle counts cleanly.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
