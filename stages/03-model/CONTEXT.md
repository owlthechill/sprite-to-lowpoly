# Stage 03: Model

Build a low-poly model of the sprite, with each moving part as its own object.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 01 | `stages/01-intake/output/` | Notes and palette | Brief and colours |
| Stage 02 | `stages/02-upscale/output/[slug]-upscaled.png` | Full file | Reference image |
| Reference | `stages/03-model/references/pixel-art-rules.md` | Full file | Overrides for sprites, recipe template |
| Skill | `.agents/skills/blender-lpm-skill/SKILL.md` | "Procedure", "Style rules", "Do not" | How to build |
| Skill | `.agents/skills/blender-lpm-skill/references/reference-to-lowpoly.md` | Sections 1 to 5 | Image to model |

## Process

1. Write the audit table: parts, proportions, palette use, guessed sides. For each moving part give its object name and hinge point.
2. Write the recipe script and run it:
   `python3 .agents/skills/blender-lpm-skill/scripts/bl.py --script stages/03-model/output/<slug>-recipe.py`
3. Render the views, then compare the view that matches the sprite's camera (`front` or `side`) with the upscaled sprite:
   `python3 .agents/skills/blender-lpm-skill/scripts/bl.py --script .agents/skills/blender-lpm-skill/scripts/render_views.py -- --input stages/03-model/output/<slug>-model.blend --out stages/03-model/output/<slug>-views --ortho`
   `python3 .agents/skills/blender-lpm-skill/scripts/bl.py --script .agents/skills/blender-lpm-skill/scripts/compare_silhouette.py -- --ref stages/02-upscale/output/<slug>-upscaled.png --render stages/03-model/output/<slug>-views/front.png --out stages/03-model/output/<slug>-views/overlay.png`
4. Fix and rerun, at most three rounds.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|---------------|---------------|
| 1 | Audit table | Approve or change parts and pivots before any code |
| 4 | View sheet and overlay | Approve the shape |

## Audit

| Check | Pass Condition |
|-------|---------------|
| Silhouette | IoU at least 0.90 for a front or side sprite, 0.75 for three-quarter. Top-down: judge by eye |
| Budget | `[parts]` line in the recipe output says OK |
| Parts | One object per audit table part that moves, plus the root |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Audit table | `stages/03-model/output/[slug]-audit-table.md` | Markdown, editable |
| Recipe | `stages/03-model/output/[slug]-recipe.py` | Python, editable |
| Model | `stages/03-model/output/[slug]-model.blend` | Blender file with UVs and palette material |
| Views | `stages/03-model/output/[slug]-views/` | PNG renders and overlay |
