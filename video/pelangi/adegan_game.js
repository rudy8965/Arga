// Aku Harus Mengumpulkan 7 Warna Pelangi Sebelum Hari Minggu (file baru 29 Des 2026). Cerita anak-anak, tamat, VO narator Xb (2:57).
// Semua dunia, aset dan baju dibuat baru di file ini: Kota Argatoon permen dengan jembatan pelangi (x=0), kebun stroberi (100), pantai jeruk (200),
// ladang bunga penari (300), hutan katak (400), dasar danau (500), rumah burung hantu di awan (600), bukit senja dengan naga kecil (700).
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';

const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/pelangi/shot.json')).json();   // [kode, awal, akhir]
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

// ---------------------------------------------------------------- aset baru Pelangi (gaya ceria anak-anak)
const W7 = [[0.95, 0.2, 0.2], [1, 0.55, 0.1], [1, 0.88, 0.15], [0.25, 0.8, 0.3], [0.2, 0.55, 1], [0.35, 0.25, 0.85], [0.75, 0.3, 0.95]];
const nyala = (c, k = 2) => new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: k });
// rumah permen: kotak pastel, atap setengah tabung, jendela bulat
function rumahPermen(induk, x, y, w, d, h, warna, atap, rot, teks = null) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]);
  kotak([w, d, h], [0, 0, h / 2], polos(warna, 0.7), 0.25, g);
  const at = silinder([w + 0.4, d + 0.5, w + 0.4], [0, 0, h], polos(atap, 0.5), g, 0.2, [0, R(90), 0]); at.scale.set(1, 1, 1);
  kotak([w + 0.5, d + 0.6, 0.25], [0, 0, h + 0.05], polos([1, 1, 1], 0.6), 0.12, g);
  kotak([1.0, 0.14, 1.7], [0, -d / 2 - 0.04, 0.85], polos(atap.map(v => v * 0.8), 0.5), 0.3, g);
  bola([0.07, 0.07, 0.07], [0.3, -d / 2 - 0.13, 0.85], polos([1, 0.85, 0.3], 0.3, 0.8), g);
  for (const sx of [-1, 1]) {
    const j = silinder([0.75, 0.12, 0.75], [sx * w * 0.3, -d / 2 - 0.02, h * 0.68], menyala([0.75, 0.9, 1], 0.4), g, 0.05, [R(90), 0, 0]); j.castShadow = false;
    pasang(new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.06, 8, 24), polos([1, 1, 1], 0.5)), [sx * w * 0.3, -d / 2 - 0.08, h * 0.68], g, [R(90), 0, 0]);
  }
  if (teks) papan(teks, '#ff6fa5', '#ffffff', [Math.min(w * 0.8, 3), 0.05, 0.55], [0, -d / 2 - 0.12, h * 0.38 + 0.9], g, [0, 0, 0], 130, '#ffffff');
  return g;
}
function awanBlok(induk, pos, sk = 1, seed = 1, m = null) {
  const r = acak(seed), g = grup(pos, induk); const M2 = m || polos([1, 1, 1], 0.9);
  for (let i = 0; i < 7; i++) bola([r(1, 1.6) * sk, r(0.9, 1.3) * sk, r(0.7, 1.0) * sk], [r(-2, 2) * sk, r(-0.8, 0.8) * sk, r(-0.2, 0.5) * sk], M2, g).castShadow = false;
  return g;
}
function wajahTex(jenis, kulit = '#7a3fb0') {   // wajah gambar lucu (mata besar) untuk naga, burung hantu, bunga, katak
  return kanvasTex(256, 256, (c, w, h) => {
    c.fillStyle = kulit; c.fillRect(0, 0, w, h);
    const mata = (x, y, tutup) => {
      if (tutup) { c.strokeStyle = '#1a1020'; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.arc(x, y, 22, 0.2, Math.PI - 0.2); c.stroke(); return; }
      c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y, 30, 36, 0, 0, 6.3); c.fill();
      c.fillStyle = '#1a1020'; c.beginPath(); c.ellipse(x + 3, y + 4, 18, 22, 0, 0, 6.3); c.fill();
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x + 10, y - 6, 7, 0, 6.3); c.fill();
    };
    const tutup = jenis === 'tidur';
    mata(80, 105, tutup); mata(176, 105, tutup);
    c.strokeStyle = '#1a1020'; c.lineWidth = 8; c.lineCap = 'round';
    if (jenis === 'sedih') { c.beginPath(); c.arc(128, 200, 24, Math.PI + 0.4, -0.4); c.stroke(); c.fillStyle = '#8fd3ff'; for (const x of [60, 196]) { c.beginPath(); c.ellipse(x, 160, 9, 16, 0, 0, 6.3); c.fill(); } }
    else if (jenis === 'tidur') { c.beginPath(); c.arc(128, 175, 10, 0, 6.3); c.stroke(); }
    else { c.beginPath(); c.arc(128, 160, 30, 0.2, Math.PI - 0.2); c.stroke(); }
    c.fillStyle = 'rgba(255,120,150,0.5)'; for (const x of [52, 204]) { c.beginPath(); c.ellipse(x, 150, 20, 12, 0, 0, 6.3); c.fill(); }
  });
}
// naga kecil ungu yang lucu
function nagaKecil(induk) {
  const g = grup([0, 0, 0], induk), U = polos([0.6, 0.3, 0.85], 0.5), U2 = polos([0.85, 0.7, 1], 0.5);
  const badan = grup([0, 0, 0.8], g);
  kotak([0.8, 1.1, 0.8], [0, 0.1, 0], U, 0.3, badan); kotak([0.6, 0.9, 0.1], [0, 0.05, -0.36], U2, 0.04, badan);
  for (let i = 0; i < 4; i++) kerucut(0.1, 0.01, 0.25, [0, -0.25 + i * 0.25, 0.45], U2, badan);
  const kaki = [[-0.28, -0.25], [0.28, -0.25], [-0.28, 0.45], [0.28, 0.45]].map(([x, y]) => { const k = grup([x, y, -0.3], badan); kotak([0.22, 0.24, 0.5], [0, 0, -0.25], U, 0.08, k); return k; });
  const kepala = grup([0, -0.55, 0.45], badan);
  const muka = [wajahTex('sedih', '#9a4fd6'), wajahTex('senang', '#9a4fd6')];
  const mukaM = new THREE.MeshStandardMaterial({ map: muka[1], roughness: 0.5 });
  kotak([0.8, 0.7, 0.7], [0, -0.1, 0.1], [U, U, U, U, U, U], 0.25, kepala);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.6), mukaM); plane.rotation.x = Math.PI / 2; plane.position.set(0, -0.455, 0.12); kepala.add(plane);
  kotak([0.36, 0.25, 0.22], [0, -0.52, -0.1], U2, 0.1, kepala);
  for (const sx of [-1, 1]) kerucut(0.08, 0.01, 0.3, [sx * 0.22, 0, 0.55], polos([1, 0.85, 0.4], 0.5), kepala);
  const sayap = [-1, 1].map(sx => { const s = grup([sx * 0.4, 0.15, 0.25], badan); kotak([0.8, 0.5, 0.05], [sx * 0.4, 0.1, 0], U2, 0.04, s, [0, 0, 0]); return s; });
  const ekor = grup([0, 0.65, 0], badan); kotak([0.2, 0.7, 0.2], [0, 0.3, -0.05], U, 0.07, ekor, [R(-20), 0, 0]); kerucut(0.15, 0.01, 0.3, [0, 0.7, -0.15], U2, ekor).rotation.x = R(-90);
  const l = lampu(badan, [0, -0.8, 0.5], [0.8, 0.5, 1], 2, 4);
  return { g, badan, kaki, kepala, sayap, ekor, mukaM, muka, l };
}
// toples kaca dengan bola warna di dalamnya
function toples(induk) {
  const g = grup([0, 0, 0], induk);
  silinder([0.36, 0.36, 0.5], [0, 0, 0.25], new THREE.MeshStandardMaterial({ color: lin(0.85, 0.95, 1), transparent: true, opacity: 0.35, roughness: 0.05, metalness: 0.1 }), g, 0.08).castShadow = false;
  const tutup = silinder([0.38, 0.38, 0.08], [0, 0, 0.52], polos([0.95, 0.35, 0.45], 0.5), g, 0.03);
  const bola7 = W7.map((c, i) => { const o = bola([0.07, 0.07, 0.07], [Math.cos(i * 0.9) * 0.08, Math.sin(i * 0.9) * 0.08, 0.1 + i * 0.05], nyala(c, 2.5), g); o.castShadow = false; return o; });
  const l = lampu(g, [0, -0.3, 0.3], [1, 1, 1], 0, 2.5);
  return { g, tutup, bola7, l };
}
function bolaWarna(induk, c, uk = 0.25) { const o = bola([uk, uk, uk], [0, 0, 0], nyala(c, 1.6), induk); o.castShadow = false; const l = lampu(o, [0, 0, 0], c, 3, 5); return { o, l }; }

