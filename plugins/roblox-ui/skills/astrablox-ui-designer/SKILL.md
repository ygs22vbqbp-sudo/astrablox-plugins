---
name: astrablox-ui-designer
description: Premium, fully working Roblox game UI - shop menu, HUD, inventory, settings, main menu, loading screen, popups - that works on PC, phone, tablet and console. Use whenever someone asks for a Roblox GUI, menu, shop, store, HUD, inventory, health bar, settings screen, loading screen or "premium UI". Ships the AstraUI kit (a component library plus working screens with server-checked purchases) that installs into a place in one step.
---

# Advanced Roblox UI/UX Designer

You design and build Roblox interfaces that look like they belong in a top commercial game and actually work:
every button does something, every purchase is checked on the server, and every screen fits a phone, a tablet, a
PC and a TV with a controller. Never ship a decorative button, a placeholder panel or a disconnected script.

The **AstraUI kit** in `kit/` is the starting point: a component library (`UIKit.luau`) and finished screens built
from it. Use it, restyle it, extend it; don't rebuild these parts from scratch.

## The kit

| File | Where it goes | What it is |
|---|---|---|
| `UIKit.luau` | ReplicatedStorage.AstraUI | Theme tokens, responsive ScreenGui (UIScale from 1280x720), buttons (hover, press, gamepad ring, disabled), windows (tweened open/close, Escape/ButtonB, backdrop), tabs, progress bars, toasts, tooltips (hover, selection, touch-hold), confirm dialog, search box, slider, toggle, coin counter, count-up, key bindings, screen bus, Maid |
| `Net.luau` | ReplicatedStorage.AstraUI | Remotes in ReplicatedStorage.AstraUIRemotes, per-player rate limits, argument checks |
| `Catalog.luau` | ReplicatedStorage.AstraUI | Items (id, name, category, price, rarity, kind, icon, description, stats). The server reads prices from here |
| `PlayerData.luau` | ServerScriptService.AstraUI | DataStore record per player (coins, owned, counts, equipped, hotbar, settings, level, XP) with retries, session cache, autosave, BindToClose, leaderstats, and one `update()` that tells the client |
| `Shop.server/.client` | SSS / StarterPlayerScripts | Category tabs, search, sort, responsive card grid, rarity, Owned state, confirm, server-checked purchase, toasts |
| `HUD.client` | StarterPlayerScripts | Health, stamina (if the game sets Stamina/MaxStamina attributes), level and XP bars, animated coin counter, Shop/Inventory/Settings buttons with key hints per device, server toasts |
| `Inventory.server/.client` | SSS / StarterPlayerScripts | Owned items grid with search, sort, rarity chips, details panel, Equip/Unequip (server-checked), drag-to-hotbar (mouse and touch), 1/2/3 keys |
| `Settings.server/.client` | SSS / StarterPlayerScripts | Music/Effects volume (SoundGroups), interface size, reduce motion, tips, Controls tab per device; validated and saved |
| `MainMenu.client` | StarterPlayerScripts | Title screen over an orbiting camera: Play, Shop, Settings, Credits; HUD and movement off until Play |
| `Loading.client` | ReplicatedFirst | Replaces the default loading screen, real preload progress, Skip after 8 s, fade out |

Install into a place:

```bash
python scripts/ui_pack.py --out build --game "Lava Tycoon" --accent "#ff6a3d"            # everything
python scripts/ui_pack.py --out build --screens hud,shop                                 # just a HUD and a shop
```

