# Roblox Studio MCP tools

Roblox Studio has its own MCP server; the official guide is <https://create.roblox.com/docs/studio/mcp>. Read the
live tool list before relying on any of these: Roblox adds and changes tools, and only what the connected server
exposes is real.

## By job

| Job | Tools |
| --- | --- |
| Pick the place | `list_roblox_studios` (name, instance id, place id), then pass `studio_id` on every call |
| Look around | `get_studio_state`, `search_game_tree` (flat JSON, filters, depth), `inspect_instance` (properties, attributes, children) |
| Scripts | `script_read` (whole or by lines), `script_search` (by name), `script_grep` (by text), `multi_edit` (several edits at once; creates the script if missing) |
| Run code | `execute_luau` |
| Assets | `search_asset` (Creator Store and the creator's inventory), `insert_asset` (numeric id), `upload_image`, `store_image` |
| Generate | `generate_mesh`, `generate_material`, `generate_procedural_model` + `wait_job_finished`, `generate_avatar`, `generate_animation` |
| Playtest | `start_stop_play`, `character_navigation`, `user_keyboard_input`, `user_mouse_input`, `screen_capture` (stills; video when asked), `get_console_output` |
| Save | `save_place` (like File > Save; it never publishes) |
| Help | `http_get` (Roblox docs), `skill` (Roblox's own reference material), `subagent` (explore or playtest helper) |

## Gotchas

- **Several Studio windows:** always call `list_roblox_studios` first and carry the chosen `studio_id`. Places that were never saved show by name only.
- **Never-saved places** must be saved once by hand before `save_place` works.
- **One playtest at a time.** Starting a second one while one runs can hang. Stop every playtest you start.
- **Edit vs Play:** changes made during Play are thrown away when it stops. Build in Edit, test in Play.
- **Plugin security isn't client security.** Code that runs in `execute_luau` runs with plugin rights; a LocalScript can still fail in Play. Test client code by playing.
- **Screenshots of a background Studio can be stale.** Make sure Studio is the active window before `screen_capture`, and change something visible (a clock label) when you need to prove the frame is new.
- **Mouse input on UI:** target the GUI element by its instance path, not by screen coordinates, whenever you can.
- **Timeouts:** a call that runs past about three minutes is stuck. Look at the place before retrying anything that changes it; the change may already be there.
- **Imported models can carry scripts.** Run the check in `free-model-safety.md` after every `insert_asset`.
- `submit_feedback` reports problems to Roblox. Tell the person each time you use it.
