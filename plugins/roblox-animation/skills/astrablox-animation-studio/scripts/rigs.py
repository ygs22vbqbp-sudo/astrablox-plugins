# Copyright (c) 2026 AstraBlox. All rights reserved. Part of the AstraBlox plugins; use is covered by the LICENSE file.
"""Roblox character rigs for authoring and checking animations without Studio.

A KeyframeSequence stores, for every joint, a CFrame that Roblox puts in Motor6D.Transform:
    Part1.CFrame = Part0.CFrame * C0 * Transform * C1:Inverse()
Animations here are written in BODY space: rotations in degrees about the parent part's own axes
(X = right, Y = up, Z = back; Roblox characters face -Z). +X swings a hanging arm or leg forward and up and bends
elbows; -X bends knees and leans the torso forward; +Y turns left; +Z raises the right arm or leg sideways, -Z the left.
to_joint() turns a body-space rotation into the joint-space Transform for that rig: R15 joints have unrotated
C0/C1 (Transform = body rotation), while R6 joints are rotated, so the rotation is conjugated by C0's rotation.

Part sizes and pivots are a standard blocky avatar (about 5.3 studs tall). They drive the preview and the checks;
the Transforms themselves do not depend on them, so animations play on any R15 (or R6) character.
"""
import numpy as np

# ---------------------------------------------------------------------------------------------------------------
# R15: (part, parent part, Motor6D name, pivot in world at rest, part centre at rest, part size)
R15 = [
    ("LowerTorso", "HumanoidRootPart", "Root", (0, 2.55, 0), (0, 2.55, 0), (2, 0.5, 1)),
    ("UpperTorso", "LowerTorso", "Waist", (0, 2.8, 0), (0, 3.6, 0), (2, 1.6, 1)),
    ("Head", "UpperTorso", "Neck", (0, 4.4, 0), (0, 4.98, 0), (1.15, 1.15, 1.15)),
    ("LeftUpperArm", "UpperTorso", "LeftShoulder", (-1.25, 4.1, 0), (-1.5, 3.85, 0), (1, 1.1, 1)),
    ("LeftLowerArm", "LeftUpperArm", "LeftElbow", (-1.5, 3.3, 0), (-1.5, 2.9, 0), (1, 1.0, 1)),
    ("LeftHand", "LeftLowerArm", "LeftWrist", (-1.5, 2.4, 0), (-1.5, 2.22, 0), (1, 0.38, 1)),
    ("RightUpperArm", "UpperTorso", "RightShoulder", (1.25, 4.1, 0), (1.5, 3.85, 0), (1, 1.1, 1)),
    ("RightLowerArm", "RightUpperArm", "RightElbow", (1.5, 3.3, 0), (1.5, 2.9, 0), (1, 1.0, 1)),
    ("RightHand", "RightLowerArm", "RightWrist", (1.5, 2.4, 0), (1.5, 2.22, 0), (1, 0.38, 1)),
    ("LeftUpperLeg", "LowerTorso", "LeftHip", (-0.5, 2.3, 0), (-0.5, 1.8, 0), (1, 1.05, 1)),
    ("LeftLowerLeg", "LeftUpperLeg", "LeftKnee", (-0.5, 1.3, 0), (-0.5, 0.85, 0), (1, 1.0, 1)),
    ("LeftFoot", "LeftLowerLeg", "LeftAnkle", (-0.5, 0.35, 0), (-0.5, 0.17, 0.05), (1, 0.34, 1.1)),
    ("RightUpperLeg", "LowerTorso", "RightHip", (0.5, 2.3, 0), (0.5, 1.8, 0), (1, 1.05, 1)),
    ("RightLowerLeg", "RightUpperLeg", "RightKnee", (0.5, 1.3, 0), (0.5, 0.85, 0), (1, 1.0, 1)),
    ("RightFoot", "RightLowerLeg", "RightAnkle", (0.5, 0.35, 0), (0.5, 0.17, 0.05), (1, 0.34, 1.1)),
]
R15_HRP = ((0, 2.55, 0), (2, 2, 1))

