# Settings

Answered when the workflow was built. Edit here and in the named file to change one.

| Setting | Value | Used in |
|---------|-------|---------|
| Reference views | Single sprite, no fal.ai | `stages/03-model/references/pixel-art-rules.md` |
| Texture style | Flat palette colours from the sprite | `stages/03-model/references/pixel-art-rules.md` |
| Delivered files | `.blend`, `.glb`, `.fbx` | `stages/04-texture/CONTEXT.md`, `stages/05-export/references/export.py` |
| Moving parts | Separate objects with a hinge pivot, no bones | `stages/03-model/references/pixel-art-rules.md` |
| Mesh | Watertight if it fits the budget | `shared/parts.py` |
| Upscaled size | Longest side up to 1024 px | `shared/sprite.py` |

Asked on every run instead: asset name, real size in metres, triangle budget.
