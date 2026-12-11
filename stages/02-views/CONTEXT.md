# Stage 02: Views

Enlarge the sprite, then get the other sides of the asset. The views become the model's textures.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stage 01 | `stages/01-intake/output/` | Notes and palette | Brief, colour symbols |
| Stage 02 | `stages/02-views/output/[slug]-view-front.png` | Full file | The sprite at one pixel per art pixel, made by intake |

## Process

Stage 01 intake already made the upscaled sprite and the front view. If they are missing, run `python3 shared/sprite.py upscale <slug>` or rerun intake.

Skip the rest when the intake notes give a camera other than `front`: those assets use flat colours, with no views.

1. Work out the depth in sprite pixels: depth in metres divided by (width in metres / front view width in pixels).
2. Get `back`, `top` and one side (`left` or `right`; the other mirrors it, so add both only if they differ). For each, take the first source available:
   - an image the user supplies;
   - an image generation tool, if you have one. It sends the sprite to an outside service and may cost money, so ask the user before every use;
   - your own drawing, as a `.txt` grid in `stages/02-views/output/`: one row per line, one symbol per pixel from the intake palette list, `.` for empty.
3. Fit each one to the pixel grid and palette:
   `python3 shared/sprite.py view <slug> <face> <file> --depth <pixels>`
   Keep downloaded or generated originals in `stages/02-views/output/` as `[slug]-source-<face>.png`.
4. Where views disagree, the front sprite wins on size and colour.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|---------------|---------------|
| 3 | The `-preview.png` of every view | Approve or redraw each |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Upscaled image | `stages/02-views/output/[slug]-upscaled.png` | PNG |
| Views | `stages/02-views/output/[slug]-view-<face>.png` | PNG, palette colours only |
