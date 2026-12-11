# Ball Asset Generator

Generate 50 visually distinct soccer-ball models with Blender and upload them as separate Roblox group Model assets.

## Output
- 50 GLB files (one model per ball)
- 50 PNG texture previews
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
- Review assets in Studio before using them in a published experience.
