# Pixel Art Rules

Changes to `blender-lpm-skill` for this pipeline. Where they disagree with the skill, these win.

## Palette

- Build the palette from `[slug]-palette.json`, not `PALETTE_ROMAN`. Use metallic 0 and roughness 0.9:
  `lpm.Palette([(name, hex, 0.0, 0.9), ...])`
- Every face takes one palette colour, unchanged.

## One view only

- The sprite is the only reference. Model from it by hand: the skill's turnaround, fal.ai and 3D generator routes stay unused.
- Write down in the audit table what is guessed for the sides and back.

## Parts

- Each moving part (lid, door, wheel, lever) is its own object. Everything else joins the root part.
- Every part is a closed shell, including the faces hidden while the part is shut.
- Build in asset space: base at z = 0, centred in x, front facing -Y. The pivot is the hinge point in that space.
- `finish_parts` replaces `lpm.finish` and `lpm.export_unity`. Stage 05 does all exports.

## Recipe template

`lpm.box(name, size, at, color)`: `at` is the centre of the **base**, not of the box.

```python
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / ".agents/skills/blender-lpm-skill/scripts"), str(ROOT / "shared")]
import lpm
from parts import finish_parts

lpm.reset()
P = lpm.Palette([...])
# one lpm object per part. Primitives joined into one part overlap, or stay apart, by at least 2 mm:
# closer faces get welded and render black.
body = ...
lid = ...
finish_parts({"Body": body, "Lid": lid}, "Body", {"Lid": (x, y, z)}, P, budget=800)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name("<slug>-model.blend")))
```

## Output

- Put all files in `stages/03-model/output/`, not the paths shown in the skill.
