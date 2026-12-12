#!/usr/bin/env python3
"""Generate the 3 football KeyframeSequence files (Idle, Walk, Attack) as .rbxmx.

Targets the shared skeleton defined in generator/common/r15.py (identical for all
238 players): Root > HumanoidRootNode > LowerTorso > {UpperTorso > {Head, arms}, legs}.
Pose CFrames are joint Transforms relative to the rest pose (rotations in degrees
here, studs for translation).  Roblox convention: character faces -Z, so a positive
rotation about X swings a hanging limb FORWARD.  Knee flexion = negative X on LowerLeg.

Usage: python generate_football_animations.py <out_dir> [fbx|r15]
"""
import math, sys
from pathlib import Path

FPS = 30
L1 = L2 = 0.85          # thigh / shin length (r15.py: hip 2.0, knee 1.15, ankle 0.3)
ANKLE_H = 0.3

BONES = [  # (name, parent) -- same order/hierarchy as generator/common/r15.py
    ("Root", None), ("HumanoidRootNode", "Root"), ("LowerTorso", "HumanoidRootNode"),
    ("UpperTorso", "LowerTorso"), ("Head", "UpperTorso"),
]
for s in ("Left", "Right"):
    BONES += [(s+"UpperArm", "UpperTorso"), (s+"LowerArm", s+"UpperArm"), (s+"Hand", s+"LowerArm"),
              (s+"UpperLeg", "LowerTorso"), (s+"LowerLeg", s+"UpperLeg"), (s+"Foot", s+"LowerLeg")]

# a pose = {bone: (rx, ry, rz, tx, ty, tz)}; missing bones/values are identity
def pad6(v):
    return tuple(v) + (0,) * (6 - len(v))

def P(**kw):
    return {k: pad6(v) for k, v in kw.items()}

def plant(theta, knee):
    """Pelvis offset (ty,tz) + flat-foot pitch that keeps a support foot on the ground."""
    a = math.radians(theta); b = math.radians(theta - knee)  # absolute thigh / shin angle
    y = L1 * math.cos(a) + L2 * math.cos(b)
    f = L1 * math.sin(a) + L2 * math.sin(b)                  # ankle forward of hip
    return -((L1 + L2) - y), f, -(theta - knee)              # ty, tz(+z = back), foot rx

def support_leg(side, theta, knee):
    ty, tz, foot = plant(theta, knee)
    return {side+"UpperLeg": (theta,), side+"LowerLeg": (-knee,), side+"Foot": (foot,)}, ty, tz

# ---------------------------------------------------------------- authored keys
def idle_pose(t):                      # 2 s loop, breathing + slight weight shift
    ph = 2 * math.pi * t / 2.0
    br, sh = math.sin(ph), math.sin(ph)  # one full cycle
    return P(LowerTorso=(0, 0, 0.6*sh, 0.0, 0.025*br, 0),
             UpperTorso=(1.2*br, 0, -0.8*sh),
             Head=(-0.8*br, 0, 0.5*sh),
             LeftUpperArm=(2+1.0*br, 0, -4 - 0.6*br), LeftLowerArm=(8 + 1.5*br,),
             RightUpperArm=(2+1.0*br, 0, 4 + 0.6*br), RightLowerArm=(8 + 1.5*br,),
             LeftUpperLeg=(0, 0, 0.5*sh), RightUpperLeg=(0, 0, 0.5*sh))

def walk_pose(t):                      # 1 s loop = 2 steps
    ph = 2 * math.pi * t / 1.0
    def leg(p):
        a = 28 * math.sin(p)                                   # thigh swing (+ = forward)
        k = 5 + 42 * max(0.0, math.cos(p - 0.2)) ** 2.5        # knee flexes in the swing phase
        reach = L1 * math.cos(math.radians(a)) + L2 * math.cos(math.radians(a - k))
        return a, k, reach
    ar, kr, yr = leg(ph)
    al, kl, yl = leg(ph + math.pi)
    ty = -((L1 + L2) - max(yr, yl))                            # lowest foot always on the ground
    def foot(a, k, reach):                                     # flat foot on stance, toe-down in swing
        w = 1.0 if reach >= max(yr, yl) - 0.02 else 0.55
        return -(a - k) * w
    s = math.sin(ph)
    return P(LowerTorso=(0, 5 * s, 1.5 * s, 0, ty, 0),
             UpperTorso=(5.0, -7 * s, -1.2 * s),
             Head=(-4.0, 3 * s),
             RightUpperLeg=(ar,), RightLowerLeg=(-kr,), RightFoot=(foot(ar, kr, yr),),
             LeftUpperLeg=(al,), LeftLowerLeg=(-kl,), LeftFoot=(foot(al, kl, yl),),
             RightUpperArm=(-ar * 0.85, 0, 3), RightLowerArm=(22 + 8 * max(0, -s),),
             LeftUpperArm=(-al * 0.85, 0, -3), LeftLowerArm=(22 + 8 * max(0, s),))