# R6: Motor6D C0/C1 as Roblox ships them (row-major rotation). Pivot = HRP-space position of C0.
_I = np.eye(3)
def _m(*r): return np.array(r, float).reshape(3, 3)
_RS = _m(0, 0, 1, 0, 1, 0, -1, 0, 0); _LS = _m(0, 0, -1, 0, 1, 0, 1, 0, 0); _RJ = _m(-1, 0, 0, 0, 0, 1, 0, 1, 0)
R6 = [   # (part, parent, motor, C0 (pos, rot), C1 (pos, rot), part centre at rest, size)
    ("Torso", "HumanoidRootPart", "RootJoint", ((0, 0, 0), _RJ), ((0, 0, 0), _RJ), (0, 3, 0), (2, 2, 1)),
    ("Head", "Torso", "Neck", ((0, 1, 0), _RJ), ((0, -0.5, 0), _RJ), (0, 4.5, 0), (1.2, 1, 1)),
    ("Left Arm", "Torso", "Left Shoulder", ((-1, 0.5, 0), _LS), ((0.5, 0.5, 0), _LS), (-1.5, 3, 0), (1, 2, 1)),
    ("Right Arm", "Torso", "Right Shoulder", ((1, 0.5, 0), _RS), ((-0.5, 0.5, 0), _RS), (1.5, 3, 0), (1, 2, 1)),
    ("Left Leg", "Torso", "Left Hip", ((-1, -1, 0), _LS), ((-0.5, 1, 0), _LS), (-0.5, 1, 0), (1, 2, 1)),
    ("Right Leg", "Torso", "Right Hip", ((1, -1, 0), _RS), ((0.5, 1, 0), _RS), (0.5, 1, 0), (1, 2, 1)),
]
R6_HRP = ((0, 3, 0), (2, 2, 1))

# Natural ranges in body space (degrees) for the joint-limit check: (x min, x max), (y), (z).
LIMITS_R15 = {
    "LowerTorso": ((-90, 90), (-180, 180), (-60, 60)), "UpperTorso": ((-60, 35), (-60, 60), (-35, 35)),
    "Head": ((-55, 50), (-80, 80), (-40, 40)),
    "LeftUpperArm": ((-80, 190), (-150, 150), (-180, 30)), "RightUpperArm": ((-80, 190), (-150, 150), (-30, 180)),
    "LeftLowerArm": ((0, 150), (-90, 90), (-20, 20)), "RightLowerArm": ((0, 150), (-90, 90), (-20, 20)),
    "LeftHand": ((-80, 80), (-40, 40), (-35, 35)), "RightHand": ((-80, 80), (-40, 40), (-35, 35)),
    "LeftUpperLeg": ((-40, 130), (-50, 50), (-60, 30)), "RightUpperLeg": ((-40, 130), (-50, 50), (-30, 60)),
    "LeftLowerLeg": ((-150, 0), (-20, 20), (-10, 10)), "RightLowerLeg": ((-150, 0), (-20, 20), (-10, 10)),
    "LeftFoot": ((-50, 45), (-25, 25), (-25, 25)), "RightFoot": ((-50, 45), (-25, 25), (-25, 25)),
}
LIMITS_R6 = {"Torso": ((-90, 90), (-180, 180), (-60, 60)), "Head": ((-55, 50), (-80, 80), (-40, 40)),
             "Left Arm": ((-80, 190), (-100, 100), (-180, 30)), "Right Arm": ((-80, 190), (-100, 100), (-30, 180)),
             "Left Leg": ((-40, 130), (-50, 50), (-60, 30)), "Right Leg": ((-40, 130), (-50, 50), (-30, 60))}

# R15 names accepted for R6 so one spec can target both (elbows, knees, hands, feet fold into their limb).
R15_TO_R6 = {"LowerTorso": "Torso", "UpperTorso": "Torso", "Head": "Head", "LeftUpperArm": "Left Arm", "RightUpperArm": "Right Arm",
             "LeftUpperLeg": "Left Leg", "RightUpperLeg": "Right Leg"}


def euler(deg):
    """Body-space rotation from degrees, applied as Roblox's CFrame.Angles(x, y, z) (X, then Y, then Z in parent axes)."""
    x, y, z = np.radians(np.asarray(deg, float))
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return X @ Y @ Z


