# VFX craft for Roblox

## Timing: four beats

1. **Anticipation** (0 to 0.4 s, optional): energy gathering inward (Sphere, Surface, Inward), a growing glow, a
   charge sound. Skip it for hits; use it for ultimates and spells.
2. **Impact** (first 0.05 to 0.15 s): a white or near-white flash, the biggest and brightest moment. A light keyed
   to 6 to 15 brightness for under 0.1 s. A camera shake for heavy hits.
3. **Follow-through** (0.1 to 0.8 s): the shape of the effect. Fire, shards, sparks, rings, slashes. Fast at first,
   then slowed by drag.
4. **Dissipation** (0.5 to 3 s): smoke, mist, embers, lingering glow fading out. Slower, darker, less saturated.

Most weak effects fail on beat 2 (no flash) or beat 4 (they vanish instead of fading).

## Layering

Three to six layers read as one effect: core glow, main body, small fast details (sparks), large slow volume (smoke),
one flat ground element (ring), plus a light. Give each layer a different size, speed and lifetime so they separate.

## Colour

- Ramps go hot to cold over a particle's life: white or pale yellow, then the effect colour, then a dark, desaturated
  tail. Fire: `#fff1a0 > #ffb02e > #ff4d12 > #5a1004`. Magic: `#ffffff > #c58bff > #5a2cff`.
- Additive layers (`light_emission` 1) glow and add up; keep their colours a little darker than you want, because
  overlap brightens them. Smoke and dust use `light_emission` 0 and `light_influence` 1.
- One effect, one hue family, plus white. `--recolor` keeps that structure.

## Size and readability

- A character is about 5 studs tall. Hits: 4 to 12 studs. Spells: 8 to 20. Ultimates: 20 to 80.
- Readable from 50 studs: one big shape (ring, flash, beam) beats many small particles.
- Effects that repeat often (basic attacks) stay small and short (under 0.6 s).

## Performance (phones)

- Under about 400 particles alive at the peak per effect (the build report estimates it).
- Prefer bursts and fewer, larger particles; cut rate before lifetime.
- Lights: one or two per effect, no shadows.
- Flipbooks need 1024 x 1024 textures for Grid4x4 at good quality; on low-end devices keep flipbook effects rare.

## Style recipes

| Style | How |
|---|---|
| Anime | Hard shapes (`slash`, `impact`, `ring`, `star`), white cores, high brightness, short lifetimes, big camera shake, speed lines (`spark` with VelocityParallel and squash) |
| Realistic | Fire, smoke and explosion flipbooks, `light_influence` 1 smoke, gravity on debris, low saturation, long dissipation |
| Cartoon | Fewer, rounder, bigger particles (`soft_dot`, `glow`), saturated colours, bouncy size curves (overshoot then settle) |
| Dark / void | Deep purples and black smoke (`light_emission` 0), inward motion, slow rotation |
| Holy / heal | Gold and white, rising motion, stars, soft rings, no shake |
| Sci-fi | Cyan and white beams with Wrap textures and `texture_speed`, thin rings, flat hard flashes |

## Roblox emitter details that catch people out

- An emitter inside an **Attachment** emits from a single point; `Shape` only works when the emitter is inside a
  **part** and is scaled to that part. The builder makes an invisible part for any layer with `area`.
- `Box` fires along `EmissionDirection`. `Sphere`, `Cylinder` and `Disc` fire outward from the shape (or inward with
  `ShapeInOut` Inward). To make something rise from the ground, use a thin Box with direction Top; to push dust out
  in a ring, use a Cylinder with Surface style.
- Flat ground rings: `VelocityPerpendicular`, direction Top, `spread` `[0, 0]`, a tiny speed (0.01). Without
  `spread [0,0]` the ring tilts randomly.
- Streaks: `VelocityParallel` with a tall texture (`spark`, `droplet`) and positive `squash`.
- `Drag` halves speed every 1/Drag seconds: drag 4 means a burst slows almost to a stop in half a second.
- `LightEmission` 1 is additive and ignores scene light; `LightInfluence` 0 means the particle is not darkened at
  night. Smoke wants the opposite of both.
- `ZOffset` only changes draw order and position toward the camera, not world position.
- Trails need moving attachments; beams between two fixed attachments are best for bolts and lasers.
- Particles do not collide. Debris that should hit the floor needs short lifetimes or real parts.
