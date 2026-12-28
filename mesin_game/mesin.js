// Mesin game Arga (file baru 28 Des 2026): render 3D gaya game dengan three.js (WebGL), tanpa Blender.
// Koordinat sama dengan Blender: Z ke atas, satuan meter, depan tokoh menghadap -Y.
// Dipakai oleh mesin_game/utama.js; adegan tiap video ada di video/<nama>/adegan_game.js.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { N8AOPass } from 'n8ao';

export { THREE };
THREE.Object3D.DEFAULT_UP.set(0, 0, 1);
export const R = d => d * Math.PI / 180;
export const lin = (r, g, b) => new THREE.Color().setRGB(r, g, b);   // warna linear seperti di Blender

// ---------------------------------------------------------------- dunia
export const M = {};
export function mulai(lebar = 1080, tinggi = 1920, latar = [0.85, 0.66, 0.45]) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, alpha: true });
  renderer.setSize(lebar, tinggi); renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = lin(...latar);
  const latarG = new THREE.Group(); latarG.name = 'latar'; scene.add(latarG);
  Object.assign(M, { renderer, scene, latarG, lebar, tinggi, aspek: lebar / tinggi, tokoh: [] });
  M.loader = new THREE.TextureLoader();
  M.derau = kanvasTex(256, 256, (g, w, h) => {
    const d = g.createImageData(w, h);
    for (let i = 0; i < w * h; i++) { const v = 128 + (Math.random() - 0.5) * 90; d.data.set([v, v, v, 255], i * 4); }
    g.putImageData(d, 0, 0);
  }, [3, 3], false);
  return M;
}

export function kanvasTex(w, h, gambar, rep = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; gambar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------------------------------------------------------------- bahan
export function polos(col, rough = 0.5, metal = 0, emis = null, emisKuat = 0) {
  const m = new THREE.MeshStandardMaterial({ color: lin(...col), roughness: rough, metalness: metal });
  if (emis) { m.emissive = lin(...emis); m.emissiveIntensity = emisKuat; }
  return m;
}
export function kain(col, rough = 0.85, kerut = 0.6) {
  return new THREE.MeshStandardMaterial({ color: lin(...col), roughness: rough, bumpMap: M.derau, bumpScale: kerut });
}
export function tekstur(file, rep = 1, rough = 0.75) {   // file relatif ke halaman, mis. '/tokoh/kotak/tex/kawung.png'
  const t = M.loader.load(file); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep, rep); t.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map: t, roughness: rough, bumpMap: M.derau, bumpScale: 0.4 });
}
export function menyala(col, kuat = 2) {   // benda yang memancarkan cahaya (kap lampu, layar, jendela)
  return new THREE.MeshStandardMaterial({ color: lin(...col), emissive: lin(...col), emissiveIntensity: kuat, side: THREE.DoubleSide });
}

