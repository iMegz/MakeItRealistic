// Three.js r188 starter for believable lighting. Trim what the scene does not need.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export function createRealisticStage(container = document.body, { bloom = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(innerWidth, innerHeight);
  renderer.toneMapping = THREE.AgXToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xaebfd1);
  scene.fog = new THREE.FogExp2(0xaebfd1, 0.012);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.4;
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(35, innerWidth / innerHeight, 0.1, 500);
  camera.position.set(5, 2.2, 7);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0.8, 0);
  controls.enableDamping = true;

  const sun = new THREE.DirectionalLight(0xffd2a1, 3.5);
  sun.position.set(9, 5, -2); // off to the side of the camera so faces separate
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 30 });
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 4;
  scene.add(sun);

  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(200, 200),
    new THREE.MeshStandardMaterial({ color: 0x6f665a, roughness: 0.92 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  if (bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.15, 0.3, 1.0));
  composer.addPass(new OutputPass()); // applies tone mapping and colour space

  const onResize = () => {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
    composer.setSize(innerWidth, innerHeight);
  };
  addEventListener('resize', onResize);

  const timer = new THREE.Timer();
  let frames = 0, elapsed = 0;
  function run(update) {
    renderer.setAnimationLoop((stamp) => {
      timer.update(stamp);
      const dt = Math.min(timer.getDelta(), 0.05);
      update?.(dt, timer.getElapsed());
      controls.update();
      composer.render();
      // Lower resolution if the device cannot hold the frame rate.
      frames++; elapsed += dt;
      if (elapsed > 2) {
        if (frames / elapsed < 40 && renderer.getPixelRatio() > 1) {
          renderer.setPixelRatio(1);
          composer.setPixelRatio(1);
        }
        frames = 0; elapsed = 0;
      }
    });
  }
  return { THREE, renderer, scene, camera, controls, sun, ground, composer, run };
}
