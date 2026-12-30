// Drop-in upgrades for primitive-looking Three.js scenes. Metres, Y up, sRGB output.
// Everything here is generated in code, so it works with no downloads.
// Real scanned assets (scripts/fetch_assets.py) look better still.
import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const hash = (x, y, z) => {
  const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return s - Math.floor(s);
};
const smooth = (t) => t * t * (3 - 2 * t);
const lerp = THREE.MathUtils.lerp;

// Value noise. px/py make it tile.
function noise(x, y, z = 0, px = 0, py = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
  const xf = smooth(x - xi), yf = smooth(y - yi), zf = smooth(z - zi);
  const w = (v, p) => (p ? ((v % p) + p) % p : v);
  const h = (i, j, k) => hash(w(xi + i, px), w(yi + j, py), zi + k);
  const face = (k) => lerp(lerp(h(0, 0, k), h(1, 0, k), xf), lerp(h(0, 1, k), h(1, 1, k), xf), yf);
  return lerp(face(0), face(1), zf);
}

function fbm(x, y, z = 0, octaves = 4, px = 0, py = 0) {
  let v = 0, a = 0.5, f = 1;
  for (let i = 0; i < octaves; i++) {
    v += a * noise(x * f, y * f, z * f, px * f, py * f);
    a *= 0.5;
    f *= 2;
  }
  return v / (1 - 0.5 ** octaves);
}

function canvasTexture(canvas, colour) {
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (colour) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---------- Surface textures (albedo, normal, roughness), all tileable ----------
const SURFACES = {
  grass:   { a: [52, 74, 28],   b: [112, 128, 56],  grain: 40, bump: 2.0, rough: 0.92 },
  soil:    { a: [74, 56, 40],   b: [130, 106, 80],  grain: 24, bump: 3.0, rough: 0.95 },
  sand:    { a: [160, 134, 100], b: [198, 174, 138], grain: 48, bump: 1.2, rough: 0.95 },
  rock:    { a: [84, 76, 68],   b: [160, 148, 132], grain: 12, bump: 4.0, rough: 0.85 },
  plaster: { a: [196, 176, 150], b: [218, 200, 174], grain: 64, bump: 0.8, rough: 0.9 },
  asphalt: { a: [48, 48, 52],   b: [88, 86, 86],    grain: 64, bump: 1.5, rough: 0.9 },
  paving:  { a: [140, 130, 118], b: [186, 176, 162], grain: 48, bump: 2.5, rough: 0.85, joints: 4 },
};

export function surfaceTextures(name, size = 512, seed = 1) {
  const s = SURFACES[name];
  const height = new Float32Array(size * size);
  const albedo = document.createElement('canvas');
  const normal = document.createElement('canvas');
  const rough = document.createElement('canvas');
  for (const c of [albedo, normal, rough]) c.width = c.height = size;
  const ctxA = albedo.getContext('2d'), ctxN = normal.getContext('2d'), ctxR = rough.getContext('2d');
  const A = ctxA.createImageData(size, size), N = ctxN.createImageData(size, size), R = ctxR.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = x / size, v = y / size, i = y * size + x;
      const patch = fbm(u * 6, v * 6, seed, 4, 6, 6);
      const fine = fbm(u * s.grain, v * s.grain, seed + 7, 3, s.grain, s.grain);
      let h = patch * 0.5 + fine * 0.5;
      let tone = THREE.MathUtils.clamp((patch - 0.5) * 1.4 + (fine - 0.5) * 1.6 + 0.5, 0, 1);
      if (s.joints) {
        const row = Math.floor(v * s.joints * 2);
        const bx = u * s.joints + (row % 2) * 0.5, by = v * s.joints * 2;
        const edge = Math.min(bx % 1, 1 - (bx % 1)) / 2 < 0.012 || Math.min(by % 1, 1 - (by % 1)) < 0.05;
        const block = hash(Math.floor(bx) % s.joints, row, seed);
        tone = THREE.MathUtils.clamp(tone * 0.5 + block * 0.6, 0, 1);
        if (edge) { h -= 0.6; tone *= 0.25; }
      }
      height[i] = h;
      for (let k = 0; k < 3; k++) A.data[i * 4 + k] = lerp(s.a[k], s.b[k], tone);
      const r = THREE.MathUtils.clamp(s.rough + (patch - 0.5) * 0.3, 0, 1) * 255;
      R.data[i * 4] = R.data[i * 4 + 1] = R.data[i * 4 + 2] = r;
      A.data[i * 4 + 3] = R.data[i * 4 + 3] = N.data[i * 4 + 3] = 255;
    }
  }
  const at = (x, y) => height[((y + size) % size) * size + ((x + size) % size)];
  const n = new THREE.Vector3();
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      n.set((at(x - 1, y) - at(x + 1, y)) * s.bump * 2, (at(x, y + 1) - at(x, y - 1)) * s.bump * 2, 1).normalize();
      const i = (y * size + x) * 4;
      N.data[i] = (n.x * 0.5 + 0.5) * 255;
      N.data[i + 1] = (n.y * 0.5 + 0.5) * 255;
      N.data[i + 2] = (n.z * 0.5 + 0.5) * 255;
    }
  }
  ctxA.putImageData(A, 0, 0);
  ctxN.putImageData(N, 0, 0);
  ctxR.putImageData(R, 0, 0);
  return { map: canvasTexture(albedo, true), normalMap: canvasTexture(normal), roughnessMap: canvasTexture(rough) };
}