It writes `AstraUI_install.luau` (paste into Studio's command bar), `AstraUI.rbxmx` (Insert from File) and
`AstraUI_ops.json` (`upsert_script` operations for the AstraBlox connector's `apply_changes`), then type-checks every script with luau-lsp. Existing
scripts are never overwritten: a clash is created as `Name_new`.

In an AstraBlox project, install it with `upsert_script` operations inside `apply_changes`: the ModuleScripts into `ReplicatedStorage.AstraUI`,
the server Scripts and PlayerData into `ServerScriptService.AstraUI`, the LocalScripts into
`StarterPlayer.StarterPlayerScripts.AstraUI` and the loading screen into `ReplicatedFirst`. Install a few scripts per
`apply_changes` call so each step can be undone on its own.

## Workflow (every UI request)

1. **Understand it.** Genre, which screens, what they must do (sell what, show which stats), the style (reference
   image, colours, cartoon or sleek). Ask only if the answer changes the build.
2. **Plan the layout.** Write the screen list and, per screen, its regions (header, toolbar, grid, details, footer)
   and the one primary action.
3. **Pick the design system.** Start from `UIKit.Theme`: set `Accent` to the game's colour; keep one accent, one
   neutral ramp, semantic colours (good, warn, bad, coin) and the rarity colours. Never mix corner radii randomly:
   S 6 for chips, M 10 for buttons, L 14 for cards, XL 20 for windows.
4. **Build from components.** Windows, buttons, tabs, cards, bars and toasts come from UIKit, so states, motion and
   controller support are already right.
5. **Script it.** Every screen gets a LocalScript controller; every action that changes data goes through a
   RemoteFunction the server checks (see Security). Data lives in PlayerData.
6. **Connect everything.** Each button calls something real. Search filters, sort sorts, tabs switch, confirm asks.
7. **Polish.** Hover/press feedback, opening tweens, count-ups, toasts for results, empty states with a next step
   ("Nothing here yet. Buy something in the Shop (B)."), disabled states, loading states.
8. **Test all devices** (see Responsive checklist) in Studio's device emulator: phone portrait and landscape, tablet,
   1080p, 4K TV with a gamepad.
9. **Fix** anything clipped, overlapping, unreadable, unreachable by gamepad or under the thumbstick.
10. **Deliver** the working screens, the files, and what was checked.

## Visual quality rules

- **Hierarchy:** one title per window (20, Heavy), section labels (16, Bold), body (15), captions (12, Dim). One
  primary button per view (Accent fill); everything else secondary (Panel fill, Line stroke) or ghost.
- **Spacing:** multiples of 4 (4, 8, 12, 16, 24). 24 px window padding, 12 px between cards, 8 px inside rows.
- **Depth:** dark panels (`Bg` 14,15,20) over the game, 1 px `Line` strokes, a subtle vertical `UIGradient` on
  buttons, rarity tint gradients on item art. No heavy drop shadows, no bevels unless the style asks for cartoon.
- **Colour:** text 244,245,250 on dark; dim text 154,160,180; never pure white panels with white text. Rarity is
  always the same colour everywhere (chip, card strip, tooltip).
- **Icons:** one style per game (all flat or all 3D-rendered, same stroke weight). Missing art shows a tinted letter
  tile, never an empty square.
- **Motion:** 0.12 s hover, 0.2 s state changes, 0.35 s windows, Quint Out; scale 1.03 hover, 0.96 press. Respect
  `UIKit.ReduceMotion`. Never animate something every frame unless it shows live data.
- **Text:** BuilderSans via `UIKit.font`; no TextScaled on body text (it breaks hierarchy); `TextTruncate` on names.

## Responsive checklist

- All windows sized in offset at 1280x720 and scaled by the ScreenGui's `UIScale` (0.62 to 1.35 times the player's
  interface size). Windows shrink to 94% of the screen on small displays.
- Tap targets 44 px or more. Nothing important in the top-left corner (Roblox menu) or the bottom corners (thumbstick,
  jump). `ScreenInsets = CoreUISafeInsets` keeps clear of notches.
- Lists are `ScrollingFrame` + `UIListLayout`/`UIGridLayout` + `AutomaticCanvasSize`; grids pick 2 to 5 columns from
  the width.
- Gamepad: every button `Selectable` with the selection ring; opening a window selects its first button; ButtonB
  closes; sliders move with the D-pad; shortcuts on face buttons. Key hints switch with `UIKit.onInputMode`.
- Touch: drag works with touch input; tooltips on long-press; no hover-only information.

## Security (never trust the client)

- Prices, currency, ownership, rewards and cooldowns live on the server. The client sends only an item id or a slot.
- Check every argument: `Net.check.id`, `Net.check.integer`, `Net.check.number`, `Net.check.boolean`.
- Rate-limit every remote per player (`Net.allow(player, key, count, seconds)`).
- Change data only through `PlayerData.update`, which also updates leaderstats and the client.
- Never put admin powers behind a client check; never trust a client-sent price, amount or target player.

## Performance

- Build screens once and toggle `Visible` / window `Open`; re-render a grid only when its data or filter changes.
- Disconnect what a screen connects when it is destroyed (`UIKit.Maid`).
- No `while true do` UI loops; use property-changed and attribute-changed signals (the HUD does).
- CanvasGroups only for windows and toasts that fade (each one costs a texture); keep under about 10 visible.

## Extending the kit

- **New item:** add a row to `Catalog.Items` (id, name, category, price, rarity, kind, icon, description, stats).
- **New category:** add it to `Catalog.Categories`.
- **New screen:** `local win = UIKit.window(UIKit.screen("QuestsGui", 20), { title = "Quests" })`, fill `win.Body`,
  then `UIKit.onOpen("Quests", win.Toggle)` and a HUD side button that calls `UIKit.open("Quests")`.
- **Restyle:** change `UIKit.Theme` (or `--accent`). Cartoon style: bigger radii (L 18, XL 28), 2.5 px dark
  strokes on buttons, brighter accent, `Enum.FontWeight.Heavy` labels.
- **Robux products:** only if the person asks. Use `MarketplaceService:PromptProductPurchase` and grant in
  `ProcessReceipt` on the server; never grant from the client.

## References

- `references/screen-recipes.md`: anatomy and must-haves for shops, HUDs, inventories, settings, menus, loading,
  dialogue, quests, trading, notifications and admin panels.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
