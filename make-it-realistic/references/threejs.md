# Three.js notes (checked against r188)

Start from `assets/three-realism-starter.js`: tone mapping, image-based light, fitted shadows, ground, bloom, correct output pass, adaptive pixel ratio. It uses WebGLRenderer so it runs nearly everywhere.

## Which renderer
- WebGLRenderer with EffectComposer: broad support, custom GLSL, simple scenes.
- WebGPURenderer (`three/webgpu`) with TSL (`three/tsl`) and `RenderPipeline`: GTAO, SSR, SSGI, TRAA, motion blur, compute particles and cloth. Effects are in `three/addons/tsl/display/`. It does not take `ShaderMaterial`, `onBeforeCompile` or EffectComposer. Keep a lower quality path for weak devices.

## Current API points
- `PostProcessing` is now `RenderPipeline`. `Clock` is deprecated, use `Timer`.
- Use `PCFShadowMap` (already soft). `PCFSoftShadowMap` is deprecated or removed.
- HDR files load with `HDRLoader`.
- Colour textures: `colorSpace = SRGBColorSpace`. Normal, roughness, metalness and AO stay linear.
- With EffectComposer, end with `OutputPass` or tone mapping is lost.
- Effect parameters changed between releases. Check the installed source before tuning.

## Technique to module

| Need | Use |
|---|---|
| Car paint, glass, cloth, brushed metal | `MeshPhysicalMaterial` (clearcoat, transmission, sheen, anisotropy) |
| Studio fill with no files | `RoomEnvironment` + `PMREMGenerator` |
| Physical sky | `Sky` (WebGL) or `SkyMesh` (WebGPU) |
| Water | `Water` or `WaterMesh`, `Reflector` for planar mirrors |
| Large-world shadows | `CSM` or `CSMShadowNode` |
| IK | `CCDIKSolver` |
| Scatter | `InstancedMesh`, `MeshSurfaceSampler` |
| Rigid bodies | `RapierPhysics` or the Rapier package |
| Stills with true ray tracing | `three-gpu-pathtracer` |

## Performance
Cap pixel ratio at 2, instance repeats, keep few shadow-casting lights, fit shadow cameras tightly, compress textures (KTX2), and measure frame time on the weakest target device.
