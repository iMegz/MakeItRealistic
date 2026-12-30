# The same brief built with make-it-realistic, using only the skill's Blender kit.
import math, random, sys, os
if KIT not in sys.path: sys.path.insert(0, KIT)
from blender_kit import *

random.seed(7)
scene = new_scene("mir_real")
WOOD, IRON, CLAY, STONE, SOIL, PLASTER = wood("wood"), iron(), terracotta(), stone(), soil(), plaster()
LEAF = leafmat("leaf", (0.025, 0.09, 0.012), (0.11, 0.24, 0.035))
DEAD = leafmat("dead", (0.16, 0.07, 0.015), (0.35, 0.2, 0.04), 0.2)
STEM = leafmat("stem", (0.09, 0.07, 0.02), (0.14, 0.12, 0.03), 0.0)
BLADE = leafmat("blade", (0.06, 0.14, 0.015), (0.2, 0.3, 0.05))

# bench
BX = -0.25
for i, y in enumerate((-0.185, -0.075, 0.035, 0.145)):
    z = 0.455 + rnd(-0.002, 0.002)
    plank(scene, "seat", 1.52 + rnd(-0.008, 0.008), 0.096, 0.034, (BX + rnd(-0.006, 0.006), y, z), WOOD,
          rot=(rnd(-0.008, 0.008), 0, rnd(-0.004, 0.004)), seed=i)
    for x in (-0.69, 0.69):
        screw(scene, (BX + x + rnd(-0.004, 0.004), y + rnd(-0.004, 0.004), z + 0.0172), IRON, SOIL)
for i, z in enumerate((0.615, 0.725, 0.835)):
    y = 0.225 + (z - 0.6) * 0.17
    plank(scene, "back", 1.52 + rnd(-0.008, 0.008), 0.03, 0.092, (BX + rnd(-0.006, 0.006), y, z), WOOD,
          rot=(math.radians(-10), rnd(-0.005, 0.005), 0), seed=i + 9)
    for x in (-0.69, 0.69):
        screw(scene, (BX + x + rnd(-0.004, 0.004), y - 0.0165, z + rnd(-0.01, 0.01)), IRON, SOIL, 'Y')
for x in (BX - 0.69, BX + 0.69):
    for points, radius in (
        ([(x, -0.235, 0.012), (x, -0.20, 0.10), (x, -0.185, 0.25), (x, -0.215, 0.40), (x, -0.225, 0.44)], 0.019),
        ([(x, 0.33, 0.012), (x, 0.235, 0.18), (x, 0.225, 0.40), (x, 0.262, 0.62), (x, 0.31, 0.89)], 0.019),
        ([(x, -0.225, 0.428), (x, 0.0, 0.415), (x, 0.23, 0.43)], 0.015),
        ([(x, -0.19, 0.44), (x, -0.215, 0.58), (x, -0.19, 0.655), (x, 0.05, 0.668), (x, 0.255, 0.645)], 0.017),
        ([(x, -0.19, 0.655), (x, -0.258, 0.64), (x, -0.262, 0.59), (x, -0.232, 0.578), (x, -0.225, 0.607), (x, -0.24, 0.615)], 0.010),
        ([(x, -0.19, 0.17), (x, -0.02, 0.29), (x, 0.225, 0.20)], 0.010)):
        tube(scene, "frame", points, radius, IRON)
    for y in (-0.237, 0.332):
        add(scene, "foot", lathe("foot", [(0.0, 0.016), (0.022, 0.016), (0.031, 0.008), (0.033, 0.0), (0.0, 0.0)], 32), loc=(x, y, 0), mat=IRON)

# pot, ground, wall
POT = Vector((0.82, -0.08, 0))
LEAVES = leaf_set(LEAF)
pot_with_soil(scene, POT, CLAY, SOIL)
plant(scene, POT + Vector((0, 0, 0.31)), LEAVES, STEM)
paving(scene, -2.6, 2.6, -1.9, 0.645, STONE, SOIL)
pebbles(scene, STONE, [(rnd(-2, 2), 0.63 - abs(random.gauss(0, 0.09))) for i in range(300)])
pebbles(scene, STONE, [(rnd(-2, 2), rnd(-1.6, 0.6)) for i in range(120)], size=(0.002, 0.006))
dead = leaf_set(DEAD, 4, (0.05, 0.075), (0.02, 0.028), (-0.25, 0.3))
for i in range(46):
    near = i % 3
    base = POT if near == 0 else Vector((rnd(-1.3, 1.3), 0.55 if near == 1 else rnd(-1.3, 0.4), 0))
    a = rnd(0, math.tau)
    place_leaf(scene, dead, Vector((base.x + rnd(-0.3, 0.3), min(base.y + rnd(-0.28, 0.1), 0.6), rnd(0.002, 0.008))),
               Vector((math.cos(a), math.sin(a), rnd(-0.05, 0.12))), rnd(0.6, 1.0))
blades = leaf_set(BLADE, 5, (0.07, 0.13), (0.0035, 0.0036), (0.3, 0.8))
for c in range(34):
    cx, cy = rnd(-1.9, 1.9), 0.632 - abs(random.gauss(0, 0.012))
    for i in range(int(rnd(8, 28))):
        a = rnd(0, math.tau)
        place_leaf(scene, blades, Vector((cx + rnd(-0.025, 0.025), cy, -0.008)),
                   Vector((math.cos(a) * 0.5, math.sin(a) * 0.3 - 0.2, rnd(0.5, 1.4))), rnd(0.35, 1.0))
wall(scene, -3.2, 3.2, 2.4, 0.665, PLASTER)

sky_light(scene, SUN_EL, SUN_AZ, SKY_STRENGTH, EXPOSURE)
dapple(scene, LEAVES, (-0.75, 0.66, 1.0), SUN_EL, SUN_AZ)
camera(scene, (0.95, -2.5, 1.15), (0.0, 0.05, 0.43), lens=50, fstop=2.8)
render(scene, os.path.join(OUT, NAME), samples=SAMPLES, res=RES)
