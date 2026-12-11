# Ball Asset Generator

A GitHub Actions project for generating 50 progressively rarer soccer-ball assets with Blender, then optionally uploading the finished 3D models to a Roblox group.

## Design progression

The 50 balls are divided into 10 rarity stages, with 5 balls in each stage. Rarity must increase through both accessory complexity and, at higher stages, changes to the ball's actual body shape. It must not be a collection of ordinary spheres with only different textures.

| Ball numbers | Design stage | Design rules |
|---|---|---|
| **001–005** | Basic balls | No accessories. Keep the normal soccer-ball body shape. Vary the base colors, panels, and surface patterns. |
| **006–010** | Simple accessories | Keep the normal ball shape. Add one simple accessory, such as a small crown, ring, or glasses. |
| **011–015** | Enhanced simple accessories | Keep the normal ball shape, but use more noticeable accessories or combinations of a few simple accessories. |
| **016–020** | Advanced accessories | More detailed and layered accessories, with stronger visual identity. The main ball body remains recognizable as a standard sphere. |
| **021–025** | Elaborate accessories | Large or multiple ornaments, such as wings, elemental effects, or creature-inspired decorations. The body is still primarily spherical. |
| **026–030** | Early custom body forms | Begin modifying the ball body itself. Introduce custom contours, protrusions, recessed areas, or integrated shapes instead of relying only on attached accessories. |
| **031–035** | Distinct custom shapes | The ball's silhouette should be clearly different from a standard sphere. Accessories and body geometry should work together as one design. |
| **036–040** | Creature-inspired forms | Use more ambitious custom silhouettes, such as a dragon coiling around or forming part of the ball. The creature geometry should be integrated into the model. |
| **041–045** | Mythical / complex forms | Highly distinctive custom body shapes with multiple integrated structural details and coordinated visual effects. |
| **046–050** | Ultimate custom forms | The most elaborate and recognizable designs. The body itself should have a unique silhouette, not just a sphere covered in decorations. |

### Important modeling rules

- Balls **001–005 must have no accessories**.
- Do not add crowns, rings, glasses, wings, or other ornaments to the first five balls.
- Balls **006–010** introduce simple accessories, one clear idea per design.
- Each next stage should add meaningful complexity rather than repeating the same accessory with a different color.
- From the custom-form stages onward, change the geometry of the ball itself. Do not satisfy this requirement by attaching a few extra objects to an otherwise unchanged sphere.
- A dragon design may wrap around the ball, form a structural part of it, or create a distinct silhouette. It should not be just a small dragon ornament sitting on top.
- Textures and colors support the design; they do not replace geometry differences.
- Every model must remain a coherent, usable 3D asset.

The stage ranges above define the intended progression. Individual ball concepts should still be visually distinct within each range.

## Required output specification

A successful build must produce these files for every ball:

| File | Required quantity | Purpose |
|---|---:|---|
| `SoccerBall_001.fbx` – `SoccerBall_050.fbx` | 50 | 3D models for import into Roblox Studio |
| `SoccerBall_001_preview.png` – `SoccerBall_050_preview.png` | 50 | Rendered screenshots/previews of the 3D models |

The preview PNG must be a rendered view of the finished 3D model. A flat texture image is **not** a preview and does not satisfy this requirement.

The build may also include:
- `manifest.json` — model names, rarity stage, and build metadata.
- `roblox_asset_ids.json` — asset IDs returned after successful Roblox uploads.
- A ZIP archive containing the generated deliverables.

Standalone texture images are internal generator resources. They must not be presented as the final model screenshots or as substitutes for FBX files.

## Current build status

**The latest artifact is not a valid completed asset package.** The artifact inspected for this project contained texture PNG files rather than the required set of 50 FBX models and 50 rendered model previews.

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
- [ ] Balls 001–005 have no accessories.
- [ ] Balls 006–010 have simple accessories.
- [ ] Later stages increase complexity in a visible, intentional progression.
- [ ] Higher-stage custom-form balls have genuinely different body silhouettes.
- [ ] FBX files import into Roblox Studio.
- [ ] Imported models retain their intended geometry and material appearance.
- [ ] The ZIP contains the deliverables directly and does not contain an unnecessary copy of itself.
- [ ] Roblox publishing is tested only after artifact validation succeeds.
