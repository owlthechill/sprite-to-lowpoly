"""Run inside Blender: clean the final model, export .glb and .fbx, re-import each and verify it.

  bl.py --blend final.blend --script export.py -- <slug>
"""
import json
import struct
import sys
import tempfile
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / ".agents/skills"
for skill in ("blender-game-optimization", "blender-export-pipelines"):
    sys.path.insert(0, str(SKILLS / skill / "scripts"))
import export_asset
import make_lods
import mesh_stats

slug = sys.argv[sys.argv.index("--") + 1]
out = ROOT / "stages/05-export/output"
meshes = [o for o in bpy.data.objects if o.type == "MESH" and "lpm_tris" in o]
if not meshes:
    raise SystemExit("FAIL: no finished model found in this file")
root = next(o for o in meshes if o.parent is None)
for ob in meshes:
    make_lods.cleanup(ob)
bpy.context.view_layer.update()
# engines can't read the mask-map node chain: write the palette's fixed metallic and roughness as plain values
for material in {ob.data.materials[0] for ob in meshes}:
    shader = material.node_tree.nodes["Principled BSDF"]
    for socket, value in (("Metallic", 0.0), ("Roughness", 0.9)):
        for link in list(shader.inputs[socket].links):
            material.node_tree.links.remove(link)
        shader.inputs[socket].default_value = value
    base = shader.inputs["Base Color"].links[0].from_node
    for node in [n for n in material.node_tree.nodes if n.type == "TEX_IMAGE" and n != base]:
        material.node_tree.nodes.remove(node)


def glb_json(path):
    data = path.read_bytes()
    return json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])


def snapshot(obs):
    """name -> (parent, world position, world size, texture colours, texture coordinates)"""
    found = {}
    for ob in obs:
        base = ob.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].links[0].from_node.image
        w, h = base.size
        px = base.pixels[:]
        colours = {tuple(round(v * 255) for v in px[o:o + 3]) for o in range(0, w * h * 4, 4)}
        uvs = {(round(l.uv.x, 3), round(l.uv.y, 3)) for l in ob.data.uv_layers[0].data}
        corners = [ob.matrix_world @ v.co for v in ob.data.vertices]
        size = [max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)]
        found[ob.name] = (ob.parent.name if ob.parent else None, list(ob.matrix_world.translation), size, colours, uvs)
    return found


want = snapshot(meshes)
# mobile is the strictest game budget, so passing it suits any target
stats = mesh_stats.run(objects=[o.name for o in meshes], budget="mobile")
paths = []
for preset, ext in (("gltf", "glb"), ("roblox", "fbx")):
    path = out / f"{slug}.{ext}"
    result = export_asset.run(preset=preset, objects=[root.name], out=str(path))
    if not result["ok"]:
        raise SystemExit(f"FAIL: {preset} export: {result}")
    paths.append(path)

for m in glb_json(paths[0])["materials"]:
    pbr = m["pbrMetallicRoughness"]
    assert "metallicRoughnessTexture" not in pbr and pbr.get("metallicFactor", 1) == 0 \
        and abs(pbr.get("roughnessFactor", 1) - 0.9) < 1e-3, f"{paths[0].name}: wrong material values {pbr}"

for path in paths:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with tempfile.TemporaryDirectory() as tmp:     # FBX import unpacks textures next to the file
        copy = Path(tmp) / path.name
        copy.write_bytes(path.read_bytes())
        importer = bpy.ops.import_scene.gltf if path.suffix == ".glb" else bpy.ops.import_scene.fbx
        importer(filepath=str(copy))
        bpy.context.view_layer.update()
        got = snapshot([o for o in bpy.context.scene.objects if o.type == "MESH"])
    assert got.keys() == want.keys(), f"{path.name}: objects {sorted(got)} != {sorted(want)}"
    for name, (parent, pos, size, colours, uvs) in want.items():
        g_parent, g_pos, g_size, g_colours, g_uvs = got[name]
        assert g_parent == parent, f"{path.name}: {name} parent {g_parent} != {parent}"
        assert max(abs(a - b) for a, b in zip(pos + size, g_pos + g_size)) < 1e-3, \
            f"{path.name}: {name} pivot/size {g_pos} {g_size} != {pos} {size}"
        assert all(any(max(abs(a - b) for a, b in zip(c, d)) <= 1 for d in colours) for c in g_colours), \
            f"{path.name}: {name} colours changed"
        assert all(any(abs(u - a) < 2e-3 and abs(v - b) < 2e-3 for a, b in uvs) for u, v in g_uvs), \
            f"{path.name}: {name} texture coordinates changed"

lines = [f"# {slug} export notes", "", f"- Files: {', '.join(p.name for p in paths)}",
         f"- Triangles: {stats['total_tris']}",
         f"- Mobile budget check: {stats['budget']['over'] or 'within budget'}",
         "- Re-import check: PASS (object names, parents, pivots, sizes, colours)",
         "- Not included: collision meshes (naming differs per engine) and LODs", ""]
(out / f"{slug}-export-notes.md").write_text("\n".join(lines))
print("PASS:", ", ".join(str(p.relative_to(ROOT)) for p in paths))
