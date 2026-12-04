# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Check Luau with Roblox's API types (luau-lsp). Also pulls every Script/LocalScript/ModuleScript out of .rbxmx files.

    python check_luau.py file.luau model.rbxmx ...   [--tools DIR]

Downloads luau-lsp and Roblox's type definitions into --tools (default ~/.astrablox/luau) the first time (GitHub).
Exit code 0 = no errors. Warnings (lints) are printed but don't fail.
"""
import argparse, io, os, platform, re, subprocess, sys, tempfile, urllib.request, zipfile
import xml.etree.ElementTree as ET

LSP = {"Linux": "luau-lsp-linux-x86_64.zip", "Darwin": "luau-lsp-macos.zip", "Windows": "luau-lsp-win64.zip"}
DEFS = "https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/scripts/globalTypes.d.luau"


def tools(d):
    os.makedirs(d, exist_ok=True)
    exe = os.path.join(d, "luau-lsp.exe" if platform.system() == "Windows" else "luau-lsp")
    if not os.path.exists(exe):
        url = "https://github.com/JohnnyMorganz/luau-lsp/releases/latest/download/" + LSP[platform.system()]
        zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url).read())).extractall(d)
        os.chmod(exe, 0o755)
    defs = os.path.join(d, "globalTypes.d.luau")
    if not os.path.exists(defs):
        open(defs, "wb").write(urllib.request.urlopen(DEFS).read())
    return exe, defs


def scripts_from_rbxmx(path, out_dir):
    files = []
    root = ET.parse(path).getroot()
    for item in root.iter("Item"):
        if item.get("class") not in ("Script", "LocalScript", "ModuleScript"): continue
        props = item.find("Properties")
        name = (props.findtext("string[@name='Name']") or item.get("class")).replace("/", "_")
        src = props.findtext("ProtectedString[@name='Source']") or ""
        p = os.path.join(out_dir, f"{os.path.splitext(os.path.basename(path))[0]}__{name}.luau")
        open(p, "w").write(src); files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("files", nargs="+"); ap.add_argument("--tools", default=os.path.expanduser("~/.astrablox/luau"))
    a = ap.parse_args()
    exe, defs = tools(a.tools)
    tmp = tempfile.mkdtemp(); targets = []
    for f in a.files:
        targets += scripts_from_rbxmx(f, tmp) if f.endswith(".rbxmx") else [f]
    r = subprocess.run([exe, "analyze", f"--definitions={defs}", "--platform=roblox", *targets], capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l and not l.startswith("[INFO]")]
    errors = [l for l in lines if re.search(r"\): (TypeError|SyntaxError)", l)]
    for l in lines: print(l)
    print(f"checked {len(targets)} script(s): {len(errors)} error(s), {len(lines) - len(errors)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
