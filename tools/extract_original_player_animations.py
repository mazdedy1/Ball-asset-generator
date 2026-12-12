#!/usr/bin/env python3
"""Read ReplicatedStorage.Animations (Throw, PullUp) out of world/World.rbxl into data/original_player_animations.json.
Usage: python tools/extract_original_player_animations.py path/to/World.rbxl
(Only needed to regenerate the JSON; the JSON is committed.)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rbxl_reader import load

def main(world):
    insts, roots = load(world, want_props=("Time", "Loop", "Priority", "CFrame", "EasingStyle", "EasingDirection", "Weight",
                                           "Value", "AuthoredHipHeight"))
    rs = next(r for r in roots if r.name == "ReplicatedStorage")
    anims = next(c for c in rs.children if c.name == "Animations")
    out = {}
    for ks in anims.children:
        if ks.cls != "KeyframeSequence": continue
        kfs = sorted((c for c in ks.children if c.cls == "Keyframe"), key=lambda k: k.props["Time"])
        frames = []
        for k in kfs:
            poses = {}
            def walk(i, parent):
                for c in i.children:
                    if c.cls != "Pose": continue
                    (rot, tr) = c.props["CFrame"]
                    poses[c.name] = {"parent": parent, "rot": [round(x, 7) for x in rot], "pos": [round(x, 7) for x in tr],
                                     "style": c.props.get("EasingStyle", 0), "dir": c.props.get("EasingDirection", 0),
                                     "weight": c.props.get("Weight", 1.0)}
                    walk(c, c.name)
            walk(k, None)
            marks = [{"name": m.name, "value": m.props.get("Value", "")} for m in k.children if m.cls == "KeyframeMarker"]
            frames.append({"time": round(k.props["Time"], 6), "poses": poses, "markers": marks})
        out[ks.name] = {"loop": bool(ks.props.get("Loop")), "priority": ks.props.get("Priority", 2),
                        "hip": ks.props.get("AuthoredHipHeight", 2.0), "length": frames[-1]["time"], "frames": frames}
        print(ks.name, "keyframes", len(frames), "length", frames[-1]["time"])
    Path(__file__).resolve().parent.parent.joinpath("data", "original_player_animations.json").write_text(json.dumps(out))

if __name__ == "__main__":
    main(sys.argv[1])
