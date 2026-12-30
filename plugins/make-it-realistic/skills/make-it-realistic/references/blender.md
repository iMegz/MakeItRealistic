# Blender notes (checked against 5.3)

## Scripts in this skill
```
blender -b scene.blend --python scripts/audit_scene.py
```
`scripts/realism_kit.py` has helpers for existing models: bevel, procedural roughness and bump, sun and sky, camera, cloth, renderer setup.
`scripts/blender_kit.py` builds new props and settings with layered materials (see SKILL.md). It was tested on a bench, pot, paving and wall scene with bpy 5.3.1.

## Faults seen while testing renders, and the fix
| What the render showed | Fix |
|---|---|
| Physical sky with sun disc: scene dark or washed out | Keep sky strength near 0.12 and set exposure near -1.9, then judge by eye |
| Plaster cracks look like a drawn net of polygons | Distort the Voronoi coordinates with noise, keep cracks thin and rare |
| Edge wear looks like a cartoon outline | Wear colour only a little lighter than the base, broken up by noise |
| Large flat wall looks empty and computer made | Shadow from a branch outside the frame (`dapple`) |

## Sources for the workflow
- https://domer.io/blog/blender-photorealistic-rendering-workflow-guide (references, scale, layered roughness, lens, checking)
- https://80.lv/articles/how-to-model-texture-a-photorealistic-wooden-box-with-natural-wear-and-tear (dark rough cavities, light smooth edges, dust in occluded areas)

## API traps in 5.x
Older code is common in examples and will fail.

- EEVEE engine id is `BLENDER_EEVEE` (4.x used `BLENDER_EEVEE_NEXT`).
- `action.fcurves` is gone. Curves live in slot channelbags. `keyframe_insert()` still works and is the simplest path.
- `scene.node_tree` is gone. Compositor is `scene.compositing_node_group`.
- EEVEE has no `use_bloom`. Use a compositor Glare node.
- Do not rely on `material.use_nodes`; node materials are the default.
- Look up node sockets by name, and check the name exists before writing.
- Principled BSDF uses `Subsurface Weight`, `Subsurface Scale`, `Coat Weight`, `Sheen Weight`, `Transmission Weight`, `Emission Color`, `Emission Strength`.

If unsure about a property, print `dir()` or `bl_rna.properties` in the running version instead of guessing.

## Choosing the engine
- Cycles: stills and hero animation. Use denoising and a sensible sample count.
- EEVEE: previews and long animations. Turn on ray tracing for reflections.

## Defaults worth setting
AgX view transform, metric units, motion blur shutter 0.5, apply scale before bevel or physics, bake simulations before the final render.

## Export to web (glTF)
Bake procedural materials and simulations to textures or shape keys, export deform bones only, check that sheen, clearcoat and transmission survived, compress with meshopt or Draco.
