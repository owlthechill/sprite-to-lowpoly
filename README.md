# 2D to 3D Asset Workflow

Turns an 8-bit sprite into a low-poly game model (`.blend`, `.glb`, `.fbx`) that uses only the sprite's colours, with moving parts as separate objects. An AI coding agent runs it stage by stage, with you approving the parts and the shape.

## Requirements

- Blender 5.2 or newer, on `PATH` or set in `BLENDER_EXE`
- Python 3 with Pillow
- Optional: an image generation tool in your agent, for the other sides
- A coding agent that can read files and run commands

On Windows, clone with `git config --global core.symlinks true` so `CLAUDE.md` and `.claude/skills` stay links.

## Use

1. Put a sprite with a transparent background (PNG, GIF, lossless WebP, TGA or TIFF) in `stages/01-intake/input/`.
2. Run `/sprite-to-lowpoly`, or ask your agent to read `AGENTS.md` and run the workflow.
3. The last stage moves everything to `runs/<name>/`, which git ignores.

Only use sprites you have the right to use.

## Licence and credits

MIT, see `LICENSE`. The Blender skills are third-party work, see `THIRD_PARTY_NOTICES.md`. The folder layout follows [Interpretable Context Methodology](https://github.com/RinDig/Interpretable-Context-Methodology).