// Textured material sampled in world space: no UVs needed, same texel size on
// every object, plus large scale variation that hides tiling.
export function worldMaterial(name, { metres = 2, variation = 0.35, tint = 0xffffff, size = 512 } = {}) {
  const tex = surfaceTextures(name, size);
  const m = new THREE.MeshStandardMaterial({ color: tint, ...tex, roughness: 1 });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uMetres = { value: metres };
    shader.uniforms.uVary = { value: variation };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWPos; varying vec3 vWNorm;')
      .replace('#include <fog_vertex>', `#include <fog_vertex>
        vec4 wp = vec4(transformed, 1.0); vec3 wn = objectNormal;
        #ifdef USE_INSTANCING
          wp = instanceMatrix * wp; wn = mat3(instanceMatrix) * wn;
        #endif
        vWPos = (modelMatrix * wp).xyz; vWNorm = normalize(mat3(modelMatrix) * wn);`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform float uMetres; uniform float uVary;
        varying vec3 vWPos; varying vec3 vWNorm;
        vec2 wUV() {
          vec3 a = abs(vWNorm);
          return (a.y > a.x && a.y > a.z ? vWPos.xz : a.x > a.z ? vWPos.zy : vWPos.xy) / uMetres;
        }
        float wHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float wNoise(vec2 p) {
          vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
          return mix(mix(wHash(i), wHash(i + vec2(1, 0)), f.x), mix(wHash(i + vec2(0, 1)), wHash(i + 1.0), f.x), f.y);
        }`)
      .replace('#include <map_fragment>', `diffuseColor *= texture2D(map, wUV());
        vec2 big = wUV() * uMetres;
        float m1 = wNoise(big * 0.13) * 0.65 + wNoise(big * 0.71) * 0.35;
        diffuseColor.rgb *= 1.0 + (m1 - 0.5) * 2.0 * uVary;`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness * texture2D(roughnessMap, wUV()).g;`)
      .replace('#include <normal_fragment_maps>', `{
        vec2 st = wUV();
        vec3 mapN = texture2D(normalMap, st).xyz * 2.0 - 1.0;
        vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition);
        vec2 st0 = dFdx(st), st1 = dFdy(st);
        vec3 q1perp = cross(q1, normal), q0perp = cross(normal, q0);
        vec3 T = q1perp * st0.x + q0perp * st1.x, B = q1perp * st0.y + q0perp * st1.y;
        float det = max(dot(T, T), dot(B, B));
        float sc = det == 0.0 ? 0.0 : inversesqrt(det);
        normal = normalize(mat3(T * sc, B * sc, normal) * mapN);
      }`);
  };
  m.customProgramCacheKey = () => 'world-' + name + metres;
  return m;
}

// ---------- Rocks ----------
export function rockGeometry(radius = 0.5, { seed = 1, detail = 12, flatten = 0.65 } = {}) {
  let g = new THREE.IcosahedronGeometry(1, detail);
  g.deleteAttribute('uv');
  g.deleteAttribute('normal');
  g = mergeVertices(g);
  const p = g.attributes.position, v = new THREE.Vector3(), col = [];
  const o = seed * 13.37;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const big = fbm(v.x * 1.3 + o, v.y * 1.3, v.z * 1.3, 3) - 0.5;
    const ridge = 1 - Math.abs(fbm(v.x * 2.6, v.y * 2.6 + o, v.z * 2.6, 4) * 2 - 1);
    const grit = fbm(v.x * 9, v.y * 9, v.z * 9 + o, 3) - 0.5;
    const d = 1 + big * 0.9 + (ridge - 0.7) * 0.28 + grit * 0.07;
    v.multiplyScalar(d * radius);
    v.y *= flatten;
    if (v.y < -radius * 0.25) v.y = -radius * 0.25 + (v.y + radius * 0.25) * 0.15;
    p.setXYZ(i, v.x, v.y + radius * 0.2, v.z);
    const shade = THREE.MathUtils.clamp(0.55 + (v.y / radius + 0.25) * 0.7 + (ridge - 0.7) * 0.6, 0.35, 1.15);
    col.push(shade, shade, shade);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  return g;
}

