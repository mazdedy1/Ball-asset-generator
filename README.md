# Ball Asset Generator

Generate 50 soccer-themed fantasy ball models with Blender and upload them as separate Roblox group Model assets.

## 3D design families
The generator creates five variants of each family:
1. Crown — raised crown, peaks, and gems.
2. Dragon — a coiled dragon with head, horns, eyes, and back spines.
3. Ice Dragon — coiled dragon plus wings.
4. Royal Wing — wings and a raised circlet.
5. Mechanical — intersecting orbit rings and gear nodes.
6. Crystal — raised crystal shards and a top crystal.
7. Spike — raised armor spikes around the ball.
8. Flame — raised flame ribbons winding around the ball.
9. Skull — raised skull face, eyes, and fangs.
10. Shadow Dragon — dark coiled dragon and orbit ring.

Each model also receives its own procedural color texture. These are actual raised mesh/curve details, not texture-only decorations. Some decorations extend beyond the ball's spherical silhouette.

## Output
- 50 GLB files (one model per ball)
- 50 PNG textures
- `manifest.json` with design metadata
- `roblox_asset_ids.json` after successful uploads
- ZIP artifact containing the generated files

## Run
1. Open **Actions → Generate Soccer Balls**.
2. Select **Run workflow**.
3. Choose whether to upload to Roblox.
4. Download the `soccer-ball-assets` artifact.

## Roblox upload setup
Create a Roblox Open Cloud API key with permission to create assets for group **293996896**. Add it to this repository as an Actions secret named `ROBLOX_API_KEY`. Do not put the key in source code.

The upload job creates 50 separate Model assets owned by group 293996896. It polls each upload operation and records IDs only after Roblox returns a completed asset operation.

## Important
- GLB is supported for Model uploads by Roblox Open Cloud.
- Roblox may moderate or reject individual uploads. A successful HTTP request is not the same as moderation approval.
- The workflow does not insert models into a Roblox place; it uploads them to the group's creations/packages.
- Review generated models in Studio before using them in a published experience.
- The updated generator has not yet been validated by a completed GitHub Actions run.
