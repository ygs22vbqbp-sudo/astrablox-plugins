---
name: astrablox-tycoon-simulator-economy
description: Complete Roblox Tycoon & Pet/Egg Simulator architecture: automatic plot claiming, droppers/conveyors, weighted RNG egg hatching, client spring pet followers, equip-best, fusion, offline earnings, and rebirth scaling.
---

# Tycoon, Pet Simulator & Balanced Progression Loops

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-tycoon-simulator-economy`.

## When to Use
Use this skill whenever the user asks about: **tycoon, simulator, pet, egg, hatch, rebirth, conveyor, dropper, plot, economy, clicker, upgrade**.

## Production Engineering Rules
- Design clean economic pacing curves (`cost = baseCost * growthRate ^ level`, rebirth multiplier scaling) so early progression hooks players in the first 30 seconds while mid/late game remains rewarding.
- In Tycoons, assign player plots deterministically on join, persist unlocked button IDs in DataStore, and clear/reset plots cleanly on leave with zero orphaned instances.
- In Pet Simulators, roll weighted RNG egg hatches strictly on the Server, display exact legal odds on egg billboards, and animate smooth floating pet followers on the Client (`AlignPosition`/`CFrame:Lerp` formation grid) so servers never waste physics CPU.
- Implement quality-of-life staples: `Equip Best`, `Auto-Delete` rarity filters, golden/rainbow craft fusion, bulk buy, and rebirth preview modals.
- Show clear visual next-goal beams/arrows so new players always know what to buy or unlock next.

## Standard Execution Workflow
1. Define balanced `ProgressionConfig` (buttons/upgrades/eggs/pets/rarities/rebirth tiers).
2. Build server-authoritative `PlotService` / `PetService` / `EconomyService` persisted via DataStore.
3. Build tactile client feedback (floating +Coins popups, hatch animation, responsive shop & pet inventory UI).

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
