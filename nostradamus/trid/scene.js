// Нострадамус 2027 — настоящий 3D-контейнер (его слово 04.12: «именно 3D, а не 2D»; направление 22:40 по Кейси:
// «картинка отражается на полу, больше света, больше реализма» — как в пилоте «Животных»).
// Рендерит ПРОСТРАНСТВО: глянцевый пол-зеркало с отражением самой картинки, корпус экрана со светящейся кромкой,
// бирюзовый ключ + янтарная заливка, световые конусы, блик в объектив, bloom, дымка, пыль.
// Проекция совпадает с k._project (FCAM·SCAM, pitch, yaw, dist, ox): живую страницу (с подчёркиваниями) PIL кладёт
// поверх точно в тот же четырёхугольник. renderFrame(n) детерминирован.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Lensflare, LensflareElement } from 'three/addons/objects/Lensflare.js';

const Q = new URLSearchParams(location.search);
const SPEC_URL = Q.get('spec') || './spec.json';
const SPEC = await (await fetch(SPEC_URL)).json();
const BASE = SPEC_URL.slice(0, SPEC_URL.lastIndexOf('/') + 1);
const W = 1920, H = 1080, FPS = SPEC.fps || 30;
const FCAM = 1.9, SCAM = 1120.0, FOC = FCAM * SCAM;          // px на единицу при d = 1 — как в k._project
const CY = SPEC.cy_px ?? H * 0.545;
window.TOTAL_FRAMES = Math.max(1, Math.round(SPEC.dur * FPS));

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x070b10, 0.04);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ── купол: графит с бирюзой у горизонта и янтарным пятном справа (как в пилоте), не «чёрный экран»
function domeTexture() {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const g = c.getContext('2d');
  const v = g.createLinearGradient(0, 0, 0, 1024); v.addColorStop(0, '#04060a'); v.addColorStop(0.5, '#090f14'); v.addColorStop(0.72, '#0d1d23'); v.addColorStop(1, '#081115');
  g.fillStyle = v; g.fillRect(0, 0, 2048, 1024);
  const a = g.createRadialGradient(1480, 600, 10, 1480, 600, 760); a.addColorStop(0, 'rgba(255,150,70,0.20)'); a.addColorStop(1, 'rgba(255,150,70,0)');
  g.fillStyle = a; g.fillRect(0, 0, 2048, 1024);
  const b = g.createRadialGradient(480, 540, 10, 480, 540, 820); b.addColorStop(0, 'rgba(60,220,200,0.16)'); b.addColorStop(1, 'rgba(60,220,200,0)');
  g.fillStyle = b; g.fillRect(0, 0, 2048, 1024);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; return t;
}
{ const dt = domeTexture(); dt.mapping = THREE.UVMapping; const dome = new THREE.Mesh(new THREE.SphereGeometry(90, 64, 32), new THREE.MeshBasicMaterial({ map: dt, side: THREE.BackSide, fog: false, toneMapped: false })); dome.rotation.y = Math.PI * 0.5; scene.add(dome); }

// ── камера: та же проекция, что в PIL
const fov = 2 * Math.atan((H / 2) / FOC) * 180 / Math.PI;
const camera = new THREE.PerspectiveCamera(fov, W / H, 0.1, 200);
camera.setViewOffset(W, H, 0, -(CY - H / 2), W, H);
scene.add(camera);

const world = new THREE.Group(); scene.add(world);
const PITCH = THREE.MathUtils.degToRad(SPEC.pitch ?? 3.0);
world.rotation.x = -PITCH;

