# Ball Asset Generator

A GitHub Actions project for generating a collection of 50 progressively rarer soccer-ball assets with Blender, then optionally uploading the finished 3D models to a Roblox group.

## Project goal

The intended collection contains 50 distinct soccer-ball designs. The visual progression starts with simple balls and becomes increasingly elaborate:

- **#1 Classic:** traditional black-and-white football.
- **#2 Watermelon:** watermelon-inspired colors and pattern.
- **#3 Crown:** a ball with a raised crown ornament.
- **#4–#10:** increasingly decorated royal, winged, and orbit-ring concepts.
- **#11–#20:** dragon-inspired coils, horns, scales, and crystal ornaments.
- **#21–#30:** layered orbit rings, elemental ribbons, spikes, and emblems.
- **#31–#40:** more elaborate creature details, multiple orbits, and ornament combinations.
- **#41–#50:** high-rarity designs with expanded wings, halos, floating gems, and radial ornaments.

Higher rarity should change the 3D shape and ornaments, not merely swap the ball's texture.

## Required output specification

A successful build must produce these files for every ball:

| File | Required quantity | Purpose |
|---|---:|---|
| `SoccerBall_001.fbx` – `SoccerBall_050.fbx` | 50 | 3D models for import into Roblox Studio |
| `SoccerBall_001_preview.png` – `SoccerBall_050_preview.png` | 50 | Rendered screenshots/previews of the 3D models |

The preview PNG must be a rendered view of the finished 3D model. A flat texture image is **not** a preview and does not satisfy this requirement.

The build may also include:
- `manifest.json` — model names and build metadata.
- `roblox_asset_ids.json` — asset IDs returned after successful Roblox uploads.
- A ZIP archive containing the generated deliverables.

Standalone texture images are internal generator resources. They must not be presented as the final model screenshots or as substitutes for FBX files.

## Current build status

**The latest artifact is not a valid completed asset package.** The artifact inspected for this project contained a PNG texture file and a nested ZIP, but did not contain the required 50 FBX models or 50 rendered model previews.

Therefore:
- Do not treat the current artifact as ready for Roblox Studio.
- Do not use **publish** mode until the generator and export steps have been corrected and an **artifact** build has been inspected.
- A successful workflow status alone is not sufficient; verify the actual contents of the downloaded ZIP.

This README describes the target output and records the known failure. It does not claim that the current generator has successfully produced the required assets.

## Run with GitHub Actions

1. Open **Actions** in the repository.
2. Select **Generate Soccer Balls**.
3. Choose **Run workflow**.
4. Select **artifact** to build and package files without uploading them to Roblox.
5. Download the workflow artifact and inspect its contents.

Use **artifact** mode for validation first. Only use **publish** after the downloaded package contains all 50 FBX models and all 50 rendered preview PNGs, and the models have been checked in Roblox Studio.

## Roblox upload setup

To use **publish**, configure a Roblox Open Cloud API key with permission to create assets for group **293996896**. Add the key to the repository's GitHub Actions secrets as `ROBLOX_API_KEY`. Never commit the key or paste it into source code.

The intended upload process creates separate Model assets owned by group **293996896** and records the returned asset IDs. Uploading a model to the group inventory does **not** insert it into a Roblox place; inserting assets into a place is a separate step.

## Validation checklist

Before considering a build complete, verify:

- [ ] There are 50 FBX files, one for each ball.
- [ ] There are 50 rendered preview PNGs, one for each ball.
- [ ] Preview PNGs show the 3D models and are not flat texture sheets.
- [ ] FBX files import into Roblox Studio.
- [ ] Imported models retain their intended geometry and material appearance.
- [ ] The ZIP contains the deliverables directly and does not contain an unnecessary copy of itself.
- [ ] Roblox publishing is tested only after artifact validation succeeds.
