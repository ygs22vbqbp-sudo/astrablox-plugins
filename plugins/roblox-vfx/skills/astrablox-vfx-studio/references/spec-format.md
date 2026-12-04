# Effect spec format

One JSON file per effect. Times are seconds from the start of the effect; sizes and distances are studs; colours are
`"#rrggbb"`. A curve is either a number or a list of `[time 0..1, value]` keys over each particle's life.

```json
{
  "name": "Fireball",
  "duration": 1.4,
  "loop": false,
  "about": "One line on what it is.",
  "attachments": {"Core": [0, 0, 0], "Sky": [0, 45, 0, 0, 0, 0]},
  "layers": [ ... ]
}
```

| Key | Meaning |
|---|---|
| `name` | Model name in Studio and file names. Letters and digits. |
| `duration` | Length of one play. Looping effects repeat their layers every `duration`. |
| `loop` | `true` = plays until `handle:Stop()` (auras, portals, weather). |
| `attachments` | Named points relative to the effect's centre: `[x, y, z]` or `[x, y, z, rx, ry, rz]` (degrees). `-Z` is forward. Layers may also name a new attachment and give its `offset`. |

## Layer: particles

| Key | Default | Roblox property / meaning |
|---|---|---|
| `name` | required | Emitter name |
| `texture` | `glow` | Generated texture name (see vfx_textures.py), or an `rbxassetid://` / `rbxasset://` URL |
| `attachment` | `Core` | Emits from that point. Ignored when `area` is set |
| `offset` | `[0,0,0]` | Position of a new attachment, or of the area part |
| `area` | none | `[x, y, z]` size of an invisible part to emit from (needed for Shape) |
| `area_name`, `area_rotation` | | Part name; rotation in degrees |
| `shape` | `Box` | `Box` fires along `direction`; `Sphere`, `Cylinder` and `Disc` fire outward from the shape (or inward) |
| `shape_style` | `Volume` | `Volume` or `Surface` |
| `shape_in_out` | `Outward` | `Outward`, `Inward`, `InAndOut` |
| `direction` | `Top` | EmissionDirection: `Top Bottom Front Back Left Right` |
| `spread` | `[180, 180]` | SpreadAngle in degrees. `[0, 0]` for flat rings and beams of particles |
| `burst` | `[]` | `[[time, count], ...]` one-off emits |
| `rate` | `0` | Particles per second while enabled |
| `enabled` | `[]` | `[[start, end], ...]` windows when `rate` runs |
| `always` | false | Rate runs from `start` (default 0) until the effect is stopped |
| `lifetime` | `[0.5, 1]` | Seconds, `[min, max]` or a number |
| `speed` | `[1, 3]` | Studs per second |
| `drag` | `0` | Speed halves every 1/drag seconds |
| `acceleration` | `[0,0,0]` | Studs/s² (gravity is about `[0, -40, 0]` for debris) |
| `size` | `[[0,1],[1,0]]` | Curve |
| `transparency` | fade out | Curve, 0 opaque to 1 invisible |
| `color` | white | `"#hex"` or `[[t, "#hex"], ...]` |
| `squash` | none | Curve; positive stretches particles tall and thin |
| `rotation`, `rot_speed` | `[0,360]`, `[-30,30]` | Degrees, degrees per second |
| `orientation` | `FacingCamera` | `FacingCameraWorldUp`, `VelocityParallel` (streaks), `VelocityPerpendicular` (flat rings) |
| `light_emission` | `1` | 1 = additive glow, 0 = normal (smoke) |
| `light_influence` | `0` | 1 = lit by the scene (smoke, dust, water) |
| `brightness` | `1` | Glow strength |
| `zoffset` | `0` | Draw nearer (+) or farther (-) than other emitters |
| `locked` | false | LockedToPart: particles move with the emitter |
| `inherit` | `0` | VelocityInheritance |
| `time_scale` | `1` | TimeScale |
| `flipbook` | none | `{"layout": "Grid4x4", "mode": "OneShot|Loop|PingPong|Random", "fps": [20, 28], "start_random": false}`; only for `fire_flipbook`, `smoke_flipbook`, `explosion_flipbook` once uploaded |

## Layer: beam

`{"type": "beam", "name", "from": "<attachment>", "to": "<attachment>", "texture", "width": [w0, w1],
"color", "transparency", "texture_mode": "Wrap|Stretch|Static", "texture_length", "texture_speed", "segments",
"curve": [c0, c1], "face_camera", "light_emission", "light_influence", "brightness", "zoffset", "enabled", "always"}`

## Layer: trail

Like a beam, between two attachments, with `lifetime`, `width_scale` (curve) and `min_length`. Trails only draw while
their attachments move, so attach them to a moving part (a sword, a projectile).

## Layer: light

`{"type": "light", "name", "kind": "PointLight|SpotLight", "color", "range", "keys": [[t, brightness], ...],
"shadows": false, "angle": 60}`. Brightness tweens between keys.

## Layer: mesh

`{"type": "mesh", "name", "shape": "ball|cylinder|block|meshpart", "mesh": "<name in textures.json>" or
"mesh_id": "rbxassetid://...", "size", "offset", "rotation", "color", "material": "Neon", "transparency",
"keys": [{"t", "dur", "size", "transparency", "color", "ease", "dir"}]}`. A `meshpart` without an uploaded id is
built as `fallback_shape` (default `ball`) and the report says so.

## Layer: shake and sound

`{"type": "shake", "t", "magnitude", "duration"}` (clients only) and `{"type": "sound", "t", "id", "volume", "speed"}`.
