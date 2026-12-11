# Stage 02: Upscale

Make a larger copy of the sprite for use as the modelling reference.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 01 | `stages/01-intake/output/[slug]-source.png` | Full file | Image to enlarge |

## Process

1. Run `python3 shared/sprite.py upscale <slug>`.

Nearest-neighbour at a whole-number factor is the only resize used: smoothing and AI upscalers add colours that are not in the sprite.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Upscaled image | `stages/02-upscale/output/[slug]-upscaled.png` | PNG |
| Notes | `stages/02-upscale/output/[slug]-upscale-notes.md` | Method and scale factor |
