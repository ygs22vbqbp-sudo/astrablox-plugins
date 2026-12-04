# Scale and placement

1 stud ≈ 0.28 m. Give every model and generator a target size; without one, everything tends to come out about
the same size (a fire hydrant once came out 24 studs, nearly 7 m, tall).

| Thing | Studs |
| --- | --- |
| Character (R15) | ~5 tall |
| Door | ~7 tall, ~4 wide |
| Wall of one storey | ~12-14 tall |
| Fire hydrant, traffic cone | ~3 |
| Bench | ~6 long |
| Street lamp | ~16 |
| Car | ~16 long, ~6 tall |
| Bus | ~40 long |
| Tree (oak) | ~30 |
| Palm tree | ~34 |
| House (two storeys) | ~38 tall |
| Skyscraper | ~200+ |

## Placing

- The top of the baseplate is Y = 0. A model's bottom sits on the surface under it.
- Leave walking room: paths at least 8 studs wide, doors at least 4.
- Space repeated props so their bounding boxes don't touch; vary rotation (and scale by ±10 %) so copies don't look stamped.
- Pivot props at their base and held items at the grip (`PivotTo` for moves).
- Anchor scenery. Collision on props: `Box` or `Hull`. Decoration the player never touches: `CanCollide`, `CanTouch` and `CanQuery` off.
- Read a generated model's orientation before placing copies: the front isn't always −Z.

## Grouping and names

```
Workspace
  Map
    Spawn
    Zone1_Meadow
      Trees
      Rocks
    Zone2_Desert
  Interactables
    CoinSpawns
    ShopPads
ReplicatedStorage
  Remotes
  Shared
ServerScriptService
  Services
StarterGui
```

Name things for what they are (`ShopPad`, not `Part37`). Scripts find things by these names.
