# make-it-realistic

A Claude skill that turns toy-looking 3D into believable, cinematic 3D.

"Make it realistic" gives an AI nothing to work with. This skill reads the scene, names what looks fake, and applies only the techniques that fix it. It covers Three.js, Blender and games: modelling, materials, lighting, camera, post-processing, animation, rigging, cloth, hair and physics, with over 100 techniques to choose from.

## How it works

1. Reads the context: engine, live or rendered, subject, camera distance, time of day.
2. Looks at the current scene (screenshot, render or audit script).
3. Maps each visible problem to a technique. A floating car gets contact shadows. Uniform shine gets roughness variation.
4. Applies them in order: scale, shape, lighting, materials, contact, motion, wear, camera.
5. Renders, compares, and removes anything that does not help.

A typical scene uses 6 to 15 techniques, not the whole catalog.

## Install

**Claude Code (recommended).** Run these inside Claude Code:

```
/plugin marketplace add iMegz/MakeItRealistic
/plugin install make-it-realistic@imegz
```

To get later updates:

```
/plugin marketplace update imegz
```

**Claude app:** turn on code execution, then go to Customize > Skills, click "+", then "Create skill", then "Upload a skill", and choose `dist/make-it-realistic.zip`.

## Use

Ask in plain words. You do not need to know any technique names.

- "This car looks like a toy. Make it realistic."
- "Make my Three.js desert scene cinematic, it has to run on a phone."
- "My character's walk looks stiff."
- "Give me prompts to make this city render look real."

## What is inside

| Path | Purpose |
|---|---|
| `plugins/make-it-realistic/skills/make-it-realistic/SKILL.md` | Workflow and symptom to technique picker |
| `plugins/make-it-realistic/skills/make-it-realistic/references/` | Technique catalogs, scene recipes, engine notes, video sources |
| `plugins/make-it-realistic/skills/make-it-realistic/scripts/audit_scene.py` | Reports common realism faults in a Blender scene |
| `plugins/make-it-realistic/skills/make-it-realistic/scripts/realism_kit.py` | Blender helpers: bevel, surfaces, sun, camera, cloth |
| `plugins/make-it-realistic/skills/make-it-realistic/assets/three-realism-starter.js` | Three.js starting scene with good lighting |
| `dist/make-it-realistic.zip` | Ready to upload |
| `.claude-plugin/marketplace.json` | Lets Claude Code install from this repo |

Run the Blender audit on any file:

```
blender -b scene.blend --python plugins/make-it-realistic/skills/make-it-realistic/scripts/audit_scene.py
```

## Checks so far

- **Blender 5.3:** on a deliberately toy-like car scene, the audit reported over 30 faults. After using the helpers, 1 minor note remained. The shape stayed boxy, because shape needs real modelling.
- **Three.js r188:** the starter rendered in headless Chrome.

![Blender test scene before and after the helpers](docs/audit-demo.png)

Fabric settings and other numbers are starting points. Tune them per scene.

## Test results

<!-- Add your own runs here. Put screenshots in docs/ -->

| Test | Prompt | Engine | Techniques the skill picked | Result |
|---|---|---|---|---|
| Vehicle | "Make this car on a road realistic" | | | |
| Character | "This walk looks stiff" | | | |
| Environment | "Make this desert cinematic, it must run on a phone" | | | |

### Before and after

<!-- ![before](docs/before.png) ![after](docs/after.png) -->

## Credits

The starting word lists came from these short videos by their creators. The catalog, ordering, selection logic and code were then extended with further research.

| Video | Subject |
|---|---|
| [Just User](https://youtube.com/shorts/V9ylwPmJlq0) | Off-road vehicle on a forest road |
| [Maharat AI](https://youtube.com/shorts/EKTyW3tGG7I) | Pickup in the desert |
| [Ahmed Khaled](https://youtube.com/shorts/I_MPLa8JAtw) | Desert to city |
| [Expert Devs](https://youtube.com/shorts/RsUVvO-knGo) | Truck in a desert town |
| [Facebook reel](https://www.facebook.com/reel/2382790285852130) | Falcon over Cairo |
| [Facebook reel](https://www.facebook.com/reel/1655777622320404) | Camper van website |
| [wunjoai](https://www.facebook.com/reel/1756698409458694) | Motorbike chase |
| [Facebook reel](https://www.facebook.com/reel/1182623860800884) | Jet over a river valley |

This project is not affiliated with those creators or with any vehicle brand.

## Blender test

The same scene, built the quick way and built with the skill's Blender kit. Both were written by the same author, so treat it as a demonstration and not a blind test. Scripts are in `tests/blender-bench`.

![Without and with the skill](docs/blender-demo.png)
