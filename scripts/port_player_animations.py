#!/usr/bin/env python3
"""Build the two USER animations as standard R15 KeyframeSequences (.rbxmx).

Source: data/original_player_animations.json (extracted from the game's World.rbxl):
  * PullUp - already R15 in the game; exported unchanged (sparse keyframes, same easing/weights).
  * Throw  - authored for the R6 ThrowRig (Torso / Right Arm / ...).  It is ported joint by joint to R15
             (HumanoidRootPart > LowerTorso > UpperTorso > ...), keeping all 75 keyframes, the length (1.2333 s)
             and the markers the game listens to: Smash @0.133, Smash @0.600, Throw @0.983.

R6 -> R15: an R6 Motor6D pose T acts as  C0 * T * C1^-1  with C0/C1 sharing one rotation Q (verified on the
ThrowRig), so the limb orientation in the parent frame is Q T Q^T.  R15 joints are axis aligned, so that matrix
is used directly as the R15 pose.  Translations become Q t.  The R6 torso spins about its centre, which sits
~0.8 stud above the R15 LowerTorso origin, so the torso translation gets the matching pivot correction.

Usage: python scripts/port_player_animations.py [out_dir]     (default animations/r15)
"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "original_player_animations.json"
PIVOT = (0.0, 0.8, 0.0)            # R6 torso centre in the R15 LowerTorso frame

Q_ROOT = [[-1, 0, 0], [0, 0, 1], [0, 1, 0]]    # RootJoint / Neck C0 rotation
Q_RIGHT = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]   # Right Shoulder / Right Hip
Q_LEFT = [[0, 0, -1], [0, 1, 0], [1, 0, 0]]    # Left Shoulder / Left Hip

R15_PARENT = {"HumanoidRootPart": None, "LowerTorso": "HumanoidRootPart", "UpperTorso": "LowerTorso", "Head": "UpperTorso",
              "LeftUpperArm": "UpperTorso", "LeftLowerArm": "LeftUpperArm", "RightUpperArm": "UpperTorso",
              "RightLowerArm": "RightUpperArm", "LeftUpperLeg": "LowerTorso", "LeftLowerLeg": "LeftUpperLeg",
              "LeftFoot": "LeftLowerLeg", "RightUpperLeg": "LowerTorso", "RightLowerLeg": "RightUpperLeg",
              "RightFoot": "RightLowerLeg"}
# R6 part -> (R15 part that receives the pose, frame matrix, extra R15 parts that stay identity)
R6_TO_R15 = {"Torso": ("LowerTorso", Q_ROOT, ["UpperTorso"]),
             "Head": ("Head", Q_ROOT, []),
             "Right Arm": ("RightUpperArm", Q_RIGHT, ["RightLowerArm"]),
             "Left Arm": ("LeftUpperArm", Q_LEFT, ["LeftLowerArm"]),
             "Right Leg": ("RightUpperLeg", Q_RIGHT, ["RightLowerLeg", "RightFoot"]),
             "Left Leg": ("LeftUpperLeg", Q_LEFT, ["LeftLowerLeg", "LeftFoot"])}
IDENT = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

def mat(r9): return [list(r9[0:3]), list(r9[3:6]), list(r9[6:9])]
def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a, v): return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]

def conj(q, r):  return mm(mm(q, r), tr(q))

def convert_throw_frame(poses):
    out = {}
    out["HumanoidRootPart"] = dict(rot=poses["HumanoidRootPart"]["rot"], pos=poses["HumanoidRootPart"]["pos"],
                                   weight=poses["HumanoidRootPart"]["weight"], style=0, dir=0)
    for r6, (r15, q, extras) in R6_TO_R15.items():
        p = poses[r6]
        r = conj(q, mat(p["rot"]))
        t = mv(q, p["pos"])
        if r6 == "Torso":      # rotate about the R6 torso centre instead of the R15 pelvis
            rp = mv(r, PIVOT)
            t = [t[i] + PIVOT[i] - rp[i] for i in range(3)]
        out[r15] = dict(rot=[x for row in r for x in row], pos=t, weight=p["weight"], style=p["style"], dir=p["dir"])
        for e in extras:
            out[e] = dict(rot=[1, 0, 0, 0, 1, 0, 0, 0, 1], pos=[0, 0, 0], weight=p["weight"], style=0, dir=0)
    return out

# ---------------------------------------------------------------- rbxmx writer
def fmt(x):
    s = ("%.7f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s

def pose_xml(name, p, seq, depth, children_xml):
    pad = "  " * depth
    r, t = p["rot"], p["pos"]
    cf = "".join(f"{pad}      <{k}>{fmt(v)}</{k}>\n" for k, v in zip(
        ["X", "Y", "Z", "R00", "R01", "R02", "R10", "R11", "R12", "R20", "R21", "R22"], list(t) + list(r)))
    return (f'{pad}<Item class="Pose" referent="{seq}_{name}">\n{pad}  <Properties>\n'
            f'{pad}    <string name="Name">{name}</string>\n'
            f'{pad}    <CoordinateFrame name="CFrame">\n{cf}{pad}    </CoordinateFrame>\n'
            f'{pad}    <float name="Weight">{fmt(p["weight"])}</float>\n'
            f'{pad}    <token name="EasingStyle">{p["style"]}</token>\n'
            f'{pad}    <token name="EasingDirection">{p["dir"]}</token>\n'
            f'{pad}  </Properties>\n{children_xml}{pad}</Item>\n')

def build(name, anim, frames):
    out = ['<?xml version="1.0" encoding="utf-8"?>\n<roblox version="4">\n',
           '  <Item class="KeyframeSequence" referent="RBX0">\n    <Properties>\n',
           f'      <string name="Name">{name}</string>\n',
           f'      <bool name="Loop">{"true" if anim["loop"] else "false"}</bool>\n',
           f'      <token name="Priority">{anim["priority"]}</token>\n',
           f'      <float name="AuthoredHipHeight">{fmt(anim["hip"])}</float>\n    </Properties>\n']
    for i, fr in enumerate(frames):
        out.append(f'    <Item class="Keyframe" referent="KF{i}">\n      <Properties>\n'
                   f'        <string name="Name">Keyframe</string>\n'
                   f'        <float name="Time">{fr["time"]:.6f}</float>\n      </Properties>\n')
        poses = fr["poses"]
        kids = {}
        for n in poses:
            kids.setdefault(poses[n].get("parent", R15_PARENT.get(n)), []).append(n)
        def emit(n, d):
            inner = "".join(emit(c, d + 1) for c in kids.get(n, []))
            return pose_xml(n, poses[n], f"{name}_{i}", d, inner)
        out.extend(emit(n, 3) for n in kids.get(None, []))
        for m in fr.get("markers", []):
            out.append(f'      <Item class="KeyframeMarker" referent="KF{i}_{m["name"]}">\n        <Properties>\n'
                       f'          <string name="Name">{m["name"]}</string>\n'
                       f'          <string name="Value">{m["value"]}</string>\n        </Properties>\n      </Item>\n')
        out.append("    </Item>\n")
    out.append("  </Item>\n</roblox>\n")
    return "".join(out)

def main(out_dir):
    d = json.loads(DATA.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    # PullUp: already R15 -> unchanged
    (out_dir / "Player_PullUp.rbxmx").write_text(build("Player_PullUp", d["PullUp"], d["PullUp"]["frames"]), encoding="utf-8")
    # Throw: R6 -> R15
    th = d["Throw"]
    frames = [{"time": f["time"], "markers": f["markers"], "poses": convert_throw_frame(f["poses"])} for f in th["frames"]]
    (out_dir / "Player_Throw.rbxmx").write_text(build("Player_Throw", th, frames), encoding="utf-8")
    print("wrote Player_Throw (%d keyframes, %.4f s) and Player_PullUp (%d keyframes, %.4f s) to %s" % (
        len(frames), th["length"], len(d["PullUp"]["frames"]), d["PullUp"]["length"], out_dir))

if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "animations" / "r15")
