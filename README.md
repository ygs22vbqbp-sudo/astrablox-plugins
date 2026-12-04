# AstraBlox plugins for Claude Code

Build real Roblox games with Claude Code. These plugins connect Claude to **AstraBlox** (your projects, the
AstraBlox model library and checkpoints) and to the **official Roblox Studio MCP** (the place open in Studio,
Luau, the Creator Store, playtests and screenshots), and teach Claude how to plan, build, script, test and fix a
game from start to finish.

AstraBlox™ is a trademark of AstraBlox. Roblox is a trademark of Roblox Corporation; AstraBlox isn't affiliated
with or endorsed by Roblox.

## Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-builder@astrablox
```

Then add the areas you want. Each one is its own plugin:

| Plugin | What it adds |
| --- | --- |
| `roblox-builder` | **Start here.** The AstraBlox connection and the build loop: brief, look, plan, build, script, interface, playtest, check, fix, report. |
| `roblox-ui` | HUDs, shops, inventories, menus, settings and loading screens that work on PC, phone and console |
| `roblox-worlds` | Maps, terrain, biomes and whole worlds |
| `roblox-vfx` | Particles, beams, magic, explosions, weather and lighting looks |
| `roblox-animation` | R15/R6 animations and rigging |
| `roblox-audio` | Music, sound effects and 3D sound placement |
| `roblox-gameplay` | Melee combat, guns, NPCs and bosses, vehicles |
| `roblox-systems` | Saving data, purchases, live events, anti-exploit, Luau structure |
| `roblox-genres` | Obby, tycoon, simulator, horror, RPG, roleplay, dungeons, tower defense |
| `roblox-quality` | Automated playtests and performance |
| `roblox-3d` | Custom 3D models in Blender for Roblox |

```bash
claude plugin install roblox-ui@astrablox
claude plugin install roblox-worlds@astrablox
# ...and so on
```

## Set up

1. **Sign in to AstraBlox.** Start Claude Code, run `/mcp`, choose `astrablox` and sign in with your AstraBlox
   account in the browser. You never paste a key. AstraBlox is in testing, so only approved accounts can sign in.
2. **Connect Roblox Studio** (optional, for building in your own place). In Studio, open **Assistant → … → Manage
   MCP Servers**, turn on **Enable Studio as MCP server**, and under **Quick connect** turn on **Claude Code**. Restart
   Studio and Claude Code.
3. **Check it.** Ask Claude: "Check my AstraBlox connection." It calls `check_connection` and tells you who's signed
   in. If Studio is connected, ask "Which Roblox Studio places can you see?"

Full steps and fixes: [SETUP.md](SETUP.md).

## Use it

```text
/roblox-builder:roblox-builder Make a stylised pet simulator in my open Studio place: 10 pets, an inventory, a shop and trading.
```

```text
/roblox-builder:roblox-builder In a new AstraBlox project, build a lava obby with 15 stages and checkpoints.
```

Claude asks a few questions first (style, features), plays back a short brief, then builds, playtests and reports
what it checked.

## Credits

Looking at your projects is free. Building in an AstraBlox project (`apply_changes`) and generating assets with
AstraBlox use your AstraBlox credits, the same credits as the rest of AstraBlox. When you run out, Claude tells you
and stops; top up on [astrablox.one](https://astrablox.one/profile). Roblox Studio's own tools are Roblox's and
don't use AstraBlox credits.

## Update or remove

```bash
claude plugin marketplace update astrablox
claude plugin update roblox-builder@astrablox
claude plugin uninstall roblox-builder@astrablox
```

Claude Code doesn't auto-update third-party marketplaces by default. To turn it on, open `/plugin`, go to
**Marketplaces**, pick `astrablox` and choose **Enable auto-update**.

## License

Free to use: install these plugins and use them, their skills and their scripts to build your own Roblox games,
including games you publish or sell. The games you make are yours.

Not allowed: copying the plugins, skills, references or scripts into another plugin, skill pack, template, course or
product, or republishing them as your own, without written permission from AstraBlox. Forks are only for sending
fixes back here. Copies that break these terms are taken down. The full terms are in [LICENSE](LICENSE).

## Privacy

The `roblox-builder` plugin connects to `https://astrablox.one/mcp` with your AstraBlox sign-in. See the
[AstraBlox privacy policy](https://astrablox.one/privacy). The Roblox Studio connection runs on your computer and
goes to Roblox, not AstraBlox.
