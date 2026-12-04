# roblox-builder

The core AstraBlox plugin for Claude Code. It connects Claude to your AstraBlox account at
`https://astrablox.one/mcp` and teaches it to build Roblox games end to end, together with the official Roblox Studio
MCP that you turn on inside Roblox Studio.

## What's inside

- **AstraBlox connection** (`.mcp.json`): projects, places, scripts, the AstraBlox model library, building with
  checkpoints, and undo. You sign in with your AstraBlox account; there's no key to paste.
- **The `roblox-builder` skill**: the build loop (brief → look → plan → assets → build → scripts → interface →
  playtest → check → fix → report), real-world scale, safe use of free models, and the checks to run before saying a
  game works.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-builder@astrablox
```

Run `/mcp`, choose `astrablox` and sign in. To build in your own Roblox Studio place too, turn on Studio's MCP server
and its Quick connect for Claude Code (see the repository's SETUP.md).

## Try it

```text
/roblox-builder:roblox-builder Check my AstraBlox connection, then build a small forest island in a new project.
```

Add the area plugins (`roblox-ui`, `roblox-worlds`, `roblox-vfx` and more) for deeper help in each part of a game.

Building in an AstraBlox project and generating assets use AstraBlox credits; looking is free.
