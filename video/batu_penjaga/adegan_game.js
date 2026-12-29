// Hewan Penjagaku Cuma Sebutir Batu (file baru 29 Des 2026). Cerita tamat satu video tentang Arga, VO narator Xb (3:07).
// Semua dunia, aset dan baju dibuat baru di file ini: Kota Argatoon di lereng gunung dengan altar penjaga (x=0), kamar Arga (x=60),
// singa api, rusa hijau, elang angin, naga bayangan dan naga batu. Kamera dijaga bebas tiang dan tokoh.
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';

const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/batu_penjaga/shot.json')).json();   // [kode, awal, akhir]
const F = Object.fromEntries(SHOT.map(([k, a, b]) => [k, [a, b]]));
const shotDi = f => (SHOT.find(([, a, b]) => f >= a && f <= b) || SHOT[SHOT.length - 1])[0];
const t01 = (f, a, b) => Math.min(1, Math.max(0, (f - a) / Math.max(1, b - a)));
const hl = t => t * t * (3 - 2 * t);
const fv = (k, p) => Math.round(F[k][0] + (F[k][1] - F[k][0]) * p);   // frame pada bagian p (0..1) dari shot k
const VO = s => Math.round((s + 0.4) * 30) + 1;                         // frame dari detik rekaman VO
const lerp = (a, b, t) => a + (b - a) * t;

// ---------------------------------------------------------------- tekstur dan bahan baru
function teksTex(teks, latar, warna, w = 1024, h = 256, ukuran = 150, bingkai = null) {
  return kanvasTex(w, h, (g) => {
    g.fillStyle = latar; g.fillRect(0, 0, w, h);
    if (bingkai) { g.strokeStyle = bingkai; g.lineWidth = h * 0.07; g.strokeRect(h * 0.06, h * 0.06, w - h * 0.12, h - h * 0.12); }
    let u = ukuran; do { g.font = `bold ${u}px Georgia, 'DejaVu Serif', serif`; u -= 4; } while (g.measureText(teks).width > w * 0.86 && u > 10);
    g.fillStyle = warna; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 6; g.shadowOffsetY = 4; g.fillText(teks, w / 2, h / 2 + 6);
  }, [1, 1]);
}
function papan(teks, latar, warna, uk, pos, induk, rot = [0, 0, 0], ukuran = 150, bingkai = '#f0d080') {
  const t = teksTex(teks, latar, warna, 1024, Math.round(1024 * uk[2] / uk[0]), ukuran, bingkai); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const g = new THREE.PlaneGeometry(uk[0], uk[2]); g.rotateX(Math.PI / 2);
  return pasang(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, side: THREE.DoubleSide })), pos, induk, rot);
}
function ubinTex(dasar, rep, seed, bentuk = 'bulat') {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#4a3f36'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) {
      const k = r(-20, 20), off = y % 2 ? 32 : 0; g.fillStyle = `rgb(${dasar[0] + k},${dasar[1] + k},${dasar[2] + k})`;
      g.beginPath(); if (bentuk === 'bulat') g.ellipse(x * 64 + off + 32, y * 64 + 32, 28, 26, r(0, 3), 0, 6.3); else g.roundRect(x * 64 + off + 3, y * 64 + 3, 58, 58, 6); g.fill();
    }
  }, rep);
}
function kayuTex(dasar, rep, seed = 5) {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    for (let y = 0; y < 8; y++) {
      const k = r(-16, 16); g.fillStyle = `rgb(${dasar[0] + k},${dasar[1] + k * 0.7},${dasar[2] + k * 0.5})`; g.fillRect(0, y * 64, w, 62);
      g.strokeStyle = 'rgba(40,20,10,0.22)'; g.lineWidth = 2;
      for (let s = 0; s < 3; s++) { g.beginPath(); const yy = y * 64 + r(8, 56); g.moveTo(0, yy); g.bezierCurveTo(w / 3, yy + r(-6, 6), w * 2 / 3, yy + r(-6, 6), w, yy); g.stroke(); }
      g.fillStyle = '#2a1a10'; g.fillRect(0, y * 64 + 62, w, 2);
    }
  }, rep);
}
const bahan = (tex, rough = 0.85) => new THREE.MeshStandardMaterial({ map: tex, roughness: rough });
const API = [];
function api(induk, pos, besar = 1, warna = [[1, 0.35, 0.05], [1, 0.6, 0.12], [1, 0.85, 0.4]]) {
  const g = grup(pos, induk), lapis = [];
  warna.forEach((c, i) => {
    const m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 3 - i * 0.6, transparent: true, opacity: 0.92 - i * 0.1, depthWrite: false });
    const o = helai(g, [0, 0, 0], [0, 0, 1], (0.32 - i * 0.08) * besar, (0.12 - i * 0.03) * besar, m, 1, 0.9); o.castShadow = false; lapis.push(o);
  });
  API.push({ g, lapis, fase: Math.random() * 10 }); return g;
}
const lampu = (induk, pos, warna, kuat, jarak) => { const l = new THREE.PointLight(lin(...warna), kuat, jarak, 1.6); l.position.set(...pos); induk.add(l); return l; };
// bola sihir di telapak tangan: inti menyala + lingkaran cahaya + lampu
function sihirTangan(r, k, warna) {
  const g = grup([0, -0.05, -0.55], r.siku[k]);
  const m = new THREE.MeshStandardMaterial({ color: lin(...warna), emissive: lin(...warna), emissiveIntensity: 2, transparent: true, opacity: 0.95 });
  const inti = bola([0.13, 0.13, 0.13], [0, 0, 0], m, g); inti.castShadow = false;
  const mh = new THREE.MeshBasicMaterial({ color: lin(...warna), transparent: true, opacity: 0.25, depthWrite: false });
  const halo = bola([0.3, 0.3, 0.3], [0, 0, 0], mh, g); halo.castShadow = false;
  const l = lampu(g, [0, -0.2, 0], warna, 2.5, 4);
  return { g, m, mh, l, warna, set(v, w = null) { g.visible = v > 0.01; const c = w || this.warna; m.color = lin(...c); m.emissive = lin(...c); mh.color = lin(...c); l.color = lin(...c); m.emissiveIntensity = 2 * v; mh.opacity = 0.18 * v; l.intensity = 2.5 * v; g.scale.setScalar(0.6 + 0.4 * v); } };
}
const pelangi = h => { const c = new THREE.Color().setHSL(h % 1, 0.9, 0.55); return [c.r, c.g, c.b]; };

// rumah balok Kota Argatoon (desain baru): alas batu, dinding plester, atap lengkung bertingkat, kotak bunga di jendela
function rumah(induk, x, y, w, d, h, warna, atap, rot, opsi = {}) {
  const r = acak(opsi.seed || 3), g = grup([x, y, 0], induk, [0, 0, R(rot)]);
  const BATU = bahan(ubinTex([140, 128, 112], [w / 2, 1], 7, 'kotak'), 0.9);
  kotak([w + 0.2, d + 0.2, 0.9], [0, 0, 0.45], BATU, 0.05, g);
  kotak([w, d, h - 0.9], [0, 0, 0.9 + (h - 0.9) / 2], polos(warna, 0.92), 0.05, g);
  const ATAP = polos(atap, 0.6), ATAP2 = polos(atap.map(v => v * 0.75), 0.6);
  for (let i = 0; i < 4; i++) kotak([w + 0.6 - i * 0.6, d + 0.6 - i * 0.5, 0.35], [0, 0, h + 0.17 + i * 0.35], i % 2 ? ATAP2 : ATAP, 0.15, g);
  kotak([0.5, 0.5, 1.4], [w * 0.3, d * 0.2, h + 1.4], polos([0.55, 0.35, 0.28], 0.8), 0.05, g);
  const KAYU = polos([0.3, 0.18, 0.1], 0.6);
  const pintuX = opsi.pintuX ?? -w * 0.2;
  kotak([1.1, 0.14, 2.1], [pintuX, -d / 2 - 0.03, 1.05 + 0.0], polos([0.42, 0.24, 0.12], 0.6), 0.04, g);
  kotak([1.3, 0.12, 0.14], [pintuX, -d / 2 - 0.05, 2.15], KAYU, 0.02, g);
  bola([0.05, 0.05, 0.05], [pintuX + 0.38, -d / 2 - 0.12, 1.05], polos([0.9, 0.7, 0.3], 0.3, 0.8), g);
  const nj = Math.max(1, Math.floor(w / 2.4));
  for (let i = 0; i < nj; i++) {
    const jx = -w / 2 + (i + 0.5) * w / nj; if (Math.abs(jx - pintuX) < 1.0) continue;
    kotak([0.9, 0.1, 1.0], [jx, -d / 2 - 0.02, h * 0.62], menyala(opsi.malam ? [1, 0.75, 0.4] : [0.55, 0.7, 0.85], opsi.malam ? 1.4 : 0.35), 0.02, g);
    kotak([1.05, 0.14, 0.1], [jx, -d / 2 - 0.05, h * 0.62 - 0.55], KAYU, 0.01, g);
    kotak([0.06, 0.12, 1.0], [jx, -d / 2 - 0.04, h * 0.62], KAYU, 0.005, g);
    kotak([1.0, 0.3, 0.22], [jx, -d / 2 - 0.2, h * 0.62 - 0.68], KAYU, 0.03, g);
    for (let b = 0; b < 5; b++) bola([0.09, 0.09, 0.09], [jx - 0.4 + b * 0.2, -d / 2 - 0.2, h * 0.62 - 0.5], polos([[0.95, 0.3, 0.35], [0.98, 0.8, 0.25], [0.8, 0.45, 0.9]][b % 3], 0.6), g);
  }
  if (opsi.papan) papan(opsi.papan, '#24355e', '#ffd45a', [Math.min(w * 0.8, 3.6), 0.05, 0.7], [0, -d / 2 - 0.1, h - 0.6], g, [0, 0, 0], 130);
  return g;
}
const POHON = [];
function pohon(induk, x, y, sk = 1, seed = 2) {
  const r = acak(seed), g = grup([x, y, 0], induk);
  silinder([0.35 * sk, 0.35 * sk, 2.4 * sk], [0, 0, 1.2 * sk], polos([0.32, 0.2, 0.11], 0.8), g, 0.03);
  const daun = grup([0, 0, 2.3 * sk], g), DAUN = [polos([0.2, 0.5, 0.18], 0.8), polos([0.28, 0.6, 0.22], 0.8)];
  for (let i = 0; i < 7; i++) bola([r(0.7, 1.0) * sk, r(0.7, 1.0) * sk, r(0.6, 0.85) * sk], [r(-0.6, 0.6) * sk, r(-0.6, 0.6) * sk, r(0.3, 1.5) * sk], DAUN[i % 2], daun);
  POHON.push({ daun, fase: r(0, 6) });
}
const BENDERA = [];
function bendera(induk, pos, teks, tinggi = 3) {
  silinder([0.08, 0.08, tinggi], [pos[0], pos[1], pos[2] + tinggi / 2], polos([0.6, 0.5, 0.25], 0.3, 0.8), induk, 0.01);
  const g = grup([pos[0] + 0.05, pos[1], pos[2] + tinggi - 0.5], induk);
  const geo = new THREE.PlaneGeometry(1.8, 0.9, 16, 4); geo.rotateX(Math.PI / 2); geo.translate(0.9, 0, 0);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: teksTex(teks, '#1f5f8a', '#ffffff', 1024, 512, 170, '#ffd45a'), roughness: 0.8, side: THREE.DoubleSide }));
  m.userData.asal = geo.attributes.position.array.slice(); g.add(m); BENDERA.push({ m, fase: Math.random() * 6 });
}

// ---------------------------------------------------------------- baju baru (warna sihir tiap tokoh)

