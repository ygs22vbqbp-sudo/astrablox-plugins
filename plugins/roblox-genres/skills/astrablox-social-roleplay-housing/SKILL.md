---
name: astrablox-social-roleplay-housing
description: Complete Roblox Roleplay & Social experiences: shift jobs with paychecks, claimable/customizable player houses, vehicle spawners, interactive roleplay tools, safe trading escrow, and modern TextChatService commands/tags.
---

# Roleplay Towns, Jobs, Owned Plots & TextChatService

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-social-roleplay-housing`.

## When to Use
Use this skill whenever the user asks about: **roleplay, town, job, house, housing, plot, trade, trading, chat, textchatservice, rp, hangout**.

## Production Engineering Rules
- Use modern `TextChatService` (`TextChatCommand`, `OnIncomingMessage` client formatting, `TextChannel:DisplaySystemMessage`) — NEVER deprecated legacy `Chat` / `DefaultChatSystemChatEvents`.
- Build customizable player houses on standardized plot anchors storing furniture placement relative to the plot's `OriginCFrame:ToObjectSpace(itemCFrame)` so saved houses load cleanly onto ANY claimed plot in any server!
- Implement two-phase atomic Trading Escrow (`Offer` -> `BothReady` -> `3s Lock Countdown` -> `Atomic Server Swap`) with immediate unlock whenever either player edits an offer to prevent scam switches.
- Structure Roleplay Jobs with clear uniform/tool grants, periodic paycheck ticks, and interactive mini-tasks (deliveries, cashier, firefighter, medic).

## Standard Execution Workflow
1. Set up `HousePlotService` with plot-relative CFrame serialization into DataStore.
2. Build `JobService`, `TradeEscrowService`, and `TextChatService` role tags/commands.
3. Build clean furniture catalog, job selector, and safe trade window UIs.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