def to_euler(R):
    """Inverse of euler() (degrees). Of the two equivalent X-Y-Z solutions, returns the one with the smaller angles."""
    a = _to_euler(R)
    b = np.array([a[0] + 180, 180 - a[1], a[2] + 180]); b = (b + 180) % 360 - 180
    return a if np.abs(a).max() <= np.abs(b).max() else b


def _to_euler(R):
    y = np.arcsin(np.clip(R[0, 2], -1, 1))
    if abs(R[0, 2]) < 0.9999:
        x = np.arctan2(-R[1, 2], R[2, 2]); z = np.arctan2(-R[0, 1], R[0, 0])
    else:
        x = np.arctan2(R[2, 1], R[1, 1]); z = 0.0
    return np.degrees([x, y, z])


class Rig:
    def __init__(self, kind="R15"):
        self.kind = kind.upper()
        if self.kind == "R15":
            self.joints = [dict(part=p, parent=pa, motor=m, pivot=np.array(pv, float), center=np.array(c, float), size=np.array(s, float),
                                c0r=_I, c1r=_I) for p, pa, m, pv, c, s in R15]
            self.hrp = R15_HRP; self.limits = LIMITS_R15
        elif self.kind == "R6":
            hc = np.array(R6_HRP[0], float); js = []
            for p, pa, m, (c0p, c0r), (c1p, c1r), c, s in R6:
                parent_c = hc if pa == "HumanoidRootPart" else np.array([x for x in R6 if x[0] == pa][0][5], float)
                js.append(dict(part=p, parent=pa, motor=m, pivot=parent_c + np.array(c0p, float), center=np.array(c, float), size=np.array(s, float),
                               c0r=c0r, c1r=c1r))
            self.joints = js; self.hrp = R6_HRP; self.limits = LIMITS_R6
        else:
            raise ValueError("rig must be R15 or R6")
        self.by = {j["part"]: j for j in self.joints}
        self.parts = [j["part"] for j in self.joints]

    def name(self, n):
        """Accept a part name for this rig, an R15 name on R6, or a few friendly aliases."""
        alias = {"Torso": "UpperTorso" if self.kind == "R15" else "Torso", "Hips": "LowerTorso" if self.kind == "R15" else "Torso",
                 "Root": "LowerTorso" if self.kind == "R15" else "Torso"}
        if n in self.by: return n
        if self.kind == "R6" and n in R15_TO_R6: return R15_TO_R6[n]
        if n in alias and alias[n] in self.by: return alias[n]
        return None

    def to_joint(self, part, R_body, p_body=(0, 0, 0)):
        """Body-space rotation/offset to the joint-space Transform (rotation matrix, position) stored in a Pose."""
        c0r = self.by[part]["c0r"]
        return c0r.T @ R_body @ c0r, c0r.T @ np.asarray(p_body, float)

    def fk(self, pose, root=None):
        """World transforms of every part for a pose {part: (R_body, p_body)}. Returns {part: (R, centre)}.
        root = (R, offset) moves the whole body (root motion, previews)."""
        Rr, pr = root if root else (_I, np.zeros(3))
        hc = np.array(self.hrp[0], float)
        world = {"HumanoidRootPart": (Rr, Rr @ hc * 0 + hc + pr)}
        out = {}
        for j in self.joints:
            PR, Pc = world[j["parent"]] if j["parent"] in world else world["HumanoidRootPart"]
            parent_rest_c = hc if j["parent"] == "HumanoidRootPart" else self.by[j["parent"]]["center"]
            R_b, p_b = pose.get(j["part"], (_I, np.zeros(3)))
            # pivot rotates with the parent; the child turns about the pivot by the body-space rotation
            piv = Pc + PR @ (j["pivot"] - parent_rest_c)
            Rw = PR @ R_b
            cw = piv + Rw @ (j["center"] - j["pivot"]) + PR @ np.asarray(p_b, float)
            world[j["part"]] = (Rw, cw); out[j["part"]] = (Rw, cw)
        return out