// ---------------------------------------------------------------- aset baru Batu Penjaga
// rumah kayu bergaya rangka (dinding putih, balok kayu gelap, atap pelana genteng merah); depan = sisi -Y lokal
function rumahKayu(induk, x, y, w, d, h, warna, atap, rot, opsi = {}) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]);
  const KAYU = polos([0.28, 0.17, 0.09], 0.7), DIND = polos(warna, 0.92);
  kotak([w + 0.2, d + 0.2, 0.6], [0, 0, 0.3], bahan(ubinTex([120, 112, 100], [w / 2, 1], 9, 'kotak'), 0.9), 0.04, g);
  kotak([w, d, h - 0.6], [0, 0, 0.6 + (h - 0.6) / 2], DIND, 0.03, g);
  for (const sx of [-1, 1]) kotak([0.18, 0.2, h - 0.6], [sx * (w / 2 - 0.05), -d / 2 - 0.02, 0.6 + (h - 0.6) / 2], KAYU, 0.01, g);
  kotak([w, 0.2, 0.18], [0, -d / 2 - 0.02, h * 0.55], KAYU, 0.01, g); kotak([w, 0.2, 0.18], [0, -d / 2 - 0.02, h - 0.05], KAYU, 0.01, g);
  for (let i = 0; i < 2; i++) kotak([0.14, 0.18, Math.hypot(w / 2, h * 0.45) * 0.95], [(i ? 1 : -1) * w * 0.25, -d / 2 - 0.03, h * 0.78], KAYU, 0.01, g, [0, (i ? -1 : 1) * R(48), 0]);
  // atap pelana dua bidang miring + ujung segitiga
  const ATAP = bahan(kanvasTex(256, 256, (c, W2, H2) => { c.fillStyle = '#7a2a1c'; c.fillRect(0, 0, W2, H2); for (let yy = 0; yy < 8; yy++) for (let xx = 0; xx < 8; xx++) { c.fillStyle = `rgb(${150 + ((xx + yy) % 3) * 12},${58 + (yy % 2) * 8},${38})`; c.beginPath(); c.roundRect(xx * 32 + (yy % 2) * 16, yy * 32, 30, 28, 8); c.fill(); } }, [w / 2, 2]), 0.7);
  if (atap) ATAP.color = lin(...atap);
  const miring = R(32), pj = (d / 2 + 0.5) / Math.cos(miring);
  for (const s of [-1, 1]) kotak([w + 0.6, pj, 0.16], [0, s * (d / 4 + 0.25), h + Math.tan(miring) * (d / 4 + 0.25) * 1.0], ATAP, 0.03, g, [s * miring, 0, 0]);
  const tg = Math.tan(miring) * (d / 2 + 0.1);
  const seg = new THREE.Shape(); seg.moveTo(-d / 2, 0); seg.lineTo(d / 2, 0); seg.lineTo(0, tg); seg.lineTo(-d / 2, 0);
  for (const sx of [-1, 1]) { const m = new THREE.Mesh(new THREE.ShapeGeometry(seg), DIND); m.rotation.set(Math.PI / 2, sx * Math.PI / 2, 0); m.position.set(sx * w / 2, 0, h); g.add(m); }
  kotak([0.5, 0.5, 1.4], [w * 0.28, d * 0.15, h + tg * 0.6], polos([0.45, 0.4, 0.38], 0.9), 0.03, g);
  // pintu dan jendela
  const px = opsi.pintuX ?? -w * 0.22;
  kotak([1.0, 0.12, 2.0], [px, -d / 2 - 0.04, 1.6], polos([0.36, 0.2, 0.1], 0.6), 0.03, g);
  kotak([0.1, 0.1, 0.1], [px + 0.32, -d / 2 - 0.12, 1.6], polos([0.9, 0.7, 0.3], 0.3, 0.8), 0.02, g);
  const JEND = [];
  for (const jx of opsi.jendela || [w * 0.22]) {
    const kaca = kotak([0.9, 0.08, 0.9], [jx, -d / 2 - 0.02, h * 0.62], menyala(opsi.malam ? [1, 0.75, 0.4] : [0.62, 0.78, 0.9], 0.35), 0.01, g);
    for (const dx of [-0.48, 0.48]) kotak([0.08, 0.14, 1.0], [jx + dx, -d / 2 - 0.05, h * 0.62], KAYU, 0.005, g);
    kotak([1.04, 0.14, 0.08], [jx, -d / 2 - 0.05, h * 0.62 + 0.5], KAYU, 0.005, g); kotak([1.04, 0.14, 0.08], [jx, -d / 2 - 0.05, h * 0.62], KAYU, 0.005, g); kotak([1.1, 0.25, 0.1], [jx, -d / 2 - 0.1, h * 0.62 - 0.5], KAYU, 0.005, g);
    JEND.push({ x: jx, z: h * 0.62, kaca });
  }
  if (opsi.papan) papan(opsi.papan, '#5a1f14', '#ffd45a', [Math.min(w * 0.7, 3.2), 0.05, 0.6], [0, -d / 2 - 0.12, h * 0.55 + 0.45], g, [0, 0, 0], 130);
  return { g, JEND };
}
// kios pasar dengan tenda bergaris
function kios(induk, x, y, rot, warna, teks) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]);
  const KY = polos([0.4, 0.26, 0.14], 0.7);
  kotak([2.4, 1.0, 0.9], [0, 0, 0.45], KY, 0.03, g);
  for (const [dx, dy] of [[-1.15, -0.45], [1.15, -0.45], [-1.15, 0.45], [1.15, 0.45]]) kotak([0.1, 0.1, 2.3], [dx, dy, 1.15], KY, 0.01, g);
  const tenda = bahan(kanvasTex(256, 64, (c, W2, H2) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#f4ecd8' : warna; c.fillRect(i * 32, 0, 32, H2); } }, [1, 1]), 0.8);
  kotak([2.7, 1.5, 0.08], [0, -0.2, 2.35], tenda, 0.02, g, [R(-14), 0, 0]);
  const BUAH = [[0.9, 0.2, 0.15], [0.95, 0.7, 0.15], [0.4, 0.7, 0.25]].map(c => polos(c, 0.6));
  const r = acak(x * 7 + y);
  for (let i = 0; i < 14; i++) bola([0.11, 0.11, 0.11], [r(-1, 1), r(-0.35, 0.3), 0.98], BUAH[i % 3], g).castShadow = false;
  papan(teks, '#1d3b5c', '#ffd45a', [2.2, 0.05, 0.42], [0, -0.98, 2.05], g, [R(-14), 0, 0], 120);
  return g;
}
// singa api: badan balok oranye, surai dan ekor dari nyala api
function singa(induk) {
  const g = grup([0, 0, 0], induk), O = polos([0.85, 0.45, 0.15], 0.6), O2 = polos([0.7, 0.32, 0.1], 0.6);
  kotak([0.62, 1.25, 0.6], [0, 0.1, 0.85], O, 0.12, g);
  const kaki = [[-0.22, -0.35], [0.22, -0.35], [-0.22, 0.55], [0.22, 0.55]].map(([x, y]) => { const k = grup([x, y, 0.65], g); kotak([0.2, 0.22, 0.65], [0, 0, -0.33], O2, 0.05, k); return k; });
  const kepala = grup([0, -0.62, 1.12], g);
  kotak([0.52, 0.5, 0.5], [0, -0.1, 0], O, 0.12, kepala); kotak([0.3, 0.2, 0.2], [0, -0.38, -0.1], polos([0.95, 0.75, 0.5], 0.6), 0.06, kepala);
  kotak([0.1, 0.05, 0.06], [0, -0.49, -0.02], polos([0.15, 0.08, 0.05], 0.5), 0.02, kepala);
  for (const sx of [-1, 1]) { const o = kotak([0.1, 0.04, 0.08], [sx * 0.13, -0.36, 0.08], new THREE.MeshStandardMaterial({ color: lin(1, 0.85, 0.3), emissive: lin(1, 0.6, 0.1), emissiveIntensity: 2 }), 0.02, kepala); o.castShadow = false; }
  const surai = [];
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; surai.push(api(kepala, [Math.cos(a) * 0.3, 0.05, Math.sin(a) * 0.3], 0.9)); }
  const ekor = grup([0, 0.72, 1.0], g); kotak([0.08, 0.6, 0.08], [0, 0.28, 0.1], O2, 0.02, ekor, [R(30), 0, 0]); api(ekor, [0, 0.55, 0.3], 0.7);
  const l = lampu(g, [0, -0.6, 1.5], [1, 0.55, 0.2], 3, 6);
  return { g, kaki, kepala, ekor, l };
}
// rusa hijau: kaki ramping, tanduk bercabang yang menyala
function rusa(induk) {
  const g = grup([0, 0, 0], induk), C = polos([0.45, 0.33, 0.2], 0.7), C2 = polos([0.92, 0.88, 0.8], 0.7);
  kotak([0.45, 1.05, 0.48], [0, 0.1, 1.05], C, 0.12, g); kotak([0.36, 0.6, 0.06], [0, 0.1, 0.83], C2, 0.03, g);
  const kaki = [[-0.16, -0.3], [0.16, -0.3], [-0.16, 0.5], [0.16, 0.5]].map(([x, y]) => { const k = grup([x, y, 0.85], g); kotak([0.12, 0.13, 0.85], [0, 0, -0.43], C, 0.03, k); return k; });
  const leher = grup([0, -0.38, 1.2], g, [R(-25), 0, 0]); kotak([0.24, 0.24, 0.65], [0, 0, 0.3], C, 0.06, leher);
  const kepala = grup([0, 0, 0.65], leher, [R(25), 0, 0]); kotak([0.28, 0.5, 0.3], [0, -0.12, 0], C, 0.08, kepala); kotak([0.1, 0.06, 0.06], [0, -0.38, 0.02], polos([0.1, 0.07, 0.05], 0.5), 0.02, kepala);
  for (const sx of [-1, 1]) { kotak([0.06, 0.03, 0.06], [sx * 0.1, -0.3, 0.08], polos([0.05, 0.05, 0.05], 0.3), 0.01, kepala); kotak([0.06, 0.16, 0.24], [sx * 0.17, 0.08, 0.15], C, 0.03, kepala, [0, sx * R(40), 0]); }
  const TM = new THREE.MeshStandardMaterial({ color: lin(0.4, 1, 0.55), emissive: lin(0.3, 1, 0.45), emissiveIntensity: 2.5 });
  for (const sx of [-1, 1]) {
    helai(kepala, [sx * 0.09, 0.05, 0.14], [sx * 0.5, 0.2, 1], 0.55, 0.05, TM, 1, 0.7);
    for (const [h0, ax] of [[0.25, 0.9], [0.4, 0.3]]) helai(kepala, [sx * (0.09 + h0 * 0.4), 0.05 + h0 * 0.12, 0.14 + h0 * 0.9], [sx * ax, -0.3, 0.8], 0.3, 0.04, TM, 1, 0.7);
  }
  const l = lampu(kepala, [0, 0, 0.6], [0.4, 1, 0.5], 3, 5);
  return { g, kaki, leher, kepala, TM, l };
}
// elang angin: sayap mengepak, ekor berbulu, ditemani pusaran angin biru
function elang(induk) {
  const g = grup([0, 0, 0], induk), B = polos([0.55, 0.68, 0.85], 0.6), P = polos([0.95, 0.97, 1], 0.6);
  bola([0.3, 0.55, 0.3], [0, 0, 0], B, g); bola([0.24, 0.24, 0.24], [0, -0.42, 0.12], P, g);
  kerucut(0.07, 0.01, 0.2, [0, -0.62, 0.1], polos([0.95, 0.75, 0.2], 0.4), g).rotation.x = R(90);
  for (const sx of [-1, 1]) kotak([0.04, 0.03, 0.05], [sx * 0.11, -0.55, 0.18], polos([0.05, 0.05, 0.05], 0.3), 0.01, g);
  const sayap = [-1, 1].map(sx => { const s = grup([sx * 0.15, 0, 0.05], g); kotak([1.1, 0.45, 0.05], [sx * 0.55, 0.05, 0], B, 0.03, s); kotak([0.6, 0.3, 0.04], [sx * 1.05, 0.12, 0], P, 0.03, s); return s; });
  kotak([0.35, 0.4, 0.05], [0, 0.6, 0], P, 0.03, g, [R(10), 0, 0]);
  const l = lampu(g, [0, 0, 0.4], [0.5, 0.8, 1], 2, 4);
  return { g, sayap, l };
}
// sayap besar dari segitiga (naga)
function sayapNaga(induk, sx, m, panjang) {
  const s = grup([sx * 1.1, 0, 0.8], induk);
  const v = [0, 0, 0, sx * panjang, 1.5, 0.4, sx * panjang * 0.8, 3.6, 0, 0, 0, 0, sx * panjang * 0.8, 3.6, 0, sx * panjang * 0.45, 4.4, -0.2, 0, 0, 0, sx * panjang * 0.45, 4.4, -0.2, 0, 3.2, 0];
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); geo.computeVertexNormals();
  const mm = m.clone(); mm.side = THREE.DoubleSide; s.add(new THREE.Mesh(geo, mm));
  silinder([0.2, 0.2, panjang], [sx * panjang / 2, 0.75, 0.2], m, s, 0.02, [0, R(90), R(-sx * 20)]);
  return s;
}
// naga: badan, leher bersegmen, kepala dengan rahang, sayap, ekor, kaki
function naga(induk, m, mata, panjangSayap, opsi = {}) {
  const g = grup([0, 0, 0], induk);
  const badan = grup([0, 0, 0], g);
  kotak([3.0, 5.2, 2.6], [0, 0, 0], m, 0.6, badan);
  for (let i = 0; i < 6; i++) kerucut(0.35, 0.02, 1.0 + (i % 2) * 0.3, [0, -1.8 + i * 0.75, 1.5], opsi.duri || m, badan);
  const leher = []; let ind = badan, pos = [0, -2.6, 0.6]; const sud = opsi.leher ?? -7;
  for (let i = 0; i < 4; i++) { const s = grup(pos, ind, [R(sud), 0, 0]); kotak([1.4 - i * 0.12, 1.5, 1.3 - i * 0.1], [0, -0.6, 0], m, 0.3, s); leher.push(s); ind = s; pos = [0, -1.2, 0]; }
  const kepala = grup([0, -1.2, 0], ind, [R(opsi.kepala ?? 12), 0, 0]);
  kotak([1.7, 2.3, 1.1], [0, -0.9, 0.2], m, 0.3, kepala);
  const rahang = grup([0, -0.2, -0.3], kepala); kotak([1.4, 1.9, 0.4], [0, -0.85, -0.1], m, 0.15, rahang);
  const GIGI = polos([0.95, 0.93, 0.85], 0.4);
  for (let i = 0; i < 5; i++) for (const sx of [-1, 1]) { const o = kerucut(0.07, 0.01, 0.25, [sx * 0.55, -1.6 + i * 0.3, -0.25], GIGI, kepala); o.rotation.x = Math.PI; }
  const mataO = [-1, 1].map(sx => { const o = kotak([0.45, 0.2, 0.2], [sx * 0.6, -1.5, 0.6], mata, 0.05, kepala, [0, sx * R(-15), 0]); o.castShadow = false; return o; });
  for (const sx of [-1, 1]) { const o = kerucut(0.18, 0.02, 1.0, [sx * 0.55, 0.0, 0.9], opsi.duri || m, kepala); o.rotation.x = R(-50); }
  const sayap = [-1, 1].map(sx => sayapNaga(badan, sx, opsi.selaput || m, panjangSayap));
  const ekor = []; ind = badan; pos = [0, 2.6, -0.2];
  for (let i = 0; i < 5; i++) { const s = grup(pos, ind, [R(8), 0, 0]); kotak([1.2 - i * 0.2, 1.4, 1.0 - i * 0.15], [0, 0.6, 0], m, 0.2, s); ekor.push(s); ind = s; pos = [0, 1.2, 0]; }
  const kaki = [[-1.2, -1.6], [1.2, -1.6], [-1.2, 1.7], [1.2, 1.7]].map(([x, y]) => { const k = grup([x, y, -0.8], badan); kotak([0.8, 0.9, opsi.kakiPanjang || 1.8], [0, 0, -(opsi.kakiPanjang || 1.8) / 2], m, 0.2, k); kotak([1.0, 1.2, 0.4], [0, -0.2, -(opsi.kakiPanjang || 1.8)], m, 0.15, k); return k; });
  return { g, badan, leher, kepala, rahang, sayap, ekor, kaki, mataO };
}
function retakTex(n, seed, warna = '#ffd45a') {
  return kanvasTex(512, 512, (c, W2, H2) => {
    c.clearRect(0, 0, W2, H2); const r = acak(seed); c.strokeStyle = warna; c.lineCap = 'round';
    for (let i = 0; i < n; i++) { let x = r(0, W2), y = r(0, H2); c.lineWidth = r(3, 7); c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 6; k++) { x += r(-60, 60); y += r(-60, 60); c.lineTo(x, y); } c.stroke(); }
  }, [1, 1]);
}
function kacaRetakTex() {
  return kanvasTex(512, 512, (c, W2, H2) => {
    c.clearRect(0, 0, W2, H2); const r = acak(77); c.strokeStyle = 'rgba(255,255,255,0.95)'; c.lineWidth = 4;
    const cx = W2 * 0.45, cy = H2 * 0.4;
    for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283 + r(-0.2, 0.2); let x = cx, y = cy; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 4; k++) { const d = r(50, 110); x += Math.cos(a + r(-0.3, 0.3)) * d; y += Math.sin(a + r(-0.3, 0.3)) * d; c.lineTo(x, y); } c.stroke(); }
    for (let rr = 40; rr < 260; rr += 70) { c.beginPath(); for (let i = 0; i <= 14; i++) { const a = i / 14 * 6.283; const q = rr + r(-15, 15); i ? c.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q) : c.moveTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } c.stroke(); }
  }, [1, 1]);
}

