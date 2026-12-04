# AstraBlox connector tools

Server: `https://astrablox.one/mcp` (sign in with your AstraBlox account; no key to paste). Always read the live
schemas first: this page describes version 1 and new tools may appear.

| Tool | Changes things? | What it does |
| --- | --- | --- |
| `check_connection` | no | Who is signed in and how many projects they can open. Call it when the person asks whether AstraBlox works. |
| `list_projects` | no | Projects the person owns or was invited to, with ids, places and last save. |
| `get_project` | no | One project and its places (each place is one world of the game). |
| `get_place` | no | Outline of a place: objects with positions, sizes, colours and materials, its scripts and lighting. Read it before building. |
| `read_script` | no | Full Luau source of one script, by dotted path (`ServerScriptService.GameLoop`). |
| `list_assets` | no | Search the AstraBlox library of 3D models (trees, rocks, islands, houses, props, vehicles, obby pieces). Returns keys for `insert_asset`. |
| `create_project` | yes | New project with one place (a baseplate and a spawn). Takes a name, a description and a genre. |
| `create_place` | yes | Add another place (a level or world) to a project. |
| `apply_changes` | yes | Build or change a place. All operations apply together or not at all, a checkpoint is saved first, and anyone with the place open in Studio Web sees it update live. Returns the open link. |
| `undo_last_change` | yes | Put the place back to before the last `apply_changes` made by an AI app. |

## `apply_changes` operations

Each operation is an object with `op`:

- `insert_asset {asset, position:[x,y,z], rotation?, scale?, name?, parent?}`: a model from `list_assets`; `position` is where its **bottom** sits.
- `create_instance {className, parent, name, properties}`: Part, WedgePart, SpawnLocation, Model, Folder, PointLight, SpotLight, ParticleEmitter, Sound, ScreenGui, Frame, TextLabel, TextButton, Atmosphere, values, RemoteEvent and more. Part properties: `Size [x,y,z]`, `Position [x,y,z]` (centre), `Orientation [x,y,z]` in degrees, `Color [r,g,b]` 0-255, `Material`, `Anchored`, `CanCollide`, `Transparency`, `Shape`.
- `set_properties {path, properties}`, `delete_instance {path}`, `move_instance {path, parent}`, `clone_instance {path, name?, properties?}`, `ensure_folder {path}`
- `upsert_script {parent, name, className: Script|LocalScript|ModuleScript, source}` and `patch_script {path, find, replace}`
- `set_lighting {properties: {ClockTime, Brightness, Ambient, OutdoorAmbient, FogEnd, FogColor}}`

Paths are dotted from a service (`Workspace.Town.Shop`). Units are studs, Y is up, and the top of the baseplate is Y = 0.

## Habits that work

- One `apply_changes` per coherent step ("lay out the island", "add the shop building", "add the shop scripts"), so `undo_last_change` takes back one step, not the whole game.
- Use `insert_asset` for anything natural or detailed and keep to one art style; use Parts for structure.
- After a big step, read the place back with `get_place` and check positions against the plan.
- Give the person the open link from the result after building.
