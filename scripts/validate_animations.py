#!/usr/bin/env python3
"""Validate every .rbxmx before upload (no network).  Exit 1 on any problem."""
import math, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# name: (length s, loop, Roblox priority token 0 Idle / 1 Movement / 2 Action, markers {name: time})
FOOTBALL = {
    "Footballer_Idle": (2.0, True, 0, {}),
    "Footballer_Walk": (1.0, True, 1, {}),
    "Footballer_Attack": (1.2, False, 2, {}),
}
PLAYER = {  # R15 user rigs (ThrowRig-R15 / PullUpRig).  Markers are read by ThrowController.
    "Player_Throw": (1.2333, False, 2, {"Smash": [0.1333, 0.6], "Throw": [0.9833]}),
    "Player_PullUp": (0.6667, True, 2, {}),
}
R15 = {"HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm",
       "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot"}
FBX = (R15 - {"HumanoidRootPart"}) | {"Root", "HumanoidRootNode"}
TOL = 1e-3

def poses(kf):
    out = {}
    def walk(e):
        for c in e.findall("Item[@class='Pose']"):
            name = c.find("Properties/string[@name='Name']").text
            cf = {x.tag: float(x.text) for x in c.find("Properties/CoordinateFrame")}
            if any(math.isnan(v) or math.isinf(v) for v in cf.values()): raise ValueError("NaN/inf in pose " + name)
            r = [[cf["R00"], cf["R01"], cf["R02"]], [cf["R10"], cf["R11"], cf["R12"]], [cf["R20"], cf["R21"], cf["R22"]]]
            for i in range(3):
                for j in range(3):
                    if abs(sum(r[i][k] * r[j][k] for k in range(3)) - (1 if i == j else 0)) > 1e-3:
                        raise ValueError(f"rotation of {name} is not orthonormal")
            out[name] = cf
            walk(c)
    walk(kf)
    return out

def check(path, name, spec, allowed, root_name, full):
    length, loop, prio, markers = spec
    errs = []
    if not path.exists(): return [f"{path}: missing"]
    try: ks = ET.parse(path).getroot().find(".//Item[@class='KeyframeSequence']")
    except ET.ParseError as e: return [f"{path.name}: invalid XML ({e})"]
    if ks is None: return [f"{path.name}: no KeyframeSequence"]
    props = {p.get("name"): p.text for p in ks.find("Properties")}
    if props.get("Name") != name: errs.append(f"{path.name}: Name is {props.get('Name')}")
    if (props.get("Loop") == "true") != loop: errs.append(f"{path.name}: Loop should be {loop}")
    if int(props.get("Priority", -1)) != prio: errs.append(f"{path.name}: Priority should be {prio}")
    kfs = ks.findall("Item[@class='Keyframe']")
    times = [float(k.find("Properties/float[@name='Time']").text) for k in kfs]
    if not kfs or times[0] != 0.0: errs.append(f"{path.name}: first keyframe must be at 0")
    if times != sorted(times) or len(set(times)) != len(times): errs.append(f"{path.name}: times not strictly increasing")
    if abs(times[-1] - length) > TOL: errs.append(f"{path.name}: length {times[-1]:.4f} != {length}")
    try: trees = [poses(k) for k in kfs]
    except ValueError as e: return errs + [f"{path.name}: {e}"]
    for i, t in enumerate(trees):
        extra = set(t) - allowed
        if extra: errs.append(f"{path.name}: keyframe {i} has unknown poses {sorted(extra)}"); break
    if root_name and root_name not in trees[0]: errs.append(f"{path.name}: root pose {root_name} missing")
    if full:
        for i, t in enumerate(trees):
            if set(t) != set(trees[0]): errs.append(f"{path.name}: keyframe {i} pose set differs"); break
    got = {}
    for k in kfs:
        tm = float(k.find("Properties/float[@name='Time']").text)
        for m in k.findall("Item[@class='KeyframeMarker']"):
            got.setdefault(m.find("Properties/string[@name='Name']").text, []).append(tm)
    for mk, want in markers.items():
        have = sorted(got.get(mk, []))
        if len(have) != len(want) or any(abs(a - b) > 2e-3 for a, b in zip(have, sorted(want))):
            errs.append(f"{path.name}: marker {mk} at {have}, expected {want}")
    if set(got) - set(markers): errs.append(f"{path.name}: unexpected markers {sorted(set(got) - set(markers))}")
    # first/last must match (loops, and the one-shot football kick returns to its start)
    if name != "Player_Throw":
        a, b = trees[0], trees[-1]
        diff = max(abs(a[p][k] - b[p][k]) for p in a if p in b for k in a[p])
        if diff > 1e-4: errs.append(f"{path.name}: last pose differs from first (max {diff:.2g})")
    if not errs:
        print(f"ok  {path.parent.name}/{path.name}: {len(kfs)} keyframes, {times[-1]:.4f} s, loop={loop}, priority={prio}, markers={ {k: [round(x, 3) for x in sorted(v)] for k, v in got.items()} }")
    return errs

def main():
    errs = []
    for variant, root, allowed in (("fbx", "Root", FBX), ("r15", "HumanoidRootPart", R15)):
        for name, spec in FOOTBALL.items():
            errs += check(ROOT / "animations" / variant / f"{name}.rbxmx", name, spec, allowed, root, True)
    for name, spec in PLAYER.items():          # user rigs are always R15
        errs += check(ROOT / "animations" / "r15" / f"{name}.rbxmx", name, spec, R15, None, name == "Player_Throw")
    if errs:
        print("\nVALIDATION FAILED:"); [print(" -", e) for e in errs]; sys.exit(1)
    print("\nAll animation files valid.")

if __name__ == "__main__":
    main()
