# Modelling Rules

Everything stage 03 needs to write a recipe.

## Palette and sources

- Build the palette from `[slug]-palette.json`: `P = lpm.Palette([(name, hex, 0.0, 0.9), ...])`, then `P[name]` is a colour index.
- Shapes are modelled by hand. Write down in the audit table what is guessed.
- With views (front-facing sprites): build shapes only and pass `views` to `finish_parts`. Pixel detail comes from the texture, so a flat detail needs no geometry. Colour each shape with the palette colour its bottom and its faces against other parts should show.
- Without views: every face takes one palette colour, so detail is geometry.

## Style

- Rebuild the object from primitives, flat-shaded, with no normal maps. Add geometry where it changes the outline or stands proud (rings, hinges, latches).
- Spend triangles where the outline changes; a flat region is a single quad. Curves take 6-8 sides (grips, rivets), 8-12 (domes, shafts) or 10-16 (wheels, shields).
- Real size in metres from the brief. Write proportions as ratios first, then convert.
- Neighbouring parts use contrasting colours.
- Mirror symmetric parts; add asymmetry only where the sprite shows it.
- Over budget: remove a facet ring, merge two shapes or drop a detail.

## Parts

- Each moving part (lid, door, wheel, lever) is its own object. Everything else joins the root part.
- Every part is a closed shell, including the faces hidden while the part is shut.
- Shapes inside a part sink into each other, or stand apart, by at least 2 mm: closer faces get welded or flicker and render black.
- Build in asset space: Z up, front facing -Y, base at z = 0, centred in x. The pivot is the hinge point in that space.

## `lpm` calls

`at` is the centre of the **base**, not of the shape.

| Call | Makes |
|------|-------|
| `box(name, (x, y, z), at, color, taper=(1, 1))` | Block; `taper` scales the top |
| `prism(name, sides, radius, height, at, color, radius_top=None, rotate=0)` | n-sided column, ring or rivet |
| `lathe(name, [(r, z), ...], segments, at, color)` | Revolved profile, bottom to top |
| `sweep(name, [(x, z), ...], depth, at, color, axis="y")` | Extruded outline; with `axis="z"` the outline is (x, y) |
| `plate(name, width, height, thickness, corner, at, color)` | Plate with rounded corners |
| `move(ob, dx, dy, dz)`, `rotate(ob, deg, axis, about)`, `scale(ob, sx, sy, sz, about)` | Edit in place |
| `taper(ob, factor_top, z0, z1)`, `bend(ob, radius, axis)` | Deform |
| `mirror_x(ob)` | Returns a mirrored copy as a new shape |

For pixel-exact faces, build a `bmesh` yourself (corners counter-clockwise seen from outside), then
`ob = lpm._object(name, bm, 0)` and set `ob.data.attributes["lpm_color"].data[face].value = P[name]` for each face.
Merge same-colour pixels into larger rectangles to save triangles.

## Recipe template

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
body = ...   # one object per part; join its shapes with bpy.ops.object.join()
lid = ...
V = ROOT / "stages/02-views/output"
views = {f: V / f"<slug>-view-{f}.png" for f in ("front", "back", "right", "top")}
finish_parts({"Body": body, "Lid": lid}, "Body", {"Lid": (x, y, z)}, P, budget=800, views=views)   # views=None for flat colours
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name("<slug>-model.blend")))
```

Put all files in `stages/03-model/output/`.

## Fixing the silhouette

In `overlay.png`, red is sprite only (volume missing) and green is model only (extra volume). Fix one cause per round, starting with the largest area.