export function rockMaterial() {
  const m = worldMaterial('rock', { metres: 1.2, variation: 0.25 });
  m.vertexColors = true;
  return m;
}

// ---------- Grass, reeds ----------
function bladeGeometry(segments = 4, width = 0.012, bend = 0.45) {
  const pos = [], col = [], idx = [], nor = [];
  for (let i = 0; i <= segments; i++) {
    const t = i / segments, w = width * (1 - t * 0.9), z = bend * t * t, y = t - bend * t * t * 0.35;
    pos.push(-w, y, z, w, y, z);
    const s = 0.75 + t * 0.55;
    col.push(s, s, s * 0.85, s, s, s * 0.85);
    nor.push(0, 1, 0.05, 0, 1, 0.05);
    if (i < segments) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  return g;
}

// area: { x, z, width, depth }. allow(x, z) returns false over paths and water.
export function grassField(area, {
  count = 60000, height = 0.07, color = 0x9dbb55, allow = () => true, seed = 3, perClump = 6, spread = 0.06,
} = {}) {
  const r = rng(seed);
  const mat = new THREE.MeshStandardMaterial({ color, vertexColors: true, roughness: 0.8, side: THREE.DoubleSide });
  // Keep the upward normal on both faces so blades do not go black from behind.
  mat.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;');
  };
  const mesh = new THREE.InstancedMesh(bladeGeometry(3, Math.max(0.006, height * 0.07)), mat, count);
  const d = new THREE.Object3D(), c = new THREE.Color();
  let n = 0, cx = 0, cz = 0;
  for (let tries = 0; n < count && tries < count * 3; tries++) {
    if (tries % perClump === 0) { cx = area.x + (r() - 0.5) * area.width; cz = area.z + (r() - 0.5) * area.depth; }
    const x = cx + (r() - 0.5) * spread * 2, z = cz + (r() - 0.5) * spread * 2;
    if (!allow(x, z)) continue;
    d.position.set(x, 0, z);
    d.rotation.set((r() - 0.5) * 0.5, r() * Math.PI * 2, (r() - 0.5) * 0.5);
    const h = height * (0.6 + r() * 0.8);
    d.scale.set(1, h, h);
    d.updateMatrix();
    mesh.setMatrixAt(n, d.matrix);
    const dry = fbm(x * 0.25, z * 0.25, seed, 3);
    c.setHSL(0.26 - Math.max(0, dry - 0.55) * 0.35 + (r() - 0.5) * 0.03, 0.3, 0.72 + (r() - 0.5) * 0.2);
    mesh.setColorAt(n, c);
    n++;
  }
  mesh.count = n;
  mesh.receiveShadow = true;
  return mesh;
}

export function reedClump(x, z, { blades = 140, height = 0.8, color = 0xb0a45c, seed = 5 } = {}) {
  const m = grassField({ x, z, width: 0.01, depth: 0.01 }, { count: blades, height, color, seed, perClump: 1, spread: 0.14 });
  m.castShadow = true;
  return m;
}

