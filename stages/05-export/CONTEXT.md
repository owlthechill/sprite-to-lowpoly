# Stage 05: Optimise and Export

Clean the final model and write engine-neutral exports.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 04 | `stages/04-texture/output/[slug]-final.blend` | Full file | Model to export |
| Reference | `stages/05-export/references/export.py` | Run it, no need to read | Cleanup, budget check, export, re-import check |

## Process

1. Run `python3 .agents/skills/blender-lpm-skill/scripts/bl.py --blend stages/04-texture/output/<slug>-final.blend --script stages/05-export/references/export.py -- <slug>`
2. If it does not print PASS, fix the cause in the stage 03 recipe and repeat stages 03 to 05.

For engine-specific import notes, see `.agents/skills/blender-export-pipelines/references/`.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Godot, Roblox | `stages/05-export/output/[slug].glb` | glTF binary |
| Roblox | `stages/05-export/output/[slug].fbx` | FBX, textures embedded |
| Notes | `stages/05-export/output/[slug]-export-notes.md` | Triangles, budget and re-import results |
