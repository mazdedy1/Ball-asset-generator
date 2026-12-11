# Ball Asset Generator

Generate 50 soccer-themed ball models in an ordered rarity progression using Blender, then optionally upload each as a separate Roblox group Model asset.

## Rarity progression
- **#1 Classic:** standard soccer-ball silhouette with a traditional black-and-white panel texture.
- **#2 Watermelon:** spherical ball with green rind bands and dark seed details in its texture.
- **#3 Crown:** first ornamented rarity, with a raised crown and gem.
- **#4–#10:** increasingly decorated royal, winged, and orbit-ring designs.
- **#11–#20:** dragon coils, horns, scales, and crystal ornaments begin appearing.
- **#21–#30:** layered orbit rings, elemental ribbons, spikes, and skull emblems.
- **#31–#40:** twin dragon details, triple orbits, and denser ornament combinations.
- **#41–#50:** floating gems, expanded wings, legendary halos, and radial ornaments.

Higher indices add more raised 3D geometry and layered details. The progression is cumulative, so the rarest models are more elaborate than the early common models. The first two balls remain simple spherical designs.

## Output
- 50 GLB files (one model per ball)
- 50 PNG textures
- `manifest.json` with design metadata and rarity rank
- `roblox_asset_ids.json` after successful uploads
- ZIP artifact containing generated files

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
- The ordered rarity generator has not yet been validated by a completed GitHub Actions run.
