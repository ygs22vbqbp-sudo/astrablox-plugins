# World design for Roblox

## Layout

- **Landmarks first.** One tall thing players can see from anywhere (a mountain, a castle, a volcano) orients them.
- **Spawn in the safest, flattest place** with the clearest view of the first goal. The builder puts it at the first
  village, camp or harbor.
- **Paths lead the eye.** Roads join every place; rivers and ridges are natural borders between areas.
- **Pacing.** Alternate open ground with tight spaces (forests, canyons, ruins). Put the next goal in sight before
  the current one is done.
- **Distance.** On foot at WalkSpeed 16, 512 studs takes about 30 seconds. Space important places 150 to 300 studs
  apart on foot; vehicles need roads and 2 to 4 times the distances.

## Terrain rules that matter in Roblox

- Terrain voxels are 4 studs. Write with `Terrain:WriteVoxels` in chunks (the builder uses 32 x 32 columns).
- Characters can climb slopes up to the Humanoid `MaxSlopeAngle` (89 by default), but anything over about 35 degrees
  looks wrong to walk up. Keep roads under a 35% grade where you can; the report flags anything over 60%.
- Water is a terrain material: fill to the water surface after the ground.
- Smooth terrain blends materials automatically; keep one material per surface cell and let Roblox blend.
- Big maps: StreamingEnabled on, `StreamingTargetRadius` 512 to 1024, models that are far apart split into folders.
- Parts on terrain: sink them 0.3 to 0.5 studs so there is no gap; the builder does this for plants.

## Biomes by height and moisture

Beach at the waterline; grass and forest in the lowlands (forest where it is wet); desert and savanna where it is dry
and hot; tundra and snow where it is high or cold; rock on slopes over about 38 degrees; swamp in wet, flat lowland.

## Lighting by mood

| Mood | ClockTime | Atmosphere | Notes |
|---|---|---|---|
| Bright adventure | 13 to 15 | Density 0.25, Haze 1 | Saturated, clear |
| Cold mountains | 10 to 11 | Density 0.35, Haze 1.6 | Blue-grey decay |
| Desert heat | 12 | Density 0.32, Haze 2.2 | Warm decay, strong glare |
| Ominous | 18 to 19 | Density 0.45, Haze 2.6 | Red-brown, low sun |
