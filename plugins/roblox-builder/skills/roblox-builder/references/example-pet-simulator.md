# Worked example: a pet simulator

Request: "Create a complete pet simulator with a beautiful inventory, 10 pets, a trading system and a shop."

## 1. Brief

Already settled: genre, 10 pets, inventory, trading, shop. Still open: style, solo/multiplayer (trading means
multiplayer), where to build. Ask two questions (style, where), recommend "stylised and colourful" and the open Studio
place if one is connected. Play back:

> Stylised pet simulator in your open Studio place: collect coins in 2 zones, 10 pets from 2 eggs with shown odds,
> inventory with equip (3 slots) and delete, a coin shop for upgrades, and player-to-player trading with both sides
> confirming. Not included: rebirths, Robux purchases. Starting with the map.

## 2. Look

`list_roblox_studios` → pick the place → `search_game_tree` depth 2 → note the existing baseplate, spawn and any scripts.

## 3. Plan

| Piece | Source | Count |
| --- | --- | --- |
| Spawn island, zone 2 island | Parts + terrain (`roblox-worlds`) | 2 areas |
| Trees, rocks, flowers | Generator (one hero tree first) or AstraBlox library | 3 models, ~40 placements |
| Coins | One coin model, spawned by the server | 1 model |
| 10 pets | `generate_mesh`, one style sentence repeated, ~3 studs | 10 models |
| 2 eggs | `generate_mesh` | 2 models |
| Inventory, shop, trade, HUD | `roblox-ui` kit screens | 4 screens |
| Data, purchases | `roblox-systems` patterns | ProfileData module |

## 4. Build order

1. Map grey-box (spawn, path, zone gate) → screenshot.
2. Coin loop: server spawns coins, touch collects, leaderstats shows coins → playtest.
3. Data: save coins and pets with `UpdateAsync`; test leave and rejoin.
4. Eggs: odds table on the server, shown on the egg's BillboardGui; hatch on the server only.
5. Pets: the server owns each equipped pet and moves it beside its player with `AlignPosition`/`AlignOrientation`; equip up to 3.
6. Inventory screen: grid of owned pets, equip/unequip, delete with confirm.
7. Shop: upgrades priced in coins; the server checks the price.
8. Trading: request → both pick pets → both confirm → the server swaps once and saves both players; cancel on leave.
9. Art pass: generated trees, rocks and pets placed; one lighting look (`roblox-vfx`).

## 5. Check

Two-player playtest for trading where the tools allow it; otherwise test the trade server functions with
`execute_luau` and say the two-player part wasn't run. Run the playtest checklist. Capture: HUD with coins, an egg
hatching, the inventory with equipped pets, the shop, a trade window.

## 6. Report

What's in, where each script lives, which checks ran (with captures), and what's left (for example: "the two-player
trade wasn't tested with two real players").
