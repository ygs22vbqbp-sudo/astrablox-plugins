---
name: astrablox-automated-studio-playtesting
description: Disciplined Roblox QA & automated verification: Luau static checks, runtime error/console audits, spatial grounded-part checks, combat/economy smoke tests, and clean Studio rollback verification.
---

# Automated Studio Playtesting, Verification & QA

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-automated-studio-playtesting`.

## When to Use
Use this skill whenever the user asks about: **test, playtest, debug, fix bug, verify, audit, error, broken, qa, unit test**.

## Production Engineering Rules
- Never declare a Roblox feature finished without verifying: 1) Zero Luau syntax/type errors, 2) Zero infinite yields (`WaitForChild` missing targets), 3) Zero runtime exceptions in Server/Client Studio Output, 4) Zero floating/unanchored map parts.
- Reproduce bugs systematically: inspect exact stack trace & line number, check Client vs Server RunContext & replication boundaries, isolate root cause before patching, and verify the fix end-to-end.
- Verify every RemoteEvent, DataStore load/save, combat hit, shop purchase, and UI button across both PC and simulated Mobile viewport sizes.
- Keep every Studio mutation cleanly grouped for instant Undo/Rollback in case the creator wants to iterate.

## Standard Execution Workflow
1. Run static script & hierarchy inspection across modified services and Workspace models.
2. Verify runtime initialization, remote security, and core gameplay loop execution in Studio.
3. Report concrete verification evidence and any remaining edge cases transparently.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
