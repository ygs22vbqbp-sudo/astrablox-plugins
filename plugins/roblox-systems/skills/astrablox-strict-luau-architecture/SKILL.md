---
name: astrablox-strict-luau-architecture
description: Write production --!strict Luau with clean Server/Client/Shared separation, RunContext, service/controller bootstrapper, task library, CollectionService tags, and leak-free cleanup.
---

# Modern Strict Luau & Scalable Roblox Game Architecture

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-strict-luau-architecture`.

## When to Use
Use this skill whenever the user asks about: **script, luau, architecture, module, framework, service, controller, clean code, refactor, strict**.

## Production Engineering Rules
- Always start scripts with `--!strict` (or `--!nonstrict` only when interfacing with untyped dynamic instances) and use modern Luau syntax: `task.wait`, `task.spawn`, `task.defer`, `task.delay`, string interpolation `` `text {var}` ``, and `if ... then ... else ...` expressions.
- Never use deprecated APIs (`wait()`, `spawn()`, `delay()`, `BodyVelocity`, `BodyGyro`, `BodyPosition`, `Humanoid:LoadAnimation()`). Use `Animator:LoadAnimation()`, `LinearVelocity`, `AlignOrientation`, `UserInputService`, and `TextChatService`.
- Enforce clean boundaries: Server logic in `ServerScriptService`, shared configs/types/modules/remotes in `ReplicatedStorage`, client controllers in `StarterPlayer.StarterPlayerScripts` or `StarterGui`.
- Use `CollectionService` tags + `GetInstanceAddedSignal` / `GetInstanceRemovedSignal` instead of duplicating scripts inside hundreds of Workspace parts.
- Track every `RBXScriptConnection`, thread, and temporary instance in a per-player or per-entity cleanup list (`Janitor`/`Trove` pattern) cleaned on `PlayerRemoving` / `Destroying`.

## Standard Execution Workflow
1. Design shared typed contracts & configuration tables in `ReplicatedStorage.Shared`.
2. Build server-authoritative service modules in `ServerScriptService.Services` initialized by a deterministic bootstrapper.
3. Build responsive client controllers in `StarterPlayerScripts.Controllers` that send intents and render state updates.
4. Validate zero Luau syntax/type errors and zero memory leaks on player leave/respawn.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.
