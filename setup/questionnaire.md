# Settings

Answered when the workflow was built. Edit here and in the named file to change one.

| Setting | Value | Used in |
|---------|-------|---------|
| Reference views | Front sprite plus views; image generation only after asking | `stages/02-views/CONTEXT.md` |
| Texture style | Pixel textures from the views, palette colours only; flat colours without views | `shared/parts.py` |
| Delivered files | `.blend`, `.glb`, `.fbx` | `stages/04-texture/CONTEXT.md`, `stages/05-export/references/export.py` |
| Moving parts | Separate objects with a hinge pivot, no bones | `stages/03-model/references/pixel-art-rules.md` |
| Mesh | Watertight if it fits the budget | `shared/parts.py` |
| Upscaled size | Longest side up to 1024 px | `shared/sprite.py` |

Asked on every run instead: asset name, real size in metres, triangle budget.
