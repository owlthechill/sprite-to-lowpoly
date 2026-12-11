"""Turn recipe parts into separate game-ready objects: shared palette, hinge pivots, watertight if the budget allows.

  from parts import finish_parts
  finish_parts({"Body": body, "Lid": lid}, "Body", {"Lid": (0, 0.3, 0.5)}, palette, budget)
"""
import bmesh
import bpy
from mathutils import Matrix, Vector

import lpm

EPS = 1e-5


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


def finish_parts(parts, root, pivots, palette, budget):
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