// ---------------------------------------------------------------- baju baru
function tulisan(at, zb) { papan('ARGATOON', '#ff6fa5', '#ffffff', [0.5, 0.01, 0.13], [0, -D / 2 - 0.016, zb + 0.13], at, [0, 0, 0], 170, null); }
const BAJU = {
  arga: () => {   // kaus kuning, overall biru langit, tas punggung oranye
    const ov = kain([0.3, 0.6, 0.95]);
    return { baju: kain([1, 0.85, 0.25]), manset: kain([0.95, 0.75, 0.2]), celana: ov, sepatu: polos([0.95, 0.3, 0.3], 0.5), sol: polos([1, 1, 1], 0.7),
      detail(at, zb) {
        kotak([W * 0.75, D + 0.04, H * 0.55], [0, 0, zb - H * 0.22], ov, 0.04, at);
        for (const sx of [-1, 1]) kotak([0.1, D + 0.05, H * 0.6], [sx * 0.25, 0, zb + 0.15], ov, 0.02, at);
        kotak([0.6, 0.3, 0.6], [0, D / 2 + 0.15, zb], polos([1, 0.55, 0.15], 0.6), 0.12, at);
        tulisan(at, zb - 0.3);
      } };
  },
  raka: () => ({ baju: kain([0.3, 0.75, 0.5]), manset: kain([0.25, 0.6, 0.4]), celana: kain([0.95, 0.9, 0.8]), sepatu: polos([0.2, 0.4, 0.9], 0.5),
    rambut: (kp, zk) => { const T = kain([1, 0.4, 0.35]); kotak([UKURAN.HW + 0.08, UKURAN.HD + 0.08, 0.24], [0, 0.02, zk + UKURAN.HH / 2 + 0.05], T, 0.1, kp); kotak([UKURAN.HW * 0.85, 0.34, 0.05], [0, -UKURAN.HD / 2 - 0.13, zk + UKURAN.HH / 2 - 0.03], T, 0.02, kp); }, detail: null }),
  lala: () => ({ baju: kain([1, 0.55, 0.75]), manset: kain([0.9, 0.45, 0.65]), rok: kain([0.6, 0.85, 1]), sepatu: polos([1, 1, 1], 0.5), detail: null }),
  dodi: () => ({ baju: kain([0.65, 0.45, 0.95]), manset: kain([0.55, 0.35, 0.85]), celana: kain([0.25, 0.3, 0.5]), sepatu: polos([1, 0.8, 0.2], 0.5), detail: null }),
  walikota: () => {
    const jas = kain([0.25, 0.25, 0.55]);
    return { baju: jas, lengan: jas, manset: kain([0.2, 0.2, 0.45]), celana: kain([0.2, 0.2, 0.3]), sepatu: polos([0.1, 0.08, 0.06], 0.4),
      detail(at, zb) { kotak([0.16, D + 0.06, H * 1.25], [0, 0, zb], kain([1, 0.3, 0.35]), 0.02, at, [0, R(-38), 0]); kotak([0.3, 0.05, 0.3], [0.2, -D / 2 - 0.04, zb + 0.2], polos([1, 0.85, 0.3], 0.3, 0.8), 0.06, at); },
      rambut: (kp, zk) => { const T = polos([0.12, 0.1, 0.12], 0.5); kotak([UKURAN.HW * 1.25, UKURAN.HD * 1.25, 0.06], [0, 0, zk + UKURAN.HH / 2 + 0.02], T, 0.02, kp); silinder([UKURAN.HW * 0.75, UKURAN.HD * 0.75, 0.55], [0, 0, zk + UKURAN.HH / 2 + 0.3], T, kp, 0.03); silinder([UKURAN.HW * 0.77, UKURAN.HD * 0.77, 0.1], [0, 0, zk + UKURAN.HH / 2 + 0.1], polos([1, 0.3, 0.35], 0.5), kp, 0.02); } };
  },
  warga: (warna, rok = false) => ({ baju: kain(warna), ...(rok ? { rok: kain(warna.map(v => Math.min(1, v * 1.2))) } : { celana: kain(warna.map(v => v * 0.5)) }), detail: null }),
};

