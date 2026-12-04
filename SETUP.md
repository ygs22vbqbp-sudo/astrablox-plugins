# Setup and troubleshooting

## 1. Install

```bash
claude plugin marketplace add ygs22vbqbp-sudo/astrablox-plugins
claude plugin install roblox-builder@astrablox
```

If you added AstraBlox by hand before (`claude mcp add ... astrablox ...`), remove that entry first so you don't get
two AstraBlox connections:

```bash
claude mcp remove astrablox
```

## 2. Sign in to AstraBlox

1. Start Claude Code and run `/mcp`.
2. Choose **astrablox** → **Authenticate**. Your browser opens astrablox.one.
3. Sign in with Discord (and your 2FA code if you turned it on), then approve Claude Code.
4. Back in Claude Code, ask: "Check my AstraBlox connection."

You never paste a key: Claude Code keeps the sign-in it gets from AstraBlox and refreshes it. To disconnect, remove
the app on astrablox.one/profile (AI connections) or run `/mcp` and log out.

**Only approved accounts can sign in while AstraBlox is in testing.** If the sign-in page says your account isn't
approved yet, join the waitlist on astrablox.one.

## 3. Connect Roblox Studio (optional)

Needed only for building in a place open in Roblox Studio. Roblox's official guide:
<https://create.roblox.com/docs/studio/mcp>.

1. In Roblox Studio, open **Assistant**.
2. Click **…** → **Manage MCP Servers** and turn on **Enable Studio as MCP server**.
3. Under **Quick connect**, turn on **Claude Code**. (If Claude Code isn't listed, install it, then restart Studio.)
4. Look for the green dot next to **Enable Studio as MCP server**, then restart Studio and Claude Code.
5. Ask Claude: "Which Roblox Studio places can you see?"

If Quick connect isn't there, add the server by hand:

- Windows: `claude mcp add --scope user Roblox_Studio -- cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat`
- Mac: `claude mcp add --scope user Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`

Only connect apps you trust: anything connected to Studio can read and change your open places.

## 4. Fixes

| Problem | Fix |
| --- | --- |
| No AstraBlox tools in `/mcp` | Run `/mcp`, pick `astrablox`, Authenticate. Then start a new session. |
| "Account not approved" on sign-in | AstraBlox is in testing; ask to be added as a tester. |
| AstraBlox says you're out of credits | Top up on astrablox.one/profile. Reading projects still works. |
| No Roblox Studio tools | Turn on **Enable Studio as MCP server** and **Quick connect → Claude Code** in Studio, restart both. |
| Claude edits the wrong Studio window | Ask it to list Studio places and pick by place ID; it passes that `studio_id` on every call. |
| A Studio call hangs | After about three minutes, stop it. Claude checks the place before retrying. |
| Scripts in a free model | Claude scans every inserted model and removes suspicious scripts; it tells you what it removed. |

## 5. Remove

```bash
claude plugin uninstall roblox-builder@astrablox
```

Removing the plugin doesn't turn off Studio's MCP server; switch it off in Studio's **Manage MCP Servers**.
