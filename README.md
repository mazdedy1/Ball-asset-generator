# Ball Asset Generator

Generate 50 soccer ball models with Blender. Each ball produces exactly two deliverables:
- One **FBX** model file.
- One **PNG** screenshot rendered from the 3D model (not a texture sheet).

Textures are generated internally and embedded/copied during FBX export; standalone texture PNG files are removed from the output.

## Rarity progression
- **#1 Classic:** traditional black-and-white football.
- **#2 Watermelon:** green rind bands and seed pattern.
- **#3 Crown:** first raised 3D crown and gem.
- **#4–#10:** increasingly decorated royal, winged, and orbit-ring designs.
- **#11–#20:** dragon coils, horns, scales, and crystal ornaments.
- **#21–#30:** layered orbit rings, elemental ribbons, spikes, and skull emblems.
- **#31–#40:** twin dragon details, triple orbits, and denser ornament combinations.
- **#41–#50:** floating gems, expanded wings, legendary halos, and radial ornaments.

The current generator adds progressively more geometry at higher ranks. Review the screenshots and imported FBX models before using them in a live experience.

## Output
- `SoccerBall_001.fbx` through `SoccerBall_050.fbx`
- `SoccerBall_001_preview.png` through `SoccerBall_050_preview.png`
- `manifest.json`
- `roblox_asset_ids.json` only after successful Roblox uploads
- ZIP archive containing the generated files

No standalone texture files or GLB files are included.

## Run with GitHub Actions
1. Open **Actions → Generate Soccer Balls**.
2. Select **Run workflow**.
3. Choose **artifact** to only save the generated files, or **publish** to upload the FBX models to the Roblox group.
4. Download the `soccer-ball-assets` artifact.

## Roblox upload setup
For **publish**, create a Roblox Open Cloud API key with permission to create assets for group **293996896**. Add it to repository Actions secrets as `ROBLOX_API_KEY`. Never put the key in source code.

The workflow uploads each FBX as a separate Model asset owned by group 293996896 and records returned asset IDs. Uploading to the group does not insert models into a Roblox place.

## Important validation notes
- The FBX exporter is configured to copy/embed image textures where supported. Verify material appearance after importing into Roblox Studio.
- Roblox may moderate or reject individual uploads.
- This workflow has not yet been validated by a completed GitHub Actions run. The first run should use **artifact** mode to inspect all 50 FBX files and screenshots before publishing.
