# The same brief written the quick way: primitives, flat materials, one sun.
import bpy, bmesh, math, random, sys, os
if HERE not in sys.path: sys.path.insert(0, HERE)
from common import *

random.seed(3)
scene = new_scene("mir_basic")

def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m

wood, metal = mat("wood", (0.25, 0.12, 0.05)), mat("metal", (0.03, 0.03, 0.035), 0.4)
clay, leaf = mat("clay", (0.45, 0.15, 0.07)), mat("leaf", (0.05, 0.22, 0.04))
stone, wall = mat("stone", (0.32, 0.3, 0.27)), mat("wall", (0.6, 0.52, 0.42))

add(scene, "ground", box("ground", 8, 8, 0.1), loc=(0, 0, -0.05), mat=stone)
add(scene, "wall", box("wall", 8, 0.2, 3), loc=(0, 0.75, 1.5), mat=wall)
for y in (-0.16, -0.06, 0.04, 0.14):
    add(scene, "seat", box("s", 1.5, 0.085, 0.035), loc=(-0.25, y, 0.45), mat=wood)
for z in (0.62, 0.73, 0.84):
    add(scene, "back", box("b", 1.5, 0.03, 0.085), loc=(-0.25, 0.22, z), mat=wood)
for x in (-0.95, 0.45):
    for y, h in ((-0.18, 0.45), (0.2, 0.9)):
        add(scene, "leg", box("l", 0.05, 0.05, h), loc=(x, y, h / 2), mat=metal)
    add(scene, "arm", box("a", 0.05, 0.46, 0.04), loc=(x, 0.0, 0.66), mat=metal)

def cylinder(r1, r2, h):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=h)
    return mesh_from_bm("cyl", bm, smooth=False)

add(scene, "pot", cylinder(0.13, 0.19, 0.34), loc=(0.85, -0.05, 0.17), mat=clay)
for i in range(14):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.07, 0.11))
    add(scene, "bush", mesh_from_bm("ico", bm, smooth=False),
        loc=(0.85 + random.uniform(-0.14, 0.14), -0.05 + random.uniform(-0.12, 0.12), 0.45 + random.uniform(0, 0.22)), mat=leaf)

sun = bpy.data.lights.new("sun", 'SUN')
sun.energy = 3
add(scene, "sun", sun, rot=(math.radians(45), 0, math.radians(30)))
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.6, 0.8, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
scene.world = world
camera(scene, (0.95, -2.5, 1.15), (0.0, 0.05, 0.45), lens=50)
render(scene, os.path.join(OUT, "without_skill.png"), samples=SAMPLES, res=RES)
