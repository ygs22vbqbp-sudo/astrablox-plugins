# roblox-systems

Roblox game systems: saving data, purchases, live events and analytics, anti-exploit networking and clean Luau structure.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-systems@astrablox
```

## Skills

- **astrablox-datastore-persistence**: Production DataStoreService persistence with UpdateAsync session locking, exponential retry backoff, BindToClose flush, schema versioning, OrderedDataStore leaderboards, and MemoryStore queues.
- **astrablox-monetization-processreceipt**: Production MarketplaceService implementation: idempotent ProcessReceipt with DataStore receipt ledger, GamePasses, Subscriptions, legal paid-random-item odds disclosure, and gifting.
- **astrablox-liveops-retention-analytics**: Complete Roblox retention & telemetry: 7-day login streaks with grace period, playtime session gifts, secure promo codes, weekend 2X events, AnalyticsService funnels/economy, and ConfigService flags.
- **astrablox-secure-networking-anti-exploit**: Bulletproof RemoteEvent/RemoteFunction validation, NaN/infinity/type guards, rate limiting, cooldowns, atomic economy transactions, reach/noclip/speed anti-cheat, and trade anti-dupe.
- **astrablox-strict-luau-architecture**: Write production --!strict Luau with clean Server/Client/Shared separation, RunContext, service/controller bootstrapper, task library, CollectionService tags, and leak-free cleanup.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-systems:astrablox-datastore-persistence`. Skills that come with scripts need Python 3 on your computer.
