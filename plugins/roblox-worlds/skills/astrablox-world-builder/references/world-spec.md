# World spec

```json
{"name": "Kingdom", "style": "fantasy", "size": 512, "seed": 7, "rivers": 2, "vegetation": 450,
 "places": ["village", "castle", "camp", "ruins", "dungeon", "harbor"], "erosion": true,
 "about": "One line on what it is."}
```

| Key | Default | Meaning |
|---|---|---|
| `name` | required | Folder name in Studio and file names |
| `style` | `fantasy` | `fantasy`, `alpine`, `desert`, `plains`, `island`, `archipelago`, `volcanic` |
| `size` | 512 | Map width and depth in studs (rounded to 8). Peaks scale with size so steepness stays similar |
| `seed` | 1 | Same seed, same world. Try several |
| `rivers` | 2 | Rivers from springs on high ground down to the sea or into a lake |
| `vegetation` | 500 | Maximum trees, cacti and rocks (spread by biome) |
| `places` | village, castle, camp | In order of importance; earlier places get the best sites. Repeat a kind for more |
| `erosion` | true | Hydraulic and thermal erosion (gullies, scree, softer hills) |

Command line overrides: `--seed`, `--size`, `--style`, `--name`, `--center x,z` (where the middle of the map goes in
the place), `--no-preview`.

## Place sites

| Place | Footprint radius | Wants |
|---|---|---|
| castle | 44 studs | High ground, flat |
| village | 40 | Flat, near water |
| camp | 18 | Forest or grass |
| ruins | 24 | Desert, jungle, grass |
| tower | 12 | High ground |
| dungeon | 16 | Rock, forest, snow, volcanic |
| harbor | 26 | Must touch the sea |
| outpost | 14 | Savanna, desert, tundra |

Places are kept apart, levelled to their median height with a smooth rim, and never put in water or on river banks.