def attack_keys():
    """Right-footed kick. Left leg is the support leg (planted via plant())."""
    def key(sup_theta, sup_knee, kick, torso, arms, pelvis_rz=0, pelvis_ry=0):
        sup, ty, tz = support_leg("Left", sup_theta, sup_knee)
        pose = dict(sup)
        pose.update(kick); pose.update(arms)
        # pelvis yaw swings the support hip (x=-0.5, Roblox left) around Y: cancel the ankle slide
        ry = math.radians(pelvis_ry)
        pose["LowerTorso"] = (0, pelvis_ry, pelvis_rz, 0, ty, -(-0.5 * -math.sin(ry) + (-tz) * math.cos(ry)))
        pose["UpperTorso"] = (torso.get("ux", 0), torso.get("uy", 0), torso.get("uz", 0))
        pose["Head"] = (torso.get("hx", 0), -torso.get("uy", 0) * 0.6)
        return pose
    neutral = key(0, 0, dict(RightUpperLeg=(0,), RightLowerLeg=(0,)), {},
                  dict(LeftUpperArm=(2,), RightUpperArm=(2,), LeftLowerArm=(8,), RightLowerArm=(8,)))
    return [
        (0.00, neutral),
        # 1. prepare: plant left, load right leg back, lean forward, arms counter-balance
        (0.28, key(10, 22,
                   dict(RightUpperLeg=(-38,), RightLowerLeg=(-80,), RightFoot=(25,)),
                   dict(lx=4, ux=8, uy=14, hx=-6),
                   dict(LeftUpperArm=(38, 0, -12), LeftLowerArm=(30,),
                        RightUpperArm=(-30, 0, 14), RightLowerArm=(25,)), pelvis_ry=8)),
        # 2. strike: thigh drives forward, shank whips to near-straight, torso uncoils
        (0.46, key(6, 14,
                   dict(RightUpperLeg=(66,), RightLowerLeg=(-8,), RightFoot=(-22,)),
                   dict(lx=-2, ux=-4, uy=-12, hx=3),
                   dict(LeftUpperArm=(-12, 0, -34), LeftLowerArm=(18,),
                        RightUpperArm=(30, 0, 18), RightLowerArm=(35,)), pelvis_ry=-10)),
        # 3. follow-through: leg high, body leans back slightly, support leg extends
        (0.62, key(3, 8,
                   dict(RightUpperLeg=(84,), RightLowerLeg=(-26,), RightFoot=(-12,)),
                   dict(lx=-4, ux=-9, uy=-16, hx=4),
                   dict(LeftUpperArm=(-6, 0, -40), LeftLowerArm=(15,),
                        RightUpperArm=(34, 0, 22), RightLowerArm=(40,)), pelvis_ry=-12)),
        # 4. recover: leg comes down, torso squares up
        (0.90, key(5, 12,
                   dict(RightUpperLeg=(24,), RightLowerLeg=(-34,), RightFoot=(8,)),
                   dict(lx=1, ux=2, uy=-4),
                   dict(LeftUpperArm=(8, 0, -14), LeftLowerArm=(12,),
                        RightUpperArm=(6, 0, 8), RightLowerArm=(14,)), pelvis_ry=-3)),
        (1.20, neutral),
    ]

# ---------------------------------------------------------------- sampling / output
def ease(u):  # smootherstep
    return u * u * u * (u * (u * 6 - 15) + 10)

def sample_keys(keys, t):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0))
            out = {}
            for b in set(p0) | set(p1):
                a = pad6(p0.get(b, ())); c = pad6(p1.get(b, ()))
                out[b] = tuple(x + (y - x) * u for x, y in zip(a, c))
            return out
    return keys[-1][1]

