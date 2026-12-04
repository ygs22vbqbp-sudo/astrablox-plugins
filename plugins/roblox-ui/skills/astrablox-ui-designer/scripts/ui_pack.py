# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Pack the AstraUI kit into files that install it in a Roblox place.

    python ui_pack.py --out build                                   # everything: HUD, shop, inventory, settings, menu, loading
    python ui_pack.py --out build --screens hud,shop,settings --game "Lava Tycoon" --accent "#ff6a3d"

Writes:
  AstraUI_install.luau   paste into Studio's command bar (View > Command Bar) and press Enter: creates every script in
                         the right service. Existing AstraUI scripts are kept and the new ones are named *_new, never
                         overwritten.
  AstraUI.rbxmx          the same scripts as a model (Insert from File); move the folders into the services named on them.
  AstraUI_ops.json       the same scripts as Studio Web operations (upsert_script) for KING.
  sourcemap.json         lets luau-lsp follow the kit's requires when you check it.
Then it type-checks every script with check_luau.py (luau-lsp and Roblox's types) unless --no-check.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(HERE), "kit")
sys.path.insert(0, HERE)
from rbxmx import Inst, Source, write  # noqa: E402

# file -> (service path, instance name, class)
FILES = {
    "UIKit.luau": ("ReplicatedStorage/AstraUI", "UIKit", "ModuleScript"),
    "Net.luau": ("ReplicatedStorage/AstraUI", "Net", "ModuleScript"),
    "Catalog.luau": ("ReplicatedStorage/AstraUI", "Catalog", "ModuleScript"),
    "PlayerData.luau": ("ServerScriptService/AstraUI", "PlayerData", "ModuleScript"),
    "Shop.server.luau": ("ServerScriptService/AstraUI", "Shop", "Script"),
    "Inventory.server.luau": ("ServerScriptService/AstraUI", "Inventory", "Script"),
    "Settings.server.luau": ("ServerScriptService/AstraUI", "Settings", "Script"),
    "HUD.client.luau": ("StarterPlayer/StarterPlayerScripts/AstraUI", "HUD", "LocalScript"),
    "Shop.client.luau": ("StarterPlayer/StarterPlayerScripts/AstraUI", "Shop", "LocalScript"),
    "Inventory.client.luau": ("StarterPlayer/StarterPlayerScripts/AstraUI", "Inventory", "LocalScript"),
    "Settings.client.luau": ("StarterPlayer/StarterPlayerScripts/AstraUI", "Settings", "LocalScript"),
    "MainMenu.client.luau": ("StarterPlayer/StarterPlayerScripts/AstraUI", "MainMenu", "LocalScript"),
    "Loading.client.luau": ("ReplicatedFirst", "AstraUILoading", "LocalScript"),
}
CORE = ["UIKit.luau", "Net.luau", "Catalog.luau", "PlayerData.luau"]
SCREENS = {
    "hud": ["HUD.client.luau"],
    "shop": ["Shop.server.luau", "Shop.client.luau"],
    "inventory": ["Inventory.server.luau", "Inventory.client.luau"],
    "settings": ["Settings.server.luau", "Settings.client.luau"],
    "menu": ["MainMenu.client.luau"],
    "loading": ["Loading.client.luau"],
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def customise(name, src, args):
    if args.game and name in ("MainMenu.client.luau", "Loading.client.luau"):
        src = src.replace('local GAME_NAME = "My Game" -- change me', f'local GAME_NAME = {json.dumps(args.game)}')
    if args.tagline and name == "MainMenu.client.luau":
        src = src.replace('local TAGLINE = "Build, battle, collect."', f"local TAGLINE = {json.dumps(args.tagline)}")
    if args.accent:
        r, g, b = hex_to_rgb(args.accent)
        if name == "UIKit.luau":
            src = src.replace("Accent = Color3.fromRGB(124, 92, 255),", f"Accent = Color3.fromRGB({r}, {g}, {b}),")
            src = src.replace("bg2 = Color3.fromRGB(98, 70, 230)", f"bg2 = Color3.fromRGB({int(r * .8)}, {int(g * .8)}, {int(b * .8)})")
        if name == "Loading.client.luau":
            src = src.replace("local ACCENT = Color3.fromRGB(124, 92, 255)", f"local ACCENT = Color3.fromRGB({r}, {g}, {b})")
    return src


def long_string(s):
    level = 0
    while ("]" + "=" * level + "]") in s:
        level += 1
    eq = "=" * level
    return f"[{eq}[\n{s}]{eq}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build")
    ap.add_argument("--screens", default="hud,shop,inventory,settings,menu,loading")
    ap.add_argument("--game", default="")
    ap.add_argument("--tagline", default="")
    ap.add_argument("--accent", default="", help='primary colour, e.g. "#ff6a3d"')
    ap.add_argument("--no-check", action="store_true")
    args = ap.parse_args()

    wanted = [s.strip().lower() for s in args.screens.split(",") if s.strip()]
    bad = [s for s in wanted if s not in SCREENS]
    if bad:
        sys.exit(f"Unknown screen(s): {', '.join(bad)}. Pick from: {', '.join(SCREENS)}")
    if any(s in wanted for s in ("shop", "inventory", "settings")) and "hud" not in wanted:
        print("Note: without the HUD there are no on-screen buttons; the keys (B, G, P) still open the screens.")
    files = CORE + [f for s in wanted for f in SCREENS[s]]
    os.makedirs(args.out, exist_ok=True)

    sources = {}
    for f in files:
        sources[f] = customise(f, open(os.path.join(KIT, f), encoding="utf-8").read(), args)

    # 1) command-bar installer
    lines = [
        "-- AstraUI installer: paste into View > Command Bar and press Enter. Creates the kit's scripts; never overwrites.",
        "local function at(path)",
        "\tlocal node = game",
        "\tfor part in string.gmatch(path, \"[^/]+\") do",
        "\t\tlocal nxt = node:FindFirstChild(part)",
        "\t\tif not nxt then",
        "\t\t\tlocal ok, svc = pcall(function() return game:GetService(part) end)",
        "\t\t\tif node == game and ok and svc then nxt = svc else nxt = Instance.new(\"Folder\"); nxt.Name = part; nxt.Parent = node end",
        "\t\tend",
        "\t\tnode = nxt",
        "\tend",
        "\treturn node",
        "end",
        "local made, renamed = 0, 0",
        "local function put(path, name, className, source)",
        "\tlocal parent = at(path)",
        "\tlocal finalName = name",
        "\tif parent:FindFirstChild(name) then finalName = name .. \"_new\"; renamed += 1 end",
        "\tlocal s = Instance.new(className)",
        "\ts.Name = finalName",
        "\ts.Source = source",
        "\ts.Parent = parent",
        "\tmade += 1",
        "end",
        "local ChangeHistoryService = game:GetService(\"ChangeHistoryService\")",
        "local rec = ChangeHistoryService:TryBeginRecording(\"Install AstraUI\")",
    ]
    for f in files:
        path, name, cls = FILES[f]
        lines.append(f'put({json.dumps(path)}, {json.dumps(name)}, {json.dumps(cls)}, {long_string(sources[f])})')
    lines += [
        "if rec then ChangeHistoryService:FinishRecording(rec, Enum.FinishRecordingOperation.Commit) end",
        'print(string.format("AstraUI: added %d scripts%s. Press Play to try it.", made, renamed > 0 and (" (" .. renamed .. " named *_new because a script with that name already exists)") or ""))',
    ]
    open(os.path.join(args.out, "AstraUI_install.luau"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    # 2) model file: one folder per destination
    folders = {}
    roots = []
    for f in files:
        path, name, cls = FILES[f]
        if path not in folders:
            folder = Inst("Folder", path.replace("/", " > "))
            folders[path] = folder
            roots.append(folder)
        folders[path].add(Inst(cls, name, Source=Source(sources[f])))
    write(os.path.join(args.out, "AstraUI.rbxmx"), roots)

    # 3) Studio Web operations
    ops = []
    for f in files:
        path, name, cls = FILES[f]
        parent = path.replace("/", ".")
        ops.append({"op": "upsert_script", "parent": parent, "name": name, "className": cls, "source": sources[f]})
    json.dump({"ops": ops}, open(os.path.join(args.out, "AstraUI_ops.json"), "w"), indent=1)

    # 4) sourcemap for luau-lsp, and the check
    def node(name, cls, children=None, path=None):
        n = {"name": name, "className": cls}
        if path:
            n["filePaths"] = [path]
        if children:
            n["children"] = children
        return n
    tree = {}
    for f in files:
        path, name, cls = FILES[f]
        cur = tree
        for part in path.split("/"):
            cur = cur.setdefault(part, {})
        cur[name] = (cls, os.path.join(args.out, "src", f))
    os.makedirs(os.path.join(args.out, "src"), exist_ok=True)
    for f in files:
        open(os.path.join(args.out, "src", f), "w", encoding="utf-8").write(sources[f])

    def build(d):
        out = []
        for k, v in d.items():
            if isinstance(v, tuple):
                out.append(node(k, v[0], path=os.path.abspath(v[1])))
            else:
                svc = k if k in ("ReplicatedStorage", "ServerScriptService", "StarterPlayer", "ReplicatedFirst") else None
                out.append(node(k, svc or ("StarterPlayerScripts" if k == "StarterPlayerScripts" else "Folder"), build(v)))
        return out
    smap = node("Game", "DataModel", build(tree))
    json.dump(smap, open(os.path.join(args.out, "sourcemap.json"), "w"), indent=1)

    print(f"Packed {len(files)} scripts for: {', '.join(wanted)}")
    for f in files:
        path, name, cls = FILES[f]
        print(f"  {path.replace('/', '.')}.{name}  ({cls}, {len(sources[f].splitlines())} lines)")
    if not args.no_check:
        src = [os.path.join(args.out, "src", f) for f in files]
        r = subprocess.run([sys.executable, os.path.join(HERE, "check_luau.py"), *src], capture_output=True, text=True)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if "Unknown require" not in l]
        real = [l for l in lines if re.search(r"(Type|Syntax)Error", l)]
        print("Luau check:", "no errors" if not real else f"{len(real)} error(s)")
        for l in real:
            print("  " + l)
        if real:
            sys.exit(1)


if __name__ == "__main__":
    main()
