"""Turn recipe parts into separate game-ready objects: shared texture, hinge pivots, watertight if the budget allows.

  from parts import finish_parts
  finish_parts({"Body": body, "Lid": lid}, "Body", {"Lid": (0, 0.3, 0.5)}, palette, budget, views)

With views ({"front": png, "back": png, "left"/"right": png, "top": png}) the faces are textured from them.
"""
import bmesh
import bpy
from mathutils import Matrix, Vector

import lpm

EPS = 1e-5
SWATCH = 4
# face normal (axis, sign) -> view shown there, then (axis, sign) of the picture's right and up directions
FACING = {(1, -1): ("front", (0, 1), (2, 1)), (1, 1): ("back", (0, -1), (2, 1)),
          (0, 1): ("right", (1, 1), (2, 1)), (0, -1): ("left", (1, -1), (2, 1)),
          (2, 1): ("top", (0, 1), (1, 1))}


def _open_edges(bm):
    return sum(len(e.link_faces) != 2 for e in bm.edges)


def _tris(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def _close_t_junctions(bm):
    """Split each open edge at the vertices lying on it, then fan the split faces so no triangle is flat."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    split = set()
    for edge in [e for e in bm.edges if len(e.link_faces) == 1]:
        a, b = edge.verts
        ab = b.co - a.co
        on = []
        for v in bm.verts:
            t = (v.co - a.co).dot(ab) / ab.length_squared
            if EPS < t < 1 - EPS and (a.co + ab * t - v.co).length < EPS:
                on.append((t, v.co.copy()))
        prev = a
        for _, co in sorted(on, key=lambda x: x[0]):
            if (co - prev.co).length < EPS:
                continue
            split.update(edge.link_faces)
            _, new = bmesh.utils.edge_split(edge, prev, (co - prev.co).length / (b.co - prev.co).length)
            new.co = co
            edge = next(e for e in new.link_edges if e.other_vert(new) is b)
            prev = new
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    if split:
        bmesh.ops.poke(bm, faces=[f for f in split if f.is_valid])


def _load_view(path):
    """Rows bottom-up, with empty pixels filled from their neighbours so no face shows a hole."""
    image = bpy.data.images.load(str(path))
    w, h = image.size
    px = list(image.pixels)
    grid = [[tuple(px[(y * w + x) * 4:(y * w + x) * 4 + 3]) if px[(y * w + x) * 4 + 3] > .5 else None
             for x in range(w)] for y in range(h)]
    bpy.data.images.remove(image)
    while any(None in row for row in grid):
        grid = [[c or next((grid[j][i] for i, j in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                            if 0 <= i < w and 0 <= j < h and grid[j][i]), None)
                 for x, c in enumerate(row)] for y, row in enumerate(grid)]
    return grid


def _atlas(name, views, palette):
    """One image: the views side by side, with a row of palette swatches above them for the flat faces."""
    grids = {face: _load_view(path) for face, path in views.items()}
    for a, b in (("left", "right"), ("right", "left")):
        if a not in grids and b in grids:
            grids[a] = [row[::-1] for row in grids[b]]
    missing = {v[0] for v in FACING.values()} - grids.keys()
    if missing:
        raise SystemExit(f"FAIL: missing views: {sorted(missing)}")
    top = max(len(g) for g in grids.values())
    width = max(sum(len(g[0]) for g in grids.values()), SWATCH * len(palette.entries))
    height = top + SWATCH
    px = [0.0, 0.0, 0.0, 1.0] * (width * height)
    def put(x, y, colour):
        px[(y * width + x) * 4:(y * width + x) * 4 + 3] = colour
    rects, left = {}, 0
    for face, grid in grids.items():
        for y, row in enumerate(grid):
            for x, colour in enumerate(row):
                put(left + x, y, colour)
        rects[face] = (left / width, 0, len(grid[0]) / width, len(grid) / height)
        left += len(grid[0])
    for i, entry in enumerate(palette.entries):
        for x in range(i * SWATCH, (i + 1) * SWATCH):
            for y in range(top, height):
                put(x, y, lpm._hex(entry[1]))
    image = bpy.data.images.new(f"{name}_BaseColor", width, height, alpha=False)
    image.pixels = px
    image.pack()
    swatches = [((i + .5) * SWATCH / width, (top + SWATCH / 2) / height) for i in range(len(palette.entries))]
    return image, rects, swatches


def _texture(obs, root, palette, views):
    """Project the views onto the faces. Bottoms and faces against another part keep their recipe colour."""
    image, rects, swatches = _atlas(root, views, palette)
    material = bpy.data.materials.new(f"M_{root}")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image, texture.interpolation = image, "Closest"
    shader = nodes["Principled BSDF"]
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.9
    material["lpm_base_image"] = image.name

    boxes = {n: [(min(v.co[i] for v in o.data.vertices), max(v.co[i] for v in o.data.vertices))
                 for i in range(3)] for n, o in obs.items()}
    lo = [min(b[i][0] for b in boxes.values()) for i in range(3)]
    hi = [max(b[i][1] for b in boxes.values()) for i in range(3)]
    for name, ob in obs.items():
        me = ob.data
        old = me.materials[0]
        colours = me.attributes["lpm_color"].data
        for poly in me.polygons:
            axis = max(range(3), key=lambda i: abs(poly.normal[i]))
            side = FACING.get((axis, 1 if poly.normal[axis] > 0 else -1))
            probe = poly.center + poly.normal * 1e-3
            covered = any(all(a - EPS <= probe[i] <= b + EPS for i, (a, b) in enumerate(box))
                          for other, box in boxes.items() if other != name)
            for li in poly.loop_indices:
                if side is None or covered:
                    uv = swatches[colours[poly.index].value]
                else:
                    view, right, up = side
                    p = me.vertices[me.loops[li].vertex_index].co
                    u, v = (((p[i] - lo[i]) if s > 0 else (hi[i] - p[i])) / (hi[i] - lo[i]) for i, s in (right, up))
                    x, y, w, h = rects[view]
                    uv = (x + u * w, y + v * h)
                me.uv_layers["UVMap"].data[li].uv = uv
        me.materials[0] = material
        if old.users == 0:
            images = [old[k] for k in ("lpm_base_image", "lpm_mask_image") if k in old]
            bpy.data.materials.remove(old)
            for key in images:
                bpy.data.images.remove(bpy.data.images[key])


def finish_parts(parts, root, pivots, palette, budget, views=None):
    """parts: {name: lpm object}, each a closed shell built in asset space (base at z=0, centred in x).
    pivots: {name: hinge point} for moving parts. Returns {name: object}; every other part is a child of root."""
    obs = {n: lpm.finish(n, [ob], palette, ground=False, center=False) for n, ob in parts.items()}
    material = obs[root].data.materials[0]
    for name, ob in obs.items():
        if name != root:
            old = ob.data.materials[0]
            images = [old[k] for k in ("lpm_base_image", "lpm_mask_image")]
            ob.data.materials[0] = material
            bpy.data.materials.remove(old)
            for image in images:
                bpy.data.images.remove(bpy.data.images[image])

    # closing T-junctions costs triangles: keep it only if the whole asset still fits the budget
    closed = {}
    for name, ob in obs.items():
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        _close_t_junctions(bm)
        closed[name] = bm
    use_closed = sum(map(_tris, closed.values())) <= budget
    for name, ob in obs.items():
        if use_closed:
            closed[name].to_mesh(ob.data)
        closed[name].free()
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        ob["lpm_tris"], ob["lpm_open_edges"], ob["lpm_budget"] = _tris(bm), _open_edges(bm), budget
        bm.free()

    if views:
        _texture(obs, root, palette, views)

    for name, ob in obs.items():
        pivot = Vector(pivots.get(name, (0, 0, 0)))
        ob.data.transform(Matrix.Translation(-pivot))
        ob.location = pivot
        if name != root:
            ob.parent = obs[root]
    bpy.context.view_layer.update()
    total = sum(ob["lpm_tris"] for ob in obs.values())
    opened = sum(ob["lpm_open_edges"] for ob in obs.values())
    print(f"[parts] {total} tris / budget {budget} -> {'OK' if total <= budget else 'OVER BUDGET'}; open edges {opened}")
    return obs