// ---------------------------------------------------------------- baju baru
function tulisan(at, zb, latar = '#1d3b5c', warna = '#ffd45a') { papan('ARGATOON', latar, warna, [0.5, 0.01, 0.13], [0, -D / 2 - 0.016, zb + 0.13], at, [0, 0, 0], 170, null); }
const BAJU = {
  arga: () => {   // tunik toska dan rompi kulit penjelajah, tas selempang
    const tun = kain([0.12, 0.5, 0.52]), rompi = kain([0.42, 0.26, 0.13], 0.7);
    return { baju: tun, manset: kain([0.1, 0.4, 0.42]), celana: kain([0.28, 0.24, 0.2]), sepatu: polos([0.3, 0.18, 0.09], 0.5), sol: polos([0.12, 0.08, 0.05], 0.7),
      detail(at, zb) {
        for (const sx of [-1, 1]) kotak([0.26, D + 0.04, H * 0.9], [sx * 0.33, 0, zb - 0.03], rompi, 0.03, at);
        kotak([0.08, D + 0.06, H * 1.2], [0, 0, zb], polos([0.32, 0.19, 0.09], 0.6), 0.01, at, [0, R(-40), 0]);
        kotak([0.3, 0.16, 0.26], [0.36, D / 2 + 0.06, zb - 0.36], rompi, 0.05, at);
        kotak([W + 0.02, D + 0.03, 0.08], [0, 0, zb - H / 2 + 0.14], polos([0.3, 0.18, 0.09], 0.6), 0.015, at);
        tulisan(at, zb);
      } };
  },
  raka: () => {   // jaket merah dan topi
    const jak = kain([0.72, 0.13, 0.12]);
    return { baju: jak, manset: kain([0.55, 0.1, 0.1]), celana: kain([0.18, 0.2, 0.28]), sepatu: polos([0.9, 0.9, 0.88], 0.5),
      detail(at, zb) { kotak([0.06, 0.03, H * 0.9], [0, -D / 2 - 0.012, zb], polos([0.9, 0.85, 0.8], 0.4), 0.01, at); kotak([W + 0.03, D + 0.04, 0.1], [0, 0, zb - H / 2 + 0.1], kain([0.55, 0.1, 0.1]), 0.02, at); },
      rambut: (kp, zk) => { const T = kain([0.15, 0.18, 0.3]); kotak([UKURAN.HW + 0.08, UKURAN.HD + 0.08, 0.24], [0, 0.02, zk + UKURAN.HH / 2 + 0.05], T, 0.1, kp); kotak([UKURAN.HW * 0.85, 0.34, 0.05], [0, -UKURAN.HD / 2 - 0.13, zk + UKURAN.HH / 2 - 0.03], T, 0.02, kp); } };
  },
  dodi: () => ({ baju: kain([0.45, 0.72, 0.9]), manset: kain([0.35, 0.6, 0.8]), celana: kain([0.85, 0.82, 0.75]), sepatu: polos([0.35, 0.22, 0.12], 0.5),
    detail(at, zb) { kotak([W + 0.03, D + 0.04, 0.08], [0, 0, zb - 0.05], polos([0.95, 0.95, 1], 0.5), 0.015, at); } }),
  lala: () => ({ baju: kain([0.3, 0.62, 0.35]), manset: kain([0.25, 0.5, 0.3]), rok: kain([0.95, 0.9, 0.75]), sepatu: polos([0.4, 0.25, 0.12], 0.5),
    detail(at, zb) { kotak([W + 0.03, D + 0.04, 0.08], [0, 0, zb - 0.12], polos([0.95, 0.8, 0.3], 0.4, 0.4), 0.015, at); } }),
  kakek: () => {
    const jubah = kain([0.4, 0.3, 0.22]), putih = polos([0.93, 0.93, 0.9], 0.8);
    return { baju: jubah, lengan: jubah, manset: kain([0.32, 0.23, 0.16]), celana: jubah, sepatu: polos([0.2, 0.14, 0.1], 0.5),
      detail(at, zb) { kotak([0.42, 0.12, 0.42], [0, -D / 2 - 0.06, zb + H / 2 - 0.16], putih, 0.12, at); kotak([W + 0.03, D + 0.04, 0.07], [0, 0, zb - 0.15], polos([0.75, 0.6, 0.3], 0.5), 0.015, at); },
      rambut: (kp, zk) => { const P = polos([0.9, 0.9, 0.88], 0.8); kotak([UKURAN.HW + 0.06, UKURAN.HD + 0.06, 0.16], [0, 0.03, zk + UKURAN.HH / 2 + 0.03], P, 0.08, kp); for (const sx of [-1, 1]) kotak([0.07, UKURAN.HD * 0.7, UKURAN.HH * 0.45], [sx * (UKURAN.HW / 2 + 0.02), 0.06, zk + UKURAN.HH * 0.15], P, 0.03, kp); } };
  },
  warga: (warna, rok = false) => ({ baju: kain(warna), ...(rok ? { rok: kain(warna.map(v => v * 0.7)) } : { celana: kain(warna.map(v => v * 0.5)) }), detail: null }),
};