// ---------- Trees ----------
function leafTexture(seed = 2) {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d'), r = rng(seed);
  for (let i = 0; i < 70; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * 96;
    g.save();
    g.translate(128 + Math.cos(a) * d, 128 + Math.sin(a) * d);
    g.rotate(r() * Math.PI * 2);
    g.fillStyle = `hsl(${82 + r() * 26}, ${32 + r() * 22}%, ${24 + r() * 26}%)`;
    g.beginPath();
    g.ellipse(0, 0, 22, 9, 0, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = 'rgba(210,225,150,0.35)';
    g.beginPath();
    g.moveTo(-22, 0);
    g.lineTo(22, 0);
    g.stroke();
    g.restore();
  }
  return canvasTexture(c, true);
}

let leafMap;
export function tree({ height = 4, crown = 1.3, leaves = 900, seed = 1 } = {}) {
  const r = rng(seed), group = new THREE.Group();
  const bark = worldMaterial('soil', { metres: 0.5, tint: 0xb8a590 });
  const limb = (from, to, r0, r1) => {
    const dir = to.clone().sub(from);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, dir.length(), 12, 3), bark);
    m.position.copy(from).addScaledVector(dir, 0.5);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
    m.castShadow = m.receiveShadow = true;
    group.add(m);
  };
  const fork = new THREE.Vector3(0, height * 0.45, 0);
  const centre = new THREE.Vector3(0, height - crown * 0.8, 0);
  limb(new THREE.Vector3(), fork, height * 0.035, height * 0.022);
  const tips = [];
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + r();
    const tip = centre.clone().add(new THREE.Vector3(Math.cos(a) * crown * (0.3 + r() * 0.55), (r() - 0.35) * crown, Math.sin(a) * crown * (0.3 + r() * 0.55)));
    limb(fork, tip, height * 0.018, height * 0.004);
    tips.push(tip);
  }
  leafMap ||= leafTexture();
  const mat = new THREE.MeshStandardMaterial({ map: leafMap, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.7 });
  mat.emissiveMap = leafMap;
  mat.emissive.set(0x1c2408); // stands in for light passing through leaves
  mat.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;');
  };
  const quad = new THREE.PlaneGeometry(1, 1);
  const normals = quad.attributes.normal;
  const mesh = new THREE.InstancedMesh(quad, mat, leaves);
  const d = new THREE.Object3D(), c = new THREE.Color(), out = new THREE.Vector3();
  for (let i = 0; i < 4; i++) normals.setXYZ(i, 0, 0, 1);
  for (let i = 0; i < leaves; i++) {
    const tip = tips[i % tips.length];
    d.position.copy(tip).add(new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(crown * 0.85));
    // Face each card outward from the crown so the tree shades like a volume.
    out.copy(d.position).sub(centre).normalize();
    out.x += (r() - 0.5) * 0.9;
    out.y += (r() - 0.2) * 0.9;
    out.z += (r() - 0.5) * 0.9;
    d.lookAt(out.normalize().add(d.position));
    d.rotateZ(r() * Math.PI * 2);
    d.scale.setScalar(crown * (0.24 + r() * 0.18));
    d.updateMatrix();
    mesh.setMatrixAt(i, d.matrix);
    const lower = THREE.MathUtils.clamp((d.position.y - centre.y) / crown + 0.9, 0.55, 1.25);
    mesh.setColorAt(i, c.setScalar(lower));
  }
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: leafMap, alphaTest: 0.5 });
  group.add(mesh);
  return group;
}

