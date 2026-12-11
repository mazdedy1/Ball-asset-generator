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

## Required artifact contents

The downloadable file is **Artefak.zip**. Its root must contain:

```text
Artefak.zip
├── fbx/
│   ├── SoccerBall_001.fbx
│   ├── SoccerBall_002.fbx
│   └── ... SoccerBall_050.fbx
├── screenshot/
│   ├── SoccerBall_001.png
│   ├── SoccerBall_002.png
│   └── ... SoccerBall_050.png
├── manifest.json
└── asset_ids.csv  (publish mode only)
```

The artifact-mode ZIP contains 50 FBX models, 50 rendered PNG screenshots, and one JSON manifest. The publish-mode ZIP also contains `asset_ids.csv` with the Roblox asset IDs returned by successful uploads.

### File naming

Each screenshot must have the same base filename as its matching FBX. For example, `fbx/SoccerBall_001.fbx` matches `screenshot/SoccerBall_001.png`.

- The PNG must be a rendered screenshot of the complete 3D model, not a texture image or UV map.
- The FBX and PNG number must match exactly.
- Keep FBX models inside `fbx/` and rendered screenshots inside `screenshot/`.
- Do not include standalone texture PNGs, GLB files, temporary Blender files, or a nested copy of the ZIP in the final artifact.
- `asset_ids.csv` is generated only in publish mode, after Roblox returns asset IDs.

### Rarity ordering: `manifest.json`

JSON is the chosen format because it can store ordered ball entries and structured rarity metadata in one file, and it can be read by scripts later. The manifest must list all 50 balls in ascending rarity order, from 001 (most common) to 050 (rarest).

Example structure:

```json
{
  "total": 50,
  "rarity_order": "ascending",
  "balls": [
    {
      "number": 1,
      "name": "Classic Football",
      "rarity_stage": 1,
      "rarity_name": "Basic",
      "fbx": "SoccerBall_001.fbx",
      "screenshot": "SoccerBall_001.png",
      "design": "Classic black-and-white football with no accessories"
    }
  ]
}
```

The example shows the schema only; the actual manifest must contain all 50 entries. Each entry should include:
- `number`: unique sequence from 1 to 50.
- `name`: unique display name for the ball.
- `rarity_stage`: stage from 1 (common) to 10 (ultimate).
- `rarity_name`: readable stage label.
- `fbx`: exact matching FBX filename.
- `screenshot`: exact matching rendered PNG filename.
- `design`: short description of the ball's defining appearance.

The `manifest.json` is the source of truth for ordering and rarity. The optional `asset_ids.csv` is only an upload-results file; it does not replace the manifest.

## Current build status

**The latest artifact is not a valid completed asset package.** The artifact inspected for this project contained texture PNG files rather than the required 50 FBX models, 50 rendered screenshots, and one manifest JSON.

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

Use **artifact** mode for validation first. Only use **publish** after the downloaded package contains all 50 FBX models, all 50 rendered screenshots, and the manifest JSON, and the models have been checked in Roblox Studio.

## Roblox upload setup

To use **publish**, configure a Roblox Open Cloud API key with permission to create assets for group **293996896**. Add the key to the repository's GitHub Actions secrets as `ROBLOX_API_KEY`. Never commit the key or paste it into source code.

The intended upload process creates separate Model assets owned by group **293996896** and writes the returned IDs to `asset_ids.csv`. This CSV is included in `Artefak.zip` only in publish mode. Uploading a model to the group inventory does **not** insert it into a Roblox place; inserting assets into a place is a separate step.

## Validation checklist

Before considering a build complete, verify:

- [ ] ZIP contains exactly 50 `.fbx` model files under `fbx/`.
- [ ] ZIP contains exactly 50 rendered `.png` screenshots under `screenshot/`.
- [ ] ZIP contains exactly one `manifest.json` at the root.
- [ ] Publish mode additionally contains `asset_ids.csv` at the root.
- [ ] Every FBX has a PNG with the same base filename and number.
- [ ] Every PNG shows the rendered 3D model, not a texture or UV map.
- [ ] Manifest lists all 50 balls in ascending rarity order and references the correct files.
- [ ] Balls 001–005 have no accessories.
- [ ] Balls 006–010 have simple accessories.
- [ ] Later stages increase complexity in a visible, intentional progression.
- [ ] Higher-stage custom-form balls have genuinely different body silhouettes.
- [ ] FBX files import into Roblox Studio and retain intended geometry/material appearance.
- [ ] No loose textures, temporary files, GLB files, or nested ZIP archives are included.
- [ ] Roblox publishing is tested only after artifact validation succeeds.
