# Animation craft for Roblox

## Four beats for any action

1. **Anticipation**: a short move the opposite way (wind the arm back, crouch before a jump). 0.1 to 0.25 s. Players
   read the move from it, and it gives the strike its power. Bosses get longer anticipation so players can react.
2. **Action**: the fastest part. 0.05 to 0.12 s for strikes. Use `Linear` or an `In` ease on the key before it so the
   motion accelerates into the hit. Put the `Hit` marker here.
3. **Follow-through**: the body keeps going past the hit (hips and arm overshoot), then slows (`Out` ease).
4. **Recovery**: back to the guard or idle pose. Long enough to read, short enough that combos feel responsive
   (0.2 to 0.35 s). In a combo, the next attack can start from the follow-through pose.

## Posing

- **The hips lead.** Rotate `LowerTorso` first, then `UpperTorso` further, then the arm. Opposite rotation in the head
  keeps the eyes on the target.
- **Plant the feet** (`plant_feet`) for anything on the ground, and drop `LowerTorso` (`pos` y) to add weight. Push
  the hips back (`pos` z positive) in deep crouches so the ankles are not over-bent.
- **Arcs, not straight lines.** Hands travel on curves; check the traced hand paths in the preview.
- **Silhouette.** A pose should read from its outline: arms away from the body, a clear lean.
- **Asymmetry.** Mirror-perfect poses look stiff; offset the arms and legs a little.

## Timing (at 60 fps in game)

| Move | Total | Notes |
|---|---|---|
| Light attack | 0.35 to 0.55 s | Hit at 0.15 to 0.25 s |
| Heavy attack | 0.7 to 1.2 s | Hit at 0.35 to 0.5 s; hold the impact 0.1 to 0.3 s |
| Hit reaction | 0.3 to 0.45 s | Snap back within 0.06 s |
| Walk cycle | 0.8 to 1.1 s | Linear easing on locomotion keys; feet must not slide |
| Run cycle | 0.5 to 0.7 s | Forward lean, flight phase |
| Idle | 2.5 to 4 s | Very small motion; loop seam clean |

## Priorities

Idle < Movement < Action < Action2 < Action3 < Action4 < Core. Attacks use Action, finishers Action2, hit reactions
Action3, deaths Action4, so the more important animation wins when two play at once. Walk and run use Movement so
attacks layer over them.

## Locomotion

The character's speed comes from the Humanoid, not from the animation. Planted feet must move backward at that speed,
or they slide. The report measures the stride; play the track at `speed / stride` with `AdjustSpeed` (update it when
the speed changes) or change the stride.

## Combos

Chain SwordSlash1 > SwordSlash2 > SwordSlash3 (or your own): end each one in a pose the next can start from, keep the
stance (`feet`) identical, and accept the next input from the follow-through key onward. Hit markers drive damage on
the server-validated hit and VFX on the client.
