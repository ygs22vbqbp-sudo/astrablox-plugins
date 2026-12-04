# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Write Roblox model files (.rbxmx, Roblox XML) from Python.

Studio opens them with right-click > Insert from File (or drag the file into the viewport). Property names and enum
values follow Roblox's API dump (roblox_enums.json next to this file).

    from rbxmx import *
    root = Inst("Model", "Fireball")
    p = root.add(Inst("Part", "Root", Anchored=True, CanCollide=False, Transparency=1.0, size=V3(1, 1, 1)))
    a = p.add(Inst("Attachment", "Core"))
    a.add(Inst("ParticleEmitter", "Glow", Rate=40.0, Lifetime=NR(0.3, 0.5), Size=NS([(0, 2), (1, 0)]),
               Color=CS([(0, (1, 0.6, 0.2)), (1, (1, 0.2, 0))]), Shape=Enum("ParticleEmitterShape", "Sphere")))
    write("Fireball.rbxmx", [root])
"""
import json, math, os
from xml.sax.saxutils import escape

_ENUMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "roblox_enums.json")))


def _f(v):
    s = repr(float(v))
    return s[:-2] if s.endswith(".0") else s


class V3:
    def __init__(self, x, y, z): self.v = (x, y, z)
    def xml(self, n): return f'<Vector3 name="{n}"><X>{_f(self.v[0])}</X><Y>{_f(self.v[1])}</Y><Z>{_f(self.v[2])}</Z></Vector3>'


class V2:
    def __init__(self, x, y): self.v = (x, y)
    def xml(self, n): return f'<Vector2 name="{n}"><X>{_f(self.v[0])}</X><Y>{_f(self.v[1])}</Y></Vector2>'


class C3:
    """Colour with 0-1 channels (or pass a hex string like "#ff8800")."""
    def __init__(self, r, g=None, b=None):
        if isinstance(r, str):
            h = r.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        self.v = (r, g, b)
    def xml(self, n): return f'<Color3 name="{n}"><R>{_f(self.v[0])}</R><G>{_f(self.v[1])}</G><B>{_f(self.v[2])}</B></Color3>'


class C3u8(C3):
    """Part colour (serialised as Color3uint8, named Color3uint8)."""
    def xml(self, n):
        r, g, b = (max(0, min(255, round(c * 255))) for c in self.v)
        return f'<Color3uint8 name="{n}">{(0xFF000000 | (r << 16) | (g << 8) | b)}</Color3uint8>'


class CF:
    """CFrame from a position and optional rotation in degrees (X, Y, Z applied as Roblox's CFrame.Angles: X then Y then Z),
    or a full 3x3 rotation matrix (rows)."""
    def __init__(self, pos=(0, 0, 0), rot=(0, 0, 0), matrix=None):
        self.p = pos
        if matrix is None:
            rx, ry, rz = (math.radians(a) for a in rot)
            cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
            X = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]; Y = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]; Z = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
            mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
            matrix = mul(mul(X, Y), Z)
        self.m = matrix
    def xml(self, n):
        m = self.m
        parts = [f"<X>{_f(self.p[0])}</X><Y>{_f(self.p[1])}</Y><Z>{_f(self.p[2])}</Z>"]
        for i in range(3):
            for j in range(3):
                parts.append(f"<R{i}{j}>{_f(round(m[i][j], 7))}</R{i}{j}>")
        return f'<CoordinateFrame name="{n}">{"".join(parts)}</CoordinateFrame>'


class NS:
    """NumberSequence from [(time, value), ...] or [(time, value, envelope), ...]; time 0..1. A single number = constant."""
    def __init__(self, keys):
        if isinstance(keys, (int, float)): keys = [(0, keys), (1, keys)]
        self.k = [(k[0], k[1], k[2] if len(k) > 2 else 0) for k in keys]
    def xml(self, n): return f'<NumberSequence name="{n}">{" ".join(f"{_f(t)} {_f(v)} {_f(e)}" for t, v, e in self.k)} </NumberSequence>'


class CS:
    """ColorSequence from [(time, colour), ...] where colour is (r, g, b) 0-1 or "#hex". A single colour = constant."""
    def __init__(self, keys):
        if isinstance(keys, (str, tuple)) and not (isinstance(keys, tuple) and isinstance(keys[0], (tuple, list))): keys = [(0, keys), (1, keys)]
        self.k = [(t, C3(*c).v if isinstance(c, (tuple, list)) else C3(c).v) for t, c in keys]
    def xml(self, n): return f'<ColorSequence name="{n}">{" ".join(f"{_f(t)} {_f(c[0])} {_f(c[1])} {_f(c[2])} 0" for t, c in self.k)} </ColorSequence>'


class NR:
    def __init__(self, lo, hi=None): self.v = (lo, lo if hi is None else hi)
    def xml(self, n): return f'<NumberRange name="{n}">{_f(self.v[0])} {_f(self.v[1])} </NumberRange>'


class Enum:
    def __init__(self, enum, item):
        if enum not in _ENUMS or item not in _ENUMS[enum]:
            raise ValueError(f"Unknown enum {enum}.{item}")
        self.enum, self.item, self.v = enum, item, _ENUMS[enum][item]
    def xml(self, n): return f'<token name="{n}">{self.v}</token>'


class Content:
    def __init__(self, url): self.url = url or ""
    def xml(self, n): return f'<Content name="{n}"><url>{escape(self.url)}</url></Content>' if self.url else f'<Content name="{n}"><null></null></Content>'


class Ref:
    def __init__(self, inst): self.inst = inst
    def xml(self, n): return f'<Ref name="{n}">{self.inst.ref if self.inst else "null"}</Ref>'


class Source:
    """Script source (ProtectedString)."""
    def __init__(self, code): self.code = code
    def xml(self, n): return f'<ProtectedString name="{n}"><![CDATA[{self.code.replace("]]>", "]]]]><![CDATA[>")}]]></ProtectedString>'


_counter = [0]


class Inst:
    def __init__(self, cls, name=None, **props):
        _counter[0] += 1
        self.cls, self.ref, self.props, self.children = cls, f"RBX{_counter[0]:08X}", dict(props), []
        self.props["Name"] = name or cls

    def add(self, child):
        self.children.append(child); return child

    def set(self, **props):
        self.props.update(props); return self

    def find(self, name):
        for c in self.children:
            if c.props.get("Name") == name: return c
            f = c.find(name)
            if f: return f
        return None

    def _prop(self, n, v):
        if hasattr(v, "xml"): return v.xml(n)
        if isinstance(v, bool): return f'<bool name="{n}">{"true" if v else "false"}</bool>'
        if isinstance(v, int): return f'<int name="{n}">{v}</int>'
        if isinstance(v, float): return f'<float name="{n}">{_f(v)}</float>'
        if isinstance(v, str): return f'<string name="{n}">{escape(v)}</string>'
        raise TypeError(f"{self.cls}.{n}: can't write {type(v).__name__}")

    def xml(self, depth=1):
        pad = "  " * depth
        props = "".join(f"\n{pad}    {self._prop(n, v)}" for n, v in self.props.items())
        kids = "".join("\n" + c.xml(depth + 1) for c in self.children)
        return f'{pad}<Item class="{self.cls}" referent="{self.ref}">\n{pad}  <Properties>{props}\n{pad}  </Properties>{kids}\n{pad}</Item>'


def write(path, roots):
    body = "\n".join(r.xml() for r in roots)
    text = ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">\n' + body + "\n</roblox>\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path
