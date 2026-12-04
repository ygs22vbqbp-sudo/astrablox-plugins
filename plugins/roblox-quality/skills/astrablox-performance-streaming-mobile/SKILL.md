---
name: astrablox-performance-streaming-mobile
description: Diagnose and eliminate lag, frame drops, memory leaks, and StreamingEnabled bugs: MicroProfiler budgets, draw-call reduction, collision tuning, atomic streaming models, and mobile touch ergonomics.
---

# 60 FPS Mobile Optimization & StreamingEnabled Mastery

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-performance-streaming-mobile`.

## When to Use
Use this skill whenever the user asks about: **performance, lag, fps, optimize, memory leak, streaming, streamingenabled, mobile, crash, draw call**.

## Production Engineering Rules
- Audit and minimize physics/rendering cost: anchor static geometry, disable `CanTouch` and `CanQuery` on pure decorative parts, disable `CastShadow` on small foliage/props, and use `CollisionFidelity = Box/Hull` wherever exact mesh collision isn't walked inside.
- Make all client scripts 100% `StreamingEnabled`-safe: use `WaitForChild(name, timeout)` or `CollectionService` signals, set `ModelStreamingMode = Atomic` on interactive props/vehicles/NPCs, and never assume distant Workspace children exist at startup.
- Eliminate memory leaks: disconnect connections on `Destroying`/`PlayerRemoving`, avoid unbounded history tables, and never spin `while true do task.wait() end` loops per individual part (batch inside a single manager loop).
- Batch frequent server-to-client replication (delta updates, `UnreliableRemoteEvent` for fast cosmetic FX/positions, `buffer` packing for high-frequency streams).
- Target mobile-friendly budgets: `< 300` active draw calls in view, crisp touch controls with generous hit targets (`>= 48px`), and low particle overdraw.

## Standard Execution Workflow
1. Audit Workspace parts for unanchored clutter, excessive `PreciseConvexDecomposition`, and shadow spam.
2. Audit scripts for `Heartbeat` loops, leaked connections, and `StreamingEnabled` nil-indexing risks.
3. Apply batched updates, atomic model streaming modes, and verify smooth 60 FPS frame budget.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