def rot_xyz(rx, ry, rz):
    """CFrame.Angles(rx,ry,rz) rotation matrix (degrees in), row-major."""
    x, y, z = map(math.radians, (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return [[cy*cz, -cy*sz, sy],
            [cx*sz + cz*sx*sy, cx*cz - sx*sy*sz, -cy*sx],
            [sx*sz - cx*cz*sy, cz*sx + cx*sy*sz, cx*cy]]

def pose_xml(name, seq, v, depth, flip=False):
    if v and v[0] == "M":                 # ("M", 3x3 matrix, (tx,ty,tz)) pose
        m = [list(r) for r in v[1]]; tx, ty, tz = v[2]
    else:
        rx, ry, rz, tx, ty, tz = pad6(v)
        m = rot_xyz(rx, ry, rz)
    if flip:  # FBX bone-local frame is the Roblox frame turned 180 deg about Y: R' = C R C, t' = C t
        c = (-1, 1, -1)
        m = [[m[i][j] * c[i] * c[j] for j in range(3)] for i in range(3)]
        tx, tz = -tx, -tz
    pad = "  " * depth
    f = lambda n: ("%.6f" % n).rstrip("0").rstrip(".") if abs(n) > 1e-9 else "0"
    cf = "".join(f"{pad}      <{k}>{f(val)}</{k}>\n" for k, val in
                 [("X", tx), ("Y", ty), ("Z", tz), ("R00", m[0][0]), ("R01", m[0][1]), ("R02", m[0][2]),
                  ("R10", m[1][0]), ("R11", m[1][1]), ("R12", m[1][2]),
                  ("R20", m[2][0]), ("R21", m[2][1]), ("R22", m[2][2])])
    return (f'{pad}<Item class="Pose" referent="{seq}_{name}">\n{pad}  <Properties>\n'
            f'{pad}    <string name="Name">{name}</string>\n'
            f'{pad}    <CoordinateFrame name="CFrame">\n{cf}{pad}    </CoordinateFrame>\n'
            f'{pad}    <float name="Weight">1.0</float>\n'
            f'{pad}    <token name="EasingStyle">0</token>\n'
            f'{pad}    <token name="EasingDirection">0</token>\n'
            f'{pad}  </Properties>\n')

def bones_for(profile):
    """fbx = Root>HumanoidRootNode with the FBX bone-local axes (forward=+Z; verified from the 238 FBX files);
    r15 = HumanoidRootPart (what Studio's R15 rig import normally produces)."""
    if profile == "r15":
        return [("HumanoidRootPart", None), ("LowerTorso", "HumanoidRootPart")] + BONES[3:]
    return BONES

def build(name, length, loop, priority, fn, fps=FPS, profile="fbx"):
    n = round(length * fps)
    kids = {}
    bones = bones_for(profile)
    for b, p in bones:
        kids.setdefault(p, []).append(b)
    out = ['<?xml version="1.0" encoding="utf-8"?>\n<roblox version="4">\n',
           '  <Item class="KeyframeSequence" referent="RBX0">\n    <Properties>\n',
           f'      <string name="Name">{name}</string>\n',
           f'      <bool name="Loop">{"true" if loop else "false"}</bool>\n',
           f'      <token name="Priority">{priority}</token>\n',
           '      <float name="AuthoredHipHeight">2.0</float>\n    </Properties>\n']
    for i in range(n + 1):
        t = round(i / fps, 6)
        pose = fn(t)
        out.append(f'    <Item class="Keyframe" referent="KF{i}">\n      <Properties>\n'
                   f'        <string name="Name">Keyframe</string>\n'
                   f'        <float name="Time">{t:.6f}</float>\n      </Properties>\n')
        def emit(b, d):
            out.append(pose_xml(b, f"{name}_{i}", pose.get(b, (0,) * 6), d, profile == "fbx"))
            for c in kids.get(b, []):
                emit(c, d + 1)
            out.append("  " * d + "</Item>\n")
        emit(bones[0][0], 3)
        out.append("    </Item>\n")
    out.append("  </Item>\n</roblox>\n")
    return "".join(out)

SPECS = {  # name: (length s, loop, Roblox AnimationPriority token, sample fps)
    "Footballer_Idle":   (2.0, True, 0, 10),   # Idle
    "Footballer_Walk":   (1.0, True, 1, 20),   # Movement
    "Footballer_Attack": (1.2, False, 2, 30),  # Action
}

def pose_fn(name):
    if name.endswith("Idle"): return idle_pose
    if name.endswith("Walk"): return walk_pose
    keys = attack_keys()
    return lambda t: sample_keys(keys, t)

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    profile = sys.argv[2] if len(sys.argv) > 2 else "fbx"
    for nm, (ln, lp, pr, fp) in SPECS.items():
        (out / f"{nm}.rbxmx").write_text(build(nm, ln, lp, pr, pose_fn(nm), fp, profile), encoding="utf-8")
        print("wrote", nm, ln, "s")
