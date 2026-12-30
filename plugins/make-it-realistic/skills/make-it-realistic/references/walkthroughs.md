# Large walkthrough scenes (real estate, campus, city block, map viewers)

For browser scenes seen both from the air and on foot, often generated from code or map data. Lighting and colour alone barely change these, because the shapes and empty surfaces are what read as fake.

## Judge every viewpoint separately
Capture the same fixed cameras before and after: aerial overview, mid height, standing on a path, close to a facade, close to water or planting, and night if the app has it. Put each pair side by side. A view that looks the same is a view you have not worked on yet.

## Fix in this order

| # | Fault you see | Fix | Cheap stand-in |
|---|---|---|---|
| 1 | Rocks, plants, trees, furniture, lamps are bare primitives | Load modelled glTF assets (CC0: Poly Haven; check the licence elsewhere), instance them, vary scale, rotation and tint | Displace and smooth the primitive, add bevels, base plates, lamp heads |
| 2 | Everything sits on the ground like stickers | Screen space ambient occlusion (GTAOPass or N8AO), radius about 0.5 to 2 m | Baked dark gradient decal under each object and along wall bases |
| 3 | Lawn is one flat green | Instanced blade clumps within about 30 m of the camera, two or three scanned ground textures blended by noise, worn and dry patches | Macro colour variation multiplied over the tiled texture |
| 4 | Paths, pond and beds are flat decals | Real edges: raised curbs, pond rim with depth, mulch beds, a few cm of height difference | Dark edge line and lighter kerb strip |
| 5 | Buildings read as one texture repeated | Recess windows, environment reflections on glass, curtains or interior mapping that differs per window, plinth, doors, rain streaks, AC units, roof equipment | Random tint and blind height per window |
| 6 | Surroundings are bare flat colour with white boxes | Ground texture, roads with markings and kerbs, window bands and colour variation on far buildings, trees, haze with distance | Haze plus per building colour jitter |
| 7 | Nobody lives there | Parked and slow moving cars, a few people, benches, bins, signs | Instanced low detail cars along roads |
| 8 | Night is just a darker day | Lit windows (random share, warm and cool mix), glowing lamp heads, pools of light on paths, bloom kept low | Emissive maps and additive ground decals, very few real lights |

## Use real assets
If the project has only code-made geometry and the person wants realism, say so: primitives will not look photographic however they are lit. Propose the specific assets and textures to add (name, source, licence, size) and download only once they agree. Scanned PBR textures: Poly Haven and ambientCG, both CC0.

## Check for new damage
Striped or checkered water, shimmering paths and flickering surfaces mean overlapping faces or missing mipmaps. Fix these before adding anything else.

## Keep it fast
Instance repeats, swap to simple versions with distance, limit grass to a ring around the camera, and measure frame rate from the heaviest viewpoint.
