---
name: make-it-realistic
description: Turn toy-looking 3D into believable, cinematic 3D by choosing the right techniques for the scene. Use whenever the user builds or improves anything in 3D, in Three.js, React Three Fiber, WebGL, WebGPU, Blender (bpy), games, 3D websites, renders or animations, including models, materials, cloth, hair, skin, rigging, characters, vehicles, cities, landscapes, water, fire, lighting, cameras or post-processing. Trigger on "make it realistic", "looks fake", "looks like a toy", "looks plastic", "looks like a video game", "cinematic", "photoreal", "better graphics", or Arabic requests such as "خليه واقعي", even if the user never names a technique.
---

# Make it realistic

"Make it realistic" gives no direction. Realism comes from naming the specific thing that is wrong and applying the technique that fixes it. This skill does that translation. It is a menu, not a checklist: pick the items the scene needs. A small object may need six; a whole neighbourhood needs far more.

## Workflow

### 1. Read the context
Work these out from the request and the project. Ask only if a wrong guess would waste a lot of work.

- **Engine**: Three.js or R3F, Blender, or something else.
- **Delivery**: live in a browser or game (frame budget matters) or an offline render or video (quality matters).
- **Subject and distance**: hero object, character, environment, and how close the camera gets. Detail that covers under a few pixels is wasted.
- **Time, weather, mood**: this decides the whole lighting setup.
- **Motion**: still image, moving camera, moving objects, or characters.
- **Style**: photoreal or stylized. Stylized work still benefits from good light and weight, but not from skin pores and dirt.

### 2. Look before you choose
Get references first. For a real object or place, gather photos (working artists collect 15 to 30, some showing it in its normal surroundings) or ask the person for them. If you have none, write down the real dimensions, materials and signs of use before modelling. Put the render beside the reference and compare.

Render or screenshot the current state and look at it. For Blender, also run `scripts/audit_scene.py`. Write down what reads as fake, in plain words ("edges are razor sharp", "car floats", "everything is equally shiny").

### 3. Pick techniques from the symptoms

| What you see | Reach for | Reference |
|---|---|---|
| Boxy, blocky, toy shapes | hard-surface modelling, subdivision, correct proportions | modeling-materials |
| Razor edges, no highlights on corners | bevels, weighted normals | modeling-materials |
| Flat ground or mountains | displacement, ridged and erosion noise | modeling-materials |
| Plastic look, uniform shine | PBR values, roughness variation, normal map | modeling-materials |
| Too clean, too new | weathering, decals, edge wear, colour variation | modeling-materials |
| Flat, grey, no depth | one strong key light, HDRI or sky, tone mapping | light-camera |
| Objects float | contact shadows, ambient occlusion | light-camera |
| Far things as crisp as near things | aerial perspective, fog | light-camera |
| Looks like a screenshot, not a photo | focal length, depth of field, motion blur, grade | light-camera |
| Stiff or weightless movement | easing, weight shift, secondary motion, IK | motion-rigging-sim |
| Feet slide, joints collapse | foot locking, weight painting, twist bones | motion-rigging-sim |
| Cloth, hair, water, fire look solid | the matching simulation or shader | motion-rigging-sim |
| Empty world | instancing, scatter, procedural architecture, traffic | modeling-materials |

References live in `references/`. Read only the ones the symptoms point to:

- `modeling-materials.md`: shape, surface, scattering of props and worlds.
- `light-camera.md`: lighting, atmosphere, lens, post-processing.
- `motion-rigging-sim.md`: animation, rigging, characters, cloth, hair, physics, fluids, vehicles.
- `walkthroughs.md`: read for any large scene seen from the air and on foot (estates, campuses, city blocks).
- `recipes.md`: ready starting stacks for common scene types. Good first stop for a new scene.
- `threejs.md` or `blender.md`: engine specifics and current API changes. Read the one in use before writing code.
- `video-sources.md`: the original videos and their words, if the user asks where something came from.

### Primitives in a Three.js scene: use the kit, do not improvise
If rocks, grass, trees, water, ground or box buildings are bare primitives in flat colour, copy `assets/three-realism-kit.js` into the project and use it. It is tested code: `rockGeometry` + `rockMaterial`, `grassField`, `reedClump`, `tree`, `worldMaterial` (grass, soil, sand, rock, plaster, asphalt, paving), `facadeMaterial` + `facadeBox`, `skyEnvironment`, `waterMaterial`, `composerWithAO`. Replace the old meshes rather than adding on top. Call `skyEnvironment` before judging glass and water. Colours are defaults, so match them to the scene. It targets `WebGLRenderer`.

