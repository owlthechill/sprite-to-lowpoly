"""Run inside Blender: every colour in the model's texture must come from the intake palette.

  bl.py --blend model.blend --script check_colors.py -- palette.json
"""
import json
import sys

import bpy

palette = json.load(open(sys.argv[sys.argv.index("--") + 1]))["palette"]
allowed = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in palette] + [(0, 0, 0)]
used = set()
for ob in [o for o in bpy.data.objects if o.type == "MESH" and "lpm_tris" in o]:
    img = bpy.data.images[ob.data.materials[0]["lpm_base_image"]]
    w, h = img.size
    px = img.pixels[:]
    uvs = [loop.uv for loop in ob.data.uv_layers["UVMap"].data]
    if any(not (-1e-4 <= c <= 1 + 1e-4) for uv in uvs for c in uv):
        raise SystemExit(f"FAIL: {ob.name} has UVs outside the texture")
    used |= {tuple(round(v * 255) for v in px[o:o + 3]) for o in range(0, w * h * 4, 4)}
if not used:
    raise SystemExit("FAIL: no finished model found in this file")
# black is also the filler of unused texture space
bad = sorted(c for c in used if not any(max(abs(a - b) for a, b in zip(c, d)) <= 1 for d in allowed))
if bad:
    raise SystemExit(f"FAIL: colours not in the palette: {bad}")
print(f"PASS: {len(used)} colours, all from the palette")
