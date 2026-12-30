# Blender realism kit: procedural materials and modelling helpers that need no downloads.
# Cycles, Blender 5.x. Units are metres. Tested with bpy 5.3.1.
#
#   import sys; sys.path.insert(0, r"<skill>/scripts")
#   import blender_kit as kit
#   scene = kit.new_scene("shot")                      # leaves other scenes alone
#   oak = kit.wood("oak", axis="X")                    # axis = direction the grain runs
#   kit.plank(scene, "seat", 1.5, 0.096, 0.034, (0, 0, 0.45), oak)
#   kit.sky_light(scene, sun_elevation=44, sun_azimuth=205)
#   kit.camera(scene, (1, -2.5, 1.15), (0, 0, 0.45), lens=50, fstop=2.8)
#   kit.render(scene, "/tmp/shot.png", samples=128)
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

rnd = random.uniform

# ---------------- shader helpers ----------------
class Tree:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.bsdf = self.t.nodes["Principled BSDF"]
    def node(self, kind, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n
    def link(self, a, b):
        self.t.links.new(a, b)
    def set(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.link(value, socket)
        else:
            socket.default_value = value
    def math(self, op, a, b=None, clamp=True):
        n = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        return n.outputs[0]
    def mix(self, a, b, fac, blend='MIX'):
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        self.set(n.inputs[0], fac)
        for socket, v in ((n.inputs[6], a), (n.inputs[7], b)):
            self.set(socket, (*v, 1) if isinstance(v, tuple) else v)
        return n.outputs[2]
    def remap(self, v, lo, hi, to_lo=0.0, to_hi=1.0):
        n = self.node('ShaderNodeMapRange', clamp=True)
        for i, val in enumerate((v, lo, hi, to_lo, to_hi)):
            self.set(n.inputs[i], val)
        return n.outputs[0]
    def coords(self, scale=(1, 1, 1), world=False, per_object=True):
        if world:
            v = self.node('ShaderNodeNewGeometry').outputs['Position']
        else:
            v = self.node('ShaderNodeTexCoord').outputs['Object']
        if per_object:
            info = self.node('ShaderNodeObjectInfo')
            off = self.node('ShaderNodeVectorMath', operation='SCALE')
            self.link(info.outputs['Random'], off.inputs['Scale'])
            off.inputs[0].default_value = (37, 17, 29)
            plus = self.node('ShaderNodeVectorMath', operation='ADD')
            self.link(v, plus.inputs[0]); self.link(off.outputs[0], plus.inputs[1])
            v = plus.outputs[0]
        m = self.node('ShaderNodeMapping')
        self.link(v, m.inputs['Vector'])
        m.inputs['Scale'].default_value = scale
        return m.outputs[0]
    def noise(self, vec, scale, detail=6, rough=0.6, distort=0.0):
        n = self.node('ShaderNodeTexNoise')
        self.link(vec, n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = distort
        return n.outputs['Fac']
    def voronoi(self, vec, scale, feature='F1'):
        n = self.node('ShaderNodeTexVoronoi', feature=feature)
        self.link(vec, n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        return n.outputs['Distance']
    def ao(self, distance):
        """1 in creases and at contacts, 0 in the open."""
        n = self.node('ShaderNodeAmbientOcclusion', samples=8)
        n.inputs['Distance'].default_value = distance
        return self.remap(n.outputs['AO'], 0.35, 0.95, 1.0, 0.0)
    def edges(self, radius):
        """1 on corners, 0 on flat faces."""
        b = self.node('ShaderNodeBevel', samples=8)
        b.inputs['Radius'].default_value = radius
        g = self.node('ShaderNodeNewGeometry')
        d = self.node('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        self.link(b.outputs[0], d.inputs[0]); self.link(g.outputs['True Normal'], d.inputs[1])
        return self.remap(d.outputs['Value'], 0.995, 0.93, 0.0, 1.0)
    def facing_up(self):
        g = self.node('ShaderNodeNewGeometry')
        s = self.node('ShaderNodeSeparateXYZ')
        self.link(g.outputs['Normal'], s.inputs[0])
        return self.remap(s.outputs['Z'], 0.6, 1.0)
    def height(self):
        g = self.node('ShaderNodeNewGeometry')
        s = self.node('ShaderNodeSeparateXYZ')
        self.link(g.outputs['Position'], s.inputs[0])
        return s.outputs['Z']
    def bump(self, layers):
        normal = None
        for h, strength, dist in layers:
            n = self.node('ShaderNodeBump')
            n.inputs['Strength'].default_value = strength
            n.inputs['Distance'].default_value = dist
            self.link(h, n.inputs['Height'])
            if normal:
                self.link(normal, n.inputs['Normal'])
            normal = n.outputs['Normal']
        self.link(normal, self.bsdf.inputs['Normal'])
    def out(self, color=None, rough=None, **inputs):
        if color is not None:
            self.set(self.bsdf.inputs['Base Color'], color)
        if rough is not None:
            self.set(self.bsdf.inputs['Roughness'], rough)
        for k, v in inputs.items():
            self.set(self.bsdf.inputs[k.replace('_', ' ')], v)
        return self.m

def wood(name, axis='X'):
    t = Tree(name)
    stretch = {'X': (1.2, 22, 22), 'Y': (22, 1.2, 22), 'Z': (22, 22, 1.2)}[axis]
    grain = t.noise(t.coords(stretch), 3.0, 8, 0.65, 1.6)
    fibre = t.noise(t.coords([s * 6 for s in stretch]), 4.0, 4, 0.7)
    patch = t.noise(t.coords((1, 1, 1)), 3.5, 4)
    col = t.mix((0.10, 0.045, 0.018), (0.34, 0.18, 0.07), t.remap(grain, 0.38, 0.66))
    col = t.mix(col, (0.045, 0.022, 0.012), t.remap(fibre, 0.55, 0.72))
    # Sun bleaching on top faces, in patches.
    silver = t.math('MULTIPLY', t.facing_up(), t.remap(patch, 0.4, 0.68))
    col = t.mix(col, (0.30, 0.25, 0.19), t.math('MULTIPLY', silver, 0.75))
    wear = t.math('MULTIPLY', t.edges(0.006), t.remap(t.noise(t.coords((1, 1, 1)), 30), 0.4, 0.62))
    col = t.mix(col, (0.36, 0.24, 0.13), t.math('MULTIPLY', wear, 0.7))
    dirt = t.ao(0.05)
    col = t.mix(col, (0.035, 0.026, 0.016), t.math('MULTIPLY', dirt, 0.85))
    rough = t.remap(patch, 0.35, 0.65, 0.42, 0.68)
    rough = t.math('ADD', rough, t.math('MULTIPLY', dirt, 0.25))
    t.bump([(grain, 0.5, 0.0016), (fibre, 0.6, 0.0005)])
    return t.out(col, rough)

def iron():
    t = Tree("iron")
    v = t.coords((1, 1, 1))
    pit = t.noise(v, 160, 3)
    big = t.noise(v, 7, 6)
    chip = t.math('MULTIPLY', t.edges(0.004), t.remap(t.noise(v, 45, 5), 0.48, 0.58))
    rustmask = t.math('MAXIMUM', chip, t.remap(t.noise(v, 14, 8, 0.7), 0.64, 0.7))
    rust = t.mix((0.11, 0.035, 0.008), (0.28, 0.11, 0.025), t.remap(t.noise(v, 90), 0.4, 0.65))
    col = t.mix((0.012, 0.018, 0.016), rust, rustmask)
    dirt = t.ao(0.04)
    col = t.mix(col, (0.05, 0.038, 0.022), t.math('MULTIPLY', dirt, 0.7))
    rough = t.math('ADD', t.remap(big, 0.35, 0.65, 0.26, 0.45), t.math('MULTIPLY', rustmask, 0.4))
    t.bump([(pit, 0.25, 0.0008), (rustmask, 0.3, 0.0006)])
    return t.out(col, rough, Metallic=t.remap(rustmask, 0, 1, 0.35, 0.0))

def terracotta():
    t = Tree("terracotta")
    v = t.coords((1, 1, 1))
    mott = t.noise(v, 9, 8, 0.65)
    speck = t.voronoi(v, 140)
    col = t.mix((0.30, 0.085, 0.032), (0.55, 0.22, 0.095), t.remap(mott, 0.38, 0.62))
    col = t.mix(col, (0.62, 0.42, 0.28), t.remap(speck, 0.18, 0.05))
    z = t.height()
    damp = t.remap(t.math('ADD', z, t.math('MULTIPLY', t.noise(v, 14), 0.12, False), False), 0.20, 0.13)
    col = t.mix(col, (0.11, 0.045, 0.025), t.math('MULTIPLY', damp, 0.8))
    salt_band = t.math('MULTIPLY', t.remap(z, 0.10, 0.19), t.remap(z, 0.27, 0.18))
    salt = t.math('MULTIPLY', salt_band, t.remap(t.noise(v, 22, 10, 0.75), 0.48, 0.66))
    col = t.mix(col, (0.62, 0.55, 0.47), salt)
    col = t.mix(col, (0.06, 0.05, 0.02), t.math('MULTIPLY', t.ao(0.05), 0.7))
    rough = t.remap(damp, 0, 1, 0.82, 0.45)
    t.bump([(mott, 0.25, 0.002), (speck, 0.25, 0.001), (t.noise(v, 320, 2), 0.3, 0.0005)])
    return t.out(col, rough)

def stone():
    t = Tree("stone")
    v = t.coords((1, 1, 1))
    big = t.noise(v, 2.5, 9, 0.68)
    speck = t.voronoi(v, 110)
    info = t.node('ShaderNodeObjectInfo')
    col = t.mix((0.13, 0.115, 0.095), (0.34, 0.30, 0.245), t.remap(big, 0.36, 0.64))
    col = t.mix(col, (0.24, 0.17, 0.11), t.remap(info.outputs['Random'], 0.3, 1.0, 0.0, 0.7))
    col = t.mix(col, (0.48, 0.45, 0.4), t.remap(speck, 0.2, 0.05))
    moss = t.math('MULTIPLY', t.ao(0.05), t.remap(t.noise(t.coords((1, 1, 1), True, False), 2.2, 8), 0.45, 0.6))
    col = t.mix(col, (0.045, 0.075, 0.012), moss)
    rough = t.remap(big, 0.35, 0.65, 0.72, 0.9)
    t.bump([(big, 0.6, 0.012), (speck, 0.35, 0.003), (t.noise(v, 90, 3), 0.4, 0.0015)])
    return t.out(col, rough)

def soil():
    t = Tree("soil")
    v = t.coords((1, 1, 1))
    crumbs = t.voronoi(v, 60)
    col = t.mix((0.018, 0.011, 0.006), (0.09, 0.055, 0.03), t.remap(t.noise(v, 25, 8), 0.4, 0.65))
    t.bump([(crumbs, 1.0, 0.008), (t.noise(v, 150), 0.6, 0.002)])
    return t.out(col, 0.95)

def plaster():
    t = Tree("plaster")
    v = t.coords((1, 1, 1), True, False)
    cloud = t.noise(v, 1.4, 10, 0.68)
    col = t.mix((0.52, 0.40, 0.26), (0.68, 0.57, 0.41), t.remap(cloud, 0.38, 0.62))
    z = t.height()
    # Rain streaks, and splash dirt climbing from the ground.
    streak = t.noise(t.coords((14, 14, 0.7), True, False), 1.0, 6, 0.65)
    col = t.mix(col, (0.30, 0.22, 0.14), t.math('MULTIPLY', t.remap(streak, 0.55, 0.75), t.remap(z, 0.2, 1.6, 0.2, 0.8)))
    splash = t.remap(t.math('ADD', z, t.math('MULTIPLY', t.noise(v, 7, 10, 0.75), -0.55, False), False), 0.06, -0.2)
    col = t.mix(col, (0.13, 0.10, 0.055), t.math('MULTIPLY', splash, 0.9))
    cv = t.node('ShaderNodeVectorMath', operation='ADD')
    jitter = t.node('ShaderNodeTexNoise'); t.link(v, jitter.inputs['Vector'])
    jitter.inputs['Scale'].default_value, jitter.inputs['Detail'].default_value = 5.0, 9.0
    off = t.node('ShaderNodeVectorMath', operation='SCALE'); t.link(jitter.outputs['Color'], off.inputs[0]); off.inputs['Scale'].default_value = 0.45
    t.link(v, cv.inputs[0]); t.link(off.outputs[0], cv.inputs[1])
    crack = t.math('MULTIPLY', t.remap(t.voronoi(cv.outputs[0], 1.1, 'DISTANCE_TO_EDGE'), 0.0022, 0.0004),
                   t.remap(t.noise(v, 0.9), 0.58, 0.66))
    col = t.mix(col, (0.09, 0.065, 0.04), crack)
    fine = t.noise(v, 120, 3)
    height = t.math('SUBTRACT', t.noise(v, 9, 6), crack, False)
    t.bump([(height, 0.45, 0.012), (fine, 0.3, 0.002)])
    return t.out(col, 0.9)

def leafmat(name, a, b, trans=0.35):
    t = Tree(name)
    v = t.coords((1, 1, 1))
    info = t.node('ShaderNodeObjectInfo')
    col = t.mix(a, b, info.outputs['Random'])
    col = t.mix(col, (0.28, 0.22, 0.02), t.remap(t.noise(v, 18, 4), 0.62, 0.74))
    out = t.node('ShaderNodeOutputMaterial') if not any(n.type == 'OUTPUT_MATERIAL' for n in t.t.nodes) else next(n for n in t.t.nodes if n.type == 'OUTPUT_MATERIAL')
    tr = t.node('ShaderNodeBsdfTranslucent')
    bright = t.mix(col, (0.45, 0.6, 0.05), 0.5)
    t.link(bright, tr.inputs['Color'])
    mixer = t.node('ShaderNodeMixShader')
    mixer.inputs[0].default_value = trans
    t.out(col, t.remap(t.noise(v, 30), 0.4, 0.6, 0.3, 0.5))
    t.link(t.bsdf.outputs[0], mixer.inputs[1]); t.link(tr.outputs[0], mixer.inputs[2])
    t.link(mixer.outputs[0], out.inputs['Surface'])
    return t.m

# ---------------- scene, camera, render ----------------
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

# ---------------- modelling ----------------
def roughen(me, amount, scale, seed=0.0):
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    normals = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, normals):
        v.co += n * (noise.fractal(v.co * scale + off, 0.9, 2.0, 4) * amount)
    me.update()

def lathe(name, profile, segments=96, wobble=0.0):
    bm = bmesh.new()
    rings = []
    for i in range(segments):
        a = i / segments * math.tau
        k = 1 + wobble * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
        rings.append([bm.verts.new((r * k * math.cos(a), r * k * math.sin(a), z)) for r, z in profile])
    for i in range(segments):
        a, b = rings[i], rings[(i + 1) % segments]
        for j in range(len(profile) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bm(name, bm)

def tube(scene, name, points, radius, mat, taper=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = radius, 6, True
    s = cu.splines.new('BEZIER')
    s.bezier_points.add(len(points) - 1)
    for i, (p, bp) in enumerate(zip(points, s.bezier_points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = 1.0 if taper is None else 1.0 + (taper - 1.0) * i / (len(points) - 1)
    return add(scene, name, cu, loc=loc, mat=mat)

def screw(scene, pos, metal, slot_mat, axis='Z'):
    profile = [(0.0, 0.0036), (0.0052, 0.0032), (0.0082, 0.0016), (0.0088, 0.0)]
    rot = (0, 0, 0) if axis == 'Z' else (math.radians(90), 0, 0)
    o = add(scene, "screw", lathe("screw", profile, 20), loc=pos, rot=rot, mat=metal)
    slot = add(scene, "slot", box("slot", 0.011, 0.0018, 0.0012), loc=pos, rot=(rot[0], 0, rnd(0, 3.1)), mat=slot_mat)
    slot.location = Vector(pos) + (Vector((0, 0, 0.0034)) if axis == 'Z' else Vector((0, -0.0034, 0)))
    if axis == 'Y':
        slot.rotation_euler = (math.radians(90), rnd(0, 3.1), 0)


# ---------------- ready pieces ----------------
def plank(scene, name, length, width, thick, loc, mat, rot=(0, 0, 0), sag=0.006, seed=0):
    """A board along X with eased edges, a slight sag and an uneven face."""
    me = box(name, length, width, thick, bevel=min(width, thick) * 0.14, cuts=24)
    if width > thick:
        for v in me.vertices:
            t = v.co.x / (length / 2)
            v.co.z -= sag * (1 - t * t) * rnd(0.85, 1.15)
        me.update()
    roughen(me, 0.0016, 9, seed)
    return add(scene, name, me, loc=loc, rot=rot, mat=mat)

def leaf_mesh(length, width, curl, seed):
    """One folded, curled leaf or grass blade along +X."""
    bm = bmesh.new()
    n, m = 12, 6
    rows = []
    for i in range(n + 1):
        t = i / n
        w = width * math.sin(math.pi * min(t * 0.92 + 0.03, 1)) ** 0.85 * (1 - 0.25 * t)
        row = []
        for j in range(m + 1):
            s = j / m * 2 - 1
            z = curl * length * t * t * -1 + abs(s) ** 1.4 * w * 0.45 - (0.0012 if j == m // 2 else 0)
            z += noise.noise(Vector((t * 5 + seed, s * 3, 0))) * width * 0.12
            row.append(bm.verts.new((t * length, s * w, z)))
        rows.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    return mesh_from_bm("leaf", bm)

def leaf_set(mat, count=8, length=(0.05, 0.072), width=(0.017, 0.025), curl=(0.1, 0.4)):
    """A few different leaf meshes to instance. Never use one leaf for everything."""
    out = []
    for k in range(count):
        me = leaf_mesh(rnd(*length), rnd(*width), rnd(*curl), k * 7 + 1)
        me.materials.append(mat)
        out.append(me)
    return out

def place_leaf(scene, meshes, pos, direction, size):
    d = direction.normalized()
    q = Matrix.Rotation(rnd(-0.7, 0.7), 4, d).to_quaternion() @ d.to_track_quat('X', 'Z')
    o = add(scene, "leaf", random.choice(meshes), loc=pos)
    o.rotation_mode, o.rotation_quaternion, o.scale = 'QUATERNION', q, (size,) * 3
    return o

def plant(scene, base, leaves, stem_mat, stems=26, spread=0.21, height=(0.16, 0.42), per_stem=22):
    """A leafy shrub: curved tapered stems with leaves in a spiral."""
    base = Vector(base)
    for s in range(stems):
        a = s * 2.399 + rnd(-0.3, 0.3)
        r = rnd(0.02, spread)
        h = rnd(*height) * max(1 - r, 0.4)
        p0 = base + Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, 0))
        p2 = base + Vector((math.cos(a) * r, math.sin(a) * r, 0.03 + h))
        p1 = p0.lerp(p2, 0.5) + Vector((0, 0, h * 0.25))
        tube(scene, "stem", [p0, p1, p2], 0.0035, stem_mat, taper=0.3)
        for i in range(per_stem):
            t = 0.12 + 0.88 * i / max(per_stem - 1, 1)
            ang = i * 2.399 + a
            place_leaf(scene, leaves, p0.lerp(p1, t).lerp(p1.lerp(p2, t), t),
                       Vector((math.cos(ang), math.sin(ang), rnd(-0.1, 0.75))), rnd(0.55, 1.05) * (1 - 0.35 * t))

def pot_with_soil(scene, loc, clay_mat, soil_mat):
    """Terracotta pot, 42 cm wide and 36 cm tall, with a thick rim and lumpy soil."""
    prof = [(0.0, 0.008), (0.112, 0.008), (0.122, 0.014), (0.128, 0.03), (0.152, 0.12), (0.172, 0.21), (0.184, 0.285),
            (0.188, 0.298), (0.204, 0.302), (0.209, 0.312), (0.209, 0.345), (0.204, 0.355), (0.188, 0.357),
            (0.178, 0.350), (0.172, 0.31), (0.16, 0.26), (0.0, 0.26)]
    add(scene, "pot", lathe("pot", prof, 128, wobble=0.012), loc=loc, mat=clay_mat)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=0.172)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.xy.length > 0.168], context='VERTS')
    for v in bm.verts:
        v.co.z = 0.305 + 0.02 * (1 - (v.co.xy.length / 0.17) ** 2) + noise.fractal(v.co * 45, 1, 2, 4) * 0.012
    add(scene, "soil", mesh_from_bm("soil", bm), loc=loc, mat=soil_mat)

def paving(scene, x0, x1, y0, y1, stone_mat, soil_mat, z=0.0):
    """Irregular slabs with soil joints. Top surface sits near z."""
    y, k = y0, 0
    while y < y1:
        depth = rnd(0.34, 0.46)
        x = x0 - rnd(0, 0.4)
        while x < x1:
            width = rnd(0.36, 0.72)
            sx, sy = width - 0.014, min(y + depth, y1) - y - 0.014
            if sy > 0.05:
                me = box("slab", sx, sy, 0.06, bevel=0.007, cuts=14)
                for v in me.vertices:
                    v.co.x += noise.noise(Vector((v.co.y * 14, k, 0))) * 0.006
                    v.co.y += noise.noise(Vector((v.co.x * 14, 0, k))) * 0.006
                me.update()
                roughen(me, 0.0045, 6, k)
                add(scene, "slab", me, loc=(x + width / 2, y + 0.007 + sy / 2, z - 0.032 + rnd(-0.004, 0.003)),
                    rot=(rnd(-0.008, 0.008), rnd(-0.008, 0.008), rnd(-0.006, 0.006)), mat=stone_mat)
            x += width
            k += 1
        y += depth
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=260, y_segments=160, size=1)
    for v in bm.verts:
        v.co.x = (x0 + x1) / 2 + v.co.x * ((x1 - x0) / 2 + 0.6)
        v.co.y = (y0 + y1) / 2 + v.co.y * (y1 - y0) / 2
        v.co.z = z - 0.013 + noise.fractal(v.co * 30, 1, 2, 4) * 0.006
    add(scene, "joint_soil", mesh_from_bm("joint", bm), mat=soil_mat)

def pebbles(scene, mat, points, size=(0.003, 0.011)):
    """Grit. Pass more points along walls and edges, where it collects in real life."""
    meshes = []
    for i in range(6):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        me = mesh_from_bm("pebble", bm)
        roughen(me, 0.35, 1.4, i + 3)
        me.materials.append(mat)
        meshes.append(me)
    for x, y in points:
        s = rnd(*size)
        o = add(scene, "pebble", random.choice(meshes), loc=(x, y, s * 0.35 - 0.004), rot=(rnd(0, 3), rnd(0, 3), rnd(0, 3)))
        o.scale = (s, s * rnd(0.7, 1.3), s * rnd(0.4, 0.7))

def wall(scene, x0, x1, height, y, mat, bulge=0.018):
    """A wall facing -Y that is not perfectly flat."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=420, y_segments=190, size=1)
    for v in bm.verts:
        x, z = (x0 + x1) / 2 + v.co.x * (x1 - x0) / 2, (v.co.y + 1) / 2 * height - 0.03
        v.co = Vector((x, y + noise.fractal(Vector((x * 1.3, z * 1.3, 0.3)), 0.9, 2, 5) * bulge, z))
    bm.normal_update()
    if sum(f.normal.y for f in list(bm.faces)[:50]) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return add(scene, "wall", mesh_from_bm("wall", bm), mat=mat)

def sun_direction(elevation, azimuth):
    e, a = math.radians(elevation), math.radians(azimuth)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))

def sky_light(scene, sun_elevation=44, sun_azimuth=205, strength=0.12, exposure=-1.9):
    """Physical sky with its sun. The sun is very bright, so exposure goes down, not strength to zero."""
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    nt = world.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation, sky.sun_rotation, sky.sun_disc = math.radians(sun_elevation), math.radians(sun_azimuth), True
    nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = strength
    scene.world = world
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass
    scene.view_settings.exposure = exposure

def dapple(scene, leaves, target, sun_elevation=44, sun_azimuth=205, distance=3.2, clusters=38):
    """Tree shadow from a branch the camera never sees. Breaks up large flat walls and ground."""
    anchor = Vector(target) + sun_direction(sun_elevation, sun_azimuth) * distance
    for c in range(clusters):
        centre = anchor + Vector((random.gauss(0, 0.34), random.gauss(0, 0.2), random.gauss(0, 0.26)))
        for i in range(34):
            o = place_leaf(scene, leaves, centre + Vector((random.gauss(0, 0.07), random.gauss(0, 0.07), random.gauss(0, 0.05))),
                           Vector((rnd(-1, 1), rnd(-1, 1), rnd(-0.7, 0.5))), rnd(1.1, 1.9))
            o.visible_camera = False
