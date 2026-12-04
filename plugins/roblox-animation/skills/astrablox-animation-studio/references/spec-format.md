# Animation spec format

```json
{
  "name": "SwordSlash1", "rig": "R15", "length": 0.62, "loop": false, "priority": "Action",
  "about": "One line on what it is.",
  "plant_feet": true, "feet": {"Left": [-0.15, -0.45], "Right": [0.15, 0.35]},
  "move_speed": 0,
  "base": {},
  "ease": "CubicV2", "dir": "InOut",
  "keys": [
    {"t": 0, "label": "ready", "pose": {"RightUpperArm": [15, 0, 25], "LowerTorso": {"rot": [0, 0, 0], "pos": [0, -0.18, 0]}}},
    {"t": 0.26, "label": "strike", "marker": "Hit", "ease": "CubicV2", "dir": "Out", "pose": {}}
  ]
}
```

## Pose conventions (body space)

Each joint is named by its part (`LowerTorso`, `UpperTorso`, `Head`, `RightUpperArm`, `RightLowerArm`, `RightHand`,
`RightUpperLeg`, `RightLowerLeg`, `RightFoot` and the Left ones; on R6 `Torso`, `Head`, `Right Arm`...). R15 names also
work on R6. Rotations are degrees `[x, y, z]`, applied like Roblox's `CFrame.Angles(x, y, z)` in the parent part's axes:

| Rotation | Effect |
|---|---|
| `+X` | Swings a hanging arm or leg forward and up; bends elbows (`LowerArm`); tips the head and torso back |
| `-X` | Bends knees (`LowerLeg`); leans the torso forward; nods the head |
| `+Y` | Turns left (torso, head); with an arm raised sideways, sweeps it toward the front |
| `+Z` | Raises the right arm or leg out to the side (`-Z` for the left); tilts the torso and head right |

An arm straight forward is `[90, 0, 0]`, straight up `[180, 0, 0]`, straight out to the side `[0, 0, 90]` (right).
A horizontal arm swept across the chest: `[0, 120, 90]` (right). `LowerTorso` `pos` moves the whole body in studs
(down is negative y, forward is negative z): this is how crouches and lunges work.

## Keys

| Key | Meaning |
|---|---|
| `t` | Time in seconds |
| `label` | Keyframe name (shows in the Animation Editor and the preview) |
| `pose` | Joints keyed at this time. A joint left out is interpolated between the keys that have it, as in Roblox |
| `ease`, `dir` | Pose easing from this key to the next: `Linear`, `Constant`, `CubicV2`, `Cubic`, `Elastic`, `Bounce`; `In`, `Out`, `InOut`. Prefer `CubicV2` over `Cubic` (Roblox's older Cubic is reversed) |
| `marker` | `"Hit"`, `["Hit", "Sound"]` or `{"name": "Hit", "value": "heavy"}`: KeyframeMarkers for `GetMarkerReachedSignal` |
| `plant` | `true` keeps both feet on the floor at this key (leg IK solves hips, knees and ankles; soles flat). `["Left"]` plants one foot (kicks). `false` lets you pose the legs |
| `feet` | Per-key foot targets `{"Left": [dx, dz] or [dx, dz, lift]}` in studs from the rest spot (dz negative = forward) |
| `no_base` | Skip `base` for this key |

## Spec-wide keys

| Key | Meaning |
|---|---|
| `rig` | `R15` (default) or `R6` (also `--rig` on the command line) |
| `length` | Animation length; defaults to the last key's time. Loops should key `t = length` the same as `t = 0` |
| `loop` | KeyframeSequence.Loop |
| `priority` | `Idle`, `Movement`, `Action`, `Action2`, `Action3`, `Action4`, `Core` |
| `plant_feet`, `feet` | Defaults for every key |
| `base` | Pose merged under every key (a stance) |
| `ease`, `dir` | Default easing |
| `move_speed` | For walk and run loops: the speed (studs/s) the stride should match; the report measures it |
| `mirror_name` | Name for the `--mirror` copy |
| `allow_below_ground` | Skip the floor check (lying in a pit, swimming) |
| `root_motion` | Preview only: `{"keys": [[t, [x, y, z], yaw], ...]}` to show travel |
| `hero_t` | Time shown in gallery previews |

## What the report checks

- Joint ranges (shoulders and hips by how far the limb swings, other joints by angle).
- Snaps: joints moving over 3600 degrees per second.
- Loop seams: first and last frame must match.
- The floor: any part more than 0.25 studs below it.
- Locomotion: the planted foot's backward speed compared with `move_speed`, and the playback rate that matches.
