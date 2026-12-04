# Screen recipes

Each recipe lists the regions top to bottom, what must work, and the states to design. Screens marked (kit) are
built in `kit/`; the rest are built the same way from `UIKit` components.

## Shop (kit)
- Header: title, coin balance (counts up after a purchase), close.
- Toolbar: category tabs; search; sort (featured, price both ways, rarity, name).
- Grid of cards: art on a rarity-tinted tile, name, rarity, price with coin icon, Buy (primary if affordable, secondary
  if not) or Owned. Tooltip: description and stats.
- Flow: Buy > confirm ("It costs 750 coins. You have 1,200.") > server purchase > toast + card turns Owned.
- States: can't afford (secondary button, server says how many more coins), owned, consumable count, empty search.

## HUD (kit)
- Top left: level, health, stamina (only if the game uses it), XP. Top right: coins. Right edge: menu buttons with
  key hints. Top centre: toasts. Never the bottom corners on mobile.
- Bars tween; coins count up and pulse on gain; level-up toast.

## Inventory (kit)
- Toolbar: search, sort; rarity chips. Grid of owned items; details panel with stats and Equip. Hotbar under the grid.
- Drag to hotbar with mouse or touch; 1/2/3 keys; gamepad select card then slot. Server checks ownership.
- Empty states: "Nothing here yet. Buy something in the Shop (B)." / "Nothing matches."

## Settings (kit)
- Tabs: Audio (music, effects), Display (interface size, reduce motion, tips), Controls (per device).
- Applies instantly, saves after a short pause, server validates ranges.

## Main menu (kit) and loading screen (kit)
- Menu: game name, tagline, Play (primary), Shop, Settings, Credits over a slow camera orbit; HUD hidden until Play.
- Loading: ReplicatedFirst, RemoveDefaultLoadingScreen, real preload count, Skip after 8 s, fade.

## Dialogue / NPC
- Bottom-centre panel above the thumbstick line: portrait, name, text that types in (skippable with a tap / A),
  2 to 4 choice buttons. ProximityPrompt opens it; the server decides what each choice gives.

## Quests
- HUD tracker (top right under coins): active quest, progress bar, next step. Quests window: tabs Active / Done,
  rewards shown before accepting, Claim button that the server validates.

## Skill tree
- Pannable canvas (ScrollingFrame both directions) of nodes joined by lines; locked / available / owned states;
  details panel with cost and Learn. The server checks prerequisites and points.

## Trading
- Two columns (you / them), item grids, coin fields, Ready toggles, a countdown after both are ready, and a final
  confirm. Every change resets Ready; the server owns the trade state and swaps atomically.

## Notifications and rewards
- Toasts for small news; a centred reward popup (item art scaling in with Back easing, rarity glow, Claim) for big
  rewards; never more than one popup at a time (queue them).

## Admin / developer panel
- Visible only when the server says the player is an admin (check on the server, every request). Tabs for players,
  economy and world; every action goes through a server remote that checks the admin list again.
