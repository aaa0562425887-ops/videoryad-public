// Кейси 2027 — настоящий 3D-контейнер (его слово 04.12: «именно 3D, а не 2D»).
// Рендерит ПРОСТРАНСТВО: пол с отражением, корпус экрана, кромка, задняя панель в расфокусе, свет, дымка, пыль.
// Проекция совпадает с k._project (FCAM·SCAM, pitch, yaw, dist, ox), поэтому живую страницу (с подчёркиваниями)
// PIL кладёт поверх точно в тот же четырёхугольник. renderFrame(n) детерминирован.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const Q = new URLSearchParams(location.search);
const SPEC_URL = Q.get('spec') || './spec.json';
const SPEC = await (await fetch(SPEC_URL)).json();
const BASE = SPEC_URL.slice(0, SPEC_URL.lastIndexOf('/') + 1);   // текстуры лежат рядом со spec.json
const W = 1920, H = 1080, FPS = SPEC.fps || 30;
const FCAM = 1.9, SCAM = 1120.0, FOC = FCAM * SCAM;          // px на единицу при d = 1 — как в k._project
const CY = SPEC.cy_px ?? H * 0.545;
window.TOTAL_FRAMES = Math.max(1, Math.round(SPEC.dur * FPS));

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x0b0b0e, 0.05);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ── фон: графит, свет сверху, как space_bg
function bgTexture() {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const g = c.getContext('2d');
  const v = g.createLinearGradient(0, 0, 0, 1024); v.addColorStop(0, '#15151a'); v.addColorStop(0.5, '#0c0c10'); v.addColorStop(1, '#09090c');
  g.fillStyle = v; g.fillRect(0, 0, 2048, 1024);
  const a = g.createRadialGradient(1024, 120, 10, 1024, 120, 900); a.addColorStop(0, 'rgba(70,66,60,0.55)'); a.addColorStop(1, 'rgba(70,66,60,0)');
  g.fillStyle = a; g.fillRect(0, 0, 2048, 1024);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; return t;
}
scene.background = bgTexture();

// ── камера: та же проекция, что в PIL. Вертикальный угол из фокуса FOC; главная точка смещена вниз до CY.
const fov = 2 * Math.atan((H / 2) / FOC) * 180 / Math.PI;
const camera = new THREE.PerspectiveCamera(fov, W / H, 0.1, 200);
camera.setViewOffset(W, H, 0, -(CY - H / 2), W, H);
scene.add(camera);

// ── мир: наклон «камеры» pitch реализован поворотом мира (как в _project), панель — своим yaw и сдвигом ox
const world = new THREE.Group(); scene.add(world);
const PITCH = THREE.MathUtils.degToRad(SPEC.pitch ?? 3.0);
world.rotation.x = -PITCH;

// ── свет: тёплый ключ слева-сверху с тенями, холодная заливка справа, контровой сзади
const key = new THREE.SpotLight(0xffd9a8, 120, 40, Math.PI / 4.5, 0.6, 1.6); key.position.set(-5.0, 6.0, 4.0); key.target.position.set(0, 0, 0);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.radius = 5; key.shadow.camera.near = 1; key.shadow.camera.far = 30;
world.add(key, key.target);
const fill = new THREE.SpotLight(0x9fb8d8, 60, 40, Math.PI / 4, 0.6, 1.6); fill.position.set(5.5, 3.0, 3.0); fill.target.position.set(0.3, 0, 0); world.add(fill, fill.target);
const rim = new THREE.PointLight(0xcfd8ff, 30, 30, 1.8); rim.position.set(0, 3.5, -7); world.add(rim);
world.add(new THREE.HemisphereLight(0x34343c, 0x08080a, 0.9));
// верхний свет чуть спереди: тень экрана ложится на пол под нижним ребром (его слово: «не отбрасывает тени»)
const top = new THREE.DirectionalLight(0xfff1dc, 3.2); top.position.set(0.6, 7, 2.2); top.target.position.set(0, -0.5, -0.2);
top.castShadow = true; top.shadow.mapSize.set(2048, 2048); top.shadow.bias = -0.0006; top.shadow.normalBias = 0.02; top.shadow.radius = 4;
top.shadow.camera.left = -4; top.shadow.camera.right = 4; top.shadow.camera.top = 4; top.shadow.camera.bottom = -4; top.shadow.camera.near = 0.5; top.shadow.camera.far = 20;
world.add(top, top.target);

