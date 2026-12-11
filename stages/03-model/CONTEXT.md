# Stage 03: Model

Build a low-poly model of the sprite, with each moving part as its own object.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 01 | `stages/01-intake/output/` | Notes and palette | Brief and colours |
| Stage 02 | `stages/02-views/output/` | Upscaled image and view previews | Reference and textures |
| Reference | `stages/03-model/references/pixel-art-rules.md` | Full file | Style rules, `lpm` calls, recipe template |

## Process

1. Write the audit table: parts, proportions, palette use, guessed depth and shapes. For each moving part give its object name and hinge point.
2. Write the recipe script and run it:
   `python3 .agents/skills/blender-lpm-skill/scripts/bl.py --script stages/03-model/output/<slug>-recipe.py`
3. Render the views and score the silhouette. The last argument is the sprite's camera from the intake notes:
   `python3 shared/stage.py render <slug> front|side|three-quarter|top`
4. Look at `[slug]-views/sheet.png` and the overlay. Fix and rerun, at most three rounds.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|---------------|---------------|
| 1 | Audit table | Approve or change parts and pivots before any code |
| 4 | View sheet and overlay | Approve the shape |

## Audit

| Check | Pass Condition |
|-------|---------------|
| Silhouette | `stage.py render` prints PASS. Top-down: judge the overlay by eye |
| Budget | `[parts]` line in the recipe output says OK |
| Parts | One object per audit table part that moves, plus the root |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Audit table | `stages/03-model/output/[slug]-audit-table.md` | Markdown, editable |
| Recipe | `stages/03-model/output/[slug]-recipe.py` | Python, editable |
| Model | `stages/03-model/output/[slug]-model.blend` | Blender file with UVs and palette material |
| Views | `stages/03-model/output/[slug]-views/` | PNG renders and overlay |
