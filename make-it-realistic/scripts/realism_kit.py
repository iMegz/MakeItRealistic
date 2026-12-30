"""Small Blender 5.x helpers. Import and call only what the scene needs."""
import math
import bpy


def setup_render(engine="CYCLES", samples=128, motion_blur=False):
    s = bpy.context.scene
    s.render.engine = engine  # "CYCLES" or "BLENDER_EEVEE"
    if engine == "CYCLES":
        s.cycles.samples = samples
        s.cycles.use_denoising = True
    s.view_settings.view_transform = "AgX"
    s.render.use_motion_blur = motion_blur
    s.render.motion_blur_shutter = 0.5


def bevel(obj, width=0.005, segments=3):
    """width is in metres. Apply object scale first."""
    mod = obj.modifiers.new("RealBevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    wn = obj.modifiers.new("RealNormals", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    for p in obj.data.polygons:
        p.use_smooth = True
    return mod


def surface(name, color, roughness=0.5, metallic=0.0, variation=0.15,
            bump=0.15, detail_scale=25.0, bump_distance=0.002):
    """Principled material with noise driven roughness and bump."""
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic

    coords = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = detail_scale
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])

    remap = nt.nodes.new("ShaderNodeMapRange")
    remap.inputs["From Min"].default_value = 0.3
    remap.inputs["From Max"].default_value = 0.7
    remap.inputs["To Min"].default_value = max(0.0, roughness - variation)
    remap.inputs["To Max"].default_value = min(1.0, roughness + variation)
    nt.links.new(noise.outputs["Fac"], remap.inputs["Value"])
    nt.links.new(remap.outputs["Result"], bsdf.inputs["Roughness"])

    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = bump_distance
    nt.links.new(noise.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def sun(elevation_deg=12, azimuth_deg=135, strength=4.0, color=(1.0, 0.72, 0.48)):
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = strength
    data.color = color
    data.angle = math.radians(0.53)
    obj = bpy.data.objects.new("Sun", data)
    obj.rotation_euler = (math.radians(90 - elevation_deg), 0, math.radians(azimuth_deg))
    bpy.context.collection.objects.link(obj)
    return obj


def environment(hdri_path=None, strength=1.0, color=(0.35, 0.5, 0.8)):
    """HDRI when a file is given, otherwise a soft sky colour as fill."""
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    bg.inputs["Strength"].default_value = strength
    if hdri_path:
        tex = nt.nodes.new("ShaderNodeTexEnvironment")
        tex.image = bpy.data.images.load(hdri_path)
        nt.links.new(tex.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (*color, 1.0)
    return world


def camera(location, target, lens=50, fstop=None):
    from mathutils import Vector
    data = bpy.data.cameras.new("Cam")
    data.lens = lens
    obj = bpy.data.objects.new("Cam", data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    direction = Vector(target) - Vector(location)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if fstop:
        data.dof.use_dof = True
        data.dof.focus_distance = direction.length
        data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = obj
    return obj


FABRICS = {  # mass, tension, bending
    "silk": (0.15, 5, 0.05),
    "cotton": (0.3, 15, 0.5),
    "denim": (1.0, 40, 10),
    "leather": (0.4, 80, 150),
    "rubber": (3.0, 15, 25),
}


def cloth(obj, fabric="cotton", pin_group=None, self_collision=True, quality=8):
    mass, tension, bend = FABRICS[fabric]
    mod = obj.modifiers.new("Cloth", "CLOTH")
    st = mod.settings
    st.quality = quality
    st.mass = mass
    st.tension_stiffness = st.compression_stiffness = st.shear_stiffness = tension
    st.bending_stiffness = bend
    if pin_group:
        st.vertex_group_mass = pin_group
    mod.collision_settings.use_self_collision = self_collision
    mod.collision_settings.self_distance_min = 0.003
    return mod


def collider(obj, thickness=0.005):
    obj.modifiers.new("Collision", "COLLISION")
    obj.collision.thickness_outer = thickness
