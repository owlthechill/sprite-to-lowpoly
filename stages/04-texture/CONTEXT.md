# Stage 04: Quality Check

Confirm the texture matches the sprite, run quality checks and save the final Blender file.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 03 | `stages/03-model/output/[slug]-model.blend` | Full file | Model to check |
| Stage 01 | `stages/01-intake/output/` | Palette and notes | Allowed colours and budget |
| Script | `shared/stage.py` | Run it, no need to read | All checks |

## Process

1. Run `python3 shared/stage.py check <slug>`. It checks colours, the gate report and asset QA, then writes the final model and notes.
2. If it prints FAIL, change the stage 03 recipe, rebuild, and run it again.
3. Read the QA warnings and open edge count in the notes. Add a line explaining each one you keep.

## Audit

| Check | Pass Condition |
|-------|---------------|
| Check script | Notes file exists |
| Warnings | Each is fixed or explained in the notes |

A "back-to-back faces" warning between two parts is expected: both keep the faces where they meet, so an opened lid is not hollow.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Final asset | `stages/04-texture/output/[slug]-final.blend` | Blender file |
| Notes | `stages/04-texture/output/[slug]-texture-notes.md` | Triangles, size, check results |
