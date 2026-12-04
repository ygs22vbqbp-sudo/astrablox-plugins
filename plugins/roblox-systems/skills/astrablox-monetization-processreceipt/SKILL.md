---
name: astrablox-monetization-processreceipt
description: Production MarketplaceService implementation: idempotent ProcessReceipt with DataStore receipt ledger, GamePasses, Subscriptions, legal paid-random-item odds disclosure, and gifting.
---

# Compliant Robux Monetization & Idempotent ProcessReceipt

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-monetization-processreceipt`.

## When to Use
Use this skill whenever the user asks about: **monetization, robux, gamepass, dev product, processreceipt, shop, store, purchase, egg odds, subscription**.

## Production Engineering Rules
- Assign `MarketplaceService.ProcessReceipt` ONCE in a single dedicated server script (multiple assignments silently overwrite each other!).
- Guarantee strict idempotency: store granted `receiptInfo.PurchaseId` inside the player's DataStore profile BEFORE returning `Enum.ProductPurchaseDecision.PurchaseGranted`; if save fails, return `NotProcessedYet` so Roblox safely retries without losing Robux.
- Never grant GamePass perks from client requests — verify via `MarketplaceService:UserOwnsGamePassAsync(userId, passId)` on the server (cached per session + refreshed on `PromptGamePassPurchaseFinished`).
- For any paid random item (eggs, crates, gacha), display exact legal percentage odds visibly on the purchase UI and comply with regional PolicyService checks (`PolicyService:GetPolicyInfoForPlayerAsync`).
- Validate gifting targets are active players in-server and log every Robux economy transaction via `AnalyticsService:LogEconomyEvent`.

## Standard Execution Workflow
1. Create `MonetizationConfig` mapping ProductIds/GamePassIds to server-side grant handlers.
2. Implement atomic, idempotent `ProcessReceipt` integrated directly with the session-locked DataStore profile.
3. Wire clean client purchase prompts and post-purchase toast/celebration feedback.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