// ---------- Facades for background and blank box buildings ----------
export function facadeMaterial({ wall = '#c9b49a', floors = 4, bays = 4, lit = 0.35, night = false, seed = 4 } = {}) {
  const r = rng(seed);
  const colour = document.createElement('canvas'), glow = document.createElement('canvas');
  for (const c of [colour, glow]) c.width = c.height = 512;
  const g = colour.getContext('2d'), e = glow.getContext('2d');
  g.fillStyle = wall;
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) {
    g.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '60,40,20'},${r() * 0.07})`;
    g.fillRect(r() * 512, r() * 512, 2 + r() * 14, 2 + r() * 14);
  }
  e.fillStyle = '#000';
  e.fillRect(0, 0, 512, 512);
  const w = 512 / bays, h = 512 / floors;
  for (let y = 0; y < floors; y++) {
    g.fillStyle = 'rgba(0,0,0,0.18)';
    g.fillRect(0, y * h, 512, 4);
    for (let x = 0; x < bays; x++) {
      const wx = x * w + w * 0.2, wy = y * h + h * 0.22, ww = w * 0.6, wh = h * 0.55;
      g.fillStyle = 'rgba(0,0,0,0.3)';
      g.fillRect(wx - 3, wy - 3, ww + 6, wh + 3);
      g.fillStyle = `hsl(208, ${18 + r() * 20}%, ${18 + r() * 24}%)`;
      g.fillRect(wx, wy, ww, wh);
      g.fillStyle = 'rgba(232,224,208,0.85)';
      g.fillRect(wx, wy, ww, wh * r() * 0.55);
      g.fillRect(wx + ww / 2 - 1, wy, 3, wh);
      g.fillStyle = '#e8ddca';
      g.fillRect(wx - 5, wy + wh, ww + 10, 6);
      g.fillStyle = 'rgba(60,45,30,0.18)';
      g.fillRect(wx, wy + wh + 6, ww, h * 0.14 * r());
      if (r() < lit) {
        e.fillStyle = r() > 0.3 ? '#ffd28a' : '#cfe0ff';
        e.fillRect(wx, wy, ww, wh);
      }
    }
  }
  const emissiveMap = canvasTexture(glow, true);
  return new THREE.MeshStandardMaterial({
    map: canvasTexture(colour, true), roughness: 0.85,
    emissive: night ? 0xffffff : 0x000000, emissiveMap, emissiveIntensity: 1.0,
  });
}

// Box whose sides repeat the facade at real size (one tile = bays x floors).
export function facadeBox(width, height, depth, material, { tileW = 12, tileH = 12, roof } = {}) {
  const g = new THREE.BoxGeometry(width, height, depth);
  const uv = g.attributes.uv, spans = [depth, depth, width, width, width, width];
  for (let f = 0; f < 6; f++) {
    for (let i = f * 4; i < f * 4 + 4; i++) uv.setXY(i, uv.getX(i) * spans[f] / tileW, uv.getY(i) * height / tileH);
  }
  const top = roof || new THREE.MeshStandardMaterial({ color: 0x8d8478, roughness: 0.95 });
  const m = new THREE.Mesh(g, [material, material, top, top, material, material]);
  m.castShadow = m.receiveShadow = true;
  return m;
}

// ---------- Sky reflections and water ----------
// Gives glass, water and metal something to reflect. Skip if you already load an HDRI.
export function skyEnvironment(renderer, scene, { zenith = '#3f74bd', horizon = '#a9c4e2', ground = '#8a7a62', clouds = 0.55, seed = 8 } = {}) {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 512;
  const g = c.getContext('2d');
  const sky = g.createLinearGradient(0, 0, 0, 512);
  sky.addColorStop(0, zenith);
  sky.addColorStop(0.49, horizon);
  sky.addColorStop(0.51, ground);
  sky.addColorStop(1, ground);
  g.fillStyle = sky;
  g.fillRect(0, 0, 1024, 512);
  const img = g.getImageData(0, 0, 1024, 256), d = img.data;
  for (let y = 0; y < 250; y++) {
    for (let x = 0; x < 1024; x++) {
      const n = fbm(x / 1024 * 8, y / 512 * 18, seed, 5, 8, 0);
      const a = THREE.MathUtils.clamp((n - (1 - clouds)) * 3, 0, 0.9) * Math.min(1, (250 - y) / 90);
      const i = (y * 1024 + x) * 4;
      d[i] = lerp(d[i], 250, a);
      d[i + 1] = lerp(d[i + 1], 248, a);
      d[i + 2] = lerp(d[i + 2], 246, a);
    }
  }
  g.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromEquirectangular(tex).texture;
  scene.background = tex;
  scene.environmentIntensity = 0.55;
  pmrem.dispose();
  return tex;
}

// Call update(seconds) each frame to move the ripples. metres = size of one ripple tile
// for a mesh whose UVs span `span` metres.
export function waterMaterial({ color = 0x0f2a26, span = 6, metres = 2 } = {}) {
  const { normalMap } = surfaceTextures('sand', 256, 21);
  normalMap.repeat.setScalar(span / metres);
  const m = new THREE.MeshPhysicalMaterial({
    color, roughness: 0.06, metalness: 0, normalMap, normalScale: new THREE.Vector2(0.25, 0.25),
    envMapIntensity: 1,
  });
  m.userData.update = (t) => normalMap.offset.set(t * 0.03, t * 0.017);
  return m;
}

// ---------- Contact shading ----------
// WebGLRenderer. Needs: npm i n8ao postprocessing (r188 has no built-in GTAOPass).
// On r188 npm needs --legacy-peer-deps, as postprocessing does not list it yet.
//   import { N8AOPass } from 'n8ao';
//   const composer = composerWithAO(renderer, scene, camera, N8AOPass);
// Then call composer.render() instead of renderer.render().
export function composerWithAO(renderer, scene, camera, N8AOPass, { radius = 1, intensity = 3 } = {}) {
  const size = renderer.getSize(new THREE.Vector2());
  const composer = new EffectComposer(renderer);
  const ao = new N8AOPass(scene, camera, size.x, size.y); // renders the scene itself
  ao.configuration.aoRadius = radius;
  ao.configuration.distanceFalloff = radius;
  ao.configuration.intensity = intensity;
  ao.configuration.gammaCorrection = false;
  composer.addPass(ao);
  composer.addPass(new OutputPass());
  return composer;
}