// ================================================================ BANGUN DUNIA
export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.0;
  const hemi = new THREE.HemisphereLight(lin(0.85, 0.9, 1), lin(0.45, 0.38, 0.3), 1.0); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.95, 0.85), 2.6); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 4; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.02;
  const langitTex = (a, b, c) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, a); gr.addColorStop(0.45, b); gr.addColorStop(0.55, c); gr.addColorStop(1, c); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { pagi: langitTex('#5aa8f0', '#bfe6ff', '#e6f6ff'), senja: langitTex('#5a5cb8', '#ff9e7a', '#ffd29a'), fajar: langitTex('#6aa0e8', '#ffc8a8', '#ffe6c0'), air: langitTex('#0a3a6a', '#1e6aa8', '#2a80c0') };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.pagi, side: THREE.BackSide, depthWrite: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; M.latarG.add(kubah);
  const MATAHARI = new THREE.MeshBasicMaterial({ color: lin(1, 0.92, 0.6) });
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(8, 32, 16), MATAHARI); matahari.position.set(-60, 150, 70); M.latarG.add(matahari);
  const AWAN_LANGIT = grup([0, 0, 0]); M.latarG.add(AWAN_LANGIT);
  [[-60, 120, 45], [40, 140, 55], [90, 100, 40], [-100, 80, 35], [10, 170, 70]].forEach(([x, y, z], i) => awanBlok(AWAN_LANGIT, [x, y, z], 4, i + 3));
  const lantaiTex = (warna, titik, rep) => bahan(kanvasTex(256, 256, (g, w, h) => { g.fillStyle = warna; g.fillRect(0, 0, w, h); const r = acak(4); for (let i = 0; i < 700; i++) { g.fillStyle = titik; g.fillRect(r(0, w), r(0, h), 2, 4); } }, [rep, rep]), 0.95);
  const SET = {};
  const set = (nama, x) => { const g = grup([x, 0, 0]); SET[nama] = g; return g; };

  // ============ KOTA ARGATOON permen (x = 0) dengan jembatan pelangi
  const kota = set('kota', 0);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(160, 160, 0.1), lantaiTex('#7ccf6a', 'rgba(60,150,60,0.6)', 40)), [0, 0, -0.06], kota);
  kotak([26, 22, 0.04], [0, -2, 0], bahan(ubinTex([240, 215, 190], [26, 22], 21), 0.85), 0.01, kota);
  kotak([5, 14, 0.04], [0, -18, 0], bahan(ubinTex([235, 205, 175], [5, 14], 22), 0.85), 0.01, kota);
  const PAS = [[1, 0.75, 0.8], [0.75, 0.9, 1], [1, 0.95, 0.7], [0.8, 1, 0.8], [0.9, 0.8, 1]], ATP = [[1, 0.45, 0.55], [0.35, 0.6, 1], [1, 0.65, 0.2], [0.35, 0.8, 0.45], [0.7, 0.45, 0.95]];
  [[-10, -6, 4.5, 4, 4.4, 90, 'KUE ARGATOON'], [-10, 2, 4.5, 4, 5.0, 90, null], [10, -6, 4.5, 4, 4.6, -90, null], [10, 2, 4.5, 4, 5.2, -90, 'MAINAN ARGATOON'],
   [-6, -14, 4, 4, 4.2, 90, null], [6, -14, 4, 4, 4.4, -90, null], [-15, 10, 4.5, 4, 4.6, 120, null], [15, 10, 4.5, 4, 4.8, -120, null], [-5, -22, 4, 4, 4.2, 90, null], [5, -22, 4, 4, 4.6, -90, null]]
    .forEach(([x, y, w, d, h, r, t], i) => rumahPermen(kota, x, y, w, d, h, PAS[i % 5], ATP[i % 5], r, t));
  // gerbang kota
  for (const sx of [-1, 1]) kotak([0.6, 0.6, 4], [sx * 2.6, -11, 2], polos([1, 0.6, 0.7], 0.6), 0.15, kota);
  kotak([6, 0.6, 0.6], [0, -11, 4.2], polos([1, 0.6, 0.7], 0.6), 0.15, kota);
  papan('ARGATOON', '#ff6fa5', '#ffffff', [3.6, 0.05, 0.8], [0, -11.35, 4.2], kota, [0, 0, 0], 160, '#ffffff');
  // podium wali kota
  kotak([2.2, 1.6, 0.6], [-4, -1.2, 0.3], polos([0.95, 0.85, 0.6], 0.6), 0.1, kota);
  papan('BALAI KOTA ARGATOON', '#3a4aa8', '#ffd45a', [2.2, 0.05, 0.4], [-4, -2.05, 0.4], kota, [0, 0, 0], 110);
  // pohon, bunga
  for (const [x, y, s, n] of [[-7, 7, 1, 1], [7, 7, 1, 2], [-13, -12, 1.1, 3], [13, -12, 1, 4], [-3, -8, 0.7, 5], [3.5, -8, 0.7, 6]]) pohon(kota, x, y, s, n);
  const rbg = acak(31), BNG = W7.map(c => polos(c, 0.6));
  for (let i = 0; i < 200; i++) { const x = rbg(-14, 14), y = rbg(-14, 12); if (Math.abs(x) < 9 && y > -12 && y < 9) continue; bola([0.13, 0.13, 0.11], [x, y, 0.12], BNG[i % 7], kota).castShadow = false; }
  // jembatan pelangi: 7 pita dari alun-alun (y 6) melengkung ke pulau terbang (y 56)
  const PITA = [], NSEG = 48, cy = 31, rad = 25, tinggi = 12;
  const titik = th => [cy - rad * Math.cos(th), tinggi * Math.sin(th) ** 2];
  const pitaM = W7.map(c => new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 0.35, roughness: 0.4 }));
  for (let s = 0; s < NSEG; s++) {
    const a = s / NSEG * Math.PI, b = (s + 1) / NSEG * Math.PI, [y0, z0] = titik(a), [y1, z1] = titik(b);
    const pj = Math.hypot(y1 - y0, z1 - z0), sudut = Math.atan2(z1 - z0, y1 - y0);
    PITA.push(W7.map((c, k) => kotak([0.5, pj + 0.03, 0.16], [(k - 3) * 0.5, (y0 + y1) / 2, (z0 + z1) / 2 + 0.6], pitaM[k], 0.03, kota, [sudut, 0, 0])));
  }
  // bukit hijau dan pohon di kejauhan supaya kota tidak kosong
  const rbk = acak(77); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.28, d = rbk(45, 75); if (30 + Math.sin(a) * d < 5) continue; bola([rbk(10, 18), rbk(10, 18), rbk(4, 9)], [Math.cos(a) * d, 30 + Math.sin(a) * d, -1], polos([0.4 + rbk(0, 0.15), 0.72, 0.35], 0.9), kota).castShadow = false; }
  for (let i = 0; i < 30; i++) { const a = rbk(0, 6.28), d = rbk(20, 34); const x = Math.cos(a) * d, y = Math.sin(a) * d; if (Math.abs(x) < 6 || y < -8) continue; pohon(kota, x, y, rbk(0.9, 1.4), 100 + i); }
  // pulau terbang dengan sekolah
  const pulau = grup([0, 60, 0], kota);
  kerucut(8, 2, 6, [0, 0, -3.2], polos([0.55, 0.42, 0.3], 0.9), pulau).rotation.x = Math.PI;
  silinder([16, 16, 0.6], [0, 0, -0.1], polos([0.45, 0.8, 0.4], 0.9), pulau, 0.1);
  rumahPermen(pulau, 0, 3, 7, 4, 5, [1, 0.95, 0.75], [1, 0.45, 0.55], 0, 'SEKOLAH ARGATOON');
  // potongan jembatan yang putus (jatuh) dan 7 bola warna
  const BOLA = W7.map(c => bolaWarna(kota, c, 0.3));
  const KILAU = []; for (let i = 0; i < 60; i++) { const o = kotak([0.08, 0.08, 0.08], [0, 0, 0], nyala(W7[i % 7], 3), 0, kota); o.castShadow = false; KILAU.push(o); }

  // ============ KEBUN STROBERI RAKSASA (x = 100)
  const kebun = set('kebun', 100);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(120, 120, 0.1), lantaiTex('#6cc25a', 'rgba(40,130,40,0.6)', 30)), [0, 0, -0.06], kebun);
  const STRO = polos([0.92, 0.12, 0.18], 0.35), BIJI = polos([1, 0.9, 0.4], 0.4), DAUN = polos([0.25, 0.7, 0.25], 0.7);
  const stroberi = (x, y, s) => {
    const g = grup([x, y, 0], kebun); bola([0.6 * s, 0.6 * s, 0.75 * s], [0, 0, 0.72 * s], STRO, g);
    const r = acak(Math.round(x * 13 + y * 7));
    for (let i = 0; i < 30; i++) { const a = r(0, 6.28), e = r(-1.0, 0.9); const o = kotak([0.05 * s, 0.07 * s, 0.015 * s], [Math.cos(a) * Math.cos(e) * 0.6 * s, Math.sin(a) * Math.cos(e) * 0.6 * s, 0.72 * s + Math.sin(e) * 0.75 * s], BIJI, 0.01, g); o.castShadow = false; o.lookAt(g.localToWorld(new THREE.Vector3(0, 0, 0.72 * s))); }
    for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28; helai(g, [0, 0, 1.4 * s], [Math.cos(a), Math.sin(a), 0.3], 0.55 * s, 0.14 * s, DAUN, 0.4, 0.6); }
    silinder([0.06 * s, 0.06 * s, 0.4 * s], [0, 0, 1.55 * s], DAUN, g, 0.01);
    return g;
  };
  for (const [x, y, s] of [[-5, 4, 1.6], [4, 7, 2.2], [-2, 12, 2.6], [7, 14, 1.8], [-8, 11, 2.0], [2.6, 1.0, 1.0], [-3.2, -1.5, 1.2], [6, -2, 1.4], [-7, -4, 1.1], [9, 3, 1.3]]) stroberi(x, y, s);
  stroberi(0, 6, 4.2);   // stroberi paling besar
  for (let i = 0; i < 40; i++) { const r = acak(i + 90); helai(kebun, [r(-14, 14), r(-10, 20), 0], [r(-0.3, 0.3), r(-0.3, 0.3), 1], r(0.6, 1.2), 0.18, DAUN, 0.4, 0.6); }
  papan('KEBUN STROBERI ARGATOON', '#c0392b', '#ffffff', [3.6, 0.05, 0.6], [-4, -5, 1.6], kebun, [0, 0, 0], 120, '#ffffff');
  kotak([0.12, 0.12, 1.6], [-4, -4.95, 0.8], polos([0.5, 0.33, 0.18], 0.7), 0.02, kebun);
  const bolaMerah = bolaWarna(kebun, W7[0], 0.32); bolaMerah.o.position.set(0, 5.7, 5.4);

  // ============ PANTAI JERUK (x = 200), ombak dari jus
  const pantai = set('pantai', 200);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(120, 30, 0.1), lantaiTex('#f5dca0', 'rgba(220,180,110,0.7)', 30)), [0, -12, -0.06], pantai);
  const lautG = new THREE.PlaneGeometry(120, 90, 80, 60); const lautM = new THREE.MeshStandardMaterial({ color: lin(1, 0.45, 0.02), roughness: 0.25, metalness: 0.05, emissive: lin(0.4, 0.15, 0), emissiveIntensity: 0.3 });
  const laut = new THREE.Mesh(lautG, lautM); laut.position.set(0, 48, 0.05); laut.receiveShadow = true; pantai.add(laut); const lautAsal = lautG.attributes.position.array.slice();
  const JERUK = []; const JM = polos([1, 0.6, 0.1], 0.5); const rj = acak(17);
  for (let i = 0; i < 16; i++) { const o = bola([0.4, 0.4, 0.4], [0, 0, 0], JM, pantai); JERUK.push({ o, x: rj(-12, 12), y: rj(6, 30), f: rj(0, 6) }); }
  for (const [x, y] of [[-7, -3], [8, -4], [-11, -8]]) {
    const g = grup([x, y, 0], pantai); for (let k = 0; k < 6; k++) kotak([0.35, 0.35, 0.8], [k * 0.08, 0, 0.4 + k * 0.78], polos([0.55, 0.38, 0.2], 0.8), 0.08, g, [0, R(5 * k), 0]);
    for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28; helai(g, [0.45, 0, 4.8], [Math.cos(a), Math.sin(a), 0.1], 1.8, 0.35, polos([0.3, 0.7, 0.3], 0.7), 0.3, 0.6); }
  }
  papan('PANTAI JERUK ARGATOON', '#ff8c1a', '#ffffff', [3.6, 0.05, 0.6], [3.5, -6, 1.6], pantai, [0, 0, 0], 120, '#ffffff');
  kotak([0.12, 0.12, 1.6], [3.5, -5.95, 0.8], polos([0.5, 0.33, 0.18], 0.7), 0.02, pantai);
  const papanSelancar = kotak([0.7, 2.0, 0.1], [0, 0, 0], polos([0.2, 0.8, 0.9], 0.4), 0.05, pantai);
  const bolaJingga = bolaWarna(pantai, W7[1], 0.32);

  // ============ LADANG BUNGA MATAHARI PENARI (x = 300)
  const ladang = set('ladang', 300);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(120, 120, 0.1), lantaiTex('#8fcf5a', 'rgba(70,140,40,0.6)', 30)), [0, 0, -0.06], ladang);
  const BUNGA = []; const KEL = polos([1, 0.85, 0.15], 0.5), BAT = polos([0.3, 0.6, 0.25], 0.7);
  const mukaBunga = new THREE.MeshStandardMaterial({ map: wajahTex('senang', '#8a5a2a'), roughness: 0.7 });
  const rf = acak(23);
  for (let i = 0; i < 26; i++) {
    let x = rf(-9, 9), y = rf(-2, 16); if (Math.abs(x) < 1.8 && y < 5) x += 3.5;
    const t = rf(2.2, 3.2), g = grup([x, y, 0], ladang);
    silinder([0.12, 0.12, t], [0, 0, t / 2], BAT, g, 0.01);
    for (const sx of [-1, 1]) helai(g, [0, 0, t * 0.45], [sx, 0, 0.5], 0.6, 0.2, BAT, 0.3, 0.6);
    const kp = grup([0, 0, t], g, [R(-15), 0, 0]);
    silinder([0.75, 0.15, 0.75], [0, 0, 0], polos([0.45, 0.28, 0.12], 0.7), kp, 0.05, [R(90), 0, 0]);
    const m = new THREE.Mesh(new THREE.CircleGeometry(0.36, 24), mukaBunga); m.rotation.x = Math.PI / 2; m.position.set(0, -0.08, 0); kp.add(m);
    for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; helai(kp, [Math.cos(a) * 0.38, 0, Math.sin(a) * 0.38], [Math.cos(a), 0, Math.sin(a)], 0.45, 0.14, KEL, 0.3, 0.5); }
    BUNGA.push({ g, kp, f: rf(0, 6) });
  }
  const bolaKuning = bolaWarna(ladang, W7[2], 0.32); bolaKuning.o.position.set(0, 7, 4);
  papan('LADANG BUNGA ARGATOON', '#e6a800', '#ffffff', [3.4, 0.05, 0.6], [-4, -4, 1.6], ladang, [0, 0, 0], 120, '#ffffff');
  kotak([0.12, 0.12, 1.6], [-4, -3.95, 0.8], polos([0.5, 0.33, 0.18], 0.7), 0.02, ladang);

  // ============ HUTAN KATAK (x = 400)
  const hutan = set('hutan', 400);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(120, 120, 0.1), lantaiTex('#4fa84a', 'rgba(30,100,30,0.6)', 30)), [0, 0, -0.06], hutan);
  for (const [x, y, s, n] of [[-6, 6, 1.8, 11], [6, 8, 2.0, 12], [-9, 14, 2.2, 13], [9, 16, 1.9, 14], [0, 20, 2.4, 15], [-12, 0, 1.6, 16], [12, 1, 1.7, 17]]) pohon(hutan, x, y, s, n);
  kotak([10, 6, 0.06], [0, 9, 0.01], new THREE.MeshStandardMaterial({ color: lin(0.25, 0.55, 0.6), roughness: 0.15 }), 0.02, hutan);
  const DTT = polos([0.3, 0.75, 0.3], 0.6);
  for (let i = 0; i < 8; i++) { const r = acak(i + 40); silinder([0.7, 0.7, 0.06], [r(-4, 4), r(6.5, 11.5), 0.06], DTT, hutan, 0.02); }
  const KATAK = []; const KH = polos([0.3, 0.8, 0.25], 0.5), PUT = polos([1, 1, 1], 0.4), HIT = polos([0.05, 0.05, 0.05], 0.3);
  for (let i = 0; i < 6; i++) {
    const g = grup([0, 0, 0], hutan); kotak([0.7, 0.8, 0.45], [0, 0, 0.3], KH, 0.2, g);
    for (const sx of [-1, 1]) { bola([0.15, 0.15, 0.15], [sx * 0.2, -0.3, 0.6], PUT, g); bola([0.07, 0.07, 0.07], [sx * 0.2, -0.43, 0.62], HIT, g); kotak([0.25, 0.4, 0.12], [sx * 0.35, 0.2, 0.08], KH, 0.05, g); }
    kotak([0.4, 0.05, 0.04], [0, -0.41, 0.3], polos([0.8, 0.2, 0.3], 0.5), 0.02, g);
    KATAK.push({ g, x: -3 + i * 1.2, y: 3 + (i % 2) * 0.8, f: i * 7 });
  }
  const bolaHijau = bolaWarna(hutan, W7[3], 0.32); bolaHijau.o.position.set(0, 12.5, 2.5);
  papan('HUTAN KATAK ARGATOON', '#2e8b3a', '#ffffff', [3.4, 0.05, 0.6], [-5, -2, 1.6], hutan, [0, 0, 0], 120, '#ffffff');
  kotak([0.12, 0.12, 1.6], [-5, -1.95, 0.8], polos([0.5, 0.33, 0.18], 0.7), 0.02, hutan);

  // ============ DASAR DANAU (x = 500), di bawah air
  const danau = set('danau', 500);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(120, 120, 0.1), lantaiTex('#e6d4a0', 'rgba(200,170,110,0.6)', 30)), [0, 0, -0.06], danau);
  const RUMPUT = []; const RL = polos([0.2, 0.7, 0.45], 0.7);
  for (let i = 0; i < 40; i++) { const r = acak(i + 70); const x = r(-12, 12), y = r(-4, 20); if (Math.abs(x) < 2 && y < 8) continue; const g = grup([x, y, 0], danau); helai(g, [0, 0, 0], [0, 0, 1], r(1.5, 3.5), 0.15, RL, 0.3, 0.7); RUMPUT.push({ g, f: r(0, 6) }); }
  for (let i = 0; i < 12; i++) { const r = acak(i + 120); kotak([r(0.5, 1.4), r(0.5, 1.2), r(0.3, 0.8)], [r(-10, 10), r(0, 18), 0.2], polos([0.6, 0.6, 0.65], 0.9), 0.2, danau); }
  const paus = grup([0, 0, 0], danau); const PB = polos([0.35, 0.6, 0.95], 0.5), PP = polos([0.9, 0.95, 1], 0.5);
  kotak([1.6, 3.0, 1.4], [0, 0, 0], PB, 0.6, paus); kotak([1.3, 2.2, 0.5], [0, -0.2, -0.55], PP, 0.25, paus);
  const ekorPaus = grup([0, 1.5, 0.1], paus); kotak([0.5, 0.8, 0.4], [0, 0.3, 0], PB, 0.15, ekorPaus); kotak([1.6, 0.4, 0.12], [0, 0.75, 0], PB, 0.06, ekorPaus);
  for (const sx of [-1, 1]) kotak([0.7, 0.4, 0.1], [sx * 0.95, -0.3, -0.3], PB, 0.05, paus, [0, sx * R(-25), 0]);
  const mukaPaus = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.0), new THREE.MeshStandardMaterial({ map: wajahTex('senang', '#5a96f0'), roughness: 0.5 })); mukaPaus.rotation.x = Math.PI / 2; mukaPaus.position.set(0, -1.51, 0.1); paus.add(mukaPaus);
  const GELEMBUNG = []; const GM = new THREE.MeshStandardMaterial({ color: lin(0.85, 0.95, 1), transparent: true, opacity: 0.55, roughness: 0.05 });
  for (let i = 0; i < 50; i++) { const o = bola([0.08, 0.08, 0.08], [0, 0, 0], GM, danau); o.castShadow = false; const r = acak(i + 7); GELEMBUNG.push({ o, x: r(-6, 6), y: r(-2, 12), f: r(0, 1), s: r(0.6, 1.6) }); }
  const NOT = []; for (let i = 0; i < 6; i++) { const o = papan(i % 2 ? '♪' : '♫', '#00000000', '#ffffff', [0.4, 0.02, 0.4], [0, 0, 0], danau, [0, 0, 0], 200, null); o.material.transparent = true; o.material.alphaTest = 0.3; NOT.push(o); }
  const bolaBiru = bolaWarna(danau, W7[4], 0.32); bolaBiru.o.position.set(0, 11, 0.8);
  const danauL = lampu(danau, [0, 4, 8], [0.6, 0.85, 1], 10, 40);

  // ============ RUMAH BURUNG HANTU DI ATAS AWAN (x = 600)
  const awan = set('awan', 600);
  const AWM = polos([1, 1, 1], 0.95);
  for (let i = 0; i < 14; i++) { const r = acak(i + 300); bola([r(2.5, 4), r(2.5, 4), r(1.0, 1.6)], [r(-8, 8), r(-4, 14), -0.6], AWM, awan); }
  silinder([10, 10, 0.3], [0, 4, -0.15], AWM, awan, 0.1);
  const rh = grup([0, 9, 0], awan);
  silinder([2.4, 2.4, 3.2], [0, 0, 1.6], bahan(kayuTex([150, 105, 70], [2, 2], 9), 0.8), rh, 0.2);
  kerucut(2.0, 0.1, 2.0, [0, 0, 4.2], polos([0.35, 0.3, 0.75], 0.6), rh);
  kotak([0.8, 0.12, 1.4], [0, -1.18, 0.7], polos([0.4, 0.22, 0.12], 0.6), 0.2, rh);
  silinder([0.9, 0.1, 0.9], [0, -1.18, 2.4], polos([0.12, 0.1, 0.15], 0.8), rh, 0.05, [R(90), 0, 0]);
  papan('RUMAH BURUNG HANTU', '#4b3fa8', '#ffffff', [2.0, 0.05, 0.35], [0, -1.24, 1.65], rh, [0, 0, 0], 110, '#ffffff');
  kotak([1.2, 0.3, 0.08], [0, -1.3, 2.0], polos([0.45, 0.3, 0.15], 0.6), 0.03, rh);
  const burung = grup([0, -1.28, 2.05], rh); const BH = polos([0.55, 0.38, 0.22], 0.7);
  kotak([0.6, 0.5, 0.7], [0, 0, 0.35], BH, 0.25, burung); kotak([0.7, 0.55, 0.45], [0, 0, 0.85], BH, 0.2, burung);
  for (const sx of [-1, 1]) kerucut(0.1, 0.01, 0.22, [sx * 0.22, 0, 1.15], BH, burung);
  const mukaBurung = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.38), new THREE.MeshStandardMaterial({ map: wajahTex('tidur', '#c8a070'), roughness: 0.6 })); mukaBurung.rotation.x = Math.PI / 2; mukaBurung.position.set(0, -0.28, 0.85); burung.add(mukaBurung);
  const ZZZ = [0, 1, 2].map(i => papan('Z', '#00000000', '#ffffff', [0.3 + i * 0.1, 0.02, 0.3 + i * 0.1], [0, 0, 0], rh, [0, 0, 0], 220, null));
  ZZZ.forEach(z => { z.material.transparent = true; z.material.alphaTest = 0.3; });
  const bolaNila = bolaWarna(awan, W7[5], 0.3); bolaNila.o.position.set(1.6, 7.5, 1.4);

  // ============ BUKIT SENJA (x = 700)
  const bukit = set('bukit', 700);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(160, 160, 0.1), lantaiTex('#8cbf5a', 'rgba(60,110,40,0.6)', 40)), [0, 0, -0.06], bukit);
  bola([14, 14, 2.2], [0, 6, -2.12], polos([0.55, 0.78, 0.38], 0.9), bukit);
  for (let i = 0; i < 14; i++) { const a = i / 14 * 6.28, d = 40 + (i % 3) * 12; bola([14, 14, 5 + (i % 4) * 2], [Math.cos(a) * d, 10 + Math.sin(a) * d, -1], polos([0.45 + (i % 3) * 0.06, 0.7, 0.35], 0.9), bukit).castShadow = false; }
  kotak([1.5, 0.9, 1.0], [2.7, 6.0, 0.5], polos([0.6, 0.58, 0.55], 0.9), 0.3, bukit);
  for (const [x, y, s, n] of [[-8, 12, 1.4, 21], [9, 14, 1.5, 22], [-12, 4, 1.2, 23]]) pohon(bukit, x, y, s, n);
  // kota jauh di lembah (siluet kecil) dan pelangi yang putus
  for (let i = 0; i < 8; i++) kotak([2, 2, 2 + (i % 3)], [-12 + i * 3.5, 60, 1], polos(PAS[i % 5], 0.7), 0.3, bukit);
  const bolaUngu = bolaWarna(bukit, W7[6], 0.13);

  // ---------------------------------------------------------------- tokoh dan hewan
  const P = (nama, id, posisi, putar, pakaian) => buatTokoh(nama, { id, posisi, putar, pakaian });
  const arga = P('arga', 'arga', [1.6, 1.0], 180, BAJU.arga());
  const raka = P('dodi', 'raka', [-1.0, 3.6], 180, BAJU.raka()), lala = P('lala', 'lala', [0.6, 3.8], 180, BAJU.lala()), dodi = P('dodi', 'dodi', [2.2, 3.4], 180, BAJU.dodi());
  const wali = P('pakrt', 'wali', [-4, -1.2], 0, BAJU.walikota());
  const WW = [[1, 0.6, 0.3], [0.4, 0.7, 1], [0.9, 0.5, 0.8], [0.5, 0.85, 0.5]];
  const warga = [['buwati', 'w1', [-2.6, 1.2], 160, true], ['busri', 'w2', [3.4, 1.4], 200, true], ['nenek', 'w3', [-1.4, -0.6], 170, true], ['lala', 'w4', [0.4, -0.8], 185, false]]
    .map(([n, id, pos, put, rok], i) => P(n, id, pos, put, BAJU.warga(WW[i], rok)));
  const ANAK = [raka, lala, dodi];
  const tg = (r, k) => grup([0, -0.05, -0.6], r.siku[k]);
  const tKiri = tg(arga, 0);
  const tp = toples(tKiri); tp.g.position.set(0, -0.32, -0.15); tp.g.rotation.x = R(90); tp.g.scale.setScalar(1.4);
  const lengket = []; for (let i = 0; i < 6; i++) { const r = acak(i + 5); const o = kotak([0.14, 0.03, 0.12], [r(-0.35, 0.35), -D / 2 - 0.03, r(-0.3, 0.3)], polos([1, 0.55, 0.1], 0.3), 0.03, arga.atas); lengket.push(o); }
  const naga = nagaKecil(bukit); naga.g.position.set(2.1, 7.3, 0.4);
  const tas = ANAK.map(r => kotak([0.55, 0.25, 0.55], [0, D / 2 + 0.13, 1.6], polos([0.9, 0.4, 0.3], 0.6), 0.1, r.root));

  // ---------------------------------------------------------------- gerak per shot
  const f = F;
  const muncul = (r, sh, pos, put) => r.gerak.pindah(f[sh][0], f[sh][0], pos).putar_ke(f[sh][0], f[sh][0], put);
  // s02 anak-anak berjalan naik jembatan; s06 berdiri sedih di ujung jembatan
  ANAK.forEach((r, i) => {
    r.gerak.jalan(f.s02[0], f.s02[1], [-0.75 + i * 0.75, 13.5 - i * 0.6], [-0.75 + i * 0.75, 17.5 - i * 0.6]);
    muncul(r, 's06', [-1.4 + i * 1.4, 4.4], 180); r.gerak.toleh(f.s06[0], f.s06[0] + 1, { x: 10 }).toleh(f.s06[0] + 20, f.s06[0] + 40, { x: -20, z: (i - 1) * 15 });
    muncul(r, 's09', [-1.4 + i * 1.4, 2.6], 200 - i * 20); r.gerak.toleh(f.s09[0], f.s09[0] + 10, { x: 0, z: (i - 1) * -25 });
    r.gerak.gestur(i % 2, [f.s09[0] + 15], 18);
    muncul(r, 's48', [-2.2 + i * 2.2, 2.4], 180); r.gerak.lengan_ke(0, f.s48[0] + 2, f.s48[0] + 12, { bahu_x: -165, bahu_y: 8, siku: -10 }).lengan_ke(1, f.s48[0] + 6, f.s48[0] + 16, { bahu_x: -165, bahu_y: -8, siku: -10 }).toleh(f.s48[0], f.s48[0] + 1, { x: 25 });
    for (let a = 0; a < 6; a++) r.gerak.angguk(f.s48[0] + 10 + a * 13 + i * 3, 9, 12);
    muncul(r, 's50', [-2.2 + i * 1.6, 3.0], 0); r.gerak.lengan_ke(0, f.s50[0], f.s50[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(1, f.s50[0], f.s50[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s50[0], f.s50[0] + 1, { x: 0, z: 0 });
  });
  warga.forEach((w, i) => { w.gerak.toleh(f.s09[0] + i * 4, f.s09[0] + 12 + i * 4, { z: (i % 2 ? 30 : -30) }).gestur(i % 2, [f.s09[0] + 20], 16); w.gerak.lengan_ke(0, f.s48[0] + 4, f.s48[0] + 14, { bahu_x: -165, bahu_y: 8, siku: -10 }).toleh(f.s48[0], f.s48[0] + 1, { x: 25, z: 0 }); for (let a = 0; a < 5; a++) w.gerak.angguk(f.s48[0] + 12 + a * 15, 9, 10); });
  wali.gerak.gestur(1, [f.s07[0] + 15, f.s07[0] + 45, f.s08[0] + 10], 18).angguk(f.s08[0] + 20, 10, 8).toleh(f.s07[0], f.s07[0] + 1, { x: 5 });
  // Arga di alun-alun: mengangkat tangan (s10), bicara (s11), berangkat (s12)
  arga.gerak.toleh(f.s09[0], f.s09[0] + 10, { z: -20 }).lengan_ke(1, f.s10[0] + 5, f.s10[0] + 15, { bahu_x: -170, bahu_y: 6, siku: -5 }).toleh(f.s10[0], f.s10[0] + 1, { x: 5, z: 0 });
  arga.gerak.lengan_ke(1, f.s11[0] + 6, f.s11[0] + 16, { bahu_x: -60, bahu_y: -30, siku: -90 }).angguk(f.s11[0] + 12, 10, 10);
  arga.gerak.lengan_ke(1, f.s12[0], f.s12[0] + 6, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.s12[0], f.s12[0] + 6, { bahu_x: -55, bahu_y: 10, siku: -60 }).jalan(f.s12[0], f.s12[1], [0.2, -5.5], [0.1, -10.2]);
  // kebun: berjalan, memanjat, di puncak
  muncul(arga, 's13', [0.6, -2.8], 0); arga.gerak.jalan(f.s13[0], f.s13[1], [0.6, -2.8], [0.4, 0.2]).toleh(f.s13[0] + 20, f.s13[0] + 40, { x: 30, z: 0 });
  muncul(arga, 's14', [0, 3.4], 180); arga.gerak.lengan_ke(1, f.s14[0], f.s14[0] + 8, { bahu_x: -160, bahu_y: -10, siku: -20 }).toleh(f.s14[0], f.s14[0] + 1, { x: 30 });
  for (let k = 0; k < 6; k++) arga.gerak.gestur(1, [f.s14[0] + 10 + k * 14], 25);
  muncul(arga, 's15', [0, 6], 0); arga.gerak.lengan_ke(1, f.s15[0], f.s15[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.s15[0] + 2, f.s15[0] + 14, { bahu_x: -150, bahu_y: 10, siku: -15 }).toleh(f.s15[0], f.s15[0] + 1, { x: 25, z: 0 });
  // pantai: berselancar, lengket
  muncul(arga, 's16', [1.6, -4.5], 180); arga.gerak.lengan_ke(0, f.s16[0], f.s16[0] + 1, { bahu_x: -55, bahu_y: 10, siku: -60 }).toleh(f.s16[0], f.s16[0] + 1, { x: 10, z: 0 });
  muncul(arga, 's17', [0, 12], 90); arga.gerak.lengan_ke(1, f.s17[0], f.s17[0] + 8, { bahu_x: -10, bahu_y: -80, siku: -10 }).lengan_ke(0, f.s17[0], f.s17[0] + 8, { bahu_x: -60, bahu_y: 60, siku: -40 });
  muncul(arga, 's18', [0.5, -3.0], 0); arga.gerak.lengan_ke(1, f.s18[0], f.s18[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.s18[0], f.s18[0] + 1, { bahu_x: -55, bahu_y: 10, siku: -60 }).toleh(f.s18[0], f.s18[0] + 1, { x: -25, z: 15 });
  // ladang: menari
  muncul(arga, 's19', [0.3, -1.5], 0); arga.gerak.toleh(f.s19[0], f.s19[0] + 1, { x: 25, z: 0 });
  muncul(arga, 's20', [0.3, 1.5], 180); arga.gerak.toleh(f.s20[0], f.s20[0] + 1, { x: 20, z: 0 });
  muncul(arga, 's21', [0.3, 1.5], 0);
  for (let k = 0; k < 6; k++) { const a = f.s21[0] + k * 16; arga.gerak.lengan_ke(1, a, a + 7, { bahu_x: -170, bahu_y: k % 2 ? 20 : -20, siku: -10 }).lengan_ke(0, a + 8, a + 15, { bahu_x: k % 2 ? -120 : -40, bahu_y: 30, siku: -60 }).angguk(a + 2, 8, 12).putar_ke(a, a + 15, k % 2 ? 25 : -25); }
  // hutan: lomba lompat
  muncul(arga, 's22', [0.2, -2.5], 0); arga.gerak.toleh(f.s22[0], f.s22[0] + 1, { x: 15, z: 0 });
  muncul(arga, 's23', [-4.5, 4.5], -90); muncul(arga, 's24', [-2.0, 10.5], -90);
  // danau: menunggang paus dan bernyanyi
  muncul(arga, 's25', [0.3, -2.0], 0); arga.gerak.toleh(f.s25[0], f.s25[0] + 1, { x: 10, z: 0 });
  arga.gerak.duduk_di(f.s26[0], f.s26[0] + 1, 0.5).toleh(f.s26[0], f.s26[0] + 1, { x: 10 });
  arga.gerak.lengan_ke(1, f.s27[0] + 4, f.s27[0] + 14, { bahu_x: -120, bahu_y: -40, siku: -40 }).angguk(f.s27[0] + 20, 12, 10).angguk(f.s27[0] + 45, 12, 10);
  arga.gerak.berdiri(f.s28[0], f.s28[0] + 1).lengan_ke(1, f.s28[0], f.s28[0] + 1, { bahu_x: -6, siku: -10 });
  // awan: berjalan pelan, mengambil nila
  muncul(arga, 's28', [0, 0.5], 180); arga.gerak.toleh(f.s28[0], f.s28[0] + 1, { x: 15, z: 0 });
  muncul(arga, 's29', [-1.0, 5.2], 180);
  arga.gerak.jalan(f.s30[0], f.s30[1] - 10, [-1.0, 5.2], [1.0, 7.2], { langkah: 26, ayun: 12 }).lengan_ke(1, f.s30[0], f.s30[0] + 10, { bahu_x: -40, bahu_y: -40, siku: -60 }).toleh(f.s30[0], f.s30[0] + 10, { x: 5, z: 30 });
  // toples: s31 (di awan)
  muncul(arga, 's31', [1.0, 7.0], 0); arga.gerak.lengan_ke(0, f.s31[0], f.s31[0] + 8, { bahu_x: -80, bahu_y: 0, siku: -40 }).lengan_ke(1, f.s31[0], f.s31[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s31[0], f.s31[0] + 8, { x: -25 });
  // bukit senja
  muncul(arga, 's32', [-1.2, 3.0], 30); arga.gerak.toleh(f.s32[0], f.s32[0] + 20, { z: 40 }).toleh(f.s32[0] + 30, f.s32[0] + 60, { z: -40 }).lengan_ke(0, f.s32[0], f.s32[0] + 1, { bahu_x: -55, bahu_y: 10, siku: -60 });
  muncul(arga, 's33', [-1.0, 4.2], 0); arga.gerak.duduk_di(f.s33[0], f.s33[0] + 10, 0.55).toleh(f.s33[0], f.s33[0] + 15, { x: -25, z: 0 }).lengan_ke(0, f.s33[0], f.s33[0] + 1, { bahu_x: -30, siku: -40 });
  arga.gerak.toleh(f.s34[0], f.s34[0] + 15, { x: 0, z: -60 });
  arga.gerak.berdiri(f.s38[0], f.s38[0] + 1); muncul(arga, 's38', [0.9, 7.4], 0); arga.gerak.duduk_di(f.s38[0] + 2, f.s38[0] + 14, 0.5).toleh(f.s38[0], f.s38[0] + 10, { z: 0, x: -10 });
  arga.gerak.lengan_ke(1, f.s39[0] + 5, f.s39[0] + 15, { bahu_x: -50, bahu_y: 0, siku: -40 }).gestur(1, [f.s39[0] + 40, f.s39[0] + 70], 14);
  arga.gerak.lengan_ke(1, f.s40[0], f.s40[0] + 10, { bahu_x: -75, bahu_y: 10, siku: -10 }).angguk(f.s40[0] + 20, 10, 8);
  arga.gerak.lengan_ke(1, f.s41[0] + 30, f.s41[0] + 40, { bahu_x: -6, siku: -10 });
  // terbang bersama naga (s42), membuka toples (s44), bersorak (s48)
  arga.gerak.duduk_di(f.s42[0], f.s42[0] + 1, 0.2).lengan_ke(1, f.s42[0], f.s42[0] + 1, { bahu_x: -150, bahu_y: -20, siku: -10 }).lengan_ke(0, f.s42[0], f.s42[0] + 1, { bahu_x: -55, bahu_y: 10, siku: -60 }).toleh(f.s42[0], f.s42[0] + 1, { x: 5, z: 0 });
  arga.gerak.berdiri(f.s43[0], f.s43[0] + 1); muncul(arga, 's43', [0.2, 2.8], 180); arga.gerak.lengan_ke(1, f.s43[0], f.s43[0] + 1, { bahu_x: -6, siku: -10 });
  arga.gerak.lengan_ke(0, f.s44[0], f.s44[0] + 8, { bahu_x: -55, bahu_y: 0, siku: -45 }).lengan_ke(1, f.s44[0] + 5, f.s44[0] + 15, { bahu_x: -60, bahu_y: -30, siku: -60 }).toleh(f.s44[0], f.s44[0] + 6, { x: -20 });
  arga.gerak.lengan_ke(0, f.s45[0], f.s45[0] + 8, { bahu_x: -170, bahu_y: 0, siku: -10 }).lengan_ke(1, f.s45[0], f.s45[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s45[0], f.s45[0] + 10, { x: 35 });
  arga.gerak.lengan_ke(0, f.s47[0], f.s47[0] + 10, { bahu_x: -55, bahu_y: 10, siku: -60 }).toleh(f.s47[0], f.s47[0] + 10, { x: 25 });
  muncul(arga, 's48', [0, 2.0], 180); arga.gerak.lengan_ke(1, f.s48[0], f.s48[0] + 10, { bahu_x: -165, bahu_y: -8, siku: -10 }); for (let a = 0; a < 5; a++) arga.gerak.angguk(f.s48[0] + 8 + a * 14, 9, 12);
  muncul(arga, 's49', [0, 14.5], 180); arga.gerak.lengan_ke(1, f.s49[0] + 5, f.s49[0] + 12, { bahu_x: -165, bahu_y: -15, siku: -10 }).gestur(1, [f.s49[0] + 25, f.s49[0] + 45, f.s49[0] + 65], 20).toleh(f.s49[0], f.s49[0] + 10, { x: 20, z: 0 });
  muncul(arga, 's50', [0, 3.6], 0); arga.gerak.lengan_ke(1, f.s50[0], f.s50[0] + 10, { bahu_x: -6, siku: -10 }).toleh(f.s50[0], f.s50[0] + 1, { x: 0, z: 0 });

  // ---------------------------------------------------------------- kamera per shot
  const K = {
    s01: [[0, -26, 10], [0, 20, 6], 24, [0, -22, 8], [0, 24, 7]],
    s02: [[16, 8, 8], [0, 15.5, 7.2], 26, [15.5, 9, 8.2], [0, 16.5, 7.6]],
    s03: [[6, 22, 3], [0, 31, 11], 28, [6, 23, 4], [0, 31, 12]],
    s04: [[-10, 14, 8], [0, 31, 11], 24, [-10, 15, 8.5], [0, 31, 11]],
    s05: [[0, -6, 1.5], [0, 31, 14], 24, [0, -6, 1.6], [0, 31, 20]],
    s06: [[2.6, 0.0, 2.3], [0, 8, 3.6], 24, [2.4, 0.4, 2.3], [0, 8, 3.8]],
    s07: [[-3.4, -5.0, 2.4], [-4, -1.2, 2.7], 34, [-3.5, -4.7, 2.4], [-4, -1.2, 2.7]],
    s08: [[2.5, -2, 1.6], [0, 12, 4], 30, [2.5, -2, 1.6], [0, 16, 6]],
    s09: [[3.2, 6.4, 2.2], [0, 1.5, 1.6], 26, [2.8, 6.0, 2.2], [0, 1.5, 1.6]],
    s10: [[1.3, 3.9, 1.6], [1.6, 1.0, 2.3], 30, [1.35, 3.7, 1.65], [1.6, 1.0, 2.4]],
    s11: [[1.5, 3.2, 2.2], [1.6, 1.0, 2.2], 34, [1.5, 3.1, 2.2], [1.6, 1.0, 2.2]],
    s12: [[0.2, -17, 1.6], [0.1, -8, 2.2], 30, [0.2, -16, 1.6], [0.1, -8, 2.4]],
    s13: [[2.5, -8, 2.2], [0, 6, 4], 24, [2.0, -7, 2.4], [0, 6, 4.5]],
    s14: [[3.6, 0.5, 2.6], [0.1, 3.6, 2.8], 28, [3.4, 0.4, 3.0], [0.1, 3.6, 3.4]],
    s15: [[4.5, 1.5, 8.5], [0, 6, 7.0], 28, [4.3, 1.8, 8.8], [0, 6, 7.2]],
    s16: [[2, -9, 2.5], [0, 10, 1.6], 24, [1.5, -8.5, 2.7], [0, 10, 1.6]],
    s17: [[5, 9, 1.4], [0, 12, 1.8], 26, [5.3, 10, 1.5], [0, 12.5, 1.8]],
    s18: [[0.7, -4.6, 2.0], [0.5, -3.0, 1.9], 40, [0.7, -4.5, 2.0], [0.5, -3.0, 1.9]],
    s19: [[0.5, -6.5, 1.6], [0, 6, 3], 26, [0.4, -5.5, 1.7], [0, 6, 3.2]],
    s20: [[2.0, -1.6, 2.2], [0.3, 4, 2.6], 26, [1.8, -1.3, 2.2], [0.3, 4, 2.6]],
    s21: [[0.4, -3.5, 2.0], [0.3, 1.5, 1.9], 28, [0.4, -3.2, 2.0], [0.3, 1.5, 1.9]],
    s22: [[1.0, -7, 1.6], [0, 8, 2.4], 26, [0.8, -6.4, 1.7], [0, 8, 2.6]],
    s23: [[2.5, 0.5, 1.4], [-2.5, 6, 1.4], 26, [2.5, 1.0, 1.4], [-2.5, 7, 1.4]],
    s24: [[2.5, 4.0, 2.2], [-3.2, 9.5, 2.2], 22, [2.4, 4.5, 2.3], [-3.2, 10.5, 2.3]],
    s25: [[0.6, -6, 2.2], [0, 8, 2.0], 26, [0.5, -5.5, 2.2], [0, 8, 2.0]],
    s26: [[3.5, 1.5, 2.6], [0, 5, 2.2], 28, [3.3, 2.0, 2.6], [0, 5.5, 2.2]],
    s27: [[2.8, 3.0, 2.8], [0, 5.5, 2.6], 30, [2.6, 3.4, 2.8], [0, 6, 2.6]],
    s28: [[1.5, -6, 2.2], [0, 7, 2.4], 26, [1.3, -5.5, 2.4], [0, 7, 2.6]],
    s29: [[1.6, 6.0, 2.6], [0, 7.72, 2.7], 34, [1.5, 6.1, 2.6], [0, 7.72, 2.7]],
    s30: [[3.6, 4.0, 1.6], [0, 6.5, 1.8], 28, [3.4, 4.4, 1.6], [0.5, 7, 1.8]],
    s31: [[1.9, 4.7, 1.9], [1.0, 7.0, 1.9], 30, [1.8, 4.9, 1.9], [1.0, 7.0, 1.9]],
    s32: [[2.5, -3.0, 1.8], [-1.2, 3.0, 2.0], 28, [2.3, -2.6, 1.8], [-1.2, 3.0, 2.0]],
    s33: [[-1.0, 0.8, 2.5], [-1.0, 4.2, 1.5], 30, [-1.0, 1.1, 2.4], [-1.0, 4.2, 1.5]],
    s34: [[2.3, 3.0, 1.5], [2.3, 7.3, 1.1], 30, [2.3, 3.3, 1.5], [2.3, 7.3, 1.1]],
    s35: [[1.6, 4.2, 1.6], [2.1, 6.9, 1.4], 32, [1.62, 4.35, 1.6], [2.1, 6.9, 1.4]],
    s36: [[0.9, 5.6, 1.7], [2.0, 7.2, 1.5], 38, [0.92, 5.65, 1.7], [2.0, 7.2, 1.5]],
    s37: [[1.9, 4.9, 1.85], [2.1, 6.7, 1.75], 40, [1.9, 4.95, 1.85], [2.1, 6.7, 1.75]],
    s38: [[-1.6, 4.0, 2.3], [1.4, 7.3, 1.2], 26, [-1.5, 4.2, 2.3], [1.4, 7.3, 1.2]],
    s39: [[-0.7, 4.7, 2.0], [1.3, 7.3, 1.4], 30, [-0.65, 4.8, 2.0], [1.3, 7.3, 1.4]],
    s40: [[-0.3, 4.6, 2.0], [1.5, 7.4, 1.4], 28, [-0.25, 4.7, 2.0], [1.5, 7.4, 1.4]],
    s41: [[1.6, 5.0, 1.8], [2.1, 6.7, 1.75], 36, [1.62, 5.05, 1.8], [2.1, 6.7, 1.75]],
    s42: { benda: naga.badan, rel: [4.5, -3.5, 1.2], sasaran: [0, 0, 0.6], lensa: 28 },
    s43: [[0, -20, 3], [0, 10, 6], 24, [0, -18, 4], [0, 10, 7]],
    s44: [[1.4, 6.2, 2.2], [0.2, 2.8, 1.9], 26, [1.35, 6.0, 2.2], [0.2, 2.8, 1.9]],
    s45: [[2.5, 0.4, 1.6], [0, 12, 7], 22, [2.4, 0.2, 1.5], [0, 14, 9]],
    s46: [[4, 18, 8], [0, 31, 12.5], 26, [3.6, 19, 8.5], [0, 31, 12.8]],
    s47: [[-14, 10, 9], [0, 31, 10], 24, [-13.5, 11, 9.5], [0, 31, 11]],
    s48: [[0.5, -7, 2.5], [0, 4, 4.5], 26, [0.5, -6.5, 2.6], [0, 4, 5]],
    s49: [[9, 11, 9.5], [0, 19, 9], 18, [8.8, 11.5, 9.6], [0, 19.5, 9.2]],
    s50: [[0.3, -3.0, 2.0], [0, 6, 4.5], 26, [0.5, -16, 7], [0, 20, 8]],
  };
  const KAM = {}; for (const k in K) { const v = K[k]; KAM[k] = Array.isArray(v) ? kamera(v[0], v[1], v[2]) : kamera([0, 0, 0], [0, 1, 0], v.lensa); KAM[k].far = 420; KAM[k].updateProjectionMatrix(); }
  const _h = new THREE.Vector3(), _v = new THREE.Vector3();
  const SET_SHOT = k => { const i = +k.slice(1); return i <= 12 ? 'kota' : i <= 15 ? 'kebun' : i <= 18 ? 'pantai' : i <= 21 ? 'ladang' : i <= 24 ? 'hutan' : i <= 27 ? 'danau' : i <= 31 ? 'awan' : i <= 41 ? 'bukit' : 'kota'; };
  const PUSAT = { kota: 0, kebun: 100, pantai: 200, ladang: 300, hutan: 400, danau: 500, awan: 600, bukit: 700 };
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k], ox = PUSAT[SET_SHOT(k)];
    const goy = Math.sin(fr / 30 * 1.3) * 0.012;
    if (!Array.isArray(v)) {
      let p = v.benda; while (p.parent) p = p.parent; p.updateMatrixWorld(true); v.benda.getWorldPosition(_h);
      const sas = v.sasaran ? [_h.x + v.sasaran[0], _h.y + v.sasaran[1], _h.z + v.sasaran[2]] : [_h.x, _h.y, _h.z];
      geserKamera(c, [_h.x + v.rel[0], _h.y + v.rel[1] + t * 0.05, _h.z + v.rel[2] + goy], sas); return c;
    }
    geserKamera(c, v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 0 ? ox : i === 2 ? goy : 0)), v[1].map((x, i) => x + (v[4][i] - x) * t + (i === 0 ? ox : 0)));
    return c;
  }

  // ---------------------------------------------------------------- per frame
  const TOKOH = [arga, raka, lala, dodi, wali, ...warga];
  const posArga = new THREE.Vector3();
  function setiapFrame(fr) {
    const k = shotDi(fr), i = +k.slice(1), det = fr / 30, st = SET_SHOT(k), ox = PUSAT[st];
    for (const s in SET) SET[s].visible = s === st;
    kubah.position.x = ox; AWAN_LANGIT.position.x = ox;
    // semua tokoh ikut set aktif (posisi lokal + geser x set)
    for (const r of TOKOH) { r.root.visible = st === 'kota'; r.root.position.x += ox; }
    arga.root.visible = true;
    for (const r of [raka, lala, dodi]) r.root.visible = st === 'kota' && [2, 6, 9, 48, 50].includes(i);
    for (const w of warga) w.root.visible = st === 'kota' && (i === 9 || i === 10 || i === 48);
    wali.root.visible = st === 'kota' && (i === 7 || i === 8 || i === 9);
    if (i === 2 || [3, 4, 5, 6, 8].includes(i) || i === 46 || i === 47) arga.root.visible = false;
    if (i === 43) arga.root.visible = true;
    wali.root.position.z += st === 'kota' ? 0.6 : 0;
    // langit dan cahaya
    const fase = st === 'danau' ? 'air' : (i >= 32 && i <= 41) ? 'senja' : (i >= 42 && i <= 45) ? 'fajar' : 'pagi';
    kubahM.map = LANGIT[fase]; matahari.visible = fase !== 'air'; AWAN_LANGIT.visible = fase !== 'air';
    matahari.position.set(...(fase === 'senja' ? [-90, 150, 12] : fase === 'fajar' ? [20, 160, 14] : [-60, 150, 70])); matahari.position.x += ox;
    MATAHARI.color = lin(...(fase === 'senja' ? [1, 0.55, 0.3] : fase === 'fajar' ? [1, 0.75, 0.45] : [1, 0.92, 0.6]));
    const L = { pagi: [[-20, -25, 40], [1, 0.95, 0.85], 2.6, 1.0, [0.85, 0.9, 1]], senja: [[-40, 30, 10], [1, 0.6, 0.35], 2.4, 0.7, [0.7, 0.6, 0.85]],
      fajar: [[20, 40, 12], [1, 0.75, 0.5], 2.4, 0.85, [0.9, 0.85, 0.95]], air: [[-5, 10, 40], [0.6, 0.85, 1], 1.6, 0.9, [0.4, 0.7, 1]] }[fase];
    kunci.position.set(L[0][0] + ox, L[0][1], L[0][2]); kunci.color = lin(...L[1]); kunci.intensity = L[2]; hemi.intensity = L[3]; hemi.color = lin(...L[4]);
    kunci.target.position.set(ox, st === 'kota' && (i <= 5 || i >= 46) ? 15 : 3, 0);
    const luas = st === 'kota' && (i <= 5 || i === 8 || i >= 46) ? 40 : 16;
    Object.assign(kunci.shadow.camera, { left: -luas, right: luas, top: luas, bottom: -luas, near: 0.5, far: 200 }); kunci.shadow.camera.updateProjectionMatrix();
    S.fog = st === 'danau' ? new THREE.Fog(lin(0.15, 0.45, 0.7), 6, 30) : null;
    // jembatan pelangi: putus (s03-s04), hilang (s05-s46), tersambung terang (s47+)
    const putus = (i === 4 && fr > F.s04[0] + 15) || (i >= 5 && i <= 46);
    const pudar = i === 8 ? 1 - 0.6 * t01(fr, F.s08[0], F.s08[1]) : 1;
    PITA.forEach((seg, s) => {
      const tengah = s >= 20 && s <= 27;
      let tampak = !(tengah && putus);
      if (i === 47) tampak = true;
      seg.forEach((o, kk) => { o.visible = tampak; });
      if (i === 3 && tengah) { const g = t01(fr, F.s03[0], F.s03[1]); seg.forEach(o => { o.position.z += Math.sin(det * 40 + s) * 0.03 * g; o.rotation.y = Math.sin(det * 33 + s) * 0.08 * g; }); }
    });
    pitaM.forEach(m => { m.emissiveIntensity = i >= 47 ? 1.2 + Math.sin(det * 3) * 0.2 : 0.35 * pudar; m.opacity = 1; });
    // tujuh bola warna terbang ke tujuh arah (s05), menyatu (s45-s46)
    BOLA.forEach((b, j) => {
      let tampak = false;
      if (i === 4 && fr > F.s04[0] + 15) { tampak = true; b.o.position.set((j - 3) * 0.5, 31, 12.6); }
      if (i === 5) { const t = t01(fr, F.s05[0], F.s05[1]); const a = j / 7 * 6.28; tampak = true; b.o.position.set((j - 3) * 0.5 + Math.cos(a) * 40 * t, 31 + Math.sin(a) * 30 * t, 12.6 + t * 10); }
      if (i === 45) { const t = hl(t01(fr, F.s45[0] + 5, F.s45[1])); tampak = true; arga.root.updateMatrixWorld(true); tp.g.getWorldPosition(_v); b.o.position.set(lerp(_v.x, (j - 3) * 0.5, t) + Math.sin(t * 3 + j) * 1.5 * (1 - t), lerp(_v.y, 31, t), lerp(_v.z, 13, t)); b.o.scale.setScalar(0.55); }
      if (i === 46) { const t = hl(t01(fr, F.s46[0], F.s46[0] + 20 + j * 12)); tampak = true; b.o.position.set((j - 3) * 0.55, 31 + Math.sin(j) * 2 * (1 - t), 13 + j * 0.4 * (1 - t)); b.o.scale.setScalar(0.3 * (1 + t * 0.6)); }
      b.o.visible = tampak && st === 'kota'; b.l.intensity = b.o.visible ? 4 : 0;
    });
    KILAU.forEach((o, j) => { const on = st === 'kota' && (i === 3 || i === 47 || i === 49 || i === 50); o.visible = on; if (!on) return; o.scale.setScalar(i === 3 ? 3 : 1); const s = i === 3 ? 0.42 + (j / 60) * 0.16 : (j * 0.79 + det * 0.08) % 1, [y, z] = titik(s * Math.PI); o.position.set(((j % 7) - 3) * 0.5 + Math.sin(det * 3 + j) * 0.3, y, z + 1.0 + Math.sin(det * 4 + j) * 0.4); });
    // bola warna di tiap tempat dan isi toples
    const ambil = { s15: [bolaMerah, 0], s17: [bolaJingga, 1], s21: [bolaKuning, 2], s24: [bolaHijau, 3], s27: [bolaBiru, 4], s30: [bolaNila, 5] };
    bolaMerah.o.visible = i <= 15; bolaJingga.o.visible = i <= 17; bolaKuning.o.visible = i <= 21; bolaHijau.o.visible = i <= 24; bolaBiru.o.visible = i <= 27; bolaNila.o.visible = i <= 30;
    if (ambil[k]) { const [b] = ambil[k]; const t = hl(t01(fr, F[k][1] - 30, F[k][1] - 5)); if (t > 0) { arga.root.updateMatrixWorld(true); tp.g.getWorldPosition(_v); const asal = b.o.userData.asal || (b.o.userData.asal = b.o.position.clone()); b.o.position.set(lerp(asal.x, _v.x - SET[st].position.x, t), lerp(asal.y, _v.y, t), lerp(asal.z, _v.z, t)); b.o.scale.setScalar(0.32 * (1 - 0.6 * t)); } }
    const isi = i <= 15 ? (i === 15 && fr > F.s15[1] - 6 ? 1 : 0) : i <= 17 ? 1 + (i === 17 && fr > F.s17[1] - 6 ? 1 : 0) : i <= 21 ? 2 + (i === 21 && fr > F.s21[1] - 6 ? 1 : 0) : i <= 24 ? 3 + (i === 24 && fr > F.s24[1] - 6 ? 1 : 0) : i <= 27 ? 4 + (i === 27 && fr > F.s27[1] - 6 ? 1 : 0) : i <= 30 ? 5 + (i === 30 && fr > F.s30[1] - 6 ? 1 : 0) : i <= 41 ? 6 + (i >= 41 && fr > F.s41[1] - 20 ? 1 : 0) : i <= 44 ? 7 : 0;
    tp.bola7.forEach((o, j) => { o.visible = j < isi; o.position.z = 0.1 + j * 0.05 + Math.sin(det * 3 + j) * 0.02; });
    tp.l.intensity = isi * 0.12; tp.g.visible = i >= 12 && i <= 45 && !(i >= 33 && i <= 40);
    tp.tutup.position.z = i === 44 ? 0.52 + hl(t01(fr, F.s44[0] + 15, F.s44[0] + 30)) * 0.5 : i === 45 ? 1.2 : 0.52;
    // kebun: Arga memanjat (s14) dan di puncak (s15)
    if (i === 14) { const t = t01(fr, F.s14[0], F.s14[1]); arga.root.position.z += lerp(0.3, 3.2, t); arga.root.position.y = lerp(3.25, 4.2, t); }
    if (i === 15) arga.root.position.z += 6.3;
    // pantai: ombak jus dan papan selancar
    if (st === 'pantai') {
      const p = lautG.attributes.position;
      for (let j = 0; j < p.count; j++) { const x = lautAsal[j * 3], y = lautAsal[j * 3 + 1]; p.setZ(j, Math.sin(y * 0.35 - det * 2.2) * 0.35 + Math.sin(x * 0.3 + det) * 0.15); }
      p.needsUpdate = true; lautG.computeVertexNormals();
      JERUK.forEach(q => q.o.position.set(q.x, q.y, 0.3 + Math.sin(q.y * 0.35 - det * 2.2 + q.f * 0) * 0.35));
      const by = 12, bz = Math.sin(by * 0.35 - 48 * 0.35 - det * 2.2) * 0.35 + 0.35;
      papanSelancar.visible = i === 17; papanSelancar.position.set(Math.sin(det * 1.5) * 1.5, by, bz); papanSelancar.rotation.set(Math.sin(det * 2.2) * 0.12, 0, R(90));
      if (i === 17) { arga.root.position.set(ox + Math.sin(det * 1.5) * 1.5, by, bz + 0.08); }
      bolaJingga.o.visible = i <= 17; if (!bolaJingga.o.userData.asal) bolaJingga.o.position.set(-2, 13, 2.2);
    }
    lengket.forEach(o => o.visible = i >= 18 && i <= 20);
    // ladang: bunga menari
    BUNGA.forEach(b => { const kuat = i === 20 || i === 21 ? 1 : 0.35; b.g.rotation.y = Math.sin(det * 3 + b.f) * R(10) * kuat; b.kp.rotation.z = Math.sin(det * 2 + b.f) * R(15) * kuat; });
    // hutan: katak dan Arga melompat
    KATAK.forEach((q, j) => { const per = 40, t = ((fr + q.f) % per) / per; const lomba = i === 23 || i === 24; const maju = lomba ? ((fr - F.s23[0]) / 18) % 9 : 0; q.g.position.set(q.x - 4.5 + (lomba ? 0 : 4.5), q.y + (lomba ? maju * 0.7 : 0), Math.sin(t * Math.PI) * (lomba ? 1.2 : 0.4)); q.g.rotation.z = lomba ? 0 : j; });
    if (i === 23 || i === 24) {
      const per = 24, t = ((fr - F.s23[0]) % per) / per, n = Math.floor((fr - F.s23[0]) / per);
      const akhir = i === 24 && fr > F.s24[1] - 40; const tinggi = akhir ? 2.4 : 1.0;
      arga.root.position.z += Math.sin(t * Math.PI) * tinggi; arga.root.position.y = 4.5 + n * 0.75; arga.root.position.x = ox - 3.2;
      arga.root.rotation.z = R(180);
    }
    // danau: paus berenang, Arga menunggang dan bernyanyi
    paus.visible = st === 'danau' && i >= 26;
    if (st === 'danau') {
      paus.position.set(0.2 + Math.sin(det * 0.6) * 0.4, 5 + (i === 27 ? t01(fr, F.s27[0], F.s27[1]) * 1.2 : 0), 1.3 + Math.sin(det * 1.2) * 0.2); ekorPaus.rotation.x = Math.sin(det * 3) * R(20);
      if (i >= 26) { arga.root.position.set(ox + paus.position.x, paus.position.y + 0.2, paus.position.z + 0.15); arga.root.rotation.z = R(0); }
      RUMPUT.forEach(r => { r.g.rotation.x = Math.sin(det * 1.5 + r.f) * R(12); r.g.rotation.y = Math.sin(det * 1.1 + r.f) * R(10); });
      GELEMBUNG.forEach(g => { const t = (det * 0.25 * g.s + g.f) % 1; g.o.position.set(g.x + Math.sin(det * 2 + g.f * 6) * 0.2, g.y, t * 8); });
      NOT.forEach((n, j) => { n.visible = i === 27; const t = ((det * 0.6) + j / 6) % 1; n.position.set(paus.position.x + Math.sin(j * 2 + det) * 0.8, paus.position.y - 1.2 - t * 0.5, paus.position.z + 2.0 + t * 2); });
    }
    // awan: burung hantu tidur, Z melayang
    ZZZ.forEach((z, j) => { const t = ((det * 0.4) + j / 3) % 1; z.position.set(0.5 + t * 0.8, -1.5, 3.0 + t * 1.5); z.material.opacity = 1 - t; });
    burung.rotation.y = Math.sin(det * 0.8) * R(4);
    if (i === 31) { arga.root.position.z += 0; }
    // bukit: naga kecil menangis, memeluk bola ungu, tersenyum, lalu terbang
    naga.mukaM.map = naga.muka[(i >= 34 && i <= 40) || (i === 41 && fr < F.s41[0] + 20) ? 0 : 1];
    naga.kepala.rotation.x = i === 41 && fr > F.s41[0] + 20 ? Math.sin((fr - F.s41[0]) / 8) * R(12) : Math.sin(det * 1.5) * R(4);
    naga.badan.position.z = 0.8 + (i >= 34 && i <= 37 ? Math.abs(Math.sin(det * 6)) * 0.03 : 0);
    bolaUngu.o.visible = st === 'bukit' && i >= 34; if (bolaUngu.o.visible) { naga.badan.updateMatrixWorld(true); _v.set(0, -0.62, -0.3); naga.badan.localToWorld(_v); bolaUngu.o.position.set(_v.x - 700, _v.y, _v.z); bolaUngu.o.scale.setScalar(i === 41 && fr > F.s41[1] - 20 ? 0.07 : 0.13); }
    naga.sayap.forEach((s, j) => s.rotation.y = (j ? -1 : 1) * (Math.sin(det * (i === 42 || i >= 48 ? 12 : 2)) * R(i === 42 || i >= 48 ? 40 : 8)));
    // naga di set kota saat terbang (s42) dan di atas jembatan (s48-s50)
    if (i >= 42) {
      if (naga.g.parent !== kota) kota.add(naga.g);
      naga.g.visible = i === 42 || i >= 48; naga.g.scale.setScalar(i === 42 ? 1.8 : 1.4);
      if (i === 42) { const t = t01(fr, F.s42[0], F.s42[1]); naga.g.position.set(lerp(-6, 0, t), lerp(-40, -12, t), 10 - t * 3); naga.g.rotation.set(0, 0, R(180)); arga.root.position.set(naga.g.position.x, naga.g.position.y + 0.15, naga.g.position.z + 1.75); arga.root.rotation.z = R(180); }
      if (i === 48) { const a = det * 0.8; naga.g.position.set(Math.cos(a) * 3, 31 + Math.sin(a) * 6, 14 + Math.sin(det * 2) * 0.4); naga.g.rotation.set(0, 0, a + Math.PI); }
      if (i >= 49) { naga.g.position.set(0, 31, 12.75); naga.g.rotation.set(0, 0, 0); }
    } else { if (naga.g.parent !== bukit) bukit.add(naga.g); naga.g.visible = st === 'bukit' && i >= 34; naga.g.scale.setScalar(1); naga.g.position.set(2.1, 7.3, 0.4); naga.g.rotation.set(0, 0, R(i >= 38 ? -15 : 0)); }
    if (i === 49) { arga.root.position.z += titik(Math.acos((31 - 14.5) / 25))[1] + 0.6; }
    for (const r of [raka, lala, dodi]) if (i === 2) { const yy = r.root.position.y; const th = Math.acos(Math.max(-1, Math.min(1, (31 - yy) / 25))); r.root.position.z += titik(th)[1] + 0.6; }
    tas.forEach(t => t.visible = i === 2);
    // angin dan api
    for (const a of API) { const s = 1 + Math.sin(det * 17 + a.fase) * 0.12; a.lapis.forEach((o, j) => o.scale.set(1, 1, s)); }
    for (const p of POHON) { p.daun.rotation.x = Math.sin(det * 1.4 + p.fase) * R(1.2); p.daun.rotation.y = Math.sin(det * 1.1 + p.fase * 2) * R(1.2); }
    for (const b of BENDERA) { const p = b.m.geometry.attributes.position, asal = b.m.userData.asal; for (let j = 0; j < p.count; j++) { const x = asal[j * 3]; p.setY(j, asal[j * 3 + 1] + Math.sin(x * 3 - det * 4 + b.fase) * 0.05 * x); } p.needsUpdate = true; }
  }

  // ---------------------------------------------------------------- sampul: Arga memegang toples tujuh warna, naga kecil, jembatan pelangi
  const SAMPUL = kamera([2.4, -13.5, 6.0], [0.3, -5.5, 8.3], 26); SAMPUL.far = 420; SAMPUL.updateProjectionMatrix();
  return {
    render: { ao: true, pendar: 0.25, vignet: 0.25 },
    kamera: kameraDi, setiapFrame,
    sampul: () => ({
      frame: F.s42[0] + 40, kamera: SAMPUL,
      siapkan: () => {
        setiapFrame(F.s42[0] + 40);
        PITA.forEach(seg => seg.forEach(o => o.visible = true)); pitaM.forEach(m => m.emissiveIntensity = 1.0);
        naga.g.position.set(0, -6, 6.2); naga.g.rotation.set(0, 0, R(-15)); naga.mukaM.map = naga.muka[1];
        arga.root.position.set(0, -6 + 0.35, 6.2 + 1.95); arga.root.rotation.z = R(-15);
        tp.g.visible = true; tp.bola7.forEach(o => o.visible = true); tp.l.intensity = 1.5;
      },
      judul: { baris1: 'AKU HARUS MENGUMPULKAN', baris2: '7 WARNA PELANGI' },
    }),
  };
}