In Blender the matching kit is below. When the person wants it to look photographed, go on to real assets with `scripts/fetch_assets.py` (CC0 textures, models and HDRIs from Poly Haven). Show the list and size, and download after they agree. Real scanned assets beat generated ones.

### Primitives in a Blender scene: use the kit
For cubes and spheres with flat colours, import `scripts/blender_kit.py` (Cycles, Blender 5.x). It has procedural materials (`wood`, `iron`, `terracotta`, `stone`, `soil`, `plaster`, `leafmat`), modelled pieces (`plank`, `lathe`, `tube`, `screw`, `leaf_set`, `plant`, `pot_with_soil`, `paving`, `pebbles`, `wall`) and light (`sky_light`, `dapple`, `camera`, `render`). The header shows the usage. For a subject the kit does not cover, use it as the pattern:

1. Build the object the way it is made: separate boards, screws, a frame, a rim with thickness. Not one box.
2. Break every perfect line: eased edges, slight sag, uneven face, small random turns, a different leaf or slab each time.
3. Layer each material: base colour variation, roughness variation, two sizes of bump, then wear on corners, dirt in creases and at contacts, and water or sun marks by height and direction.
4. Put it somewhere: a floor with joints, grit and fallen leaves where walls meet floors, something that casts shadow from out of frame.

### 4. Apply in this order
Later layers cannot rescue earlier ones, and tuning materials under bad light has to be redone.

1. Scale and proportion (real metres, camera at a believable height)
2. Shape and silhouette
3. Lighting and tone mapping
4. Materials
5. Contact and atmosphere
6. Motion and simulation
7. Surface wear and small details
8. Camera and post-processing

Add one layer or a small related group, render, look, then continue. Compare against the previous frame. If a change is not visible, or makes it worse, remove it.

### 5. Verify with your eyes
Never report an improvement you have not looked at. Check a wide shot, a close shot and, for animation, several frames or a short clip. Then run this pass:

- Is there a clear light direction, and do all shadows agree with it?
- Does everything that should touch the ground touch it?
- Are blacks not pure black and highlights not clipped to flat white?
- Does roughness vary across and between surfaces?
- Does anything repeat visibly (tiles, clones, identical timing)?
- Do moving things have weight, and do wheels and feet match ground speed?
- In a browser: is the frame rate still acceptable? Measure it.

### The difference must be obvious
Capture the same cameras before and after and view each pair side by side at small size. If someone would have to hunt for the change, the work is not finished: go back to the largest fake-looking area on screen, which is usually geometry or a big empty surface, not colour or light. Repeat for every viewpoint. Do not report success while a pair looks the same. If the ceiling is the assets (only primitives, no textures), tell the person and propose what to add.

### 6. Report in a few lines
Say what was added, why each one, what was left out on purpose, and what it costs.

## Choosing well

- **Fix the biggest problem first.** Bad lighting beats every other fault. Post-processing added on top of a weak scene only makes a blurry weak scene.
- **Match the budget.** In real time, path tracing, strand hair, volumetrics and live cloth are expensive. Use the cheaper stand-in listed beside each in the references.
- **Match the context.** A desert needs dust, ridged dunes and hard sun, not wet reflections. A product shot needs studio light and perfect contact shadows, not motion blur. An interior needs bounce light and AO, not atmospheric scattering.
- **Subtle effects, bold fixes.** Shapes, surfaces and missing detail should change plainly. For screen effects only: if one is obvious (bloom halos, heavy grain, strong vignette, chromatic fringes), halve it.
- **Some popular words are not realism.** Game HUD, scroll animation and gameplay features are product features. Add them only when the user wants them.
- **Imperfection beats resolution.** Small variation in angle, colour, roughness and timing does more than 8K textures.

## Prompting words for the user
When the user wants prompts to paste and not an implementation, give a short ordered list picked for their scene, one technique per line, each with the visible result it produces. Example for a desert truck: `ridged noise dunes: flat floor becomes wind-shaped sand`.