// ---------------------------------------------------------------- bentuk
export function pasang(o, pos, induk, rot = [0, 0, 0]) {
  o.position.set(...pos); o.rotation.set(...rot); o.castShadow = true; o.receiveShadow = true;
  (induk || M.latarG).add(o); return o;
}
export function kotak(uk, pos, m, bevel = 0.02, induk = null, rot = [0, 0, 0]) {
  const r = Math.min(bevel, Math.min(...uk) / 2 - 0.0005);
  const geo = r > 0.001 ? new RoundedBoxGeometry(uk[0], uk[1], uk[2], 3, r) : new THREE.BoxGeometry(...uk);
  return pasang(new THREE.Mesh(geo, m), pos, induk, rot);
}
export function tabungBulat(rr) {   // tabung bersudut membulat: jari-jari 0.5, tinggi 1, sumbu Z
  const p = [new THREE.Vector2(0, -0.5)];
  for (let i = 0; i <= 8; i++) { const a = -Math.PI / 2 + i / 8 * Math.PI / 2; p.push(new THREE.Vector2(0.5 - rr + Math.cos(a) * rr, -0.5 + rr + Math.sin(a) * rr)); }
  for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; p.push(new THREE.Vector2(0.5 - rr + Math.cos(a) * rr, 0.5 - rr + Math.sin(a) * rr)); }
  p.push(new THREE.Vector2(0, 0.5));
  const g = new THREE.LatheGeometry(p, 64); g.rotateX(Math.PI / 2); return g;
}
export function silinder(uk, pos, m, induk = null, bevel = 0.06, rot = [0, 0, 0]) {
  const g = tabungBulat(Math.max(0.005, Math.min(0.24, bevel / Math.min(uk[0], uk[2])))); g.scale(...uk);
  return pasang(new THREE.Mesh(g, m), pos, induk, rot);
}
export function kerucut(r0, r1, tinggi, pos, m, induk = null, terbuka = false) {
  const g = new THREE.CylinderGeometry(r1, r0, tinggi, 40, 1, terbuka); g.rotateX(Math.PI / 2);
  return pasang(new THREE.Mesh(g, m), pos, induk);
}
export function bola(uk, pos, m, induk = null) {
  const o = pasang(new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), m), pos, induk); o.scale.set(...uk); return o;
}
export function helai(induk, pos, arah, panjang, tebal, m, pipih = 0.6, runcing = 0.55) {
  const g = new THREE.SphereGeometry(1, 14, 10); g.rotateX(Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) * tebal * 1.1, y = p.getY(i) * tebal * pipih, z = p.getZ(i) * panjang * 0.5;
    const t = Math.min(1, Math.max(0, (z / (panjang * 0.5) + 1) / 2)), k = 1 - runcing * Math.pow(t, 2.2);
    p.setXYZ(i, x * k, y * k, z);
  }
  g.computeVertexNormals();
  const o = new THREE.Mesh(g, m); const v = new THREE.Vector3(...arah).normalize();
  o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), v);
  o.position.set(...pos).addScaledVector(v, panjang * 0.42); o.castShadow = true;
  (induk || M.latarG).add(o); return o;
}
export function grup(pos = [0, 0, 0], induk = null, rot = [0, 0, 0]) {
  const g = new THREE.Group(); g.position.set(...pos); g.rotation.set(...rot); (induk || M.latarG).add(g); return g;
}
export function acak(seed) { let s = seed || 1; return (a = 0, b = 1) => { s = (s * 16807) % 2147483647; return a + (b - a) * (s / 2147483647); }; }

// lantai bata/petak dari kanvas
export function lantaiPetak(warna1 = '#c19670', warna2 = '#b68b63', nat = '#8a6148', ukuran = 40, ulang = 24, kolom = 2, baris = 4, selang = true) {
  const t = kanvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = nat; g.fillRect(0, 0, w, h);
    const bw = w / kolom, bh = h / baris;
    for (let r = 0; r < baris; r++) for (let c = -1; c <= kolom; c++) {
      const x = c * bw + (selang && r % 2 ? bw / 2 : 0);
      g.fillStyle = (r + c) % 2 ? warna1 : warna2; g.fillRect(x + 4, r * bh + 4, bw - 8, bh - 8);
    }
  }, [ulang, ulang]);
  return pasang(new THREE.Mesh(new THREE.BoxGeometry(ukuran, ukuran, 0.1), new THREE.MeshStandardMaterial({ map: t, roughness: 0.45 })), [0, 0, -0.05]);
}

// dinding dengan gradasi cahaya hangat dari atas (supaya tidak pucat dan datar)
export function dinding(uk, pos, warna, rot = [0, 0, 0], terang = 1.15, gelap = 0.72) {
  const c = lin(...warna).convertLinearToSRGB();
  const t = kanvasTex(16, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    const k = (f) => `rgb(${Math.min(255, c.r * 255 * f)},${Math.min(255, c.g * 255 * f)},${Math.min(255, c.b * 255 * f)})`;
    gr.addColorStop(0, k(gelap * 0.95)); gr.addColorStop(0.12, k(terang)); gr.addColorStop(0.35, k(1.0)); gr.addColorStop(1, k(gelap + 0.1));
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, [1, 1]);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const g = new THREE.PlaneGeometry(uk[0], uk[1]); g.rotateX(Math.PI / 2);   // bidang tegak menghadap -Y
  return pasang(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, roughness: 0.92 })), pos, null, rot);
}