// ── пол: тёмный графит с лёгкой сеткой (как floor_layer), глянец и отражения
function gridTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  g.fillStyle = '#131317'; g.fillRect(0, 0, 1024, 1024);
  g.strokeStyle = 'rgba(220,210,190,0.42)'; g.lineWidth = 4;
  for (let i = 0; i <= 1024; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 24); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const FLOOR_Y = SPEC.floor_y ?? -0.56;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshPhysicalMaterial({ map: gridTexture(), color: 0x5e6066, roughness: 0.5, metalness: 0.15, clearcoat: 0.45, clearcoatRoughness: 0.45, envMapIntensity: 0.7, transparent: true, opacity: 0.92 }));
floor.rotation.x = -Math.PI / 2; floor.position.y = FLOOR_Y; floor.receiveShadow = true; world.add(floor);
for (let i = 0; i < 3; i++) {   // дымка у пола вдали
  const hz = new THREE.Mesh(new THREE.PlaneGeometry(80, 1.2), new THREE.MeshBasicMaterial({ color: 0x2a2a30, transparent: true, opacity: 0.05, depthWrite: false, blending: THREE.AdditiveBlending }));
  hz.position.set(0, FLOOR_Y + 0.3 + i * 0.2, -8 - i * 3); world.add(hz);
}

// ── пыль: спрайты, медленно плывут
function dotTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,245,225,1)'); gr.addColorStop(0.4, 'rgba(255,245,225,0.3)'); gr.addColorStop(1, 'rgba(255,245,225,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const N = 900, basePos = new Float32Array(N * 3), seedv = new Float32Array(N);
let s = 4242; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
for (let i = 0; i < N; i++) { basePos[i * 3] = (rnd() - 0.5) * 9; basePos[i * 3 + 1] = rnd() * 3.5 - 1.0; basePos[i * 3 + 2] = (rnd() - 0.5) * 7 + 0.5; seedv[i] = rnd(); }
const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(basePos.slice(), 3));
const dust = new THREE.Points(pg, new THREE.PointsMaterial({ map: dotTex(), color: 0xe8e0d0, size: 0.022, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
world.add(dust);

// ── экран-контейнер: корпус со скруглением, тонкая кремовая кромка, лицо (статичная страница), ореол, отражение в полу
const loader = new THREE.TextureLoader();
function tex(url) { const t = loader.load(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const RIM = 0xe8dcbe;
function screen(url, w, h, opts = {}) {
  const g = new THREE.Group();
  const mats = [];
  const body = new THREE.Mesh(new RoundedBoxGeometry(w + 0.10, h + 0.10, 0.09, 4, 0.03), new THREE.MeshPhysicalMaterial({ color: 0x17181c, roughness: 0.35, metalness: 0.7, clearcoat: 0.6, clearcoatRoughness: 0.25, transparent: true }));
  body.position.z = -0.055; body.castShadow = true; g.add(body); mats.push(body.material);
  const bez = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.032, h + 0.032), new THREE.MeshBasicMaterial({ color: RIM, toneMapped: false, transparent: true, opacity: opts.rim ?? 0.9 }));
  bez.position.z = -0.003; g.add(bez); mats.push(bez.material);
  const t = tex(url);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, transparent: true })); g.add(pic); mats.push(pic.material);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.7, h + 0.7), new THREE.MeshBasicMaterial({ map: dotTex(), color: RIM, transparent: true, opacity: opts.halo ?? 0.22, blending: THREE.AdditiveBlending, depthWrite: false }));
  halo.position.z = -0.2; g.add(halo); mats.push(halo.material);
  if (opts.reflect) {
    const sc = document.createElement('canvas'); sc.width = 512; sc.height = 256; const sg = sc.getContext('2d');
    const rg = sg.createRadialGradient(256, 128, 10, 256, 128, 250); rg.addColorStop(0, 'rgba(0,0,0,0.75)'); rg.addColorStop(0.55, 'rgba(0,0,0,0.35)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    sg.fillStyle = rg; sg.fillRect(0, 0, 512, 256);
    const shT = new THREE.CanvasTexture(sc);
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(w + 1.3, 1.4), new THREE.MeshBasicMaterial({ map: shT, transparent: true, depthWrite: false, opacity: 1.0 }));
    shadow.rotation.x = -Math.PI / 2; shadow.position.set(0.05, -(opts.y - FLOOR_Y) + 0.004, 0.22); g.add(shadow); mats.push(shadow.material);
    const refl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: 0.26, toneMapped: false, depthWrite: false }));
    refl.position.set(0, -(2 * (opts.y - FLOOR_Y)), 0.0); refl.scale.y = -1; g.add(refl); mats.push(refl.material);
    const rb = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.032, h + 0.032), new THREE.MeshBasicMaterial({ color: RIM, transparent: true, opacity: 0.18, toneMapped: false, depthWrite: false }));
    rb.position.set(0, -(2 * (opts.y - FLOOR_Y)), -0.003); rb.scale.y = -1; g.add(rb); mats.push(rb.material);
  }
  world.add(g); return { g, mats };
}
const PW = SPEC.w ?? 1.6, PH = SPEC.h ?? 0.9;
const front = screen(BASE + SPEC.face, PW, PH, { reflect: true, y: 0.0 });
let back = null;
if (SPEC.back) {
  back = screen(BASE + SPEC.back, PW * 0.9, PH * 0.9, { reflect: false, rim: 0.45, halo: 0.1 });
  back.g.position.set(SPEC.ox_back ?? 1.35, 0.0, -2.6);     // дальше от камеры (в PIL dist + 2.6)
  back.mats.forEach(m => { m.opacity = 0.5; });
}

