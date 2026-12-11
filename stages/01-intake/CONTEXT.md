# Stage 01: Intake

Check the sprite, extract its palette and record the brief for this run.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| User | `stages/01-intake/input/` | One still image with a transparent background: PNG, GIF, lossless WebP, TGA or TIFF | The source sprite |

## Process

1. Ask the user for the asset name (the slug), real size in metres (width, height, depth) and triangle budget. Suggest a triangle budget: prop 800, hero weapon 1200, shield or helmet 1500, modular building piece 600 to 3000.
2. Run `python3 shared/sprite.py intake stages/01-intake/input/<file> <slug>`. If it reports another run, archive that one first (stage 06).
3. Look at the sprite. Note what it shows, the camera it is drawn from (front, side, three-quarter or top-down) and which parts would move.
4. Write the notes file with these fields: Asset, Size (width, height and depth in metres), Triangle budget, Camera, Source (pixel size and art scale), Subject, Moving parts.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Source copy | `stages/01-intake/output/[slug]-source.png` | PNG with on/off transparency |
| Palette | `stages/01-intake/output/[slug]-palette.json` | Size and hex colours |
| Notes | `stages/01-intake/output/[slug]-intake-notes.md` | Brief and camera angle |
