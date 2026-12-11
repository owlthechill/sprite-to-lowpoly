"""python3 .agents/skills/blender-lpm-skill/scripts/bl.py --script shared/test_parts.py"""
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / ".agents/skills/blender-lpm-skill/scripts"), str(ROOT / "shared")]
import lpm
from parts import finish_parts


def split_box():
    """A closed box, except that one face is two quads: a T-junction on both sides of the split."""
    bm = bmesh.new()
    quads = [
        [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)],          # bottom
        [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],          # top
        [(0, 0, 0), (1, 0, 0), (1, 0, .5), (0, 0, .5)],        # front, lower half
        [(0, 0, .5), (1, 0, .5), (1, 0, 1), (0, 0, 1)],        # front, upper half
        [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],          # right
        [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)],          # back
        [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)],          # left
    ]
    for q in quads:
        bm.faces.new([bm.verts.new(p) for p in q])
    ob = lpm._object("Box", bm, 0)
    ob.data.attributes["lpm_color"].data[3].value = 1             # the upper front half is blue
    return ob


for budget, closed in ((800, True), (14, False)):
    lpm.reset()
    palette = lpm.Palette([("red", "#ff0000", 0.0, 0.9), ("blue", "#0000ff", 0.0, 0.9)])
    ob = finish_parts({"Box": split_box()}, "Box", {}, palette, budget)["Box"]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for face in ob.data.polygons:
        c = face.center
        want = palette.uv(1 if abs(c.y) < 1e-6 and c.z > .5 else 0)
        for i in face.loop_indices:
            assert (ob.data.uv_layers["UVMap"].data[i].uv - Vector(want)).length < 1e-6, (budget, tuple(c))
    assert (ob["lpm_open_edges"] == 0) == closed, (budget, ob["lpm_open_edges"])
    assert min(t[0].face.calc_area() for t in bm.calc_loop_triangles()) > 1e-6
    assert closed or ob["lpm_tris"] == 14, "over budget keeps the original faces"
print("ok")