// ── свет: бирюзовый ключ слева-сверху (с тенями), янтарная заливка справа, холодный контровой, верхний свет с тенью под экран
const key = new THREE.SpotLight(0x46e0cc, 220, 60, Math.PI / 4.6, 0.55, 1.5); key.position.set(-6.0, 6.5, 4.5); key.target.position.set(0, 0, 0);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.radius = 6; key.shadow.camera.near = 1; key.shadow.camera.far = 40;
world.add(key, key.target);
const fill = new THREE.SpotLight(0xffa247, 140, 60, Math.PI / 4.4, 0.6, 1.5); fill.position.set(6.5, 4.0, 1.5); fill.target.position.set(0.3, -0.2, 0); world.add(fill, fill.target);
const rim = new THREE.PointLight(0xa8d8ff, 30, 40, 1.7); rim.position.set(0, 4.0, -8); world.add(rim);
world.add(new THREE.HemisphereLight(0x1d3a44, 0x07090c, 0.35));
const top = new THREE.DirectionalLight(0xfff1dc, 1.8); top.position.set(0.6, 7, 2.2); top.target.position.set(0, -0.5, -0.2);
top.castShadow = true; top.shadow.mapSize.set(2048, 2048); top.shadow.bias = -0.0006; top.shadow.normalBias = 0.02; top.shadow.radius = 4;
top.shadow.camera.left = -4; top.shadow.camera.right = 4; top.shadow.camera.top = 4; top.shadow.camera.bottom = -4; top.shadow.camera.near = 0.5; top.shadow.camera.far = 20;
world.add(top, top.target);

