---
name: astrablox-animation-studio
description: Make real Roblox character animations for R15 or R6 as KeyframeSequences: sword slash combo attacks, punch, kick, ground slam, spell cast, block, dodge, hit reaction, death, walk cycle, run cycle, jump, fall, land, idle, wave, cheer, sit, pick up and custom moves. Writes the .rbxmx animation, a Studio MCP build script, a play-test script, key-pose previews and checks (joint limits, snaps, loop seams, feet through the floor, foot sliding). Use for any Roblox animation request, including left-handed (mirror) or R6 versions.
---

# AstraBlox Animation Studio

An animation is one JSON spec of key poses. `anim_build.py` turns it into a Roblox KeyframeSequence plus scripts and
a report, `anim_preview.py` draws the key poses and a GIF, and the checks catch what usually looks wrong in game.
21 tested presets cover the common requests; new moves are new specs.

## Rules

- **Real files only**: hand over the `.rbxmx` (or run the build script), the preview and the report. A description
  or a preview is not an animation.
- **Never overwrite**: the build script adds to `ServerStorage.AstraBloxAnimations` and names itself `_2`, `_3` if
  the name is taken. Before running anything in the user's open Studio place, say what it adds and get a yes. Never
  replace an animation the user already has unless they ask.
- **Look before handing over**: read the report (`issues` must be empty, or each one explained), look at the key
  poses, and run `check_luau.py` on the scripts (0 errors).
- **Publishing is the user's step**: right-click the KeyframeSequence > Save to Roblox (or import it in the Animation
  Editor and publish). Never ask for a password or cookie.

## Workflow

1. **Read the request**: the move, who does it (player, NPC, boss), R15 or R6, how long, which hand, where the hit or
   cast lands (that becomes a marker), and whether it loops.
2. **Start from the closest preset** or write a spec (`references/spec-format.md`). Pose by the four beats in
   `references/animation-craft.md`: anticipation, action, follow-through, recovery.
3. **Build**: `python scripts/anim_build.py presets/SwordSlash1.json --out out/`
   Options: `--mirror` (left-handed copy), `--rig R6`, `--name NewName`.
4. **Check**: the printed report lists issues with the time and joint. Fix the spec and build again until it is
   clean. Locomotion clips report the stride speed and the playback rate for a given `move_speed`.
5. **Preview**: `python scripts/anim_preview.py presets/SwordSlash1.json --out out/` writes `<Name>.poses.png` (every
   key pose, front and side, hand paths traced, markers labelled) and `<Name>.gif`. Several at once: `--gallery all.png`.
6. **Type-check**: `python scripts/check_luau.py out/*.luau out/*.rbxmx` must say 0 errors.
7. **Into Studio**, one of:
   - Insert from File: right-click ServerStorage > Insert from File > the `.rbxmx`.
   - Roblox Studio MCP: with permission, run `<Name>.build.luau` through `execute_luau`.
   - Command bar: paste the build script.
8. **Play test**: put `<Name>.demo.luau` in a Script in ServerScriptService and press Play. It spawns a dummy, plays
   the animation through `KeyframeSequenceProvider` (no upload needed in Studio) and prints each marker. With the
   Studio MCP, start play, capture the screen, read the console, stop. Report what you saw.
9. **Publish and use**: once the user publishes it, play it with the asset id (below).

## Using it in a game

```lua
local animation = Instance.new("Animation")
animation.AnimationId = "rbxassetid://<published id>"
local track = humanoid:FindFirstChildOfClass("Animator"):LoadAnimation(animation)
track:GetMarkerReachedSignal("Hit"):Connect(function() --[[ apply damage, spawn VFX, play a sound ]] end)
track:Play()
```

Load tracks on the client for the local player (smooth) and let the server decide damage. Markers (`Hit`, `Cast`,
`Impact`, `Grab`) are where gameplay and VFX hook in: pair them with the astrablox-vfx-studio effects. Locomotion
clips: play Walk at `WalkSpeed / 6.2` and Run at `WalkSpeed / 11` with `track:AdjustSpeed()` so feet do not slide.

## Presets (R15; all build for R6 too)

| Animation | Length | Notes |
|---|---|---|
| Idle | 3.0 s loop | Breathing, weight shift. Priority Idle |
| Walk | 0.84 s loop | Feet match 6.2 studs/s at speed 1 |
| Run | 0.6 s loop | Forward lean, flight phase; feet match 11 studs/s |
| Jump | 0.5 s | Crouch, launch, tuck |
| Fall | 0.8 s loop | Arms up, legs reaching |
| Land | 0.45 s | Absorb into a crouch, rise |
| SwordSlash1 | 0.62 s | Horizontal slash, Hit marker. Combo hit 1 |
| SwordSlash2 | 0.62 s | Rising backhand, Hit marker. Combo hit 2 |
| SwordSlash3 | 0.85 s | Overhead chop finisher, Hit marker |
| Punch | 0.45 s | Right cross, Hit marker |
| Kick | 0.7 s | Front kick, left foot planted, Hit marker |
| GroundSlam | 1.1 s | Two-fisted slam, Impact marker. Priority Action2 |
| CastSpell | 0.95 s | Gather and push, Cast marker |
| Block | 1.2 s loop | Guard held up, braced |
| Dodge | 0.5 s | Low sidestep to the left (`--mirror` for right) |
| HitReact | 0.42 s | Snap back and recover. Priority Action3 |
| Death | 1.5 s | Stagger, buckle, fall onto the back. Priority Action4 |
| Wave | 1.2 s loop | Right-hand wave |
| Cheer | 0.9 s loop | Bounce with fists pumping |
| PickUp | 1.0 s | Crouch, reach, Grab marker, stand holding it |
| Sit | 2.0 s loop | Seated, hands on knees. Priority Core |

## What it does and does not do

| Works here | Needs the user or a connected app | Not covered |
|---|---|---|
| KeyframeSequence files, build and test scripts, previews, checks, Luau type check, mirrored and R6 versions | Publishing (Save to Roblox in Studio); running in their place (Studio MCP, with permission) | Facial animation and custom rigs with extra bones (use the roblox-animation or roblox-anim-blender-authoring skills, which work from a Blender rig); motion capture |

The checks and previews use a standard blocky R15 (about 5.3 studs tall). The joint rotations play on any R15
avatar, but very different body proportions (some Rthro bodies) can change foot contact a little; confirm in Studio.

## Files

- `scripts/anim_build.py`: spec to `.rbxmx`, build, demo and report files.
- `scripts/anim_preview.py`: key poses, GIF, gallery.
- `scripts/animlib.py`: spec parsing, foot planting (leg IK), Roblox-style interpolation, checks.
- `scripts/rigs.py`: R15 and R6 joint trees, R6 Motor6D frames, joint ranges.
- `scripts/check_luau.py`, `scripts/rbxmx.py`, `scripts/roblox_enums.json`: Luau checker and Roblox file writer.
- `presets/*.json`: the 21 animations above.
- `references/spec-format.md`: every spec key and the pose conventions.
- `references/animation-craft.md`: timing, posing and game-feel rules.

## In an AstraBlox project

These scripts can't run inside an AstraBlox project (Studio Web), because `apply_changes` builds instances and scripts but runs no Python. Build the KeyframeSequence directly with the same Pose tree and the
rotations from the matching preset (R15 rotations go straight into Pose.CFrame as CFrame.Angles in radians), keep
every Pose under its parent part's Pose, and point the person to Roblox Studio for previews and checks.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
