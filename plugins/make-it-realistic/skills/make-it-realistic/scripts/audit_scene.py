"""Report common realism faults in the open Blender scene. Read-only.

Usage: blender -b file.blend --python audit_scene.py
Or: import audit_scene; audit_scene.audit()
"""
import bpy
from mathutils import Vector


def _principled(mat):
    tree = getattr(mat, "node_tree", None)
    if not tree:
        return None
    return next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def audit(scene=None):
    scene = scene or bpy.context.scene
    issues = []
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]

    for o in meshes:
        if any(abs(s - 1) > 1e-3 for s in o.scale):
            issues.append(f"{o.name}: scale not applied (breaks bevel and physics)")
        polys = len(o.data.polygons)
        has_bevel = any(m.type == "BEVEL" for m in o.modifiers)
        flat = polys and not all(p.use_smooth for p in o.data.polygons)
        d = o.dimensions
        ground_like = d.z < 0.3 and min(d.x, d.y) > 5
        if 6 <= polys <= 5000 and flat and not has_bevel and not ground_like:
            issues.append(f"{o.name}: possible razor edges, no bevel (ignore for flat cards)")
        if not any(s.material for s in o.material_slots):
            issues.append(f"{o.name}: no material")

    seen = set()
    for o in meshes:
        for slot in o.material_slots:
            mat = slot.material
            if not mat or mat.name in seen:
                continue
            seen.add(mat.name)
            node = _principled(mat)
            if not node:
                continue
            inp = node.inputs
            if not inp["Roughness"].is_linked:
                issues.append(f"material {mat.name}: uniform roughness, consider variation")
            if not inp["Normal"].is_linked:
                issues.append(f"material {mat.name}: no normal or bump detail")
            metal = inp["Metallic"]
            if not metal.is_linked and 0.05 < metal.default_value < 0.95:
                issues.append(f"material {mat.name}: metallic should be 0 or 1")
            base = inp["Base Color"]
            if not base.is_linked:
                rgb = base.default_value[:3]
                if max(rgb) < 0.012 or min(rgb) > 0.87:
                    issues.append(f"material {mat.name}: albedo outside physical range")

    lights = [o for o in scene.objects if o.type == "LIGHT" and not o.hide_render]
    world = scene.world
    has_env = bool(world and world.node_tree and any(
        n.type in {"TEX_ENVIRONMENT", "TEX_SKY"} for n in world.node_tree.nodes))
    if not lights and not has_env:
        issues.append("lighting: no lights and no environment")
    if not has_env:
        issues.append("lighting: no HDRI or sky (fine for a controlled studio setup)")

    cam = scene.camera
    if not cam:
        issues.append("camera: none set")
    elif cam.data.type == "PERSP" and not 18 <= cam.data.lens <= 200:
        issues.append(f"camera: unusual focal length {cam.data.lens:.0f} mm")

    if scene.view_settings.view_transform == "Standard":
        issues.append("color: view transform is Standard, use AgX")
    if scene.frame_end > scene.frame_start and scene.objects and not scene.render.use_motion_blur:
        if any(o.animation_data and o.animation_data.action for o in scene.objects):
            issues.append("animation: motion blur is off")

    # Objects hovering just above another surface usually mean missing contact.
    bounds = {}
    for o in meshes:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        bounds[o.name] = tuple((min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3))
    for name, b in bounds.items():
        below = [c[2][1] for n, c in bounds.items() if n != name
                 and c[0][0] <= b[0][1] and c[0][1] >= b[0][0]
                 and c[1][0] <= b[1][1] and c[1][1] >= b[1][0]
                 and c[2][1] <= b[2][0] + 1e-4]
        if below:
            gap = b[2][0] - max(below)
            if 0.002 < gap < 0.15:
                issues.append(f"{name}: hovers {gap * 100:.1f} cm above the surface below")
    return issues


if __name__ == "__main__":
    found = audit()
    print(f"REALISM AUDIT: {len(found)} item(s)")
    for line in found:
        print(" -", line)
