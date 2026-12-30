# Animation, rigging, characters and simulation

## Contents
Animation, Rigging, Characters, Cloth, Hair and feathers, Physics and fluids, Vehicles

## Animation

| Term | Fixes | How | Src |
|---|---|---|---|
| Easing and spacing | robotic linear moves | ease in and out, heavy things start and stop slowly | R |
| Anticipation and follow-through | actions start and end abruptly | small opposite move before, overshoot and settle after | R |
| Arcs | joints move in straight lines | hands, head, hips travel on curves | R |
| Weight shift | character glides | hips drop on contact and move over the planted foot | R |
| Secondary motion | body moves, nothing reacts | hair, clothes, antennae, bags lag behind (spring bones) | R |
| Offset and overlap | everything moves on the same frame | stagger hips, chest, head, arms by a few frames | R |
| Idle life | frozen when still | breathing 12 to 18 a minute, blink every 3 to 5 s, small sway | R |
| Motion capture, retargeting | hand-keyed humans look wrong | retarget, clean jitter, lock feet | R |
| Blending and state machine | animations snap | crossfade 0.15 to 0.3 s, additive layers for breathing and aim | R |
| Root motion or speed matching | sliding feet | clip stride must equal travel speed. Walk is about 1.4 m/s | R |

## Rigging

| Term | Fixes | How | Src |
|---|---|---|---|
| Inverse kinematics | feet sink or float, rider sits stiffly | IK for feet on ground and hands on grips, with pole targets | V2 V5 |
| IK and FK switching | arcs or contacts are hard | FK for free swings, IK for contact | R |
| Weight painting | joints collapse, skin tears | normalize, 4 influences for games, test extreme poses | R |
| Twist bones | candy-wrapper wrists and shoulders | split forearm and upper arm twist | R |
| Dual quaternion skinning | volume loss on rotation | preserve volume option. Check the exporter supports it | R |
| Corrective shape keys | flat elbows, broken shoulders | drive a shape from joint angle | R |
| Control rig vs deform bones | unusable rig, broken export | export deform bones only | R |
| Joint limits | knees bend backwards | rotation limits | R |
| Mechanical constraints | pistons and suspension detach | aim and copy constraints | R |

## Characters

| Term | Fixes | How |
|---|---|---|
| Skin layers | mannequin skin | colour variation, pores in normal, oily zones in roughness, subsurface |
| Eyes | dead stare | separate cornea with its own highlight, wet line, lids follow gaze, eyes lead the head |
| Facial shape keys | frozen face | visemes and expressions, slightly asymmetric |
| Asymmetry | uncanny mirrored face | small left and right differences |
| Muscle and jiggle | rigid flesh on impact | soft-body or spring bones, very subtle |

## Cloth

| Term | Fixes | How | Real-time stand-in |
|---|---|---|---|
| Cloth simulation | clothes like painted shell | even mesh density, pin waist and shoulders, collide with body | baked vertex animation or spring bones |
| Fabric weight | silk behaves like canvas | change mass and bending, see table | vertex shader wind |
| Self-collision | folds pass through | enable, distance near cloth thickness | rarely affordable |
| Sewing and pattern | shrink-wrapped garments | flat panels stitched by sewing springs | pre-baked |
| Pressure | flat cushions, balloons | pressure on closed mesh | morph targets |
| Wrinkle maps | smooth bent sleeves | blend normal maps by joint angle | same |
| Thickness, seams, hems | paper-thin garments | solidify after sim, stitch detail in normal | same |
| Wind | dead flags and curtains | force with turbulence | sine plus noise in vertex shader |

Blender starting points (mass is per vertex, so retune when mesh density changes):

| Fabric | mass | tension | bending |
|---|---|---|---|
| Silk | 0.15 | 5 | 0.05 |
| Cotton | 0.3 | 15 | 0.5 |
| Denim | 1.0 | 40 | 10 |
| Leather | 0.4 | 80 | 150 |
| Rubber | 3.0 | 15 | 25 |

## Hair and feathers

| Term | Fixes | How | Real-time stand-in | Src |
|---|---|---|---|---|
| Strand groom | helmet hair | guides, clumping, frizz, taper, flyaways | hair cards with alpha | R |
| Feather groom | birds look like folded paper | layered feathers along flow, primaries fan out in flight | instanced feather cards | V2 |
| Fur shells | plush looks smooth | stacked offset layers | same | R |
| Hair shading | plastic highlight | anisotropic two-lobe highlight | anisotropy on cards | R |

## Physics and fluids

| Term | Fixes | How | Real-time stand-in | Src |
|---|---|---|---|---|
| Particle systems | tyres and water disturb nothing | spray, dust, sparks, debris with gravity and drag, soft-edged | GPU particles | V1 V3 |
| Rigid bodies | things fall like feathers or stick | real mass, friction, bounce | Rapier or Jolt | R |
| Fracture physics | crash through unbroken objects | pre-fracture, swap on impact, add dust | same | V5 |
| Volumetric fire and smoke | cardboard explosion | simulation with temperature colour, light the surroundings | flipbook sprites plus a light | V5 |
| Ocean or wave shader | flat blue floor | summed Gerstner or FFT waves, fresnel, foam at crests and shore | same | V6 V8 |
| Water interaction | objects pasted on water | wake, ripples, splash, wet line | normal-map ripples | R |
| Ground interaction | no trace of movement | footprints, tyre ruts, bent grass | decals | V3 |

## Vehicles

| Term | Fixes | How | Src |
|---|---|---|---|
| Wheel rotation match | sliding tyres | angle += distance / radius | V1 |
| Suspension | car glued to a plane | per-wheel spring and damper, body pitches when braking, rolls in turns | V1 |
| Lean | bike turns upright | lean angle = atan(v squared / (g * turn radius)) | V5 |
| Traffic simulation | frozen or clone drivers | lane following, gaps, avoidance | V5 V6 |
| Banking | aircraft yaws flat | roll into the turn before the heading changes | R |
| Heat haze and exhaust | dead engines | distortion and faint emissive behind nozzles | R |
