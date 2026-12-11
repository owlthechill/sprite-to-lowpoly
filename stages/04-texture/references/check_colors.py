"""Run inside Blender: every colour the model shows must come from the intake palette.

  bl.py --blend model.blend --script check_colors.py -- palette.json
"""
import json
import sys

import bpy

palette = json.load(open(sys.argv[sys.argv.index("--") + 1]))["palette"]
allowed = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in palette]
bad, used = set(), set()
for ob in [o for o in bpy.data.objects if o.type == "MESH" and "lpm_tris" in o]:
    img = bpy.data.images[ob.data.materials[0]["lpm_base_image"]]
    w, h = img.size
    px = img.pixels[:]
    for loop in ob.data.uv_layers["UVMap"].data:
        o = (int(loop.uv.y * h) * w + int(loop.uv.x * w)) * 4
        rgb = tuple(round(v * 255) for v in px[o:o + 3])
        used.add(rgb)
        if not any(max(abs(a - b) for a, b in zip(rgb, c)) <= 1 for c in allowed):
            bad.add(rgb)
if not used:
    raise SystemExit("FAIL: no finished model found in this file")
if bad:
    raise SystemExit(f"FAIL: colours not in the palette: {sorted(bad)}")
print(f"PASS: {len(used)} colours, all from the palette")
