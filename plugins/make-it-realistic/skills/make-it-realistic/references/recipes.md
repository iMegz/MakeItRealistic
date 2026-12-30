# Starting stacks by scene type

Each line is a starting point in apply order. Drop what the camera will not see, and add what the audit shows is missing.

| Scene | Core stack | Usually skip |
|---|---|---|
| Vehicle on a road or off-road | hard-surface model, sun plus HDRI, PBR with clearcoat, contact shadows, roughness and normal on road, suspension and wheel match, dust or spray, motion blur | subsurface, DOF at full speed |
| Desert | ridged and wind-eroded dunes, low hard sun, sand ripple normals, weathered paint, tyre ruts, sand particles, haze | wet shading, planar reflections |
| Rainy night city | procedural architecture, interior mapping, emissive signs with matching lights, wet surfaces, reflections, fog, bloom, AgX | HDRI sun |
| Daytime city, aerial | instanced buildings with variation, glass reflections, AO, soft shadows, aerial perspective, instanced traffic, coastline shader if any | pores, grain, strong DOF |
| Mountains and flight | erosion noise, slope blending, atmospheric scattering, water waves, clouds, banking camera, motion blur | AO at large distance |
| Forest and nature | instanced vegetation with tint variation, leaf translucency, dappled soft shadows, wind, height fog, god rays | planar reflections |
| Snow | soft blue-shadowed snow, very light subsurface, sparkle glints, footprints, low sun | heavy bloom |
| Ocean and coast | wave shader, foam, fresnel, sky reflection, spray, horizon haze | AO |
| Interior | real dimensions, window key light, bounce or baked GI, bevels, AO, material wear, 24 to 35 mm | atmospheric sky |
| Product shot | bevels, studio HDRI, softboxes, exact material values, perfect contact shadow, 85 mm, gentle DOF | motion blur, fog |
| Human character | proportions, deformation topology, skin, eyes, hair, cloth, three-point light, idle life, IK feet | environment detail |
| Creature or bird | silhouette, fur or feather groom, IK and follow-through, quaternion flight path, secondary motion | hard-surface items |
| Food | subsurface, roughness contrast (wet against matte), crumbs, soft window light, 85 to 100 mm | volumetrics |
| 3D website | procedural geometry, PBR, instancing, procedural textures, shadow map, emissive, gentle DOF, scroll-driven camera if wanted, quality tiers for phones | path tracing, live cloth |
| Game | baked lighting, LOD, instancing, blended animation, foot IK, particles, motion blur optional with a setting, HUD if asked | offline-only effects |
