# Stage 04: Quality Check

Confirm the texture matches the sprite, run quality checks and save the final Blender file.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 03 | `stages/03-model/output/[slug]-model.blend` | Full file | Model to check |
| Stage 01 | `stages/01-intake/output/` | Palette and notes | Allowed colours and budget |

## Process

Replace `<slug>`, `<budget>` and the object names. `BL` stands for `python3 .agents/skills/blender-lpm-skill/scripts/bl.py`; type it out.

1. Colours:
   `BL --blend stages/03-model/output/<slug>-model.blend --script stages/04-texture/references/check_colors.py -- stages/01-intake/output/<slug>-palette.json`
2. Gate report:
   `BL --script .agents/skills/blender-lpm-skill/scripts/inspect_scene.py -- --input stages/03-model/output/<slug>-model.blend --out stages/04-texture/output/<slug>-inspect.json`
   `python3 .agents/skills/blender-lpm-skill/scripts/gate_report.py stages/04-texture/output/<slug>-inspect.json --class static-prop --budget <budget>`
3. Asset QA, naming every part:
   `BL --blend stages/03-model/output/<slug>-model.blend --script .agents/skills/blender-asset-qa/scripts/qa_check.py -- --objects Body Lid`
4. If anything fails, change the stage 03 recipe, rebuild, and start again at step 1.
5. Copy the model: `cp stages/03-model/output/<slug>-model.blend stages/04-texture/output/<slug>-final.blend`
6. Write the notes: triangles, size, check results, and the open edge count from the `[parts]` line of the recipe output.

## Audit

| Check | Pass Condition |
|-------|---------------|
| Same style | `check_colors.py` prints PASS |
| Gate report | PASS |
| Asset QA | No errors except "zero-area UV faces", warnings fixed or explained |
| Watertight | 0 open edges, or the notes record the count and why (usually the budget) |

"zero-area UV faces" is expected: each face points at one spot in the palette texture, which is how it gets a flat colour. This also makes `qa_check.py` report `"pass": false`.

A "back-to-back faces" warning between two parts is also expected: both keep the faces where they meet, so an opened lid is not hollow.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Final asset | `stages/04-texture/output/[slug]-final.blend` | Blender file |
| Notes | `stages/04-texture/output/[slug]-texture-notes.md` | Triangles, size, check results |
