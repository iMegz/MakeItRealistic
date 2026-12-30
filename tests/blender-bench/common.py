import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

def new_scene(name):
    """A separate scene, so whatever is open stays untouched."""
    old = bpy.data.scenes.get(name)
    if old:
        for o in list(old.collection.objects):
            bpy.data.objects.remove(o)
        bpy.data.scenes.remove(old)
    scene = bpy.data.scenes.new(name)
    if bpy.context.window:
        bpy.context.window.scene = scene
    return scene

def add(scene, name, data, loc=(0, 0, 0), rot=(0, 0, 0), mat=None):
    o = bpy.data.objects.new(name, data)
    o.location, o.rotation_euler = loc, rot
    if mat and hasattr(data, "materials"):
        data.materials.clear()
        data.materials.append(mat)
    scene.collection.objects.link(o)
    return o

def mesh_from_bm(name, bm, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    return me

def box(name, sx, sy, sz, bevel=0.0, cuts=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    if bevel:
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.5]
        bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=3, affect='EDGES', profile=0.6)
    return mesh_from_bm(name, bm, smooth=bool(bevel))

def camera(scene, pos, target, lens=50, fstop=None):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    o = add(scene, "cam", cam, loc=pos)
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(target) - Vector(pos)).length
        cam.dof.aperture_fstop = fstop
    scene.camera = o
    return o

def render(scene, path, samples=128, res=(1600, 1000)):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = path
    scene.render.image_settings.file_format = 'PNG'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = 'GPU'
                break
        except Exception:
            continue
    bpy.ops.render.render(write_still=True, scene=scene.name)
    print("rendered", path, "device", scene.cycles.device)