// ================================================================ BANGUN DUNIA
export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.15;
  const hemi = new THREE.HemisphereLight(lin(0.8, 0.85, 1), lin(0.35, 0.28, 0.2), 0.8); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.9, 0.75), 2.6); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 4; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.02;
  const langitTex = (a, b, c) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, a); gr.addColorStop(0.45, b); gr.addColorStop(0.55, c); gr.addColorStop(1, c); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { pagi: langitTex('#4b94dd', '#b5dcf4', '#d8ecf6'), senja: langitTex('#3a3f78', '#e58a5a', '#f2c08a'), malam: langitTex('#050916', '#16204a', '#1f2a4a'),
    gelap: langitTex('#07040c', '#2a1636', '#3a2440'), cerah: langitTex('#3f8fe0', '#ffd9a0', '#ffe9c4') };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.pagi, side: THREE.BackSide, depthWrite: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; M.latarG.add(kubah);
  const bintang = grup([0, 0, 0]); M.latarG.add(bintang); const rb = acak(19); const BM = new THREE.MeshBasicMaterial({ color: lin(0.9, 0.9, 1) });
  for (let i = 0; i < 160; i++) { const a = rb(0, 6.28), e = rb(0.3, 1.2); const o = new THREE.Mesh(new THREE.SphereGeometry(rb(0.15, 0.35), 6, 4), BM); o.position.set(Math.cos(a) * Math.cos(e) * 175, Math.sin(a) * Math.cos(e) * 175, Math.sin(e) * 175); bintang.add(o); }
  const MATAHARI = new THREE.MeshBasicMaterial({ color: lin(1, 0.9, 0.6) });
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(8, 32, 16), MATAHARI); matahari.position.set(10, 160, 62); M.latarG.add(matahari);

  // ============ KOTA ARGATOON di lereng gunung (x = 0)
  const kota = grup([0, 0, 0]);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(180, 180, 0.1), bahan(kanvasTex(256, 256, (g, w, h) => { g.fillStyle = '#6a9a4a'; g.fillRect(0, 0, w, h); const r = acak(8); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r(50, 120)},${r(120, 170)},${r(40, 80)},0.6)`; g.fillRect(r(0, w), r(0, h), 2, 5); } }, [45, 45]), 0.95)), [0, 0, -0.06], kota);
  kotak([30, 30, 0.04], [0, 0, 0.0], bahan(ubinTex([168, 160, 145], [10, 10], 21, 'kotak'), 0.85), 0.01, kota);
  kotak([6.4, 34, 0.04], [0, -30, 0.0], bahan(ubinTex([150, 132, 110], [2, 12], 22), 0.85), 0.01, kota);
  const GUN = polos([0.4, 0.42, 0.46], 0.9), SALJU = polos([0.95, 0.97, 1], 0.6);
  for (const [x, y, rr, t] of [[0, 125, 42, 60], [-58, 135, 36, 45], [58, 128, 36, 48], [-28, 155, 30, 62], [32, 155, 30, 52], [-90, 110, 30, 35], [90, 110, 30, 38]]) { kerucut(rr, 2, t, [x, y, t / 2], GUN, kota); kerucut(rr * 0.33, 1, t * 0.33, [x, y, t * 0.84], SALJU, kota); }
  // altar alun-alun: lingkaran batu, cincin rune, empat tugu dengan anglo api
  const BATU = bahan(ubinTex([150, 145, 138], [4, 4], 31, 'kotak'), 0.8);
  silinder([6.4, 6.4, 0.15], [0, 0, 0.075], BATU, kota, 0.03);
  const RUNE = new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.35), emissive: lin(1, 0.7, 0.25), emissiveIntensity: 0.8 });
  pasang(new THREE.Mesh(new THREE.TorusGeometry(2.5, 0.06, 8, 64), RUNE), [0, 0, 0.16], kota).castShadow = false;
  pasang(new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.04, 8, 48), RUNE), [0, 0, 0.16], kota).castShadow = false;
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; kotak([0.25, 0.08, 0.02], [Math.cos(a) * 2.0, Math.sin(a) * 2.0, 0.16], RUNE, 0.005, kota, [0, 0, a]).castShadow = false; }
  const ANGLO = [];
  for (const a of [45, 135, 225, 315]) {
    const x = Math.cos(R(a)) * 4.1, y = Math.sin(R(a)) * 4.1;
    kotak([0.6, 0.6, 2.4], [x, y, 1.2], BATU, 0.05, kota); kotak([0.9, 0.9, 0.2], [x, y, 2.5], polos([0.3, 0.28, 0.27], 0.5, 0.6), 0.05, kota);
    api(kota, [x, y, 2.6], 1.1); ANGLO.push(lampu(kota, [x, y, 3.2], [1, 0.6, 0.28], 5, 10));
  }
  papan('ALTAR PENJAGA ARGATOON', '#3a2a14', '#ffd45a', [3.4, 0.05, 0.45], [0, -3.4, 0.5], kota, [R(-20), 0, 0], 110);
  // tiang cahaya di altar
  const tiangM = new THREE.MeshBasicMaterial({ color: lin(1, 0.85, 0.45), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  const tiang = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.4, 34, 32, 1, true), tiangM); tiang.rotation.x = Math.PI / 2; tiang.position.set(0, 0, 17); kota.add(tiang);
  const kilau = []; const KM = new THREE.MeshBasicMaterial({ color: lin(1, 0.9, 0.5) });
  for (let i = 0; i < 40; i++) { const o = kotak([0.07, 0.07, 0.07], [0, 0, 0], KM, 0, kota); o.castShadow = false; kilau.push({ o, a: i * 0.7, z: (i * 0.37) % 4, r: 0.9 + (i % 5) * 0.12 }); }
  const tiangL = lampu(kota, [0, 0, 3], [1, 0.8, 0.4], 0, 14);
  // menara lonceng kayu persegi (desain baru)
  const tw = grup([8, 9, 0], kota), KAYUT = bahan(kayuTex([120, 80, 48], [1, 4], 12), 0.8);
  kotak([2.8, 2.8, 7.5], [0, 0, 3.75], bahan(ubinTex([155, 148, 135], [2, 5], 41, 'kotak'), 0.85), 0.05, tw);
  for (const [dx, dy] of [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]]) kotak([0.3, 0.3, 2.6], [dx, dy, 8.8], KAYUT, 0.03, tw);
  kotak([3.2, 3.2, 0.3], [0, 0, 7.6], KAYUT, 0.03, tw); kotak([3.2, 3.2, 0.3], [0, 0, 10.1], KAYUT, 0.03, tw);
  kerucut(2.4, 0.05, 2.6, [0, 0, 11.5], polos([0.5, 0.18, 0.12], 0.6), tw);
  const lonc = grup([0, 0, 9.85], tw);
  const lg = new THREE.LatheGeometry([[0, -1.1], [0.62, -1.1], [0.55, -0.85], [0.44, -0.45], [0.33, -0.1], [0.16, 0], [0, 0]].map(([x, y]) => new THREE.Vector2(x, y)), 28); lg.rotateX(Math.PI / 2);
  pasang(new THREE.Mesh(lg, polos([0.82, 0.6, 0.2], 0.25, 0.85)), [0, 0, 0], lonc);
  bendera(tw, [0, 0, 12.6], 'ARGATOON', 2.2);
  papan('ARGATOON', '#5a1f14', '#ffd45a', [2.2, 0.05, 0.55], [0, -1.45, 6.2], tw, [0, 0, 0], 150);
  // rumah-rumah kayu menghadap alun-alun dan jalan selatan
  const DW = [[0.95, 0.93, 0.86], [0.96, 0.9, 0.8], [0.9, 0.92, 0.95], [0.95, 0.88, 0.85]];
  const RUMAH = [];
  const DAFTAR = [
    [-12, -7, 6, 4.5, 5.2, 90, { papan: 'ROTI ARGATOON' }], [-12, 1, 6, 4.5, 5.8, 90, {}], [-12, 9, 5, 4.5, 5.2, 90, {}],
    [12, -7, 6, 4.5, 5.4, -90, {}], [12, 1, 6, 4.5, 5.0, -90, { papan: 'PANDAI BESI' }],
    [-6.5, 17, 6, 4.5, 5.6, 0, { jendela: [-1.4, 1.4] }], [6.5, 17.5, 5, 4.5, 5.2, 0, {}],
    [-6.2, -17, 5, 4.2, 5.0, 90, {}], [6.2, -17, 5, 4.2, 5.2, -90, {}], [-6.2, -25, 5, 4.2, 5.4, 90, {}], [6.2, -25, 5, 4.2, 5.0, -90, {}],
    [-18, -14, 5, 4.5, 5, 60, {}], [18, -14, 5, 4.5, 5, -60, {}], [-18, 15, 5, 4.5, 5, 120, {}], [18, 12, 5, 4.5, 5.5, -120, {}]];
  DAFTAR.forEach(([x, y, w, d, h, rot, op], i) => RUMAH.push(rumahKayu(kota, x, y, w, d, h, DW[i % 4], null, rot, op)));
  // kaca jendela yang retak (rumah utara, jendela kiri; dunia: x -7.9, y 14.73, z 3.47)
  const retakKaca = new THREE.Mesh(new THREE.PlaneGeometry(0.88, 0.88), new THREE.MeshBasicMaterial({ map: kacaRetakTex(), transparent: true, opacity: 0, depthWrite: false }));
  retakKaca.rotation.x = Math.PI / 2; retakKaca.position.set(-7.9, 14.66, 3.47); kota.add(retakKaca);
  kios(kota, -6.3, -6.2, 90, '#c0392b', 'BUAH ARGATOON'); kios(kota, 6.3, -6.2, -90, '#2e7d4f', 'PASAR ARGATOON');
  kotak([1.6, 0.6, 0.5], [5.2, -8.6, 0.25], polos([0.5, 0.48, 0.45], 0.9), 0.05, kota);   // tembok rendah tempat Arga duduk
  for (const [x, y, s, n] of [[-9, 13, 1.1, 1], [9, 15, 1, 2], [-15, -3, 1.2, 3], [15, -2, 1.1, 4], [-4, -12, 0.8, 5], [4.2, -12.5, 0.8, 6], [-15, 6, 1, 7], [3, 22, 1, 8], [-3, 23, 0.9, 9]]) pohon(kota, x, y, s, n);
  const LENTERA = [];
  for (const [x, y] of [[-3.3, -10], [3.3, -10], [-3.3, -20], [3.3, -20]]) {
    silinder([0.1, 0.1, 3], [x, y, 1.5], polos([0.1, 0.1, 0.12], 0.4, 0.7), kota, 0.01);
    kotak([0.42, 0.42, 0.5], [x, y, 3.25], new THREE.MeshStandardMaterial({ color: lin(1, 0.85, 0.6), emissive: lin(1, 0.65, 0.3), emissiveIntensity: 0.8, transparent: true, opacity: 0.55 }), 0.02, kota).castShadow = false;
    kerucut(0.34, 0.04, 0.28, [x, y, 3.64], polos([0.1, 0.1, 0.12], 0.4, 0.7), kota);
    api(kota, [x, y, 3.06], 0.7); LENTERA.push(lampu(kota, [x, y, 3.3], [1, 0.68, 0.36], 5, 9));
  }
  // asap dan debu
  const ASAP = []; const asapM = new THREE.MeshStandardMaterial({ color: lin(0.35, 0.35, 0.37), transparent: true, opacity: 0.5, depthWrite: false });
  for (let i = 0; i < 18; i++) { const o = bola([1, 1, 1], [0, 0, 0], asapM, kota); o.castShadow = false; ASAP.push({ o, f: i / 18, sx: Math.sin(i * 2.3) }); }
  const DEBU = []; const debuM = new THREE.MeshBasicMaterial({ color: lin(0.25, 0.15, 0.35) }), emasM = new THREE.MeshBasicMaterial({ color: lin(1, 0.8, 0.3) });
  const rd = acak(61);
  for (let i = 0; i < 220; i++) { const o = kotak([0.18, 0.18, 0.18], [0, 0, 0], i % 4 ? debuM : emasM, 0, kota); o.castShadow = false; DEBU.push({ o, t: rd(0, 1), v: [rd(-6, 6), rd(-2, 6), rd(-3, 6)], s: rd(1, 5) }); }

  // ============ HEWAN PENJAGA
  const singaR = singa(kota), rusaL = rusa(kota), elangD = elang(kota);
  // naga bayangan (hitam keunguan, mata ungu menyala)
  const HITAM = new THREE.MeshStandardMaterial({ color: lin(0.07, 0.06, 0.09), roughness: 0.5, emissive: lin(0.14, 0.04, 0.22), emissiveIntensity: 0.35 });
  const SELAPUT = new THREE.MeshStandardMaterial({ color: lin(0.12, 0.06, 0.18), roughness: 0.7, emissive: lin(0.2, 0.05, 0.3), emissiveIntensity: 0.4, transparent: true, opacity: 0.92 });
  const MATA_U = new THREE.MeshStandardMaterial({ color: lin(0.9, 0.4, 1), emissive: lin(0.8, 0.25, 1), emissiveIntensity: 5 });
  const nb = naga(kota, HITAM, MATA_U, 11, { selaput: SELAPUT });
  nb.g.scale.setScalar(1.25);
  const nbL = lampu(nb.kepala, [0, -2.5, 0.5], [0.7, 0.3, 1], 8, 25);
  const bolaGelap = bola([1, 1, 1], [0, -2.6, -0.3], new THREE.MeshStandardMaterial({ color: lin(0.1, 0.02, 0.15), emissive: lin(0.45, 0.1, 0.65), emissiveIntensity: 1.5, transparent: true, opacity: 0.9 }), nb.kepala); bolaGelap.castShadow = false;
  const sinarM = new THREE.MeshStandardMaterial({ color: lin(0.06, 0.01, 0.1), emissive: lin(0.22, 0.04, 0.35), emissiveIntensity: 1.0, transparent: true, opacity: 0.9, depthWrite: false });
  const sinar = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 1.4, 1, 20, 1, true), sinarM); sinar.castShadow = false; kota.add(sinar);
  // naga batu (abu-abu, retakan emas, mata emas)
  const ABU = new THREE.MeshStandardMaterial({ color: lin(0.42, 0.42, 0.44), roughness: 0.95, map: ubinTex([120, 118, 115], [2, 2], 71, 'kotak'), emissiveMap: retakTex(12, 9), emissive: lin(1, 0.75, 0.3), emissiveIntensity: 1.0 });
  const MATA_E = new THREE.MeshStandardMaterial({ color: lin(1, 0.85, 0.3), emissive: lin(1, 0.75, 0.2), emissiveIntensity: 5 });
  const nt = naga(kota, ABU, MATA_E, 8, { kakiPanjang: 3.4, leher: -14, kepala: 42 }); nt.g.scale.setScalar(1.5);
  const ntL = lampu(nt.g, [0, -4, 6], [1, 0.8, 0.4], 0, 30);
  const gelombangM = new THREE.MeshBasicMaterial({ color: lin(1, 0.85, 0.45), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  const gelombang = new THREE.Mesh(new THREE.TorusGeometry(1, 0.15, 8, 48), gelombangM); gelombang.castShadow = false; kota.add(gelombang);
  // batu Arga dan pecahan cangkangnya
  const BATU_M = new THREE.MeshStandardMaterial({ color: lin(0.45, 0.45, 0.47), roughness: 0.9, emissiveMap: retakTex(9, 3), emissive: lin(1, 0.75, 0.3), emissiveIntensity: 0 });
  const CANGKANG = []; const rc = acak(5);
  for (let i = 0; i < 16; i++) { const o = new THREE.Mesh(new THREE.DodecahedronGeometry(rc(0.05, 0.12)), BATU_M); o.castShadow = true; kota.add(o); CANGKANG.push({ o, a: rc(0, 6.28), d: rc(0.4, 1.6) }); }

  // ============ KAMAR ARGA malam (x = 60)
  const kmr = grup([60, 0, 0]);
  const KYK = bahan(kayuTex([140, 98, 64], [1, 3]), 0.85);
  kotak([10, 9, 0.1], [0, 0, -0.05], bahan(kayuTex([110, 75, 48], [4, 4], 8), 0.6), 0.01, kmr);
  kotak([10, 0.2, 4.2], [0, 2.6, 2.1], KYK, 0.02, kmr); kotak([0.2, 9, 4.2], [-3.2, -1.9, 2.1], KYK, 0.02, kmr); kotak([0.2, 9, 4.2], [3.4, -1.9, 2.1], KYK, 0.02, kmr);
  kotak([1.4, 0.1, 1.2], [1.8, 2.48, 2.4], menyala([0.15, 0.2, 0.45], 0.5), 0.01, kmr);
  for (const dx of [-0.72, 0, 0.72]) kotak([0.08, 0.14, 1.3], [1.8 + dx, 2.45, 2.4], polos([0.3, 0.18, 0.1], 0.6), 0.01, kmr);
  // ranjang: kepala ranjang di barat, bantal di x -1.9
  kotak([2.4, 1.3, 0.45], [-1.2, 1.1, 0.23], polos([0.45, 0.28, 0.15], 0.6), 0.04, kmr);
  kotak([2.3, 1.2, 0.2], [-1.2, 1.1, 0.55], kain([0.85, 0.88, 0.95]), 0.08, kmr);
  kotak([1.4, 1.22, 0.1], [-0.6, 1.1, 0.68], kain([0.2, 0.45, 0.6]), 0.06, kmr);
  kotak([0.12, 1.4, 1.1], [-2.45, 1.1, 0.55], polos([0.45, 0.28, 0.15], 0.6), 0.03, kmr);
  kotak([0.6, 0.9, 0.2], [-2.0, 1.1, 0.75], kain([0.97, 0.97, 0.95]), 0.09, kmr);
  const batuBantal = new THREE.Mesh(new THREE.DodecahedronGeometry(0.075), BATU_M); batuBantal.position.set(-2.0, 0.75, 0.9); batuBantal.castShadow = true; kmr.add(batuBantal);
  const batuBantalL = lampu(kmr, [-2.0, 0.6, 1.0], [1, 0.75, 0.35], 0, 1.5);
  // meja dengan lampu minyak (api berkedip, sumber cahaya hangat)
  kotak([0.8, 0.7, 0.7], [-2.2, -0.4, 0.35], polos([0.4, 0.25, 0.13], 0.6), 0.03, kmr);
  silinder([0.18, 0.18, 0.16], [-2.2, -0.4, 0.78], polos([0.6, 0.45, 0.2], 0.3, 0.7), kmr, 0.02);
  silinder([0.16, 0.16, 0.32], [-2.2, -0.4, 1.02], new THREE.MeshStandardMaterial({ color: lin(1, 0.9, 0.7), transparent: true, opacity: 0.35, roughness: 0.1 }), kmr, 0.05).castShadow = false;
  api(kmr, [-2.2, -0.4, 0.92], 0.55);
  const lampuKmr = lampu(kmr, [-2.2, -0.4, 1.15], [1, 0.62, 0.3], 9, 9);
  kotak([2.2, 0.3, 0.08], [0.6, 2.42, 2.9], polos([0.4, 0.25, 0.14], 0.6), 0.02, kmr);
  papan('ARGATOON', '#1d3b5c', '#ffd45a', [1.3, 0.04, 0.45], [-1.0, 2.48, 2.3], kmr, [0, 0, 0], 160);
  [[0.8, 0.3, 0.2], [0.3, 0.6, 0.4], [0.3, 0.4, 0.8]].forEach((c, i) => kotak([0.18, 0.22, 0.32], [0 + i * 0.4, 2.42, 3.1], polos(c, 0.7), 0.02, kmr));

  // ---------------------------------------------------------------- tokoh
  const P = (nama, id, posisi, putar, pakaian) => buatTokoh(nama, { id, posisi, putar, pakaian });
  const arga = P('arga', 'arga', [1.2, -4.8], 180, BAJU.arga());
  const raka = P('dodi', 'raka', [-0.6, -5.2], 180, BAJU.raka());
  const lala = P('lala', 'lala', [-1.8, -5.0], 180, BAJU.lala());
  const dodi = P('dodi', 'dodi', [2.4, -5.3], 180, BAJU.dodi());
  const kakek = P('pakrt', 'kakek', [-2.2, 2.6], 0, BAJU.kakek());
  const WW = [[0.7, 0.25, 0.2], [0.25, 0.45, 0.7], [0.75, 0.6, 0.2], [0.5, 0.3, 0.55], [0.3, 0.55, 0.35], [0.8, 0.45, 0.5]];
  const warga = [['buwati', 'w1', [-3.6, -5.8], 160, true], ['busri', 'w2', [3.8, -5.6], 200, true], ['nenek', 'w3', [-5.2, -4.0], 140, true], ['lala', 'w4', [5.0, -4.2], 220, false], ['dodi', 'w5', [-2.4, -6.6], 175, false], ['buwati', 'w6', [2.0, -6.9], 185, true]]
    .map(([n, id, pos, put, rok], i) => P(n, id, pos, put, BAJU.warga(WW[i], rok)));
  const argaK = P('arga', 'arga_k', [60.3, 0.95], -90, BAJU.arga());
  const tangan = r => grup([0, -0.05, -0.6], r.siku[1]);
  const tA = tangan(arga), tAK = tangan(argaK);
  const batuA = new THREE.Mesh(new THREE.DodecahedronGeometry(0.075), BATU_M); batuA.position.set(0, -0.06, 0); batuA.castShadow = true; tA.add(batuA);
  const batuAL = lampu(tA, [0, -0.2, 0.1], [1, 0.75, 0.35], 0, 3);
  const batuK = new THREE.Mesh(new THREE.DodecahedronGeometry(0.075), BATU_M); batuK.position.set(0, -0.06, 0); tAK.add(batuK);
  // tongkat kakek
  const tongkat = grup([0, -0.05, -0.55], kakek.siku[0]); silinder([0.06, 0.06, 1.7], [0, -0.05, -0.2], polos([0.35, 0.22, 0.1], 0.7), tongkat, 0.01);

  // ---------------------------------------------------------------- gerak tokoh per shot
  const f = F;
  // upacara: tiap anak naik ke altar lalu turun ke samping
  const naik = (r, sh, tempat, putTempat) => {
    r.gerak.pindah(f[sh][0], f[sh][0], [0, -0.2]).putar_ke(f[sh][0], f[sh][0], 0).toleh(f[sh][0], f[sh][0] + 1, { x: 8 });
    r.gerak.lengan_ke(1, f[sh][0] + 8, f[sh][0] + 20, { bahu_x: -150, bahu_y: 10, siku: -10 }).lengan_ke(0, f[sh][0] + 8, f[sh][0] + 20, { bahu_x: -150, bahu_y: -10, siku: -10 });
    r.gerak.lengan_ke(1, f[sh][1], f[sh][1] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(0, f[sh][1], f[sh][1] + 1, { bahu_x: -6, siku: -10 });
    r.gerak.pindah(f[sh][1] + 1, f[sh][1] + 1, tempat).putar_ke(f[sh][1] + 1, f[sh][1] + 1, putTempat);
  };
  naik(raka, 's04', [-2.6, -2.2], 40); naik(lala, 's05', [-3.6, -0.8], 60); naik(dodi, 's06', [2.8, -2.2], -40);
  for (const w of warga) { w.gerak.toleh(f.s01[0], f.s01[0] + 1, { x: 5 }); for (let a = 0; a < 6; a++) w.gerak.angguk(f.s14[0] + a * 10 + (w.id.charCodeAt(1) % 5) * 3, 8, 12); }
  for (const r of [raka, lala, dodi]) for (let a = 0; a < 5; a++) r.gerak.angguk(f.s14[0] + 4 + a * 11, 8, 12);
  // Arga naik ke altar (s08), menutup mata (s09), batu di tangan (s11-s13)
  arga.gerak.jalan(f.s08[0] - 5, f.s08[0] + 30, [1.2, -4.8], [0, -0.3]).putar_ke(f.s08[0] + 30, f.s08[0] + 38, 0).toleh(f.s09[0], f.s09[0] + 10, { x: -12 });
  arga.gerak.lengan_ke(1, f.s10[0] + 60, f.s10[1], { bahu_x: -70, bahu_y: 6, siku: -65 }).toleh(f.s11[0], f.s11[0] + 10, { x: -30, z: 0 });
  arga.gerak.toleh(f.s14[0], f.s14[0] + 10, { x: -8, z: 15 });
  raka.gerak.putar_ke(f.s15[0], f.s15[0] + 1, 130).lengan_ke(1, f.s15[0] + 4, f.s15[0] + 14, { bahu_x: -90, bahu_y: -10, siku: -5 }).toleh(f.s15[0], f.s15[0] + 1, { x: 5 });
  raka.gerak.putar_ke(f.s16[0], f.s16[0] + 1, 40);
  raka.gerak.lengan_ke(1, f.s15[1], f.s15[1] + 1, { bahu_x: -6, siku: -10 });
  // pulang (s16 lorong senja), menggenggam (s17)
  arga.gerak.pindah(f.s16[0], f.s16[0], [0.2, -9.0]).jalan(f.s16[0], f.s17[1], [0.2, -9.0], [0.1, -14.0]).toleh(f.s16[0], f.s16[0] + 1, { x: -28, z: 0 });
  // pagi berikutnya: kakek menepuk pundak (s21-s22)
  arga.gerak.pindah(f.s21[0], f.s21[0], [0.6, -3.4]).putar_ke(f.s21[0], f.s21[0], -113).lengan_ke(1, f.s21[0], f.s21[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s21[0], f.s21[0] + 1, { x: -10, z: 0 });
  kakek.gerak.pindah(f.s21[0], f.s21[0], [-0.35, -3.0]).putar_ke(f.s21[0], f.s21[0], 67).lengan_ke(1, f.s21[0] + 15, f.s21[0] + 30, { bahu_x: -80, bahu_y: -25, siku: -30 }).toleh(f.s21[0], f.s21[0] + 1, { x: -12 });
  kakek.gerak.lengan_ke(1, f.s22[0], f.s22[0] + 10, { bahu_x: -6, siku: -10 }).gestur(0, [f.s22[0] + 25, f.s22[0] + 60], 12).angguk(f.s22[0] + 40, 10, 8);
  arga.gerak.toleh(f.s22[0], f.s22[0] + 10, { x: 8, z: -15 }).toleh(f.s23[0], f.s23[0] + 8, { x: -15, z: 20 });
  // s24 duduk di tembok pasar, memandangi batu
  arga.gerak.pindah(f.s24[0], f.s24[0], [5.2, -9.05]).putar_ke(f.s24[0], f.s24[0], 0).duduk_di(f.s24[0], f.s24[0] + 1, 0.5).lengan_ke(1, f.s24[0] + 2, f.s24[0] + 14, { bahu_x: -70, bahu_y: 6, siku: -70 }).toleh(f.s24[0], f.s24[0] + 1, { x: -25, z: 0 });
  // serangan: anak-anak maju bersama (s29), menyerang, tumbang (s35)
  arga.gerak.berdiri(f.s25[0], f.s25[0] + 1).pindah(f.s25[0], f.s25[0], [-4.6, -5.6]).putar_ke(f.s25[0], f.s25[0], 180).lengan_ke(1, f.s25[0], f.s25[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s25[0], f.s25[0] + 1, { x: 25, z: 0 });
  for (const [r, a, b] of [[raka, [-1.6, -4.4], [-1.4, -0.6]], [lala, [0.4, -4.8], [0.3, -1.2]], [dodi, [2.2, -4.4], [1.8, -0.6]]]) {
    r.gerak.pindah(f.s25[0], f.s25[0], a).putar_ke(f.s25[0], f.s25[0], 180).toleh(f.s25[0], f.s25[0] + 1, { x: 25 });
    r.gerak.jalan(f.s29[0], f.s29[0] + 45, a, b, { lari: true }).putar_ke(f.s29[0] + 45, f.s29[0] + 50, 180).toleh(f.s29[0] + 45, f.s29[0] + 50, { x: 20 });
  }
  raka.gerak.lengan_ke(1, f.s30[0], f.s30[0] + 10, { bahu_x: -100, bahu_y: 0, siku: -5 }).lengan_ke(1, f.s32[0] + 20, f.s32[0] + 30, { bahu_x: -6, siku: -10 });
  dodi.gerak.lengan_ke(0, f.s33[0], f.s33[0] + 10, { bahu_x: -100, bahu_y: 0, siku: -5 }).lengan_ke(0, f.s33[1] - 20, f.s33[1], { bahu_x: -6, siku: -10 });
  lala.gerak.lengan_ke(1, f.s34[0], f.s34[0] + 10, { bahu_x: -80, bahu_y: 0, siku: -20 }).lengan_ke(1, f.s34[1] - 15, f.s34[1], { bahu_x: -6, siku: -10 });
  for (const [r, pos, d] of [[raka, [-1.5, -1.5], 0], [lala, [0.3, -2.1], 8], [dodi, [1.7, -1.4], 16]]) {
    r.gerak.pindah(f.s35[0], f.s35[0], pos).putar_ke(f.s35[0], f.s35[0], 180).duduk_di(f.s35[0] + d, f.s35[0] + 18 + d, 0.18).lengan_ke(0, f.s35[0], f.s35[0] + 1, { bahu_x: -30, siku: -40 }).lengan_ke(1, f.s35[0], f.s35[0] + 1, { bahu_x: -30, siku: -40 }).toleh(f.s35[0] + d, f.s35[0] + 20 + d, { x: -15 });
    r.gerak.toleh(f.s36[0], f.s36[0] + 12, { x: 30, z: 0 });
  }
  raka.gerak.lengan_ke(1, f.s37[0], f.s37[0] + 10, { bahu_x: -60, bahu_y: 20, siku: -60 }).toleh(f.s37[0], f.s37[0] + 10, { x: 35, z: -10 });
  // Arga: melihat batunya (s38-s39), berlari ke depan anak-anak (s40), mengangkat batu (s42)
  arga.gerak.pindah(f.s38[0], f.s38[0], [-4.4, -4.6]).putar_ke(f.s38[0], f.s38[0], 120).lengan_ke(1, f.s38[0] + 4, f.s38[0] + 18, { bahu_x: -70, bahu_y: 6, siku: -70 }).toleh(f.s38[0], f.s38[0] + 10, { x: -25, z: 0 });
  arga.gerak.lengan_ke(1, f.s40[0], f.s40[0] + 4, { bahu_x: -30, siku: -60 }).jalan(f.s40[0], f.s40[0] + 50, [-4.4, -4.6], [0, 0.6], { lari: true }).putar_ke(f.s40[0] + 50, f.s40[0] + 56, 180).toleh(f.s40[0], f.s40[0] + 1, { x: 15, z: 0 });
  arga.gerak.lengan_ke(0, f.s40[0] + 52, f.s40[0] + 62, { bahu_x: -10, bahu_y: 35, siku: -10 });
  arga.gerak.lengan_ke(1, f.s42[0] + 4, f.s42[0] + 18, { bahu_x: -168, bahu_y: 6, siku: -8 }).toleh(f.s42[0], f.s42[0] + 10, { x: 30, z: 0 });
  arga.gerak.lengan_ke(1, f.s45[0], f.s45[0] + 20, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.s45[0], f.s45[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s45[0], f.s45[0] + 20, { x: 40, z: 0 });
  arga.gerak.toleh(f.s47[0], f.s47[0] + 20, { x: 25, z: 0 });
  // akhir: Raka mengulurkan tangan (s51), anak-anak bersorak (s52)
  for (const r of [raka, lala, dodi]) r.gerak.berdiri(f.s50[0], f.s50[0] + 1);
  raka.gerak.pindah(f.s51[0], f.s51[0], [-0.75, -0.4]).putar_ke(f.s51[0], f.s51[0], 90).toleh(f.s51[0], f.s51[0] + 1, { x: 0, z: 0 }).lengan_ke(1, f.s51[0] + 5, f.s51[0] + 20, { bahu_x: -80, bahu_y: 0, siku: -10 });
  arga.gerak.pindah(f.s51[0], f.s51[0], [0.55, -0.4]).putar_ke(f.s51[0], f.s51[0], -90).toleh(f.s51[0], f.s51[0] + 1, { x: 0, z: 0 }).lengan_ke(1, f.s51[0] + 20, f.s51[0] + 32, { bahu_x: -80, bahu_y: 0, siku: -10 });
  for (const [r, pos] of [[raka, [-1.4, -1.0]], [lala, [1.5, -1.0]], [dodi, [-2.5, -0.2]], [arga, [0.1, -0.4]]]) r.gerak.pindah(f.s52[0], f.s52[0], pos).putar_ke(f.s52[0], f.s52[0], r === arga ? 0 : (r === raka ? -20 : r === lala ? 20 : 0)).lengan_ke(1, f.s52[0], f.s52[0] + 1, { bahu_x: -6, siku: -10 });
  for (const r of [raka, lala, dodi, ...warga]) { r.gerak.lengan_ke(0, f.s52[0] + 4, f.s52[0] + 14, { bahu_x: -165, bahu_y: 8, siku: -10 }).lengan_ke(1, f.s52[0] + 8, f.s52[0] + 18, { bahu_x: -165, bahu_y: -8, siku: -10 }); for (let a = 0; a < 5; a++) r.gerak.angguk(f.s52[0] + 10 + a * 14, 9, 12); }
  for (const [w, pos] of warga.map((w, i) => [w, [[-4.2, -4.2], [4.2, -4.0], [-5.6, -2.0], [5.6, -2.2], [-2.6, -5.0], [2.6, -5.2]][i]])) w.gerak.pindah(f.s52[0], f.s52[0], pos);
  arga.gerak.lengan_ke(1, f.s53[0] + 10, f.s53[0] + 24, { bahu_x: -70, bahu_y: 6, siku: -70 }).toleh(f.s53[0], f.s53[0] + 1, { x: 0, z: 0 });
  argaK.gerak.duduk_di(0, 0, 0.62).lengan_ke(1, f.s18[0] + 10, f.s18[0] + 30, { bahu_x: -60, bahu_y: 10, siku: -40 }).toleh(f.s18[0], f.s18[0] + 1, { x: -25 }).lengan_ke(1, f.s19[0], f.s19[0] + 10, { bahu_x: -6, siku: -10 }).toleh(f.s20[0], f.s20[0] + 8, { x: -30, z: 10 });

  // ---------------------------------------------------------------- kamera per shot: [pos awal, sasaran, lensa, pos akhir, sasaran akhir]
  const K = {
    s01: [[2, -30, 15], [0, 4, 2], 26, [1, -25, 11], [0, 4, 2]],
    s02: [[4.6, 3.6, 1.1], [0, 0, 3.0], 24, [4.4, 3.2, 1.2], [0, 0, 3.6]],
    s03: [[5.4, 4.2, 7.8], [8, 9, 9.6], 30, [5.6, 4.6, 8.0], [8, 9, 9.6]],
    s04: [[1.8, -3.6, 1.5], [-0.2, -0.2, 1.6], 28, [1.5, -3.3, 1.5], [-0.3, -0.2, 1.6]],
    s05: [[-1.5, -3.8, 1.4], [0, -0.2, 1.4], 28, [-1.3, -3.5, 1.4], [0, -0.2, 1.5]],
    s06: [[1.8, -4.2, 1.2], [0, -0.2, 2.6], 24, [1.6, -4.0, 1.2], [0, 0, 3.4]],
    s07: [[1.45, -2.9, 2.3], [1.2, -4.8, 2.25], 40, [1.45, -3.05, 2.3], [1.2, -4.8, 2.25]],
    s08: [[1.5, -11, 2.4], [0, -1.5, 1.4], 30, [1.2, -10.5, 2.4], [0, -0.8, 1.4]],
    s09: [[0.15, -2.2, 2.3], [0, -0.3, 2.3], 40, [0.15, -2.0, 2.3], [0, -0.3, 2.3]],
    s10: [[2.2, -6.0, 0.6], [0, -0.3, 4.5], 22, [2.0, -5.6, 0.7], [0, -0.3, 3.0]],
    s11: { tangan: arga, rel: [0.25, -0.75, 0.32], lensa: 36 },
    s12: { tangan: arga, rel: [0.1, -0.42, 0.2], lensa: 45 },
    s13: [[0.4, -0.6, 2.5], [0, -6, 1.5], 22, [0.4, -0.8, 2.5], [0, -6, 1.5]],
    s14: [[1.8, -3.0, 1.7], [-1.5, -5.8, 1.8], 32, [1.7, -3.1, 1.7], [-1.5, -5.8, 1.8]],
    s15: [[-0.5, -0.6, 2.2], [-2.6, -2.2, 2.0], 32, [-0.55, -0.7, 2.2], [-2.6, -2.2, 2.0]],
    s16: [[0.1, -21.5, 1.5], [0.1, -12, 1.4], 32, [0.1, -21.0, 1.5], [0.1, -12, 1.4]],
    s17: { tangan: arga, rel: [0.55, -0.5, 0.25], lensa: 38 },
    s18: [[58.6, -1.0, 1.7], [59.9, 0.95, 0.9], 26, [58.7, -0.85, 1.7], [59.9, 0.95, 0.9]],
    s19: [[59.0, 0.55, 1.75], [60.3, 0.95, 1.75], 40, [59.1, 0.6, 1.75], [60.3, 0.95, 1.75]],
    s20: [[59.55, 0.05, 1.05], [58.0, 0.75, 0.9], 50, [59.45, 0.15, 1.02], [58.0, 0.75, 0.9]],
    s21: [[2.6, -6.4, 1.9], [0.1, -3.2, 1.7], 30, [2.4, -6.1, 1.9], [0.1, -3.2, 1.7]],
    s22: [[1.0, -2.5, 2.3], [-0.35, -3.0, 2.2], 40, [0.95, -2.55, 2.3], [-0.35, -3.0, 2.2]],
    s23: [[-0.2, -2.0, 2.2], [0.6, -3.4, 2.25], 45, [-0.15, -2.1, 2.2], [0.6, -3.4, 2.25]],
    s24: [[4.6, -12.2, 1.4], [5.2, -9.05, 1.5], 32, [4.8, -11.9, 1.4], [5.2, -9.05, 1.5]],
    s25: [[0, -24, 6], [0, 20, 10], 24, [0, -23, 6.5], [0, 20, 13]],
    s26: [[0.5, -4, 1.4], [-12, 95, 42], 30, [0.5, -4, 1.4], [3, 78, 32]],
    s27: [[-2, -8, 1.2], [1.5, 60, 26], 26, [-2, -8, 1.2], [1.5, 50, 20]],
    s28: [[-7.7, 13.2, 3.4], [-7.9, 14.73, 3.47], 40, [-7.7, 13.35, 3.42], [-7.9, 14.73, 3.47]],
    s29: [[0, -10, 1.1], [0, 4, 2.2], 24, [0, -8.5, 1.1], [0, 4, 2.6]],
    s30: [[-4.5, -3.2, 1.6], [0, 14, 8], 24, [-4.2, -3.0, 1.7], [0, 16, 9]],
    s31: [[5, -6, 1.5], [0, 20, 11], 22, [5, -5.6, 1.6], [0, 20, 12]],
    s32: [[-4.5, -4.0, 1.2], [-1.5, 4, 4], 26, [-4.3, -3.8, 1.3], [-1.5, 4, 4.5]],
    s33: [[6, -4, 2.0], [3, 12, 7], 22, [6.2, -4.5, 2.2], [6, 4, 4]],
    s34: [[2.0, -4.2, 1.4], [0.3, -1.2, 1.2], 28, [1.8, -4.0, 1.4], [0.3, -1.2, 1.2]],
    s35: [[3.5, -7.5, 4.5], [0, -1, 0.6], 24, [3.2, -7, 4.2], [0, -1, 0.6]],
    s36: [[4.8, -5.5, 0.8], [0, 18, 9], 30, [4.8, -5.5, 0.8], [0, 18, 8.5]],
    s37: [[-0.9, 0.3, 0.9], [-1.5, -1.5, 1.2], 32, [-0.95, 0.2, 0.9], [-1.5, -1.5, 1.2]],
    s38: [[-3.0, -3.8, 2.2], [-4.4, -4.6, 2.2], 36, [-3.1, -3.9, 2.2], [-4.4, -4.6, 2.2]],
    s39: { tangan: arga, rel: [0.45, -0.45, 0.3], lensa: 40 },
    s40: [[-7.0, -0.4, 1.5], [-1.5, -2.2, 1.4], 26, [-6.5, 0.2, 1.5], [0, 0, 1.6]],
    s41: { benda: nb.kepala, rel: [-3, -9, -2], sasaran: [0, -1.5, -0.5], lensa: 28, geser: [0, 1.5, 0.5] },
    s42: [[-2.2, 2.2, 0.6], [0.2, 0.6, 2.8], 24, [-2.1, 2.1, 0.6], [0.2, 0.6, 3.1]],
    s43: { tangan: arga, rel: [0.5, -0.55, -0.35], lensa: 34 },
    s44: [[1.0, -3.2, 1.6], [0, 2.5, 4], 24, [1.2, -5, 2.2], [0, 4, 6]],
    s45: [[10, -3, 1.6], [0, 7, 7], 24, [9.8, -3.4, 1.8], [0, 7, 8]],
    s46: { benda: nt.kepala, rel: [4, 4, 1], sasaran: [0, 0, -0.5], lensa: 35, geser: [0, 0.8, 0] },
    s47: [[3.0, -2.6, 2.4], [0, 2, 3.2], 28, [2.8, -2.4, 2.4], [0, 2, 3.0]],
    s48: [[-6, -4, 2.0], [0, 14, 10], 22, [-6, -4.6, 2.4], [0, 14, 11]],
    s49: [[0, -8, 1.2], [0, 40, 22], 26, [0, -8, 1.4], [0, 60, 34]],
    s50: [[0, -24, 7], [0, 8, 4], 26, [0, -22, 9], [0, 8, 5]],
    s51: [[-0.1, -4.2, 2.1], [-0.1, -0.4, 2.0], 28, [-0.1, -4.0, 2.1], [-0.1, -0.4, 2.0]],
    s52: [[0.1, -5.0, 2.0], [0.1, -0.5, 2.0], 28, [0.1, -4.6, 2.0], [0.1, -0.5, 2.2]],
    s53: [[0.2, -3.0, 1.8], [0.1, -0.5, 2.2], 30, [0.4, -13, 7], [0, 3, 5]],
  };
  const KAM = {}; for (const k in K) { const v = K[k]; KAM[k] = Array.isArray(v) ? kamera(v[0], v[1], v[2]) : kamera([0, 0, 0], [0, 1, 0], v.lensa); KAM[k].far = 420; KAM[k].updateProjectionMatrix(); }
  const GETAR = { s26: 0.03, s28: 0.02, s31: 0.04, s41: 0.03, s44: 0.03, s45: 0.05, s48: 0.06 };
  const _h = new THREE.Vector3(), _v = new THREE.Vector3(), _v2 = new THREE.Vector3();
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k], g = GETAR[k] || 0;
    const gx = g ? Math.sin(fr * 2.7) * g : 0, gz = g ? Math.cos(fr * 3.3) * g : 0, goy = Math.sin(fr / 30 * 1.3) * 0.01;
    if (!Array.isArray(v)) {
      const bd = v.benda || (v.tangan === arga ? tA : tAK); let p = bd; while (p.parent) p = p.parent; p.updateMatrixWorld(true); bd.getWorldPosition(_h);
      const sas = v.sasaran ? [_h.x + v.sasaran[0], _h.y + v.sasaran[1], _h.z + v.sasaran[2]] : [_h.x, _h.y, _h.z];
      geserKamera(c, [_h.x + v.rel[0] + gx + (v.geser ? v.geser[0] * t : 0), _h.y + v.rel[1] + t * 0.04 + (v.geser ? v.geser[1] * t : 0), _h.z + v.rel[2] + goy + gz + (v.geser ? v.geser[2] * t : 0)], sas); return c;
    }
    geserKamera(c, v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 0 ? gx : i === 2 ? goy + gz : 0)), v[1].map((x, i) => x + (v[4][i] - x) * t));
    return c;
  }

  // ---------------------------------------------------------------- per frame
  const SET = { kota, kmr };
  const n = k => +k.slice(1);
  const FASE = k => { const i = n(k); return i <= 15 ? 'pagi' : i <= 17 ? 'senja' : i <= 20 ? 'malam' : i <= 24 ? 'pagi' : i <= 49 ? 'gelap' : 'cerah'; };
  const naikAltar = r => { const p = r.root.position; if (Math.hypot(p.x, p.y) < 3.15) p.z += 0.15; };
  function setiapFrame(fr) {
    const k = shotDi(fr), i = n(k), det = fr / 30, fase = FASE(k), set = k >= 's18' && k <= 's20' ? 'kmr' : 'kota';
    for (const s in SET) SET[s].visible = s === set;
    for (const r of [arga, raka, lala, dodi, kakek, ...warga]) r.root.visible = set === 'kota';
    argaK.root.visible = set === 'kmr';
    kakek.root.visible = set === 'kota' && i >= 21 && i <= 23;
    for (const w of warga) w.root.visible = set === 'kota' && (i <= 15 || i >= 52) && !(i === 1 && false);
    for (const r of [raka, lala, dodi]) r.root.visible = set === 'kota' && i !== 16 && i !== 17 && !(i >= 21 && i <= 28);
    arga.root.visible = set === 'kota' && !(i >= 26 && i <= 37 && i !== 29 && i !== 35) && !(i >= 44 && i <= 46 && i !== 44);
    for (const r of [arga, raka, lala, dodi, kakek, ...warga]) naikAltar(r);
    // langit dan cahaya
    kubahM.map = LANGIT[fase]; bintang.visible = fase === 'malam';
    matahari.visible = fase !== 'malam' && fase !== 'senja';
    MATAHARI.color = lin(...(fase === 'gelap' ? [0.5, 0.12, 0.1] : [1, 0.9, 0.6]));
    const L = { pagi: [[-20, -25, 40], [1, 0.92, 0.8], 2.7, 0.85, [0.8, 0.88, 1]], senja: [[-30, -10, 10], [1, 0.6, 0.35], 2.0, 0.55, [0.6, 0.55, 0.8]],
      malam: [[58.6, 2.0, 3.0], [0.55, 0.65, 1], 0.5, 0.25, [0.35, 0.4, 0.7]], gelap: [[-10, 25, 30], [0.6, 0.5, 0.85], 1.7, 0.85, [0.55, 0.45, 0.7]], cerah: [[-25, -20, 30], [1, 0.88, 0.7], 3.0, 0.9, [0.9, 0.9, 1]] }[fase];
    kunci.position.set(...L[0]); kunci.color = lin(...L[1]); kunci.intensity = L[2]; hemi.intensity = L[3]; hemi.color = lin(...L[4]);
    kunci.target.position.set(set === 'kmr' ? 60 : 0, 0, 0);
    const luas = set === 'kota' ? 24 : 7;
    Object.assign(kunci.shadow.camera, { left: -luas, right: luas, top: luas, bottom: -luas, near: 0.5, far: 160 }); kunci.shadow.camera.updateProjectionMatrix();
    for (const l of LENTERA) l.intensity = fase === 'senja' || fase === 'gelap' ? 5 : 0;
    for (const l of ANGLO) l.intensity = fase === 'gelap' ? 6 : fase === 'senja' ? 4 : 2;
    RUNE.emissiveIntensity = 0.8 + (k === 's02' || k === 's10' ? 2 * Math.abs(Math.sin(det * 3)) : 0);
    // tiang cahaya: tiap anak (s02, s04-s06), Arga (s10) lalu padam
    let tc = 0;
    if (k === 's02') tc = hl(t01(fr, F.s02[0], F.s02[0] + 30));
    if (k === 's04' || k === 's05' || k === 's06') tc = 1 - hl(t01(fr, F[k][0] + 25, F[k][0] + 60));
    if (k === 's10') tc = hl(t01(fr, F.s10[0], F.s10[0] + 15)) * (1 - hl(t01(fr, VO(36.4), VO(37.0))));
    tiangM.opacity = 0.35 * tc; tiang.visible = tc > 0.01; tiang.rotation.y = det * 2; tiangL.intensity = 18 * tc;
    kilau.forEach(q => { q.o.visible = tc > 0.01; const a = q.a + det * 4; const z = (q.z + det * 1.5) % 4; q.o.position.set(Math.cos(a) * q.r, Math.sin(a) * q.r - 0.2, z); });
    // lonceng berayun (s03)
    lonc.rotation.x = k === 's03' ? Math.sin((fr - F.s03[0]) / 25 * Math.PI * 2) * R(28) * (1 - t01(fr, F.s03[0], F.s03[1] + 40) * 0.5) : 0;
    // hewan penjaga: muncul, ikut pemiliknya, menyerang, tumbang
    const tampil = (obj, sh, pos, put) => { const t = hl(t01(fr, F[sh][0] + 18, F[sh][0] + 40)); obj.g.scale.setScalar(Math.max(0.001, t)); obj.g.position.set(...pos); obj.g.rotation.z = R(put); return t; };
    const hewanAda = i >= 4 && i <= 15 || i >= 29 && i <= 37 || i >= 52;
    singaR.g.visible = hewanAda && (i >= 4); rusaL.g.visible = hewanAda && i >= 5; elangD.g.visible = hewanAda && i >= 6;
    if (i === 4) tampil(singaR, 's04', [1.3, -0.6, 0.15], -30);
    else if (i < 29) { singaR.g.scale.setScalar(1); singaR.g.position.set(-3.9, -2.9, 0); singaR.g.rotation.z = R(50); }
    if (i === 5) tampil(rusaL, 's05', [-1.3, -0.4, 0.15], 30);
    else if (i < 29) { rusaL.g.scale.setScalar(1); rusaL.g.position.set(-4.9, -1.2, 0); rusaL.g.rotation.z = R(70); }
    if (i === 6) { const t = tampil(elangD, 's06', [0, -0.3, 2.2], 0); const a = det * 1.8; elangD.g.position.set(Math.cos(a) * 1.8 * t, -0.3 + Math.sin(a) * 1.8 * t, 2.2 + t * 1.2); elangD.g.rotation.z = a + Math.PI; }
    else if (i < 29) { elangD.g.scale.setScalar(1); const a = det * 1.2; elangD.g.position.set(3.0 + Math.cos(a) * 1.2, -2.0 + Math.sin(a) * 1.2, 3.4); elangD.g.rotation.z = a + Math.PI; }
    for (const s of elangD.sayap) s.rotation.y = Math.sin(det * 9) * R(35) * (s.position.x > 0 ? 1 : -1);
    singaR.kepala.rotation.x = Math.sin(det * 1.3) * R(5); rusaL.kepala.rotation.z = Math.sin(det * 0.9) * R(8);
    if (i >= 29 && i <= 37) {
      // maju bersama (s29) lalu menyerang
      const ma = hl(t01(fr, F.s29[0], F.s29[0] + 45));
      singaR.g.scale.setScalar(1); singaR.g.position.set(lerp(-3.4, -2.8, ma), lerp(-4.2, 0.6, ma), 0); singaR.g.rotation.z = R(180);
      rusaL.g.scale.setScalar(1); rusaL.g.position.set(lerp(-0.8, -0.4, ma), lerp(-5.4, 0.2, ma), 0); rusaL.g.rotation.z = R(180);
      elangD.g.scale.setScalar(1); elangD.g.position.set(lerp(2.6, 2.4, ma), lerp(-4.2, 0.4, ma), 3.0); elangD.g.rotation.z = R(180);
      singaR.kaki.forEach((q, j) => q.rotation.x = ma < 1 && i === 29 ? Math.sin(det * 14 + j * 1.6) * R(30) : 0);
      rusaL.kaki.forEach((q, j) => q.rotation.x = ma < 1 && i === 29 ? Math.sin(det * 14 + j * 1.6) * R(30) : 0);
      if (i === 33) { const t = t01(fr, F.s33[0] + 6, F.s33[0] + 50), t2 = t01(fr, F.s33[0] + 60, F.s33[0] + 95); elangD.g.position.set(lerp(2.4, 1.2, t) + lerp(0, 9.0, t2), lerp(0.4, 17.5, t) + lerp(0, -21.0, t2), lerp(3.0, 13.2, t) + lerp(0, -8.5, t2) + Math.sin(t2 * Math.PI) * 4); elangD.g.rotation.z = R(t2 > 0 ? 20 : 180); elangD.g.rotation.x = t2 > 0 ? det * 8 : 0; }
      if (i >= 34) { elangD.g.position.set(10.3, -6.2, 6.4); elangD.g.rotation.set(R(80), 0, R(30)); }
      if (i >= 35) { singaR.g.position.set(-3.0, 0.2, 0.25); singaR.g.rotation.set(0, R(80), R(200)); rusaL.g.position.set(2.9, -0.4, 0.2); rusaL.g.rotation.set(0, R(-80), R(160)); }
      else { singaR.g.rotation.x = singaR.g.rotation.y = 0; rusaL.g.rotation.x = rusaL.g.rotation.y = 0; if (i < 33) elangD.g.rotation.x = 0; }
    } else { singaR.g.rotation.x = singaR.g.rotation.y = 0; rusaL.g.rotation.x = rusaL.g.rotation.y = 0; elangD.g.rotation.x = 0; }
    if (i >= 52) { singaR.g.position.set(-3.0, -2.8, 0); singaR.g.rotation.set(0, 0, R(30)); rusaL.g.position.set(3.2, -2.6, 0); rusaL.g.rotation.set(0, 0, R(-30)); elangD.g.position.set(1.8, -2.4, 3.8 + Math.sin(det * 2) * 0.3); elangD.g.rotation.set(0, 0, det); }
    // nyala hewan: api singa padam (s32), tanduk rusa meredup (s34)
    const redup = i >= 35 ? 0.15 : i === 34 ? 1 - 0.8 * t01(fr, VO(110.9), F.s34[1]) : 1;
    rusaL.TM.emissiveIntensity = 2.5 * redup; rusaL.l.intensity = (k === 's34' ? 8 : 3) * redup;
    singaR.l.intensity = i >= 35 ? 0 : 3;
    // semburan api singa (s30) dan padam (s32)
    const sembur = k === 's30' ? hl(t01(fr, F.s30[0] + 8, F.s30[0] + 25)) : k === 's31' ? 1 : k === 's32' ? 1 - hl(t01(fr, F.s32[0], F.s32[0] + 15)) : 0;
    APIS.forEach((q, j) => { q.visible = sembur > 0.02; if (!q.visible) return; singaR.kepala.getWorldPosition(_v); const t = ((det * 1.6 + j / APIS.length) % 1); q.position.set(_v.x + t * 2.4 * sembur, _v.y + t * 14 * sembur, _v.z + t * 6 * sembur); q.scale.setScalar((0.3 + t * 1.4) * sembur); });
    apiL.intensity = 12 * sembur; if (sembur > 0) { singaR.kepala.getWorldPosition(_v); apiL.position.set(_v.x, _v.y + 3, _v.z + 1); }
    ASAP.forEach(q => { const on = k === 's32' && fr > F.s32[0] + 6; q.o.visible = on; if (!on) return; const t = ((fr - F.s32[0]) / 40 + q.f) % 1; q.o.position.set(-1.8 + q.sx * t * 1.5, 4 + t * 6, 3 + t * 4); q.o.scale.setScalar(0.4 + t * 1.6); });
    // naga bayangan: turun dari gunung (s26), menutup matahari (s27), melayang di atas kota, membuka mulut (s41), kabur (s49)
    const nbAda = i >= 26 && i <= 49; nb.g.visible = nbAda && set === 'kota'; sinar.visible = false;
    if (nbAda) {
      let pos = [0, 24, 11], put = 28, kepZ = 0, kepX = 0, rahang = 0;
      if (i === 26) { const t = hl(t01(fr, F.s26[0], F.s26[1])); pos = [lerp(-30, 4, t), lerp(110, 78, t), lerp(55, 34, t)]; put = 60; }
      if (i === 27 || i === 28) { const t = hl(t01(fr, F.s27[0], F.s28[1])); pos = [lerp(4, 1, t), lerp(78, 40, t), lerp(34, 18, t)]; put = lerp(60, 28, t); }
      if (i === 29 || i === 30) pos = [0, 26, 12];
      if (i === 36) kepZ = -25 * (1 - hl(t01(fr, F.s36[0] + 10, F.s36[0] + 50)));
      if (i >= 36) kepX = -18 * hl(t01(fr, F.s36[0] + 10, F.s36[0] + 50));
      if (i >= 41 && i <= 47) { rahang = hl(t01(fr, F.s41[0] + 5, F.s41[0] + 30)); }
      if (i === 49) { const t = hl(t01(fr, F.s49[0], F.s49[1])); pos = [lerp(0, 30, t), lerp(24, 80, t), lerp(11, 40, t)]; put = lerp(28, 200, t); }
      nb.g.position.set(pos[0] + Math.sin(det * 0.8) * 0.3, pos[1], pos[2] + Math.sin(det * 1.6) * 0.4); nb.g.rotation.z = R(put);
      nb.kepala.rotation.z = R(kepZ); nb.leher[0].rotation.x = R(-7 + kepX); nb.rahang.rotation.x = R(-35 * rahang);
      const kepak = i === 31 ? Math.sin((fr - F.s31[0]) / 22 * Math.PI * 2) * 40 : Math.sin(det * 2.2) * 22;
      nb.sayap[0].rotation.y = R(-25 + kepak); nb.sayap[1].rotation.y = R(25 - kepak);
      nb.ekor.forEach((e, j) => e.rotation.z = Math.sin(det * 1.5 - j * 0.6) * R(8));
      nb.kaki.forEach(q => q.rotation.x = R(30));
      MATA_U.emissiveIntensity = 5 + Math.sin(det * 5) * 1;
      bolaGelap.visible = i >= 41 && i <= 47; bolaGelap.scale.setScalar(0.3 + 0.9 * hl(t01(fr, F.s41[0] + 15, F.s42[1])));
      // semburan bayangan (s42 akhir s47) diterangi, pecah oleh auman (s48)
      const tembak = (i === 42 && fr > VO(142.2)) || (i >= 43 && i <= 47);
      if (tembak) {
        nb.kepala.updateMatrixWorld(true); bolaGelap.getWorldPosition(_v); _v2.set(0, 1.6, 2.6);
        const pjg = _v.distanceTo(_v2) * (i === 42 ? hl(t01(fr, VO(142.2), F.s42[1])) : 1); const arah = _v2.clone().sub(_v).normalize();
        sinar.visible = true; sinar.scale.set(1, pjg, 1); sinar.position.copy(_v).addScaledVector(arah, pjg / 2); sinar.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), arah.clone().negate());
      }
    }
    // kaca retak (s28)
    retakKaca.material.opacity = k === 's28' ? hl(t01(fr, F.s28[0] + 10, F.s28[0] + 22)) : i > 28 ? 1 : 0;
    // batu Arga: hangat (s20), retak (s43), cangkang (s44+)
    batuA.visible = (i >= 11 && i <= 17) || (i >= 21 && i <= 24) || (i >= 38 && i <= 43);
    batuK.visible = k === 's18' && fr < F.s18[0] + 30;
    batuBantal.visible = set === 'kmr' && !(k === 's18' && fr < F.s18[0] + 30);
    const hangat = k === 's20' ? hl(t01(fr, VO(65.1), VO(66.5))) : 0;
    BATU_M.emissiveIntensity = k === 's20' ? 0.6 * hangat : i === 43 ? 1.4 * hl(t01(fr, F.s43[0], F.s43[1])) : i === 42 ? 0.4 * t01(fr, VO(142.9), F.s42[1]) : 0;
    batuBantalL.intensity = 0.8 * hangat; batuAL.intensity = i === 43 ? 2 * hl(t01(fr, F.s43[0], F.s43[1])) : 0;
    lampuKmr.intensity = 9 + Math.sin(det * 13) * 0.8 + Math.sin(det * 7.3) * 0.5;
    CANGKANG.forEach(q => { const on = i >= 44 && i <= 47 && set === 'kota'; q.o.visible = on; if (!on) return; const t = Math.min(1, (fr - F.s44[0]) / 20); q.o.position.set(Math.cos(q.a) * q.d * t, 0.6 + Math.sin(q.a) * q.d * t, Math.max(0.06, 2.6 - t * 2.6 + Math.sin(t * Math.PI) * 0.8)); });
    // naga batu tumbuh dari tangan Arga (s44) dan berdiri lebih tinggi dari menara (s45+)
    const ntAda = i >= 44 && i <= 53 && set === 'kota'; nt.g.visible = ntAda; gelombang.visible = false;
    if (ntAda) {
      let sk = 1.5, pos = [0, 8, 6.6], kepX = 0, rah = 0, kepZ = 0;
      if (i === 44) { const t = hl(t01(fr, F.s44[0] + 5, F.s44[1])); sk = lerp(0.02, 1.5, t); pos = [0, lerp(1.0, 8, t), lerp(2.6, 6.6, t)]; }
      if (i === 47) kepX = 35 * hl(t01(fr, F.s47[0], F.s47[0] + 40));
      if (i === 48) { rah = Math.min(1, t01(fr, F.s48[0], F.s48[0] + 10) * 1.5); kepX = -10; }
      if (i >= 50) { kepX = 25; kepZ = 10; }
      nt.g.scale.setScalar(sk); nt.g.position.set(pos[0], pos[1], pos[2] + Math.sin(det * 1.2) * 0.05); nt.g.rotation.z = R(150);
      nt.leher[0].rotation.x = R(-14 + kepX); nt.kepala.rotation.z = R(kepZ); nt.rahang.rotation.x = R(-30 * rah);
      nt.sayap[0].rotation.y = R(-35 + Math.sin(det) * 5); nt.sayap[1].rotation.y = R(35 - Math.sin(det) * 5);
      nt.ekor.forEach((e, j) => e.rotation.z = Math.sin(det * 1.1 - j * 0.6) * R(6));
      ntL.intensity = i === 44 ? 40 * (1 - t01(fr, F.s44[1] - 20, F.s44[1]) * 0.5) : 20;
      ABU.emissiveIntensity = i === 44 ? 3 : 1.6 + Math.sin(det * 3) * 0.2;
      if (i === 48) { const t = t01(fr, F.s48[0] + 4, F.s48[0] + 40); nt.kepala.updateMatrixWorld(true); nt.mataO[0].getWorldPosition(_v); gelombang.visible = true; gelombang.position.copy(_v); gelombang.position.y += 2 + t * 6; gelombang.rotation.x = Math.PI / 2; gelombang.scale.setScalar(1 + t * 10); gelombangM.opacity = 0.7 * (1 - t); }
    }
    // debu bayangan (s48)
    DEBU.forEach(q => { const on = k === 's48' && fr > F.s48[0] + 12; q.o.visible = on; if (!on) return; const t = (fr - F.s48[0] - 12) / 30; q.o.position.set(q.t * 1.5 + q.v[0] * t, 4 + q.t * 14 + q.v[1] * t, 4 + q.t * 7 + q.v[2] * t - 1.2 * t * t); q.o.rotation.set(t * q.s, t * q.s * 0.7, 0); q.o.scale.setScalar(Math.max(0.01, 1 - t * 0.35)); });
    // api berkedip, angin, bendera, daun
    for (const a of API) { const s = 1 + Math.sin(det * 17 + a.fase) * 0.12 + Math.sin(det * 29 + a.fase * 2) * 0.08; a.lapis.forEach((o, j) => { o.scale.set(1 + Math.sin(det * 23 + j + a.fase) * 0.08, 1, s * (1 + j * 0.03)); o.rotation.y = Math.sin(det * 11 + a.fase + j) * 0.12; }); }
    const angin = fase === 'gelap' ? 1.8 : 0.6;
    for (const b of BENDERA) { const p = b.m.geometry.attributes.position, asal = b.m.userData.asal; for (let j = 0; j < p.count; j++) { const x = asal[j * 3]; p.setY(j, asal[j * 3 + 1] + Math.sin(x * 3 - det * 6 * angin + b.fase) * 0.08 * x * angin); } p.needsUpdate = true; b.m.geometry.computeVertexNormals(); }
    for (const p of POHON) { p.daun.rotation.x = Math.sin(det * 1.4 + p.fase) * R(1.5) * angin; p.daun.rotation.y = Math.sin(det * 1.1 + p.fase * 2) * R(1.5) * angin; }
  }
  // semburan api singa (partikel bola menyala)
  const APIS = []; const apiM = new THREE.MeshStandardMaterial({ color: lin(1, 0.3, 0.05), emissive: lin(0.9, 0.22, 0.03), emissiveIntensity: 1.0, transparent: true, opacity: 0.7, depthWrite: false });
  for (let j = 0; j < 30; j++) { const o = bola([0.5, 0.5, 0.5], [0, 0, 0], apiM, kota); o.castShadow = false; APIS.push(o); }
  const apiL = lampu(kota, [0, 0, 0], [1, 0.55, 0.2], 0, 25);

  // ---------------------------------------------------------------- sampul: Arga mengangkat batu bercahaya, naga batu di belakangnya
  const SAMPUL = kamera([0.9, -3.4, 1.2], [0, 4, 5.5], 22); SAMPUL.far = 420; SAMPUL.updateProjectionMatrix();
  return {
    render: { ao: true, pendar: 0.25, vignet: 0.3 },
    kamera: kameraDi, setiapFrame,
    sampul: () => ({
      frame: F.s42[1] - 5, kamera: SAMPUL,
      siapkan: () => {
        setiapFrame(F.s42[1] - 5);
        for (const r of [raka, lala, dodi]) r.root.visible = false; sinar.visible = false; nb.g.visible = false;
        arga.root.rotation.z = R(10); nt.g.visible = true; nt.g.scale.setScalar(1.5); nt.g.position.set(0, 8, 6.6); nt.g.rotation.z = R(150); nt.leher[0].rotation.x = R(-4); nt.rahang.rotation.x = R(-20);
        ntL.intensity = 30; ABU.emissiveIntensity = 1.4; BATU_M.emissiveIntensity = 1.2; batuAL.intensity = 2.5;
      },
      judul: { baris1: 'HEWAN PENJAGAKU', baris2: 'CUMA SEBUTIR BATU' },
    }),
  };
}
