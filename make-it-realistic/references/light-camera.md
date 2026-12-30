# Lighting, atmosphere, camera and post

## Contents
Lighting, Shadows and contact, Reflections and bounce, Atmosphere, Camera, Post

## Lighting

| Term | Fixes | How | Cost or skip | Src |
|---|---|---|---|---|
| HDRI sky | flat grey ambient, dead metals | environment map drives fill and reflections | a studio needs a studio HDRI | V1 V3 |
| Key, fill, rim | subject merges with background | key sets direction, fill 1/4 to 1/8 of key, rim separates | outdoor sun already is the key | R |
| Golden hour sun | noon-flat look | sun 5 to 15 degrees up, 3000 to 3500 K, long shadows | brief asks for another time | V7 |
| Colour temperature | every light pure white | candle 1900 K, tungsten 2700 K, noon 5500 K, overcast 7000 K, blue hour 10000 K | none | R |
| Area lights and softboxes | harsh tiny hotspots | size the light to the softness wanted | real-time: use sparingly | R |
| Dynamic coloured lights | sirens, neon, fire that light nothing | moving point or spot lights that hit surroundings | limit count in real time | V5 |
| Practical lights | night scene lit from nowhere | visible lamps are the light sources | day scenes | R |
| IES profiles | uniform lamp cones | real fixture distribution | outdoor daylight | R |
| Volumetric lighting, god rays | air feels like vacuum | light shafts through trees, windows, dust | very costly, use screen-space or shaft meshes | V1 V2 |

## Shadows and contact

| Term | Fixes | How | Src |
|---|---|---|---|
| Shadow mapping | nothing casts shadows | tight shadow frustum, 2048 or more, tune bias | V3 V4 |
| Soft shadows | razor shadow edges | penumbra widens with distance. Sun angle is 0.53 degrees | V1 V6 V7 |
| Contact shadows | floating wheels and feet | short dark shadow where surfaces meet | V1 |
| Ambient occlusion (GTAO) | no depth in gaps | darken crevices, keep radius near the real gap size | V6 V7 |
| Cascaded shadows | blocky or missing far shadows | several shadow ranges for large worlds | R |

## Reflections and bounce

| Term | Fixes | How | Cost or skip | Src |
|---|---|---|---|---|
| Ray tracing or path tracing | mirrors and towers reflect only sky | true reflections and bounce light | offline, or still frames on the web | V2 |
| Planar reflections | dead puddles and floors | render the scene mirrored for one flat plane | renders twice, use once | V1 |
| Screen-space reflections | glossy floor with no reflection | reflect what is on screen | misses off-screen things | V7 |
| Glass reflections | black windows | environment map plus fresnel | cheap | V6 |
| Global illumination | black unlit sides, no colour bleed | baked lightmaps, probes, SSGI or path tracer | bake if static | R |

## Atmosphere

| Term | Fixes | How | Src |
|---|---|---|---|
| Atmospheric scattering | flat blue sky, no depth | physical sky, distance turns hazy and blue | V6 V8 |
| Rayleigh and Mie scattering | wrong sunset colours, no sun halo | Rayleigh gives blue sky and red dusk, Mie gives haze and halo | V2 |
| Volumetric fog, height fog | no sense of distance | denser near ground, thins with height | V7 |
| Volumetric clouds | painted-on sky | ray-marched density, costly, use sky HDRI when not flying | V8 |
| Dust storm, haze volume | weather with no body | animated density plus particles at the front | V3 |

## Camera

| Term | Fixes | How | Src |
|---|---|---|---|
| Real focal length | toy or game look | full frame: 24 to 35 mm environments, 50 natural, 85 to 135 portraits and products | R |
| Depth of field | all equally sharp | blur matched to focal length, distance, f-stop. Too much makes it a miniature | V4 |
| Motion blur | speed feels slow, motion strobes | 180 degree shutter (0.5 frame) | V1 V3 V5 V7 V8 |
| Handheld and follow lag | robotic camera | spring-damped follow, slight noise, widen view a little at speed | R |
| Quaternion rotation | camera or bird flips and gimbal locks in loops | slerp orientations | V2 |
| Composition | subject lost | thirds, foreground element, one focal point | R |

## Post

Order: scene in linear HDR, then AO and reflections, then depth of field and motion blur, then bloom, then exposure and tone mapping, then grade, then grain and antialiasing.

| Term | Fixes | How | Src |
|---|---|---|---|
| Tone mapping: AgX or ACES | clipped highlights, neon colours | AgX keeps bright colours calmer, ACES is punchier | V6 V7 V2 |
| Exposure | grey or blown frame | set before touching materials | R |
| Bloom | emitters look flat | threshold high so only real emitters glow | V7 |
| Colour grading | raw game look | gentle contrast, warm highlights against cool shadows | V1 V8 |
| TRAA, SMAA or MSAA | jagged and shimmering edges | TRAA can ghost on skinned characters, switch to SMAA then | R |
| Grain, vignette, fringe | too-perfect image | barely visible or not at all | R |