// блик в объектив от ключевого света
function flareTex(r, g, b) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  const gr = x.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, `rgba(${r},${g},${b},1)`); gr.addColorStop(0.3, `rgba(${r},${g},${b},0.35)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
  x.fillStyle = gr; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const lf = new Lensflare();
lf.addElement(new LensflareElement(flareTex(180, 255, 240), 360, 0, new THREE.Color(0x46e0cc)));
lf.addElement(new LensflareElement(flareTex(255, 200, 150), 50, 0.55));
lf.addElement(new LensflareElement(flareTex(120, 220, 255), 80, 0.8));
lf.addElement(new LensflareElement(flareTex(255, 170, 110), 36, 1.1));
key.add(lf);

// ── световые конусы (объёмный свет) от прожекторов
function cone(color, from, to, r, op) {
  const dir = to.clone().sub(from); const len = dir.length();
  const geo = new THREE.ConeGeometry(r, len, 48, 1, true); geo.translate(0, -len / 2, 0);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: true }));
  m.position.copy(from); m.lookAt(to); m.rotateX(-Math.PI / 2); world.add(m); return m;
}
cone(0x2fb9aa, key.position.clone(), new THREE.Vector3(-0.8, -0.9, 0.4), 2.8, 0.028);
cone(0xff9a4a, fill.position.clone(), new THREE.Vector3(1.2, -0.9, -0.3), 3.0, 0.022);

// ── пол: тёмный глянец-зеркало с сеткой (отражает экран и картинку)
function gridTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  g.fillStyle = '#0c1114'; g.fillRect(0, 0, 1024, 1024);
  g.strokeStyle = 'rgba(90,210,195,0.26)'; g.lineWidth = 3;
  for (let i = 0; i <= 1024; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke(); }
  g.strokeStyle = 'rgba(90,210,195,0.07)'; g.lineWidth = 1;
  for (let i = 32; i < 1024; i += 128) for (let q = 0; q < 4; q++) { const p = i + q * 32; g.beginPath(); g.moveTo(p, 0); g.lineTo(p, 1024); g.stroke(); g.beginPath(); g.moveTo(0, p); g.lineTo(1024, p); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 24); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const FLOOR_Y = SPEC.floor_y ?? -0.56;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshPhysicalMaterial({ map: gridTexture(), color: 0x262d33, roughness: 0.18, metalness: 0.3, clearcoat: 0.6, clearcoatRoughness: 0.22, envMapIntensity: 0.8, transparent: true, opacity: 0.78 }));
floor.rotation.x = -Math.PI / 2; floor.position.y = FLOOR_Y; floor.receiveShadow = true; world.add(floor);
for (let i = 0; i < 4; i++) {   // дымка у пола вдали
  const hz = new THREE.Mesh(new THREE.PlaneGeometry(80, 1.4), new THREE.MeshBasicMaterial({ color: 0x1a3b45, transparent: true, opacity: 0.06, depthWrite: false, blending: THREE.AdditiveBlending }));
  hz.position.set(0, FLOOR_Y + 0.3 + i * 0.22, -7 - i * 2.5); world.add(hz);
}

// ── пыль в воздухе
const N = 1400, basePos = new Float32Array(N * 3), seedv = new Float32Array(N);
let s = 4242; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
for (let i = 0; i < N; i++) { basePos[i * 3] = (rnd() - 0.5) * 10; basePos[i * 3 + 1] = rnd() * 3.8 - 1.0; basePos[i * 3 + 2] = (rnd() - 0.5) * 8 + 0.5; seedv[i] = rnd(); }
const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(basePos.slice(), 3));
const dust = new THREE.Points(pg, new THREE.PointsMaterial({ map: flareTex(230, 240, 255), color: 0xdbe9ff, size: 0.03, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
world.add(dust);

// ── экран-контейнер: корпус со скруглением, светящаяся кромка, лицо, ореол, отражение картинки в полу
const loader = new THREE.TextureLoader();
function tex(url) { const t = loader.load(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const GLOW = 0x5fe0c8;
function screen(url, w, h, opts = {}) {
  const g = new THREE.Group();
  const mats = [];
  const body = new THREE.Mesh(new RoundedBoxGeometry(w + 0.12, h + 0.12, 0.10, 4, 0.035), new THREE.MeshPhysicalMaterial({ color: 0x14181d, roughness: 0.3, metalness: 0.6, clearcoat: 0.8, clearcoatRoughness: 0.2, transparent: true }));
  body.position.z = -0.06; body.castShadow = true; g.add(body); mats.push(body.material);
  const glow = opts.glow ?? GLOW;
  const bez = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.028, h + 0.028), new THREE.MeshBasicMaterial({ color: glow, toneMapped: false, transparent: true, opacity: opts.rim ?? 0.75 }));
  bez.position.z = -0.003; g.add(bez); mats.push(bez.material);
  const t = tex(url);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, transparent: true })); g.add(pic); mats.push(pic.material);
  const gc = new THREE.Color(glow);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.8, h + 0.8), new THREE.MeshBasicMaterial({ map: flareTex(Math.round(gc.r * 255), Math.round(gc.g * 255), Math.round(gc.b * 255)), transparent: true, opacity: opts.halo ?? 0.16, blending: THREE.AdditiveBlending, depthWrite: false }));
  halo.position.z = -0.22; g.add(halo); mats.push(halo.material);
  if (opts.reflect) {
    // контактная тень на полу и отражение САМОЙ КАРТИНКИ в зеркальном полу
    const sc = document.createElement('canvas'); sc.width = 512; sc.height = 256; const sg = sc.getContext('2d');
    const rg = sg.createRadialGradient(256, 128, 10, 256, 128, 250); rg.addColorStop(0, 'rgba(0,0,0,0.7)'); rg.addColorStop(0.55, 'rgba(0,0,0,0.3)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    sg.fillStyle = rg; sg.fillRect(0, 0, 512, 256);
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(w + 1.3, 1.4), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }));
    shadow.rotation.x = -Math.PI / 2; shadow.position.set(0.05, -(opts.y - FLOOR_Y) + 0.004, 0.22); g.add(shadow); mats.push(shadow.material);
    const refl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: 0.75, toneMapped: false, depthWrite: false }));
    refl.position.set(0, -(2 * (opts.y - FLOOR_Y)), 0.0); refl.scale.y = -1; g.add(refl); mats.push(refl.material);
    const rb = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.028, h + 0.028), new THREE.MeshBasicMaterial({ color: glow, transparent: true, opacity: 0.5, toneMapped: false, depthWrite: false }));
    rb.position.set(0, -(2 * (opts.y - FLOOR_Y)), -0.003); rb.scale.y = -1; g.add(rb); mats.push(rb.material);
  }
  world.add(g); return { g, mats, bez, halo };
}
const PW = SPEC.w ?? 1.6, PH = SPEC.h ?? 0.9;
const front = screen(BASE + SPEC.face, PW, PH, { reflect: true, y: 0.0 });
let back = null;
if (SPEC.back) {
  back = screen(BASE + SPEC.back, PW * 0.9, PH * 0.9, { reflect: false, rim: 0.45, halo: 0.1, glow: 0xffa247 });
  back.g.position.set(SPEC.ox_back ?? 1.35, 0.0, -2.6);
  back.mats.forEach(m => { m.opacity = 0.5; });
}

// ── плашка названия над верхним ребром, в той же плоскости
function plate(title, sub) {
  const c = document.createElement('canvas'); c.width = 1300; c.height = 95; const g = c.getContext('2d');
  g.fillStyle = 'rgba(12,14,18,0.94)'; roundRect(g, 0, 0, 1300, 95, 10); g.fill();
  g.fillStyle = '#cc221e'; g.fillRect(0, 91, 1300, 4);
  g.fillStyle = '#f0eeea'; g.font = 'bold 46px "Ubuntu", "DejaVu Sans", sans-serif'; g.textBaseline = 'middle';
  g.fillText((title || '').toUpperCase(), 34, 46);
  if (sub) { const tw = g.measureText((title || '').toUpperCase()).width; g.fillStyle = '#cecfd2'; g.font = '300 28px "Ubuntu", "DejaVu Sans", sans-serif'; g.fillText(sub.toUpperCase(), 34 + tw + 28, 47); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const pw = PW * 0.62, ph = 0.095, gap = 0.022;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false }));
  m.position.set(-PW / 2 + pw / 2, PH / 2 + gap + ph / 2, 0.0); return m;
}
function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
if (SPEC.title) { const pl = plate(SPEC.title, SPEC.sub); front.g.add(pl); front.mats.push(pl.material); }

// ── пост-обработка: bloom (свечение кромки, бликов)
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.26, 0.45, 0.93));
composer.addPass(new OutputPass());

// ── движение: yaw/dist по fly (smoother как в PIL), появление k_in — прозрачность экрана
const smoother = u => u * u * u * (u * (u * 6 - 15) + 10);
const clamp = v => Math.min(1, Math.max(0, v));
const [Y0, D0, Y1, D1] = SPEC.fly;
function pose(t) {
  const u = smoother(clamp(t / Math.max(SPEC.dur, 0.1)));
  const yaw = Y0 + (Y1 - Y0) * u, dist = Math.max(D0 + (D1 - D0) * u, 2.62);
  return { yaw, dist };
}
function setFrame(t) {
  const { yaw, dist } = pose(t);
  front.g.rotation.y = THREE.MathUtils.degToRad(yaw);
  if (back) back.g.rotation.y = THREE.MathUtils.degToRad(yaw * 0.6);
  camera.position.set(0, 0, dist); camera.lookAt(0, 0, 0);
  const kin = SPEC.fade_in > 0 ? clamp(t / SPEC.fade_in) : 1.0;
  front.mats.forEach(m => { if (m.userData.base === undefined) m.userData.base = m.opacity ?? 1; m.opacity = m.userData.base * kin; });
  // свет живой: лёгкое дыхание прожекторов, кромка чуть пульсирует
  key.intensity = 220 + Math.sin(t * 1.3) * 14; fill.intensity = 140 + Math.sin(t * 0.9 + 1) * 9;
  front.halo.material.opacity = (0.16 + 0.03 * Math.sin(t * 1.7)) * kin;
  const pos = dust.geometry.attributes.position.array;
  for (let i = 0; i < N; i++) { const sd = seedv[i]; pos[i * 3] = basePos[i * 3] + Math.sin(t * 0.25 + sd * 9) * 0.12; pos[i * 3 + 1] = basePos[i * 3 + 1] + Math.sin(t * 0.18 + sd * 7) * 0.08 + t * 0.012 * (0.3 + sd); pos[i * 3 + 2] = basePos[i * 3 + 2] + Math.cos(t * 0.2 + sd * 5) * 0.1; }
  dust.geometry.attributes.position.needsUpdate = true;
  dust.material.opacity = 0.55 * kin;
}
window.corners = function (n) {
  setFrame(n / FPS); front.g.updateMatrixWorld(true); camera.updateMatrixWorld(true); camera.updateProjectionMatrix();
  return [[-PW / 2, PH / 2, 0], [PW / 2, PH / 2, 0], [PW / 2, -PH / 2, 0], [-PW / 2, -PH / 2, 0]].map(([x, y, z]) => {
    const v = new THREE.Vector3(x, y, z); front.g.localToWorld(v); v.project(camera);
    return [((v.x + 1) / 2 * W).toFixed(1), ((1 - v.y) / 2 * H).toFixed(1)];
  });
};
window.renderFrame = function (n) {
  setFrame(n / FPS);
  composer.render();
  return renderer.domElement.toDataURL('image/jpeg', 0.93);
};
await new Promise(r => setTimeout(r, 4000));   // текстуры
window.READY = true;
