# roblox-quality

Roblox testing and performance: automated playtests, finding errors, lag, memory and mobile performance.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-quality@astrablox
```

## Skills

- **astrablox-automated-studio-playtesting**: Disciplined Roblox QA & automated verification: Luau static checks, runtime error/console audits, spatial grounded-part checks, combat/economy smoke tests, and clean Studio rollback verification.
- **astrablox-performance-streaming-mobile**: Diagnose and eliminate lag, frame drops, memory leaks, and StreamingEnabled bugs: MicroProfiler budgets, draw-call reduction, collision tuning, atomic streaming models, and mobile touch ergonomics.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-quality:astrablox-automated-studio-playtesting`. Skills that come with scripts need Python 3 on your computer.