// ── плашка названия: отдельный холст в той же плоскости, над верхним ребром (как в panel3d)
function plate(title, sub) {
  const c = document.createElement('canvas'); c.width = 1300; c.height = 95; const g = c.getContext('2d');
  g.fillStyle = 'rgba(16,16,19,0.94)'; roundRect(g, 0, 0, 1300, 95, 10); g.fill();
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

// ── движение: yaw/dist по fly (smoother как в PIL), появление k_in — прозрачность всего экрана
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
  // пыль плывёт
  const pos = dust.geometry.attributes.position.array;
  for (let i = 0; i < N; i++) { const sd = seedv[i]; pos[i * 3] = basePos[i * 3] + Math.sin(t * 0.25 + sd * 9) * 0.12; pos[i * 3 + 1] = basePos[i * 3 + 1] + Math.sin(t * 0.18 + sd * 7) * 0.08 + t * 0.012 * (0.3 + sd); pos[i * 3 + 2] = basePos[i * 3 + 2] + Math.cos(t * 0.2 + sd * 5) * 0.1; }
  dust.geometry.attributes.position.needsUpdate = true;
  dust.material.opacity = 0.5 * kin;
}
// контрольные точки: четыре угла лица экрана в пикселях (для сверки с PIL _project)
window.corners = function (n) {
  setFrame(n / FPS); front.g.updateMatrixWorld(true); camera.updateMatrixWorld(true); camera.updateProjectionMatrix();
  return [[-PW / 2, PH / 2, 0], [PW / 2, PH / 2, 0], [PW / 2, -PH / 2, 0], [-PW / 2, -PH / 2, 0]].map(([x, y, z]) => {
    const v = new THREE.Vector3(x, y, z); front.g.localToWorld(v); v.project(camera);
    return [((v.x + 1) / 2 * W).toFixed(1), ((1 - v.y) / 2 * H).toFixed(1)];
  });
};
window.renderFrame = function (n) {
  setFrame(n / FPS);
  renderer.render(scene, camera);
  return renderer.domElement.toDataURL('image/jpeg', 0.93);
};
await new Promise(r => setTimeout(r, 4000));   // текстуры
window.READY = true;
