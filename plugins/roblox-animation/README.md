# roblox-animation

Roblox character animation: R15/R6 KeyframeSequences for attacks, emotes, walk and run cycles, plus rigging.

Part of the AstraBlox plugins for Claude Code. It works on its own, and works best next to `roblox-builder`, which connects AstraBlox and the official Roblox Studio MCP and runs the build loop.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-animation@astrablox
```

## Skills

- **astrablox-animation-studio**: Make real Roblox character animations for R15 or R6 as KeyframeSequences: sword slash combo attacks, punch, kick, ground slam, spell cast, block, dodge, hit reaction, death, walk cycle, run cycle, jump, fall, land, idle, wave, cheer, sit, pick up and custom moves. Writes the .rbxmx animation, a Studio MCP build script, a play-test script, key-pose previews and checks (joint limits, snaps, loop seams, feet through the floor, foot sliding). Use for any Roblox animation request, including left-handed (mirror) or R6 versions.
- **astrablox-r6-r15-animation-rigging**: Master Roblox R6/R15 Motor6D rigging, KeyframeSequence & AnimationTrack priorities, Animation Events/Markers, weapon hand sockets, Dynamic Heads FACS lip-sync, and procedural IK.

Skills load by themselves when the work matches, or call one by name, for example `/roblox-animation:astrablox-animation-studio`. Skills that come with scripts need Python 3 on your computer.
