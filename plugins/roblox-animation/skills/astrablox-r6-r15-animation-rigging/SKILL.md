---
name: astrablox-r6-r15-animation-rigging
description: Master Roblox R6/R15 Motor6D rigging, KeyframeSequence & AnimationTrack priorities, Animation Events/Markers, weapon hand sockets, Dynamic Heads FACS lip-sync, and procedural IK.
---

# Authentic R6, R15 & Custom Rig Animation Mastery

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-r6-r15-animation-rigging`.

## When to Use
Use this skill whenever the user asks about: **animation, animator, r6, r15, rig, motor6d, keyframe, emote, combo animation, ik, dynamic head**.

## Production Engineering Rules
- Always load animations through `Humanoid:FindFirstChildOfClass('Animator'):LoadAnimation(anim)` (never deprecated `Humanoid:LoadAnimation`).
- Set exact `AnimationPriority` hierarchy: `Core` < `Idle` < `Movement` < `Action` < `Action2` < `Action3` < `Action4`, and use smooth `fadeTime` (`0.08-0.2s`) on `Play()`/`Stop()` to avoid snapping.
- Honor R6 Motor6D rest frame conjugation (`F^-1 * charSpace * F`) on `Right Shoulder`, `Left Shoulder`, `Right Hip`, `Left Hip`, `Neck`, and `RootJoint`, while R15 joints are axis-aligned.
- Attach weapons via `Motor6D` to `RightHand` (R15) or `Right Arm` (R6) so blade transforms animate cleanly in keyframes instead of rigid Weld glitches.
- Drive gameplay hits, footsteps, and VFX via `track:GetMarkerReachedSignal('Hit')` rather than fragile `task.wait()` guesses.

## Standard Execution Workflow
1. Define rig type (R6, R15, or Custom Motor6D hierarchy) and clean keyframe timing with anticipation, impact, and follow-through.
2. Attach `KeyframeMarker` events (`Hit`, `Footstep`, `VFXStart`) on exact strike/contact frames.
3. Export KeyframeSequence into `ReplicatedStorage.AstraBloxAnimations` and wire `Animator` playback + cleanup in scripts.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
