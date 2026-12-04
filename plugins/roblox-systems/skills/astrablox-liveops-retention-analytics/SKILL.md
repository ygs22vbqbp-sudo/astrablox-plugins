---
name: astrablox-liveops-retention-analytics
description: Complete Roblox retention & telemetry: 7-day login streaks with grace period, playtime session gifts, secure promo codes, weekend 2X events, AnalyticsService funnels/economy, and ConfigService flags.
---

# LiveOps Retention, Daily Rewards, Codes & AnalyticsService

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-liveops-retention-analytics`.

## When to Use
Use this skill whenever the user asks about: **liveops, retention, daily reward, streak, codes, promo code, analytics, funnel, onboarding, ab test, event**.

## Production Engineering Rules
- Build 7-day daily login streaks with a forgiving 36-48h UTC grace window stored in DataStore so players aren't unfairly punished by timezones.
- Implement playtime session reward chests (`5m`, `15m`, `30m`, `60m`) tracked strictly by server `os.clock()` per session.
- Validate promo codes strictly on the server against uppercase normalized keys, expiration timestamps, and per-player `RedeemedCodes` set in DataStore.
- Instrument genuine Roblox `AnalyticsService` telemetry: `LogOnboardingFunnelStepEvent`, `LogFunnelStepEvent`, `LogEconomyEvent`, and `LogProgressionEvent` (respecting rate budgets).
- Design first-60-seconds onboarding (FTUE) with clear visual guidance, zero wall-of-text tutorials, and immediate core-loop reward.

## Standard Execution Workflow
1. Add `DailyReward`, `PlaytimeGift`, and `CodeRedemption` data fields to player DataStore schema.
2. Build server handlers + `AnalyticsService` funnel hooks.
3. Build clean notification-badged Daily Rewards, Session Gifts, and Codes UI menus.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
