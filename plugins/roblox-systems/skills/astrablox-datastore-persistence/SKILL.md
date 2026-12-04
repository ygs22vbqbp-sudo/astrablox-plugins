---
name: astrablox-datastore-persistence
description: Production DataStoreService persistence with UpdateAsync session locking, exponential retry backoff, BindToClose flush, schema versioning, OrderedDataStore leaderboards, and MemoryStore queues.
---

# Zero-Data-Loss DataStores, Session Locking & Leaderboards

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-datastore-persistence`.

## When to Use
Use this skill whenever the user asks about: **datastore, save, data, persistence, profile, leaderboard, ordereddatastore, memorystore, inventory save, stats**.

## Production Engineering Rules
- Always use `DataStore:UpdateAsync()` (never raw `SetAsync()` for player profiles) with a session-lock token (`JobId` + timestamp) so two servers never overwrite or duplicate player items during teleport/rejoin.
- Wrap every DataStore call in `pcall` with bounded exponential backoff retries (`3-5` tries) and clear load-failure state (kick or read-only mode — NEVER overwrite a failed load with blank default data!).
- Include `SchemaVersion` in saved tables and write idempotent migration functions (`v1 -> v2 -> v3`) that backfill missing fields safely.
- Run periodic autosaves (every 120-180s staggered across players), save on `PlayerRemoving`, and flush all active profiles cleanly inside `game:BindToClose()` (yielding cleanly in live servers).
- Use `OrderedDataStore` with integer-encoded values (`math.floor`) and cached refresh intervals (`>= 60s`) for global leaderboards.

## Standard Execution Workflow
1. Define typed default player profile schema + versioned migration helper.
2. Implement session-locked `LoadProfile`, `MutateProfile`, `SaveProfile`, and `ReleaseProfile` lifecycle.
3. Connect `PlayerAdded`, `PlayerRemoving`, staggered autosave loop, and `BindToClose` shutdown flush.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