// ---------------------------------------------------------------- cahaya
// gaya game: langit + matahari/lampu utama dengan peta bayangan + lampu titik yang terlihat di gambar
export function cahaya({ langit = [1, 0.92, 0.82], tanah = [0.5, 0.33, 0.22], kuatLangit = 1.0,
  kunci = [3.5, -4, 6], warnaKunci = [1, 0.86, 0.68], kuatKunci = 2.4, sasaran = [0, 0.8, 0.8], luas = 6,
  isi = [-4, -4.5, 3], warnaIsi = [0.85, 0.9, 1], kuatIsi = 0.6 } = {}) {
  const s = M.scene;
  s.add(new THREE.HemisphereLight(lin(...langit), lin(...tanah), kuatLangit));
  const k = new THREE.DirectionalLight(lin(...warnaKunci), kuatKunci);
  k.position.set(...kunci); k.target.position.set(...sasaran); s.add(k, k.target);
  k.castShadow = true; k.shadow.mapSize.set(4096, 4096); k.shadow.radius = 4;
  Object.assign(k.shadow.camera, { left: -luas, right: luas, top: luas, bottom: -luas, near: 0.5, far: 30 });
  k.shadow.bias = -0.0004; k.shadow.normalBias = 0.02;
  if (kuatIsi) { const i = new THREE.DirectionalLight(lin(...warnaIsi), kuatIsi); i.position.set(...isi); s.add(i); }
  M.kunci = k; return k;
}
export function lampuTitik(pos, warna = [1, 0.75, 0.45], kuat = 9, jarak = 9, bayangan = false) {
  const l = new THREE.PointLight(lin(...warna), kuat, jarak, 1.6); l.position.set(...pos);
  if (bayangan) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.002; }
  M.scene.add(l); return l;
}
export function sorot(pos, sasaran, warna = [1, 0.8, 0.55], kuat = 30, sudut = 50, jarak = 12) {   // lampu sorot (misal cahaya dinding)
  const l = new THREE.SpotLight(lin(...warna), kuat, jarak, R(sudut), 0.8, 1.4); l.position.set(...pos); l.target.position.set(...sasaran);
  M.scene.add(l, l.target); return l;
}

// ---------------------------------------------------------------- kamera
export const fovV = lensa => 2 * Math.atan(18 / lensa) * 180 / Math.PI;   // sama dengan kamera Blender (sensor 36 mm, potret)
export function kamera(pos, sasaran, lensa = 30) {
  const c = new THREE.PerspectiveCamera(fovV(lensa), M.aspek, 0.05, 100); c.position.set(...pos); c.lookAt(...sasaran);
  c.userData.sasaran = new THREE.Vector3(...sasaran); return c;
}
export function geserKamera(c, pos, sasaran, lensa) {   // untuk kamera bergerak per frame
  if (pos) c.position.set(...pos); if (sasaran) c.userData.sasaran.set(...sasaran);
  if (lensa) { c.fov = fovV(lensa); c.updateProjectionMatrix(); }
  c.lookAt(c.userData.sasaran);
}

// ---------------------------------------------------------------- pasca-proses
const VIGNET = {
  uniforms: { tDiffuse: { value: null }, kuat: { value: 0.35 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; uniform float kuat; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 d = vUv - 0.5; d.x *= 0.75; float v = smoothstep(0.85, 0.25, length(d)); c.rgb *= mix(1.0 - kuat, 1.0, v); gl_FragColor = c; }',
};
export function siapkanRender({ ao = true, pendar = 0.12, vignet = 0.3 } = {}) {
  const rt = new THREE.WebGLRenderTarget(M.lebar, M.tinggi, { samples: 4, type: THREE.HalfFloatType });
  const cp = new EffectComposer(M.renderer, rt);
  const cam0 = new THREE.PerspectiveCamera();
  if (ao) {
    const p = new N8AOPass(M.scene, cam0, M.lebar, M.tinggi);
    Object.assign(p.configuration, { aoRadius: 0.9, distanceFalloff: 0.6, intensity: 2.2, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 12, halfRes: false, gammaCorrection: false });
    cp.addPass(p); M.aoPass = p;
  } else { const p = new RenderPass(M.scene, cam0); cp.addPass(p); M.renderPass = p; }
  if (pendar) cp.addPass(new UnrealBloomPass(new THREE.Vector2(M.lebar / 2, M.tinggi / 2), pendar, 0.3, 2.2));
  cp.addPass(new OutputPass());
  if (vignet) { const v = new ShaderPass(VIGNET); v.uniforms.kuat.value = vignet; cp.addPass(v); }
  M.composer = cp;
}
export function gambar(cam) {
  if (M.aoPass) M.aoPass.camera = cam; else M.renderPass.camera = cam;
  M.composer.render();
}
