# 2D to 3D Asset Workflow

Turns an 8-bit sprite into a low-poly game model (`.blend`, `.glb`, `.fbx`) that uses only the sprite's colours, with moving parts as separate objects. Built on Interpretable Context Methodology (https://github.com/RinDig/Interpretable-Context-Methodology).

## Folder Map

```
2d-to-3d-asset-workflow/
├── AGENTS.md          (you are here; CLAUDE.md links here)
├── CONTEXT.md         (task routing)
├── .agents/skills/    (Blender skills and the sprite-to-lowpoly runner; .claude/skills links here)
├── setup/             (settings chosen for this workflow)
├── shared/            (sprite.py: intake, upscale, archive; parts.py: separate parts)
├── stages/            (hold files only while a run is in progress)
│   ├── 01-intake/     (drop the 8-bit image in input/)
│   ├── 02-upscale/    (higher resolution reference)
│   ├── 03-model/      (low-poly model with palette UVs)
│   ├── 04-texture/    (colour check, quality gate, final .blend)
│   ├── 05-export/     (.glb and .fbx)
│   └── 06-archive/    (move the run to runs/)
└── runs/[slug]/       (finished runs, ignored by git)
```

## Triggers

| Keyword | Action |
|---------|--------|
| `setup` | Show `setup/questionnaire.md` and change a setting if asked |
| `status` | List finished runs in `runs/`. For the run in progress, a stage is COMPLETE if its `output/` has files other than `.gitkeep`, otherwise PENDING |

## What to Load

Load only the current stage's `CONTEXT.md` and the files in its Inputs table.

## Stage Handoffs

Each stage writes to its own `output/`. The next stage reads from there. One run at a time: stage 06 empties the stages.

- Files are named `[slug]-[artifact].[ext]`, for example `lamp-upscaled.png`. A slug is lowercase letters, digits and hyphens.
- Binary outputs get a short `[slug]-[stage]-notes.md` beside them.
- All paths in stage files and commands are relative to the project root. Run commands from there.
