# Modeling, surfaces and world building

Source tags: V1 to V8 are the videos in video-sources.md. R is extra research and craft practice.

## Contents
Shape, Terrain, Materials, Wear and detail, Filling a world

## Shape

| Term | Fixes | How | Cost or skip | Src |
|---|---|---|---|---|
| Real-world scale | wrong light falloff, physics, depth of field | 1 unit = 1 m. Door 2.0 m, car 4.5 m, eye height 1.6 m. Apply object scale | never skip | R |
| Reference matching | wrong proportions | block in from real dimensions or photos before detailing | skip for abstract work | R |
| Hard-surface modelling | toy vehicles and machines | separate panels, gaps, seals, bolts, glass thickness, wheel wells, interior shell | distant objects | V5 |
| High-poly where it shows | faceted silhouettes | add geometry on curves and hero parts, normal maps elsewhere | use LOD far away | V3 |
| Subdivision surface | lumpy or angular organic forms | clean quads, support loops or creases | bake for real time | V2 |
| Bevel or chamfer | CG-sharp edges that catch no light | 0.5 to 3 mm small objects, 5 to 20 mm architecture, 2 or 3 segments | tiny on screen | R |
| Weighted or custom normals | wavy shading on flat panels | weighted normal after bevel | organic meshes | R |
| Procedural geometry | hand-modelling cost, identical parts | build from curves, lofts, lathes, booleans, seeded variation | a single unique hero may be better modelled | V4 |
| Sculpt and multires | smooth clay characters and rocks | large forms, then medium, then pores. Bake to normal or displacement | mechanical objects | R |
| Retopology | bad deformation, heavy files | edge loops around eyes, mouth, shoulders, knees | static props | R |

## Terrain

| Term | Fixes | How | Cost or skip | Src |
|---|---|---|---|---|
| Displacement | flat ground that only pretends | move real vertices from a height map | needs dense mesh, far field uses normals | V3 |
| Procedural noise (fBm) | uniform mud, sand, stone | 4 to 6 octaves, domain warp to break the pattern | none | V1 |
| Ridged noise | rounded blobs for mountains and dunes | invert absolute noise for sharp crests | soft meadows | V3 |
| Hydraulic erosion noise | cone mountains | gullies and sediment fans, baked once to a height map | flat city scenes | V8 |
| Wind erosion | smooth fake sand | ripples across the wind, soft windward and steep lee side | no sand | V6 |
| Slope and height blending | one material over a mountain | rock on steep, snow above and on flat, grass low, noisy transitions | indoor scenes | R |
| Triplanar mapping | stretched textures on cliffs | project on three axes | properly unwrapped meshes | R |

## Materials

| Term | Fixes | How | Cost or skip | Src |
|---|---|---|---|---|
| PBR materials | paint, rubber and concrete all look alike | base colour, roughness, metalness, normal. Metalness is 0 or 1 | never skip | V2 V4 V6 V8 |
| Physical albedo | washed out or crushed surfaces | stay about sRGB 30 to 240. Charcoal near 50, fresh snow near 240 | none | R |
| Roughness variation | everything equally shiny | roughness map or noise: polish where touched, dull where dusty | none | V1 V7 |
| Normal map | no grooves, pores, weave | tangent normals, data colour space | tiny objects | V1 V7 |
| Procedural textures | missing assets, visible tiling | noise, voronoi, stripes in shader or canvas: rust, tar cracks, gravel | photo textures may be faster | V4 V7 |
| Clearcoat | car paint and lacquer look flat | second sharp reflective layer, flake normal for metallic | matte objects | R |
| Glass transmission | grey see-through plastic | transmission, IOR 1.5, real thickness, slight tint by depth | costly in real time, use reflective opaque glass at distance | R |
| Anisotropy | brushed metal, hair, vinyl look wrong | stretched highlight along the grain | rough surfaces | R |
| Sheen | velvet and cloth look like plastic | soft grazing-angle glow | non-fabric | R |
| Subsurface scattering | skin, wax, snow, leaves look like stone | light bleeds through, set radius to real scale (skin a few mm) | metals, stone. Keep very low on snow | V1 V7 |
| Translucency | paper, flags, leaves are dead when backlit | pass light through thin two-sided surfaces | thick objects | R |
| Iridescence | soap, oil, beetle shells | thin-film | rarely needed | R |
| Wet-surface shading | rain with dry-looking ground | darken base colour, lower roughness, puddles by noise mask at roughness near 0 | dry weather | V5 |
| Emissive materials | lamps that are just light-coloured paint | emission above 1 plus a real light nearby, bloom after | daylight makes it weak | V2 V4 V6 |
| Interior mapping | dark flat windows on buildings | shader fakes rooms behind each window | close-up windows need real rooms | V6 |

IOR guide: water 1.33, plastic 1.46, glass 1.5, gem 1.76, diamond 2.42.

## Wear and detail

| Term | Fixes | How | Src |
|---|---|---|---|
| Weathering: dust and scratches | showroom-clean everything | dust on upward faces, scratches on touched areas | V3 |
| Edge wear and cavity dirt | uniform surface | mask by curvature and AO | R |
| Decals | no history | tyre tracks, stains, posters, road paint, skid marks as projected quads | V3 |
| Leaks and rain streaks | walls look printed | vertical grime below ledges and vents | R |
| Surface kit-bash | empty large faces | pipes, AC units, signs, cables, kerbs | R |

## Filling a world

| Term | Fixes | How | Src |
|---|---|---|---|
| GPU instancing | empty land | one mesh drawn thousands of times with random scale, rotation, tint | V2 V4 |
| Scatter by rules | even, gridded placement | clumping noise, avoid roads and steep slopes | R |
| Procedural buildings and architecture | cardboard-box city | floor, window, roof modules with seeded height and style | V5 V6 |
| Instanced traffic | dead roads | cars follow lanes with varied speed | V6 |
| LOD and impostors | frame drops | swap distant meshes for simple ones or billboards | R |
