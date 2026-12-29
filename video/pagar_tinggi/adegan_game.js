// Pagar Tinggi di Sekolah (file baru 29 Des 2026). Cerita anak-anak, tamat, narator orang ketiga, VO rekaman Xb (2:53).
// Dunia baru bergaya sinematik: sekolah dengan tembok balok batu tinggi, kelas terbuka, menara lonceng, sungai, badai, banjir, tangga dari meja; pohon dan rumput berlapis, kabut, depth of field.
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';

import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/pagar_tinggi/shot.json')).json();   // [kode, awal, akhir]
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

function awanBlok(induk, pos, sk = 1, seed = 1, m = null) {
  const r = acak(seed), g = grup(pos, induk); const M2 = m || polos([1, 1, 1], 0.9);
  for (let i = 0; i < 7; i++) bola([r(1, 1.6) * sk, r(0.9, 1.3) * sk, r(0.7, 1.0) * sk], [r(-2, 2) * sk, r(-0.8, 0.8) * sk, r(-0.2, 0.5) * sk], M2, g).castShadow = false;
  return g;
}

// ---------------------------------------------------------------- aset baru Pagar Tinggi
// tembok balok batu tua: tekstur balok dengan nat, lumut dan noda
function batuTex(rep, seed = 3, lumut = 0.25) {
  const r = acak(seed);
  return kanvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#2a2622'; g.fillRect(0, 0, w, h);
    const bh = 128, bw = 256;
    for (let y = 0; y < h / bh; y++) for (let x = -1; x < w / bw + 1; x++) {
      const off = y % 2 ? bw / 2 : 0, k = r(-26, 26), hue = r(-10, 10), base = [128 + k + hue, 126 + k, 120 + k - hue];
      const gr = g.createLinearGradient(0, y * bh, 0, y * bh + bh);
      gr.addColorStop(0, `rgb(${base[0] + 14},${base[1] + 14},${base[2] + 12})`); gr.addColorStop(1, `rgb(${base[0] - 18},${base[1] - 18},${base[2] - 16})`);
      g.fillStyle = gr; g.beginPath(); g.roundRect(x * bw + off + 7, y * bh + 7, bw - 14, bh - 14, 14); g.fill(); g.strokeStyle = 'rgba(255,255,245,0.18)'; g.lineWidth = 4; g.beginPath(); g.moveTo(x * bw + off + 14, y * bh + 10); g.lineTo(x * bw + off + bw - 14, y * bh + 10); g.stroke();
      for (let s = 0; s < 14; s++) { g.fillStyle = `rgba(${r(40, 80)},${r(40, 70)},${r(30, 60)},${r(0.05, 0.18)})`; g.beginPath(); g.ellipse(x * bw + off + r(10, bw - 10), y * bh + r(10, bh - 10), r(4, 22), r(3, 12), r(0, 3), 0, 6.3); g.fill(); }
      if (r(0, 1) < 0.25) { g.strokeStyle = 'rgba(30,25,20,0.5)'; g.lineWidth = 2; g.beginPath(); const sx = x * bw + off + r(30, bw - 30); g.moveTo(sx, y * bh + 8); g.lineTo(sx + r(-20, 20), y * bh + r(40, bh - 8)); g.stroke(); }
    }
    for (let i = 0; i < 260 * lumut; i++) { g.fillStyle = `rgba(${r(50, 90)},${r(100, 140)},${r(40, 70)},${r(0.25, 0.6)})`; g.beginPath(); g.ellipse(r(0, w), h - r(0, h * 0.35) ** 1.0, r(6, 30), r(4, 16), 0, 0, 6.3); g.fill(); }
  }, rep);
}
// bola sepak dengan tulisan tangan
function bolaTex(teks = null) {
  return kanvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = '#f4f2ec'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1b1b1f';
    for (let i = 0; i < 12; i++) { const x = (i % 6) * w / 6 + (i < 6 ? 0 : w / 12), y = i < 6 ? h * 0.2 : h * 0.8; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k / 5 * 6.28 - 1.57; g.lineTo(x + Math.cos(a) * 46, y + Math.sin(a) * 40); } g.fill(); }
    if (teks) { g.fillStyle = '#c81e2a'; g.font = "bold 64px 'Comic Sans MS', 'DejaVu Sans', sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; teks.split('|').forEach((t, i) => g.fillText(t, w * 0.5, h * 0.44 + i * 70)); }
  }, [1, 1]);
}
// kertas gambar anak: naga, tebak-tebakan, tulisan kupu-kupu salah eja
function kertasTex(jenis) {
  return kanvasTex(512, 640, (g, w, h) => {
    g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(80,120,200,0.35)'; g.lineWidth = 2; for (let y = 60; y < h; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = 'rgba(220,60,60,0.5)'; g.beginPath(); g.moveTo(60, 0); g.lineTo(60, h); g.stroke();
    g.lineCap = 'round'; g.lineJoin = 'round';
    if (jenis === 'naga') {
      g.fillStyle = '#5cbf5a'; g.strokeStyle = '#1d4d24'; g.lineWidth = 8;
      g.beginPath(); g.ellipse(250, 380, 140, 90, -0.2, 0, 6.3); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(390, 250, 70, 56, 0, 0, 6.3); g.fill(); g.stroke();
      g.fillStyle = '#ffd34a'; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(160 + i * 45, 300 - i * 6); g.lineTo(180 + i * 45, 250 - i * 6); g.lineTo(200 + i * 45, 300 - i * 6); g.fill(); g.stroke(); }
      g.fillStyle = '#fff'; g.beginPath(); g.arc(405, 235, 16, 0, 6.3); g.fill(); g.fillStyle = '#111'; g.beginPath(); g.arc(410, 238, 8, 0, 6.3); g.fill();
      g.strokeStyle = '#ff7a1a'; g.lineWidth = 12; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(460, 260); g.quadraticCurveTo(490, 230 + i * 30, 500, 210 + i * 40); g.stroke(); }
      g.fillStyle = '#3a3a8a'; g.font = "bold 46px 'Comic Sans MS', 'DejaVu Sans', sans-serif"; g.fillText('dari SARI', 120, 590);
    } else if (jenis === 'kupu') {
      g.fillStyle = '#2b2b6a'; g.font = "bold 60px 'Comic Sans MS', 'DejaVu Sans', sans-serif";
      g.fillText('Aku suka', 90, 140); g.fillText('KUPUH-KUPUH', 70, 230);
      g.strokeStyle = '#d83a3a'; g.lineWidth = 7; g.beginPath(); g.ellipse(250, 215, 200, 48, 0, 0, 6.3); g.stroke();
      g.fillStyle = '#d83a3a'; g.font = "bold 52px 'Comic Sans MS', 'DejaVu Sans', sans-serif"; g.fillText('KUPU-KUPU ;)', 90, 330); g.fillText('- LALA', 250, 420);
      g.fillStyle = '#f2a0d0'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(250 + s * 50, 520, 46, 34, s * 0.5, 0, 6.3); g.fill(); }
    } else {
      g.fillStyle = '#2b2b6a'; g.font = "bold 44px 'Comic Sans MS', 'DejaVu Sans', sans-serif";
      ['Tebak-tebakan:', 'Hewan apa yang', 'paling pintar?', '', 'Kuda... KUDAPAT', 'nilai 100! :D'].forEach((t, i) => g.fillText(t, 80, 120 + i * 70));
    }
  }, [1, 1]);
}
// pohon kelapa
const KELAPA = [];
function kelapa(induk, x, y, tinggi = 4.6, seed = 1, miring = 8) {
  const r = acak(seed), g = grup([x, y, 0], induk, [R(r(-miring, miring)), R(r(-miring, miring)), 0]);
  const BTG = polos([0.45, 0.36, 0.26], 0.9);
  for (let i = 0; i < 12; i++) silinder([0.3 - i * 0.008, 0.3 - i * 0.008, tinggi / 12 + 0.02], [0, 0, (i + 0.5) * tinggi / 12], i % 2 ? BTG : polos([0.4, 0.32, 0.23], 0.9), g, 0.02);
  const mahkota = grup([0, 0, tinggi], g);
  // pelepah melengkung dengan anak daun berjajar (instanced), menjuntai ke bawah
  const NP = 13, NS = 24, lembar = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.06, 0.85), new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.7 }), NP * NS * 2);
  const o = new THREE.Object3D(), col = new THREE.Color(); let n = 0; const PEL = polos([0.4, 0.5, 0.2], 0.8);
  for (let p = 0; p < NP; p++) {
    const a = p / NP * 6.28 + r(-0.2, 0.2), naik = r(0.1, 0.7), L = r(2.4, 3.1);
    const titik = s2 => { const u = s2 * L; return [Math.cos(a) * u, Math.sin(a) * u, Math.sin(naik) * u * 0.9 - u * u * 0.18]; };
    for (let q = 0; q < NS; q++) {
      const s0 = q / NS, s1 = (q + 1) / NS, A = titik(s0), B = titik(s1), Mx = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2];
      const seg = kotak([0.035, 0.035, Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]) + 0.02], Mx, PEL, 0, mahkota); seg.lookAt(new THREE.Vector3(B[0], B[1], B[2]).add(mahkota.getWorldPosition(new THREE.Vector3()))); seg.castShadow = true;
      seg.quaternion.copy(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(B[0] - A[0], B[1] - A[1], B[2] - A[2]).normalize()));
      for (const sisi of [-1, 1]) {
        const pj = 0.9 * Math.sin(Math.PI * (0.15 + s0 * 0.85)) + 0.2;
        o.position.set(Mx[0] - Math.sin(a) * sisi * pj * 0.4, Mx[1] + Math.cos(a) * sisi * pj * 0.4, Mx[2] - pj * 0.25);
        o.rotation.set(0, 0, 0); o.lookAt(o.position.x + Math.cos(a), o.position.y + Math.sin(a), o.position.z);
        o.rotateY(sisi * 1.1); o.rotateX(0.5); o.scale.set(1, pj, 1); o.updateMatrix(); lembar.setMatrixAt(n, o.matrix);
        const k = r(0.8, 1.1); col.setRGB(0.3 * k, 0.55 * k, 0.18 * k); lembar.setColorAt(n, col); n++;
      }
    }
  }
  lembar.castShadow = true; mahkota.add(lembar);
  for (let i = 0; i < 5; i++) bola([0.2, 0.2, 0.22], [Math.cos(i * 1.3) * 0.25, Math.sin(i * 1.3) * 0.25, -0.25], polos([0.45, 0.55, 0.15], 0.6), mahkota);
  KELAPA.push({ mahkota, fase: r(0, 6) }); return g;
}
// pendopo kelas terbuka: lantai, tiang, atap genteng, papan tulis, meja kursi, lemari
function kelas(induk, x, y, hadap, teks) {
  const g = grup([x, y, 0], induk, [0, 0, R(hadap)]);   // hadap 0: papan tulis di -x lokal
  const KAYU = bahan(kayuTex([150, 100, 60], [2, 2], 11), 0.75), KAYU2 = bahan(kayuTex([120, 80, 50], [1, 1], 12), 0.75);
  kotak([7, 5.4, 0.3], [0, 0, 0.15], bahan(ubinTex([210, 190, 160], [7, 5], 4, 'kotak'), 0.8), 0.04, g);
  for (const [px, py] of [[-3.3, -2.5], [3.3, -2.5], [-3.3, 2.5], [3.3, 2.5], [0, -2.5], [0, 2.5]]) silinder([0.22, 0.22, 3.2], [px, py, 1.9], polos([0.55, 0.32, 0.2], 0.7), g, 0.02);
  for (const [px, py] of [[-3.3, -2.5], [3.3, -2.5], [-3.3, 2.5], [3.3, 2.5], [0, -2.5], [0, 2.5]]) { kotak([0.45, 0.45, 0.3], [px, py, 0.45], polos([0.55, 0.52, 0.48], 0.9), 0.04, g); kotak([0.4, 0.4, 0.14], [px, py, 3.45], polos([0.45, 0.26, 0.15], 0.7), 0.03, g); }
  for (const py of [-2.5, 2.5]) kotak([7.2, 0.22, 0.26], [0, py, 3.55], polos([0.45, 0.26, 0.15], 0.7), 0.03, g);
  atapPelana(g, [0, 0, 3.62], 7.0, 5.4, 1.5, 0, [176, 82, 52], new THREE.MeshStandardMaterial({ map: dindingTex([236, 228, 210], [1, 1], 3), roughness: 0.9 }));
  kotak([0.25, 5.2, 3.2], [-3.45, 0, 1.9], new THREE.MeshStandardMaterial({ map: dindingTex([232, 224, 206], [2, 1], 5), roughness: 0.9 }), 0.03, g);
  for (const sy of [-2.0, 2.0]) jendela(g, [-3.6, sy, 2.1], 0.7, 1.0, 90);
  kotak([0.06, 3.0, 1.3], [-3.3, 0, 1.9], polos([0.12, 0.25, 0.18], 0.6), 0.02, g);
  kotak([0.08, 3.2, 0.1], [-3.28, 0, 1.2], KAYU2, 0.02, g);
  papan(teks, '#1f3a2a', '#f2f2e8', [2.6, 0.02, 0.5], [-3.26, 0, 2.25], g, [0, 0, R(-90)], 120, null);
  const lemari = kotak([0.6, 1.2, 1.9], [-2.9, 2.0, 1.25], KAYU2, 0.04, g);
  const MEJA = [];
  for (const mx of [-1.6, 0.2, 2.0]) for (const my of [-1.3, 1.1]) {
    const m = grup([mx, my, 0.3], g);
    kotak([0.7, 1.5, 0.06], [0, 0, 0.72], KAYU, 0.02, m);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) kotak([0.06, 0.06, 0.7], [sx * 0.3, sy * 0.65, 0.35], polos([0.3, 0.3, 0.32], 0.5, 0.6), 0.01, m);
    const k = grup([0.75, 0, 0], m); kotak([0.45, 1.4, 0.06], [0, 0, 0.45], KAYU, 0.02, k); kotak([0.06, 1.4, 0.45], [0.2, 0, 0.7], KAYU, 0.02, k);
    for (const sy of [-1, 1]) kotak([0.06, 0.06, 0.45], [0, sy * 0.6, 0.22], polos([0.3, 0.3, 0.32], 0.5, 0.6), 0.01, k);
    MEJA.push(m);
  }
  return { g, MEJA, lemari };
}
// tumpukan meja, bangku dan lemari jadi tangga ke puncak tembok
function tangga(induk, sisi, z0, puncak) {
  const g = grup([0, 0, 0], induk), LAPIS = [], n = 7, th = (puncak - z0) / n;
  const KY = [bahan(kayuTex([160, 105, 62], [1, 1], 21), 0.75), bahan(kayuTex([130, 85, 52], [1, 1], 22), 0.75), bahan(kayuTex([175, 125, 75], [1, 1], 23), 0.75)];
  for (let i = 0; i < n; i++) {
    const lap = grup([0, 0, 0], g), jml = n - i;
    for (let j = 0; j < jml; j++) for (const y of [-0.62, 0.62]) {
      const x = sisi * (0.4 + 0.42 + j * 0.84), z = z0 + i * th;
      const b = kotak([0.8, 1.18, th - 0.03], [x, y, z + th / 2], KY[(i + j + (y > 0 ? 1 : 0)) % 3], 0.04, lap, [0, 0, R(((i * 7 + j * 3) % 5 - 2) * 1.5)]);
      kotak([0.5, 0.02, 0.08], [x, y - 0.6, z + th * 0.6], polos([0.25, 0.15, 0.08], 0.6), 0.01, lap);
    }
    LAPIS.push(lap);
  }
  return { g, LAPIS, th };
}
// pagar keliling sekolah (rendah) dan gerbang
function pagarKeliling(induk, x0, x1, y0, y1) {
  const BESI = polos([0.18, 0.3, 0.42], 0.5, 0.5), TMB = polos([0.85, 0.82, 0.75], 0.9);
  const sisi = (a, b, tetap, arahX, lompat) => {
    const pj = Math.abs(b - a), n = Math.floor(pj / 0.25);
    for (let i = 0; i <= n; i++) { const v = a + (b - a) * i / n; if (lompat && Math.abs(v - lompat) < 1.6) continue; const p = arahX ? [v, tetap, 0.75] : [tetap, v, 0.75]; kotak([0.06, 0.06, 1.5], p, BESI, 0.01, induk); }
    for (const z of [0.4, 1.4]) { const p = arahX ? [(a + b) / 2, tetap, z] : [tetap, (a + b) / 2, z]; kotak(arahX ? [pj, 0.08, 0.08] : [0.08, pj, 0.08], p, BESI, 0.01, induk); }
    const p = arahX ? [(a + b) / 2, tetap, 0.15] : [tetap, (a + b) / 2, 0.15]; kotak(arahX ? [pj, 0.3, 0.3] : [0.3, pj, 0.3], p, TMB, 0.03, induk);
  };
  sisi(x0, x1, y0, true); sisi(x0, x1, y1, true); sisi(y0, y1, x0, false, 2); sisi(y0, y1, x1, false, 2);
}
function gerbang(induk, x, y) {
  const g = grup([x, y, 0], induk), BESI = polos([0.2, 0.35, 0.5], 0.5, 0.5);
  for (const s of [-1, 1]) kotak([0.4, 0.4, 2.2], [0, s * 1.65, 1.1], polos([0.85, 0.82, 0.75], 0.9), 0.04, g);
  const daun = [-1, 1].map(s => { const d = grup([0, s * 1.45, 0], g); for (let i = 0; i < 7; i++) kotak([0.05, 0.05, 1.7], [0, -s * (i * 0.2 + 0.05), 0.95], BESI, 0.01, d); for (const z of [0.25, 1.0, 1.75]) kotak([0.06, 1.4, 0.06], [0, -s * 0.7, z], BESI, 0.01, d); return d; });
  kotak([0.1, 0.2, 0.3], [0, 0.0, 1.0], polos([0.6, 0.55, 0.2], 0.4, 0.8), 0.02, g);   // gembok berkarat
  return { g, daun };
}
// menara lonceng
function menara(induk, x, y) {
  const g = grup([x, y, 0], induk), BATA = bahan(ubinTex([180, 110, 80], [2, 6], 31, 'kotak'), 0.9);
  kotak([2.8, 2.8, 8.0], [0, 0, 4.0], BATA, 0.05, g);
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) kotak([0.4, 0.4, 2.2], [sx * 1.2, sy * 1.2, 9.1], BATA, 0.04, g);
  kotak([3.4, 3.4, 0.3], [0, 0, 8.1], polos([0.8, 0.75, 0.7], 0.8), 0.05, g);
  kerucut(2.6, 0.1, 2.0, [0, 0, 11.2], polos([0.55, 0.2, 0.15], 0.7), g).rotation.z = R(45);
  kotak([3.4, 3.4, 0.25], [0, 0, 10.25], polos([0.8, 0.75, 0.7], 0.8), 0.05, g);
  const ayun = grup([0, 0, 10.0], g);
  const lon = kerucut(0.75, 0.35, 1.0, [0, 0, -0.65], polos([0.85, 0.65, 0.25], 0.3, 0.9), ayun); lon.rotation.x = Math.PI;
  papan('SD ARGATOON', '#24355e', '#ffd45a', [2.4, 0.05, 0.55], [0, -1.43, 6.6], g, [0, 0, 0], 130);
  const jam = new THREE.Mesh(new THREE.CircleGeometry(0.55, 32), polos([0.97, 0.95, 0.9], 0.5)); jam.rotation.x = Math.PI / 2; jam.position.set(0, -1.42, 5.4); g.add(jam);
  for (const [a, p] of [[0.6, 0.35], [2.1, 0.45]]) kotak([0.05, 0.02, p], [Math.sin(a) * p / 2, -1.45, 5.4 + Math.cos(a) * p / 2], polos([0.1, 0.1, 0.1], 0.5), 0.01, g, [0, a, 0]);
  return { g, ayun };
}
// ---------------------------------------------------------------- aset sinematik tambahan: genteng, dinding plester, jendela berkusen, atap pelana, awan volumetrik
const gentengTex = (rep, warna = [176, 82, 52]) => kanvasTex(512, 512, (g, w, h) => {
  const r = acak(61); g.fillStyle = '#3a1a10'; g.fillRect(0, 0, w, h);
  const bw = 64, bh = 48;
  for (let y = -1; y < h / bh + 1; y++) for (let x = -1; x < w / bw + 1; x++) {
    const ox = (y % 2) * bw / 2, k = r(-22, 18), cx = x * bw + ox + bw / 2, cy = y * bh;
    const gr = g.createLinearGradient(cx - bw / 2, 0, cx + bw / 2, 0);
    gr.addColorStop(0, `rgb(${warna[0] + k - 40},${warna[1] + k * 0.6 - 25},${warna[2] + k * 0.4 - 18})`); gr.addColorStop(0.45, `rgb(${warna[0] + k + 15},${warna[1] + k * 0.6 + 8},${warna[2] + k * 0.4 + 5})`); gr.addColorStop(1, `rgb(${warna[0] + k - 30},${warna[1] + k * 0.6 - 20},${warna[2] + k * 0.4 - 14})`);
    g.fillStyle = gr; g.beginPath(); g.moveTo(cx - bw / 2 + 2, cy); g.lineTo(cx + bw / 2 - 2, cy); g.lineTo(cx + bw / 2 - 2, cy + bh + 6); g.quadraticCurveTo(cx, cy + bh + 16, cx - bw / 2 + 2, cy + bh + 6); g.closePath(); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(cx - bw / 2 + 2, cy + bh + 2, bw - 4, 5);
    if (r(0, 1) < 0.2) { g.fillStyle = `rgba(${r(40, 70)},${r(70, 90)},${r(30, 50)},0.35)`; g.beginPath(); g.ellipse(cx + r(-14, 14), cy + r(10, 40), r(5, 14), r(3, 8), 0, 0, 6.3); g.fill(); }
  }
}, rep);
const dindingTex = (warna, rep, seed = 4) => kanvasTex(512, 512, (g, w, h) => {
  const r = acak(seed); g.fillStyle = `rgb(${warna[0]},${warna[1]},${warna[2]})`; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) { const k = r(-14, 14); g.fillStyle = `rgba(${warna[0] + k},${warna[1] + k},${warna[2] + k},0.5)`; g.fillRect(r(0, w), r(0, h), r(2, 10), r(2, 10)); }
  for (let i = 0; i < 14; i++) { const x = r(0, w); const gr = g.createLinearGradient(0, h * 0.55, 0, h); gr.addColorStop(0, 'rgba(70,60,50,0)'); gr.addColorStop(1, 'rgba(70,60,50,0.25)'); g.fillStyle = gr; g.fillRect(x, h * 0.55, r(10, 40), h * 0.45); }
  g.fillStyle = 'rgba(60,50,40,0.25)'; g.fillRect(0, h - 26, w, 26);
}, rep);
const KACA_M = new THREE.MeshStandardMaterial({ color: lin(0.35, 0.48, 0.58), roughness: 0.05, metalness: 0.6, envMapIntensity: 1 });
const KUSEN_M = new THREE.MeshStandardMaterial({ map: kanvasTex(64, 256, (g, w, h) => { g.fillStyle = '#e9e4d6'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(120,110,90,0.12)'; g.fillRect(Math.random() * w, Math.random() * h, 2, 20); } }, [1, 1]), roughness: 0.6 });
// jendela berkusen menghadap -y lokal; rot memutar arah hadap
function jendela(induk, pos, w = 1.0, h = 1.2, rot = 0, krepyak = null) {
  const g = grup(pos, induk, [0, 0, R(rot)]);
  kotak([w, 0.04, h], [0, 0.03, 0], KACA_M, 0.005, g);
  for (const sx of [-1, 1]) kotak([0.09, 0.14, h + 0.12], [sx * (w / 2 + 0.02), 0, 0], KUSEN_M, 0.015, g);
  kotak([w + 0.14, 0.14, 0.09], [0, 0, h / 2 + 0.02], KUSEN_M, 0.015, g);
  kotak([w + 0.26, 0.24, 0.07], [0, -0.06, -h / 2 - 0.04], KUSEN_M, 0.015, g);   // ambang
  kotak([0.05, 0.08, h], [0, -0.02, 0], KUSEN_M, 0.01, g); kotak([w, 0.08, 0.05], [0, -0.02, h * 0.15], KUSEN_M, 0.01, g);
  if (krepyak) for (const sx of [-1, 1]) { const d = grup([sx * (w / 2 + 0.07), -0.05, 0], g, [0, 0, R(sx * 70)]); for (let k = 0; k < 9; k++) kotak([w * 0.48, 0.03, h / 9 - 0.02], [sx * w * 0.24, 0, -h / 2 + (k + 0.5) * h / 9], polos(krepyak, 0.6), 0.005, d, [R(18), 0, 0]); }
  return g;
}
// atap pelana genteng: bubungan sepanjang x lokal
function atapPelana(induk, pos, w, d, tinggi, rot = 0, warna = [176, 82, 52], dindingM = null) {
  const g = grup(pos, induk, [0, 0, R(rot)]), sudut = Math.atan2(tinggi, d / 2), L = Math.hypot(d / 2, tinggi) + 0.35;
  const M2 = new THREE.MeshStandardMaterial({ map: gentengTex([Math.max(1, w / 1.6), Math.max(1, L / 1.2)], warna), roughness: 0.75 });
  for (const sy of [-1, 1]) {
    const s = grup([0, sy * d / 4, tinggi / 2], g, [sy * sudut, 0, 0]);
    kotak([w + 0.6, L, 0.12], [0, 0, 0], M2, 0.03, s);
    kotak([w + 0.62, 0.12, 0.2], [0, sy * L / 2, -0.04], polos([0.35, 0.2, 0.12], 0.7), 0.02, s);   // lisplang
  }
  silinder([0.16, 0.16, w + 0.65], [0, 0, tinggi + 0.08], polos([0.55, 0.25, 0.15], 0.7), g, 0.03, [0, R(90), 0]);
  if (dindingM) for (const sx of [-1, 1]) {
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute([sx * w / 2, -d / 2, 0, sx * w / 2, d / 2, 0, sx * w / 2, 0, tinggi], 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 0.6], 2)); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, dindingM.clone()); m.material.side = THREE.DoubleSide; m.castShadow = m.receiveShadow = true; g.add(m);
  }
  return g;
}
// gedung sekolah dua lantai dengan koridor, jendela, pintu, atap genteng
function gedung(induk, x, y, w, d, hadap, teks, warna = [236, 226, 204]) {
  const g = grup([x, y, 0], induk, [0, 0, R(hadap)]);    // fasad menghadap -y lokal
  const DM = new THREE.MeshStandardMaterial({ map: dindingTex(warna, [w / 3, 2], 7), roughness: 0.9 });
  const hl = 3.2;
  kotak([w + 0.4, d + 1.6, 0.35], [0, -0.6, 0.17], bahan(ubinTex([200, 185, 160], [w / 2, 2], 9, 'kotak'), 0.85), 0.03, g);
  kotak([w, d, hl * 2], [0, 0.4, 0.35 + hl], DM, 0.04, g);
  kotak([w + 0.2, 1.8, 0.2], [0, -d / 2 - 0.5, 0.35 + hl], polos([0.85, 0.82, 0.76], 0.8), 0.03, g);   // lantai koridor atas
  for (let i = 0; i <= Math.floor(w / 2.4); i++) { const px = -w / 2 + 0.2 + i * (w - 0.4) / Math.floor(w / 2.4); for (const lt of [0, 1]) { silinder([0.24, 0.24, hl - 0.1], [px, -d / 2 - 1.25, 0.35 + lt * hl + (hl - 0.1) / 2], polos([0.93, 0.9, 0.84], 0.7), g, 0.02); kotak([0.4, 0.4, 0.12], [px, -d / 2 - 1.25, 0.41 + lt * hl], polos([0.6, 0.55, 0.5], 0.8), 0.02, g); } }
  for (let i = 0; i < Math.floor(w / 2.4); i++) kotak([w / Math.floor(w / 2.4) - 0.4, 0.06, 0.9], [-w / 2 + (i + 0.5) * w / Math.floor(w / 2.4), -d / 2 - 1.3, 0.35 + hl + 0.55], polos([0.2, 0.35, 0.3], 0.5, 0.3), 0.01, g);   // pagar koridor
  const nj = Math.floor(w / 1.8);
  for (const lt of [0, 1]) for (let i = 0; i < nj; i++) {
    const jx = -w / 2 + (i + 0.5) * w / nj;
    if (lt === 0 && i === Math.floor(nj / 2)) { kotak([1.1, 0.1, 2.1], [jx, -d / 2 + 0.36, 1.4], bahan(kayuTex([120, 70, 40], [1, 2], 31), 0.6), 0.02, g); continue; }
    jendela(g, [jx, -d / 2 + 0.36, 0.35 + lt * hl + 1.7], 1.0, 1.25, 0, lt ? [0.25, 0.45, 0.35] : null);
  }
  atapPelana(g, [0, 0.0, 0.35 + hl * 2], w + 0.4, d + 2.4, 1.8, 0, [176, 82, 52], DM);
  if (teks) papan(teks, '#1f4f8a', '#ffffff', [Math.min(4, w * 0.5), 0.06, 0.6], [0, -d / 2 - 2.18, 0.35 + hl + 0.95], g, [0, 0, 0], 130, '#ffd45a');
  return g;
}
// rumah kecil di kejauhan (kota)
function rumahKecil(induk, x, y, w, d, h, warna, rot, seed) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]), DM = new THREE.MeshStandardMaterial({ map: dindingTex(warna, [1, 1], seed), roughness: 0.9 });
  kotak([w, d, h], [0, 0, h / 2], DM, 0.04, g);
  for (let i = 0; i < Math.max(1, Math.floor(w / 2)); i++) for (let lt = 0; lt < Math.max(1, Math.floor(h / 2.8)); lt++) jendela(g, [-w / 2 + (i + 0.5) * w / Math.max(1, Math.floor(w / 2)), -d / 2 - 0.02, 1.4 + lt * 2.8], 0.8, 1.0, 0);
  atapPelana(g, [0, 0, h], w, d, Math.min(1.8, d * 0.45), 0, [150 + (seed % 3) * 20, 70, 50], DM);
  return g;
}
// awan volumetrik: puluhan gumpalan lembut (sprite) dengan sisi bawah lebih gelap
const puffTex = (() => kanvasTex(256, 256, (g, w, h) => {
  g.clearRect(0, 0, w, h); const r = acak(13);
  for (let i = 0; i < 26; i++) { const x = w / 2 + r(-60, 60), y = h / 2 + r(-50, 50), rad = r(30, 70); const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 6.3); g.fill(); }
}, [1, 1]))();
puffTex.wrapS = puffTex.wrapT = THREE.ClampToEdgeWrapping;
const AWAN3D = [];
function awanVolume(induk, pos, uk = 1, seed = 1, atas = [1, 1, 1], bawah = [0.72, 0.76, 0.84], n = 34) {
  const r = acak(seed), g = grup(pos, induk);
  for (let i = 0; i < n; i++) {
    const u = r(-1, 1), v = r(-1, 1), z = Math.abs(r(-1, 1)) * (1 - 0.5 * (u * u + v * v));
    const t = Math.min(1, Math.max(0, z));
    const c = atas.map((a, j) => bawah[j] + (a - bawah[j]) * (0.35 + 0.65 * t));
    const m = new THREE.SpriteMaterial({ map: puffTex, color: lin(...c), transparent: true, depthWrite: false, fog: false, opacity: r(0.75, 1) });
    const s = new THREE.Sprite(m); s.position.set(u * 9 * uk, v * 4 * uk, z * 4.5 * uk); const sk = r(7, 13) * uk * (1 - 0.3 * Math.abs(u)); s.scale.set(sk, sk * 0.8, 1); s.material.rotation = r(0, 6.28); g.add(s);
  }
  AWAN3D.push({ g, fase: r(0, 6) }); return g;
}

// ---------------------------------------------------------------- pohon dan rumput sinematik (daun berlapis, batang berkulit kayu)
const daunTex = (() => kanvasTex(256, 256, (g, w, h) => {
  g.clearRect(0, 0, w, h); const r = acak(77);
  for (let i = 0; i < 34; i++) {
    const x = r(30, 226), y = r(30, 226), a = r(0, 6.28), L = r(26, 46), k = r(-30, 30);
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = `rgb(${70 + k},${130 + k},${50 + k * 0.5})`; g.beginPath(); g.ellipse(0, 0, L, L * 0.38, 0, 0, 6.3); g.fill();
    g.strokeStyle = `rgba(30,60,20,0.5)`; g.lineWidth = 2; g.beginPath(); g.moveTo(-L, 0); g.lineTo(L, 0); g.stroke();
    g.fillStyle = 'rgba(255,255,220,0.18)'; g.beginPath(); g.ellipse(-L * 0.2, -L * 0.1, L * 0.5, L * 0.12, 0, 0, 6.3); g.fill();
    g.restore();
  }
}, [1, 1]))();
const kulitKayuTex = (() => kanvasTex(256, 512, (g, w, h) => {
  const r = acak(5); g.fillStyle = '#4a3424'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { const x = r(0, w); g.strokeStyle = `rgba(${r(20, 40)},${r(12, 24)},${r(6, 14)},${r(0.4, 0.8)})`; g.lineWidth = r(2, 7); g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= h; y += 32) g.lineTo(x + r(-6, 6), y); g.stroke(); }
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r(110, 150)},${r(90, 120)},${r(70, 90)},${r(0.15, 0.35)})`; g.fillRect(r(0, w), r(0, h), r(3, 10), r(8, 30)); }
}, [2, 2]))();
const DAUN_M = new THREE.MeshStandardMaterial({ map: daunTex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.75 });
const KULIT_M = new THREE.MeshStandardMaterial({ map: kulitKayuTex, roughness: 0.95 });
const POHON3D = [];
function batangGeo(r0, r1, h, seed) {
  const geo = new THREE.CylinderGeometry(r1, r0, h, 12, 10, true); geo.rotateX(Math.PI / 2); geo.translate(0, 0, h / 2);
  const p = geo.attributes.position, r = acak(seed);
  const ph = [r(0, 6), r(0, 6)];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(y, x); const s = 1 + 0.12 * Math.sin(a * 5 + z * 3 + ph[0]) + 0.06 * Math.sin(z * 7 + ph[1]) + (z < 0.4 ? (0.4 - z) * 0.8 : 0); p.setXYZ(i, x * s + Math.sin(z * 1.3 + ph[0]) * 0.05 * z, y * s, z); }
  geo.computeVertexNormals(); return geo;
}
function pohon3d(induk, x, y, sk = 1, seed = 1, jenis = 'rimbun') {
  const r = acak(seed), g = grup([x, y, 0], induk, [0, 0, r(0, 6.28)]);
  const H = (jenis === 'tinggi' ? 4.2 : 3.0) * sk;
  const btg = new THREE.Mesh(batangGeo(0.32 * sk, 0.16 * sk, H, seed), KULIT_M); btg.castShadow = btg.receiveShadow = true; g.add(btg);
  const ujung = [];
  const nC = 5 + Math.floor(r(0, 3));
  for (let i = 0; i < nC; i++) {
    const a = i / nC * 6.28 + r(-0.3, 0.3), el = r(0.5, 0.95), L = r(1.0, 1.8) * sk, z0 = H * r(0.6, 0.9);
    const c = grup([0, 0, z0], g, [0, 0, a]); const cb = grup([0, 0, 0], c, [0, R(90 - el * 57), 0]);
    const m = new THREE.Mesh(batangGeo(0.11 * sk, 0.05 * sk, L, seed * 10 + i), KULIT_M); m.castShadow = true; cb.add(m);
    ujung.push([Math.cos(a) * Math.cos(el) * L, Math.sin(a) * Math.cos(el) * L, z0 + Math.sin(el) * L]);
  }
  ujung.push([0, 0, H + 0.4 * sk]);
  // daun: kartu daun berlapis membentuk gumpalan di ujung dahan
  const per = 120, N = ujung.length * per, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.75 * sk, 0.75 * sk), DAUN_M, N);
  const o = new THREE.Object3D(), col = new THREE.Color(); let n = 0;
  for (const [ux, uy, uz] of ujung) {
    const rad = r(0.9, 1.3) * sk;
    for (let i = 0; i < per; i++) {
      const u = r(0, 1), v = r(0, 1), th = 6.28 * u, ph = Math.acos(2 * v - 1), rr = rad * Math.cbrt(r(0.25, 1));
      o.position.set(ux + rr * Math.sin(ph) * Math.cos(th), uy + rr * Math.sin(ph) * Math.sin(th), uz + rr * Math.cos(ph) * 0.75);
      o.rotation.set(r(0, 6.28), r(0, 6.28), r(0, 6.28)); o.scale.setScalar(r(0.7, 1.25)); o.updateMatrix(); im.setMatrixAt(n, o.matrix);
      const tinggi = (o.position.z - uz) / rad; const k = 0.75 + 0.35 * tinggi + r(-0.12, 0.12);
      col.setRGB(k * r(0.85, 1.05), k, k * r(0.75, 0.95)); im.setColorAt(n, col); n++;
    }
  }
  im.castShadow = true; im.receiveShadow = true;
  const daun = grup([0, 0, 0], g); daun.add(im);
  POHON3D.push({ daun, fase: r(0, 6) }); return g;
}
// rumput helai sungguhan (instanced) di area tertentu
function rumput(induk, x0, x1, y0, y1, n, seed = 1, z = 0, hindar = null) {
  const geo = new THREE.PlaneGeometry(0.05, 0.32, 1, 3); geo.rotateX(Math.PI / 2); geo.translate(0, 0, 0.16);
  const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getZ(i) / 0.32; p.setX(i, p.getX(i) * (1 - t * 0.9)); p.setY(i, p.getY(i) + t * t * 0.05); }
  geo.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.8 });
  const im = new THREE.InstancedMesh(geo, m, n), o = new THREE.Object3D(), col = new THREE.Color(), r = acak(seed); let k = 0;
  for (let i = 0; i < n * 3 && k < n; i++) {
    const x = r(x0, x1), y = r(y0, y1); if (hindar && hindar(x, y)) continue;
    o.position.set(x, y, z); o.rotation.set(r(-0.25, 0.25), r(-0.25, 0.25), r(0, 6.28)); o.scale.set(1, 1, r(0.6, 1.5)); o.updateMatrix(); im.setMatrixAt(k, o.matrix);
    const g2 = r(0.75, 1.15); col.setRGB(0.32 * g2 * r(0.8, 1.2), 0.62 * g2, 0.22 * g2); im.setColorAt(k, col); k++;
  }
  im.count = k; im.receiveShadow = true; induk.add(im); return im;
}
const rumputTex = (rep, seed = 9) => kanvasTex(512, 512, (g, w, h) => {
  const r = acak(seed); g.fillStyle = '#4f8a36'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) { const k = r(-30, 30); g.fillStyle = `rgba(${70 + k},${130 + k},${45 + k * 0.4},${r(0.4, 0.9)})`; g.fillRect(r(0, w), r(0, h), r(1, 3), r(4, 10)); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${r(90, 120)},${r(80, 100)},${r(50, 70)},${r(0.12, 0.25)})`; g.beginPath(); g.ellipse(r(0, w), r(0, h), r(10, 40), r(8, 30), 0, 0, 6.3); g.fill(); }
}, rep);

// ---------------------------------------------------------------- baju baru: seragam sekolah putih-merah
function tulisan(at, zb) { papan('ARGATOON', '#ffffff', '#c81e2a', [0.36, 0.01, 0.1], [0.2, -D / 2 - 0.016, zb + 0.22], at, [0, 0, 0], 170, null); }
function kerah(at, zb) { for (const sx of [-1, 1]) kotak([0.22, 0.05, 0.12], [sx * 0.11, -D / 2 - 0.01, zb + H / 2 - 0.06], kain([0.98, 0.98, 0.96]), 0.015, at, [0, sx * R(-26), 0]); }
const PUTIH = () => kain([0.96, 0.96, 0.93]), MERAH = () => kain([0.75, 0.1, 0.13]);
const BAJU = {
  laki: (opsi = {}) => ({ baju: PUTIH(), manset: kain([0.92, 0.92, 0.9]), celana: MERAH(), celana_pendek: 0.55, rok: null, sepatu: polos([0.08, 0.08, 0.1], 0.4), sol: polos([1, 1, 1], 0.6), skala: 0.92,
    detail(at, zb) {
      kerah(at, zb);
      kotak([0.2, 0.02, 0.2], [0.2, -D / 2 - 0.008, zb + 0.18], kain([0.93, 0.93, 0.9]), 0.01, at);
      kotak([W + 0.01, D + 0.01, 0.07], [0, 0, zb - H / 2 + 0.035], polos([0.1, 0.1, 0.12], 0.5), 0.01, at);   // ikat pinggang
      kotak([0.12, 0.02, 0.08], [0, -D / 2 - 0.012, zb - H / 2 + 0.035], polos([0.85, 0.75, 0.35], 0.3, 0.8), 0.01, at);
      if (opsi.argatoon) tulisan(at, zb);
      if (opsi.tas) kotak([0.62, 0.28, 0.62], [0, D / 2 + 0.15, zb], polos(opsi.tas, 0.6), 0.12, at);
    },
    ...(opsi.topi ? { rambut: (kp, zk) => { const T = kain(opsi.topi); kotak([UKURAN.HW + 0.08, UKURAN.HD + 0.08, 0.22], [0, 0.02, zk + UKURAN.HH / 2 + 0.05], T, 0.1, kp); kotak([UKURAN.HW * 0.85, 0.34, 0.05], [0, -UKURAN.HD / 2 - 0.13, zk + UKURAN.HH / 2 - 0.03], T, 0.02, kp); } } : {}) }),
  perempuan: (opsi = {}) => ({ baju: PUTIH(), manset: kain([0.92, 0.92, 0.9]), rok: MERAH(), panjang_rok: 0.75, celana: null, sepatu: polos([0.08, 0.08, 0.1], 0.4), sol: polos([1, 1, 1], 0.6), skala: opsi.skala || 0.92,
    detail(at, zb) {
      kerah(at, zb);
      kotak([0.1, 0.03, 0.22], [0, -D / 2 - 0.02, zb + H / 2 - 0.2], kain([0.75, 0.1, 0.13]), 0.01, at, [0, R(45), 0]);
      if (opsi.tas) kotak([0.6, 0.26, 0.6], [0, D / 2 + 0.14, zb], polos(opsi.tas, 0.6), 0.12, at);
    },
    ...(opsi.bando ? { wajah: (kp, zk) => kotak([UKURAN.HW + 0.1, 0.1, 0.08], [0, -0.05, zk + UKURAN.HH / 2 + 0.02], polos(opsi.bando, 0.5), 0.03, kp) } : {}) }),
  kepsek: () => {
    const batik = kain([0.55, 0.25, 0.2]);
    return { baju: batik, lengan: batik, manset: kain([0.45, 0.2, 0.15]), rok: kain([0.15, 0.15, 0.2]), celana: null, sepatu: polos([0.2, 0.12, 0.08], 0.4),
      detail(at, zb) { for (let k = 0; k < 6; k++) kotak([0.08, 0.02, 0.08], [((k % 3) - 1) * 0.25, -D / 2 - 0.008, zb + 0.25 - Math.floor(k / 3) * 0.35], polos([0.95, 0.8, 0.4], 0.5), 0.02, at); } };
  },
};

// ================================================================ BANGUN DUNIA
const BOLA_Z = -90;
export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.0;
  const hemi = new THREE.HemisphereLight(lin(0.75, 0.82, 1), lin(0.4, 0.33, 0.25), 0.8); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.85, 0.65), 3.0); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 3; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.02;
  const isi = new THREE.DirectionalLight(lin(0.6, 0.7, 1), 0.5); S.add(isi);   // cahaya pantul biru dari sisi lain
  const langitTex = (a, b, c) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, a); gr.addColorStop(0.42, b); gr.addColorStop(0.52, c); gr.addColorStop(1, c); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { siang: langitTex('#3f86d8', '#a9d2f0', '#f3e2c4'), badai: langitTex('#2a2f3a', '#4b5361', '#5e6670'), pagi: langitTex('#4f9be6', '#bfe3fb', '#eaf6ff') };
  const KABUT = { siang: [0.93, 0.86, 0.74, 25, 140], badai: [0.36, 0.4, 0.46, 6, 46], pagi: [0.86, 0.92, 0.98, 30, 150] };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.siang, side: THREE.BackSide, depthWrite: false, fog: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; M.latarG.add(kubah);
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(7, 24, 12), new THREE.MeshBasicMaterial({ color: lin(1, 0.9, 0.65), fog: false })); M.latarG.add(matahari);
  const AWAN = grup([0, 0, 0]); M.latarG.add(AWAN); const AWM = polos([1, 1, 1], 0.95), AWG = new THREE.MeshBasicMaterial({ color: lin(0.2, 0.22, 0.27), fog: false });
  [[-60, 110, 45], [50, 130, 50], [100, 80, 38], [-110, 60, 34], [10, 160, 60], [-30, -120, 42], [-120, -40, 36], [120, -60, 40]].forEach(([x, y, z], i) => awanVolume(AWAN, [x, y, z], 1.6, i + 3));
  const BADAI = grup([0, 0, 0]); M.latarG.add(BADAI);
  for (let i = 0; i < 18; i++) { const a = i / 18 * 6.28; awanVolume(BADAI, [Math.cos(a) * 70, Math.sin(a) * 70, 26 + (i % 3) * 6], 2.0, i + 40, [0.55, 0.58, 0.64], [0.16, 0.18, 0.22], 40); }
  awanVolume(BADAI, [0, 0, 40], 4.5, 99, [0.4, 0.43, 0.5], [0.15, 0.17, 0.21], 60);
  const dunia = grup([0, 0, 0]);

  // ---------- tanah: sisi kiri (laki-laki) z 0, sisi kanan (perempuan) lebih rendah z -0.25
  const tanahM = bahan(rumputTex([30, 30], 9), 0.95), lapM = bahan(ubinTex([190, 175, 150], [10, 30], 5, 'kotak'), 0.9);
  kotak([200, 200, 0.2], [0, 0, -0.45], tanahM, 0, dunia);
  kotak([16, 36, 0.4], [-8.4, 2, -0.2], tanahM, 0.02, dunia);
  kotak([16, 36, 0.15], [8.4, 2, -0.33], tanahM, 0.02, dunia);
  kotak([3.2, 36, 0.05], [-2.0, 2, 0.01], lapM, 0.01, dunia);        // jalan setapak di kaki tembok sisi kiri
  kotak([3.2, 36, 0.05], [2.0, 2, -0.24], lapM, 0.01, dunia);
  const lapangan = kotak([9, 8, 0.03], [-9, -8, 0.015], bahan(kanvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5f9a3e'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 5; g.strokeRect(8, 8, w - 16, h - 16); g.beginPath(); g.arc(w / 2, h / 2, 34, 0, 6.3); g.stroke(); g.beginPath(); g.moveTo(w / 2, 8); g.lineTo(w / 2, h - 8); g.stroke(); }, [1, 1]), 0.9), 0.01, dunia);
  const rumputL = rumput(dunia, -16, -0.5, -16, 20, 26000, 3, 0, (x, y) => (x > -3.6) || (x > -13.5 && x < -4.5 && y > -12 && y < -4) || (x > -10.6 && x < -3.4 && y > 3.2 && y < 8.8));
  const rumputP = rumput(dunia, 0.5, 16, -16, 20, 22000, 4, -0.25, (x, y) => (x < 3.6) || (x > 3.4 && x < 10.6 && y > 3.2 && y < 8.8));
  rumput(dunia, -40, 40, 20.5, 23.5, 9000, 5, 0);
  // ---------- tembok tinggi balok batu di x = 0 (y -15 .. 15), tinggi 5.6
  const TINGGI = 5.6;
  const temG = grup([0, 0, 0], dunia);
  const tTex = batuTex([6, 1.2], 3, 0.35); tTex.center.set(0.5, 0.5); tTex.rotation = Math.PI / 2; const temM = bahan(tTex, 0.95);
  const tembok = kotak([0.8, 30, TINGGI + 0.25], [0, 0, (TINGGI + 0.25) / 2 - 0.25], temM, 0.03, temG);
  kotak([1.0, 30.2, 0.25], [0, 0, TINGGI + 0.12], bahan(batuTex([16, 0.4], 8, 0.6), 0.95), 0.05, temG);   // batu penutup
  const rb = acak(19), BALOK_M = polos([0.5, 0.48, 0.45], 0.95);
  for (let i = 0; i < 60; i++) { const sx = i % 2 ? 1 : -1; kotak([0.12, rb(0.9, 1.6), rb(0.4, 0.55)], [sx * 0.43, rb(-14.5, 14.5), rb(0.4, TINGGI - 0.3)], BALOK_M, 0.04, temG); }
  const LUMUT = polos([0.3, 0.45, 0.2], 0.95);
  for (let i = 0; i < 70; i++) { const sx = i % 2 ? 1 : -1; const y = rb(-14.8, 14.8); helai(temG, [sx * 0.42, y, rb(0, 1.2)], [sx * 0.2, 0, 1], rb(0.3, 1.1), 0.14, LUMUT, 0.3, 0.6); }
  // tanaman rambat menjuntai dari atas tembok
  for (let i = 0; i < 26; i++) { const sx = i % 2 ? 1 : -1, y = rb(-14, 14), L = rb(1.2, 3.2); for (let k = 0; k < 10; k++) bola([0.16, 0.06, 0.12], [sx * 0.44, y + Math.sin(k) * 0.12, TINGGI - k * L / 10], polos([0.22 + rb(0, 0.1), 0.45, 0.18], 0.8), temG).castShadow = false; }
  // runtuhan tembok (hari berikutnya): balok-balok di tanah
  const RUNTUH = grup([0, 0, 0], dunia); for (let i = 0; i < 40; i++) kotak([0.8, rb(0.9, 1.4), 0.5], [rb(-2.5, 2.5), rb(-12, 12), 0.25 + (i % 3) * 0.5], BALOK_M, 0.04, RUNTUH, [0, 0, R(rb(-30, 30))]);
  // taman bermain dari balok: tangga balok, menara kecil, jembatan, ayunan
  const TAMAN = grup([0, 0, 0], dunia);
  for (let i = 0; i < 4; i++) for (let j = 0; j <= i; j++) kotak([1.0, 1.4, 0.5], [-1.5 + i * 1.0, -4, 0.25 + j * 0.5], BALOK_M, 0.04, TAMAN);
  for (let i = 0; i < 4; i++) kotak([1.4, 1.4, 0.5], [2.4, -4, 0.25 + i * 0.5], BALOK_M, 0.04, TAMAN);
  kotak([0.3, 3.2, 0.12], [2.4, -1.6, 1.2], polos([1, 0.75, 0.2], 0.5), 0.04, TAMAN, [R(-25), 0, 0]);   // perosotan
  for (let i = 0; i < 5; i++) kotak([1.2, 0.9, 0.5], [0, 2 + i * 1.0, 0.25], BALOK_M, 0.04, TAMAN);
  for (const sx of [-1, 1]) kotak([0.25, 0.25, 2.6], [sx * 1.4, 9, 1.3], polos([0.85, 0.3, 0.25], 0.5), 0.04, TAMAN);
  kotak([3.0, 0.25, 0.25], [0, 9, 2.6], polos([0.85, 0.3, 0.25], 0.5), 0.04, TAMAN);
  const ayunan = grup([0, 9, 2.6], TAMAN); for (const sy of [-0.3, 0.3]) kotak([0.03, 0.03, 1.9], [0, sy, -0.95], polos([0.3, 0.3, 0.3], 0.5), 0, ayunan); kotak([0.4, 0.8, 0.06], [0, 0, -1.9], polos([0.2, 0.5, 0.9], 0.5), 0.02, ayunan);
  papan('TAMAN BERSAMA', '#2f7d4a', '#ffffff', [2.4, 0.05, 0.5], [0, -6, 1.6], TAMAN, [0, 0, 0], 120, '#ffd45a');
  kotak([0.12, 0.12, 1.6], [0, -5.95, 0.8], polos([0.45, 0.3, 0.18], 0.7), 0.02, TAMAN);
  const gedL = gedung(dunia, -10, 14.6, 11, 4, 0, 'SD ARGATOON'), gedP = gedung(dunia, 10, 14.6, 11, 4, 0, null); gedP.position.z = -0.25;
  // ---------- menara lonceng di ujung tembok
  const mnr = menara(dunia, 0, 16.6);
  // ---------- kelas terbuka (pendopo) dua sisi
  const kelasL = kelas(dunia, -7, 6, 0, 'KELAS 4 A'), kelasP = kelas(dunia, 7, 6, 180, 'KELAS 4 B'); kelasP.g.position.z = -0.25;
  const lampuL = lampu(kelasL.g, [0, 0, 3.0], [1, 0.75, 0.45], 0, 9), lampuP = lampu(kelasP.g, [0, 0, 3.0], [1, 0.75, 0.45], 0, 9);
  const lampuGantung = [kelasL.g, kelasP.g].map(gk => { const gg = grup([0.6, -0.9, 3.45], gk); kotak([0.02, 0.02, 0.5], [0, 0, -0.25], polos([0.2, 0.2, 0.2], 0.5), 0, gg); silinder([0.22, 0.22, 0.3], [0, 0, -0.6], new THREE.MeshStandardMaterial({ color: lin(1, 0.9, 0.7), transparent: true, opacity: 0.35, roughness: 0.1 }), gg, 0.02); api(gg, [0, 0, -0.68], 0.35); return gg; });
  // ---------- gawang, tali, pohon kelapa dan pohon rindang
  const gaw = grup([-13, -8, 0], dunia); for (const sy of [-1.3, 1.3]) kotak([0.1, 0.1, 1.6], [0, sy, 0.8], polos([0.95, 0.95, 0.95], 0.4), 0.02, gaw); kotak([0.1, 2.7, 0.1], [0, 0, 1.6], polos([0.95, 0.95, 0.95], 0.4), 0.02, gaw);
  const jaring = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.6, 1, 1), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.25, side: THREE.DoubleSide })); jaring.rotation.set(Math.PI / 2, Math.PI / 2, 0); jaring.position.set(-0.6, 0, 0.8); gaw.add(jaring);
  for (const [x, y, t, s] of [[-2.8, -11, 4.8, 1], [3.2, -7.5, 5.0, 2], [-3.2, 12.5, 4.6, 3], [3.4, -12.5, 4.7, 4]]) kelapa(dunia, x, y, t, s);
  for (const [x, y, s, n, j] of [[-17.5, 9, 1.2, 1, 'tinggi'], [-14, -1, 1.0, 2, 'rimbun'], [17.5, 9.5, 1.1, 3, 'tinggi'], [14, -12, 1.0, 4, 'rimbun'], [-12.5, -14, 1.0, 5, 'rimbun'], [12.5, -3, 1.0, 6, 'rimbun'],
    [-20, 6, 1.4, 7, 'tinggi'], [-22, -10, 1.3, 8, 'rimbun'], [20, 4, 1.4, 9, 'tinggi'], [21, -9, 1.2, 10, 'rimbun'], [-18, 19, 1.3, 11, 'tinggi'], [18, 20, 1.3, 12, 'tinggi'], [-8, 28, 1.5, 13, 'tinggi'], [6, 29, 1.4, 14, 'rimbun'], [-25, 25, 1.5, 15, 'tinggi'], [24, 27, 1.5, 16, 'tinggi']])
    pohon3d(dunia, x, y, s, n, j);
  const tali = grup([5.0, -6.5, 1.05], dunia); for (let n = 0; n <= 24; n++) { const y = -2.1 + n * 4.2 / 24; kotak([0.04, 0.2, 0.04], [0, y, -Math.sin(Math.PI * n / 24) * 1.05], polos([0.95, 0.3, 0.5], 0.5), 0.01, tali); }
  // ---------- pagar keliling dan gerbang perempuan yang macet
  pagarKeliling(dunia, -16, 16, -16, 20);
  const gerL = gerbang(dunia, -16, 2), gerP = gerbang(dunia, 16, 2); gerP.g.position.z = -0.25;
  // ---------- sungai di belakang sekolah dan kota di kejauhan
  const sungaiM = new THREE.MeshStandardMaterial({ color: lin(0.35, 0.45, 0.4), roughness: 0.15, metalness: 0.1 });
  const sungaiG = new THREE.PlaneGeometry(160, 6, 120, 8); const sungai = new THREE.Mesh(sungaiG, sungaiM); sungai.position.set(0, 26, -0.3); sungai.receiveShadow = true; dunia.add(sungai); const sAsal = sungaiG.attributes.position.array.slice();
  kotak([160, 1, 0.6], [0, 22.6, -0.1], polos([0.45, 0.36, 0.26], 0.95), 0.1, dunia);
  const rk = acak(55);
  for (let i = 0; i < 16; i++) { const x = -56 + i * 7.5 + rk(-2, 2), h = rk(3.2, 7.5); rumahKecil(dunia, x, rk(38, 52), rk(4, 6), rk(3.5, 5), h, [Math.round(rk(200, 245)), Math.round(rk(185, 230)), Math.round(rk(160, 210))], rk(-8, 8), i + 3); }
  papan('KOTA ARGATOON', '#c84a3a', '#ffffff', [6, 0.1, 1.4], [-12, 39, 9], dunia, [0, 0, 0], 150, '#ffd45a');
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28, d = rk(70, 95); bola([rk(16, 26), rk(16, 26), rk(6, 12)], [Math.cos(a) * d, Math.sin(a) * d, -2], polos([0.35 + rk(0, 0.1), 0.55, 0.32], 0.95), dunia).castShadow = false; }
  // ---------- air banjir: sisi perempuan naik lebih cepat
  const airM = new THREE.MeshStandardMaterial({ color: lin(0.42, 0.36, 0.26), roughness: 0.12, metalness: 0.05, transparent: true, opacity: 0.88 });
  const airGeo = (w, h) => new THREE.PlaneGeometry(w, h, 60, 60);
  const airP = new THREE.Mesh(airGeo(15.4, 36), airM); airP.position.set(8.4, 2, -0.3); airP.receiveShadow = true; dunia.add(airP);
  const airL = new THREE.Mesh(airGeo(15.4, 36), airM); airL.position.set(-8.4, 2, -0.1); dunia.add(airL);
  const airPA = airP.geometry.attributes.position.array.slice();
  // ---------- tangga dari meja dan bangku (dua sisi)
  const tgL = tangga(dunia, -1, 0, TINGGI), tgP = tangga(dunia, 1, -0.25, TINGGI);
  // ---------- hujan: garis air jatuh di sekitar kamera
  const NH = 5000, hujanGeo = new THREE.BufferGeometry(), hp = new Float32Array(NH * 6), rh = acak(8), hujanData = [];
  for (let i = 0; i < NH; i++) hujanData.push([rh(-14, 14), rh(-14, 14), rh(0, 16), rh(0.8, 1.2)]);
  hujanGeo.setAttribute('position', new THREE.BufferAttribute(hp, 3));
  const hujan = new THREE.LineSegments(hujanGeo, new THREE.LineBasicMaterial({ color: lin(0.75, 0.8, 0.88), transparent: true, opacity: 0.45 })); hujan.frustumCulled = false; S.add(hujan);
  const CIPRAT = []; for (let i = 0; i < 80; i++) { const o = new THREE.Mesh(new THREE.RingGeometry(0.02, 0.06, 12), new THREE.MeshBasicMaterial({ color: 0xdfe8f0, transparent: true, opacity: 0.6 })); o.visible = false; S.add(o); CIPRAT.push(o); }
  // ---------- bola, kertas, payung
  const bolaPesan = bola([0.2, 0.2, 0.2], [0, 0, 0], new THREE.MeshStandardMaterial({ map: bolaTex('TENDANGANMU|KEREN!|- LALA'), roughness: 0.5 }), S);
  const bolaPolos = bola([0.2, 0.2, 0.2], [0, 0, 0], new THREE.MeshStandardMaterial({ map: bolaTex(), roughness: 0.5 }), S);
  const kertas = (jenis) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.52), new THREE.MeshStandardMaterial({ map: kertasTex(jenis), roughness: 0.9, side: THREE.DoubleSide })); m.rotation.x = Math.PI / 2; return m; };
  const kNaga = kertas('naga'), kKupu = kertas('kupu'), kTebak = kertas('tebak');
  const pensil = kotak([0.03, 0.03, 0.3], [0, 0, 0], polos([1, 0.8, 0.2], 0.5), 0.005, S);

  // ---------------------------------------------------------------- tokoh: 5 anak laki-laki, 5 anak perempuan, Bu Kepala Sekolah
  const P = (nama, id, posisi, putar, pakaian) => buatTokoh(nama, { id, posisi, putar, pakaian });
  const arga = P('arga', 'arga', [-5, -3], 90, BAJU.laki({ argatoon: true, tas: [1, 0.55, 0.15] }));
  const raka = P('dodi', 'raka', [-5.5, -1.5], 90, BAJU.laki({ topi: [0.2, 0.5, 0.95] }));
  const dodi = P('dodi', 'dodi', [-4, -3], 90, BAJU.laki({ tas: [0.3, 0.7, 0.4] }));
  const b1 = P('arga', 'b1', [-6.5, -3.5], 90, BAJU.laki({ topi: [0.95, 0.6, 0.15] }));
  const b2 = P('dodi', 'b2', [-6.5, -2], 90, BAJU.laki({ tas: [0.5, 0.35, 0.8] }));
  const lala = P('lala', 'lala', [5, -3], -90, BAJU.perempuan({ tas: [0.95, 0.45, 0.65] }));
  const sari = P('nayla', 'sari', [5.5, -1.5], -90, BAJU.perempuan({ bando: [0.3, 0.6, 1], skala: 0.88 }));
  const g1 = P('nayla', 'g1', [4, -3], -90, BAJU.perempuan({ bando: [1, 0.8, 0.2], skala: 0.86 }));
  const g2 = P('lala', 'g2', [6.5, -3.5], -90, BAJU.perempuan({ tas: [0.4, 0.75, 0.9] }));
  const g3 = P('nayla', 'g3', [6.5, -2], -90, BAJU.perempuan({ bando: [0.9, 0.3, 0.4], skala: 0.86 }));
  const kepsek = P('buwati', 'kepsek', [-5, -12], 0, BAJU.kepsek());
  const LAKI = [arga, raka, dodi, b1, b2], PEREMPUAN = [lala, sari, g1, g2, g3], ANAK = [...LAKI, ...PEREMPUAN];
  const payung = grup([0, 0, 0], kepsek.siku[1]); kerucut(1.0, 0.05, 0.45, [0, -0.1, -1.3], polos([0.15, 0.3, 0.6], 0.5), payung).rotation.x = Math.PI; kotak([0.03, 0.03, 1.2], [0, -0.1, -0.75], polos([0.2, 0.2, 0.2], 0.5), 0, payung);
  payung.rotation.x = Math.PI;
  const tangan = (r, k) => grup([0, -0.05, -0.62], r.siku[k]);
  const tArga = tangan(arga, 1), tLala = tangan(lala, 1), tRaka = tangan(raka, 1), tSari = tangan(sari, 1);
  const balokDiBawa = LAKI.concat(PEREMPUAN).map((r, i) => { const b = kotak([0.7, 0.45, 0.35], [0, -0.45, -0.1], BALOK_M, 0.04, tangan(r, i % 2)); b.visible = false; return b; });

  // ---------------------------------------------------------------- gerak per shot
  const f = F;
  const muncul = (r, k, pos, put, d = 0) => r.gerak.pindah(f[k][0] + d, f[k][0] + d, pos).putar_ke(f[k][0] + d, f[k][0] + d, put);
  const turun = (r, k) => r.gerak.lengan_ke(0, f[k][0], f[k][0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(1, f[k][0], f[k][0] + 1, { bahu_x: -6, siku: -10 });
  // s02 dua barisan anak berjalan di dua sisi tembok
  LAKI.forEach((r, i) => r.gerak.jalan(f.s02[0], f.s02[1], [-3.2 - (i % 2) * 1.2, -11 + i * 1.6], [-3.2 - (i % 2) * 1.2, -8 + i * 1.6]));
  PEREMPUAN.forEach((r, i) => r.gerak.jalan(f.s02[0], f.s02[1], [3.2 + (i % 2) * 1.2, -11 + i * 1.6], [3.2 + (i % 2) * 1.2, -8 + i * 1.6]));
  // s07 laki-laki belajar dan makan di kelas kiri (meja kelas: lokal x -1.6, 0.2, 2.0; y -1.3, 1.1; kursi di +0.75)
  const kursiL = [[-7 - 1.6 + 0.75, 6 - 1.3], [-7 + 0.2 + 0.75, 6 - 1.3], [-7 + 2.0 + 0.75, 6 - 1.3], [-7 - 1.6 + 0.75, 6 + 1.1], [-7 + 0.2 + 0.75, 6 + 1.1]];
  const kursiP = kursiL.map(([x, y]) => [-x, 12 - y]);
  LAKI.forEach((r, i) => { muncul(r, 's07', kursiL[i], -90); r.gerak.duduk_di(f.s07[0], f.s07[0] + 1, 0.75).toleh(f.s07[0] + 10 + i * 5, f.s07[0] + 30 + i * 5, { z: (i % 2 ? 20 : -15) }).lengan_ke(1, f.s07[0], f.s07[0] + 1, { bahu_x: -60, siku: -50 }); r.gerak.gestur(0, [f.s07[0] + 40 + i * 6], 18); });
  PEREMPUAN.forEach((r, i) => { muncul(r, 's09', kursiP[i], 90); r.gerak.duduk_di(f.s09[0], f.s09[0] + 1, 0.75).toleh(f.s09[0] + 8 + i * 5, f.s09[0] + 28 + i * 5, { z: (i % 2 ? -20 : 15) }).lengan_ke(1, f.s09[0], f.s09[0] + 1, { bahu_x: -60, siku: -50 }); r.gerak.gestur(0, [f.s09[0] + 40 + i * 6], 18); });
  // s08 sepak bola (laki-laki) ; s10 lompat tali (perempuan)
  LAKI.forEach((r, i) => { r.gerak.berdiri(f.s08[0], f.s08[0] + 1); turun(r, 's08'); const a = [-12 + i * 1.5, -10 + (i % 3) * 2]; r.gerak.jalan(f.s08[0], f.s08[1], a, [a[0] + 1.6, a[1] + (i % 2 ? 1.2 : -1.0)], { langkah: 12, ayun: 30 }); });
  PEREMPUAN.forEach((r, i) => { r.gerak.berdiri(f.s10[0], f.s10[0] + 1); turun(r, 's10'); });
  muncul(sari, 's10', [5.0, -8.6], 0); muncul(g1, 's10', [5.0, -4.4], 180); muncul(lala, 's10', [5.0, -6.5], 90); muncul(g2, 's10', [7.2, -5.2], -120); muncul(g3, 's10', [7.4, -7.6], -60);
  for (const r of [sari, g1]) r.gerak.lengan_ke(1, f.s10[0], f.s10[0] + 1, { bahu_x: -40, siku: -30 });
  for (let k = 0; k < 8; k++) g2.gerak.gestur(1, [f.s10[0] + k * 13], 14);
  // s11 Raka dan Sari bersandar di tembok, saling mendengar
  LAKI.forEach(r => r.gerak.berdiri(f.s11[0], f.s11[0] + 1)); turun(raka, 's11'); turun(sari, 's11');
  muncul(raka, 's11', [-0.95, -3], 90); muncul(sari, 's11', [0.95, -3.3], -90);
  raka.gerak.toleh(f.s11[0], f.s11[0] + 10, { z: -50, x: 5 }); sari.gerak.toleh(f.s11[0], f.s11[0] + 10, { z: 50, x: 5 });
  raka.gerak.lengan_ke(1, f.s11[0], f.s11[0] + 10, { bahu_x: -100, bahu_y: -20, siku: -40 }); sari.gerak.lengan_ke(0, f.s11[0], f.s11[0] + 10, { bahu_x: -100, bahu_y: 20, siku: -40 });
  // s13-s17: Dodi menendang bola, bola melambung melewati tembok
  muncul(dodi, 's13', [-4.6, -3], 70); turun(dodi, 's13'); dodi.gerak.toleh(f.s13[0], f.s13[0] + 1, { x: 10, z: 0 });
  muncul(arga, 's13', [-6.2, -4.2], 60); muncul(raka, 's13', [-6.3, -1.8], 110); muncul(b1, 's13', [-7.5, -3.2], 80); muncul(b2, 's13', [-7.6, -1.8], 100);
  for (const r of [arga, raka, b1, b2]) { turun(r, 's13'); r.gerak.toleh(f.s14[0], f.s14[0] + 10, { x: 35 }); }
  PEREMPUAN.forEach((r, i) => { turun(r, 's15'); muncul(r, 's15', [[3.4, -2.0], [5.2, -0.6], [4.6, -3.8], [6.4, -2.6], [5.6, -4.6]][i], [-120, -160, -60, -100, -80][i]); r.gerak.toleh(f.s15[0], f.s15[0] + 12, { x: 30 }).toleh(f.s15[0] + 25, f.s15[0] + 45, { x: -10 }); });
  for (const r of LAKI) r.gerak.toleh(f.s16[0], f.s16[0] + 5, { x: 30, z: 0 });
  // s18-s24 bola kembali, Lala, saling pandang, tertawa, melempar
  muncul(lala, 's20', [2.2, -1.2], -20); turun(lala, 's20'); lala.gerak.toleh(f.s20[0], f.s20[0] + 1, { x: 25 }).lengan_ke(0, f.s20[0] + 4, f.s20[0] + 14, { bahu_x: -150, bahu_y: 20, siku: -15 });
  muncul(arga, 's21', [-4.6, -2.5], 90); muncul(raka, 's21', [-3.6, -1.5], -15); muncul(dodi, 's21', [-3.5, -3.5], -165);
  arga.gerak.toleh(f.s21[0], f.s21[0] + 10, { z: 25 }).toleh(f.s21[0] + 30, f.s21[0] + 45, { z: -25 }); raka.gerak.toleh(f.s21[0], f.s21[0] + 10, { z: -20 }); dodi.gerak.toleh(f.s21[0] + 15, f.s21[0] + 25, { z: 20 });
  for (const r of [arga, raka, dodi]) for (let k = 0; k < 4; k++) r.gerak.angguk(f.s22[0] + 5 + k * 11, 7, 12);
  arga.gerak.lengan_ke(1, f.s23[0], f.s23[0] + 15, { bahu_x: -170, bahu_y: -10, siku: -60 }).lengan_ke(1, f.s23[0] + 18, f.s23[0] + 24, { bahu_x: -140, bahu_y: -10, siku: -5 });
  // s26 laki-laki membaca gambar naga ; s27 Sari menggambar ; s28-29 kertas kupu-kupu
  muncul(arga, 's26', [-4.2, -2.6], 0); muncul(raka, 's26', [-4.8, -2.2], 30); muncul(dodi, 's26', [-3.6, -2.2], -30); muncul(b1, 's26', [-5.3, -3.0], 60);
  arga.gerak.lengan_ke(1, f.s26[0], f.s26[0] + 1, { bahu_x: -75, bahu_y: -20, siku: -40 }).lengan_ke(0, f.s26[0], f.s26[0] + 1, { bahu_x: -75, bahu_y: 20, siku: -40 }).toleh(f.s26[0], f.s26[0] + 1, { x: -25 });
  for (const r of [raka, dodi, b1]) r.gerak.toleh(f.s26[0], f.s26[0] + 1, { x: -30 });
  muncul(sari, 's27', kursiP[1], 90); sari.gerak.duduk_di(f.s27[0], f.s27[0] + 1, 0.75).lengan_ke(1, f.s27[0], f.s27[0] + 1, { bahu_x: -55, siku: -60 }).toleh(f.s27[0], f.s27[0] + 1, { x: -30 });
  for (let k = 0; k < 6; k++) sari.gerak.gestur(1, [f.s27[0] + k * 14], 8);
  sari.gerak.berdiri(f.s28[0], f.s28[0] + 1);
  muncul(lala, 's28', [4.2, -2.4], 0); muncul(sari, 's28', [4.8, -2.1], -30); muncul(g1, 's28', [3.6, -2.0], 30);
  lala.gerak.lengan_ke(1, f.s28[0], f.s28[0] + 1, { bahu_x: -75, bahu_y: -20, siku: -40 }).lengan_ke(0, f.s28[0], f.s28[0] + 1, { bahu_x: -75, bahu_y: 20, siku: -40 }).toleh(f.s28[0], f.s28[0] + 1, { x: -25 });
  for (const r of [sari, g1]) r.gerak.toleh(f.s28[0], f.s28[0] + 1, { x: -30 }); for (let k = 0; k < 4; k++) lala.gerak.angguk(f.s28[0] + 30 + k * 10, 6, 10);
  muncul(raka, 's29', [-4.0, -2.4], 0); turun(raka, 's29'); raka.gerak.lengan_ke(0, f.s29[0], f.s29[0] + 1, { bahu_x: -75, bahu_y: 10, siku: -40 }).lengan_ke(1, f.s29[0] + 5, f.s29[0] + 15, { bahu_x: -165, bahu_y: -30, siku: -90 }).toleh(f.s29[0], f.s29[0] + 1, { x: -10, z: 15 });
  for (let k = 0; k < 4; k++) raka.gerak.gestur(1, [f.s29[0] + 18 + k * 14], 12);
  // s31 hujan: anak-anak berlari ke kelas
  LAKI.forEach((r, i) => { turun(r, 's31'); r.gerak.jalan(f.s31[0], f.s31[1], [-4 - i * 0.6, -4 + i * 0.5], [-6 - i * 0.6, 2 + i * 0.6], { langkah: 11, ayun: 35 }); r.gerak.lengan_ke(1, f.s31[0], f.s31[0] + 5, { bahu_x: -170, siku: -120 }); });
  // s34 perempuan berdiri di atas bangku, air naik ; s35 mendorong gerbang
  PEREMPUAN.forEach((r, i) => { muncul(r, 's34', kursiP[i], 90); turun(r, 's34'); r.gerak.toleh(f.s34[0] + i * 4, f.s34[0] + 15 + i * 4, { x: 25, z: (i - 2) * 12 }); });
  PEREMPUAN.forEach((r, i) => { muncul(r, 's35', [14.8, 0.6 + i * 0.7], 90); r.gerak.lengan_ke(0, f.s35[0], f.s35[0] + 8, { bahu_x: -90, siku: -20 }).lengan_ke(1, f.s35[0], f.s35[0] + 8, { bahu_x: -90, siku: -20 }); for (let k = 0; k < 5; k++) r.gerak.gestur(k % 2, [f.s35[0] + 10 + k * 18 + i * 3], 14); });
  // s36-s40 laki-laki di kelas: mendengar, Raka di kaki tembok, Arga menemukan ide
  LAKI.forEach((r, i) => { turun(r, 's36'); muncul(r, 's36', [-5.4 + (i % 3) * 0.8, 4.4 + Math.floor(i / 3) * 1.1], -90); r.gerak.putar_ke(f.s36[0] + 10 + i * 4, f.s36[0] + 30 + i * 4, 90).toleh(f.s36[0] + 30, f.s36[0] + 40, { x: 10 }); });
  muncul(raka, 's37', [-1.8, -0.7], 40); turun(raka, 's37'); raka.gerak.toleh(f.s37[0], f.s37[0] + 15, { x: 40, z: 10 }).lengan_ke(1, f.s37[0] + 40, f.s37[0] + 50, { bahu_x: -90, bahu_y: -40, siku: -30 });
  muncul(arga, 's38', [-6.2, 4.6], -90); turun(arga, 's38'); arga.gerak.toleh(f.s38[0], f.s38[0] + 20, { z: -40 }).toleh(f.s38[0] + 40, f.s38[0] + 60, { z: 40 }).toleh(f.s38[0] + 80, f.s38[0] + 100, { z: 0 });
  muncul(arga, 's39', [-5.2, 4.6], 90); arga.gerak.lengan_ke(1, f.s39[0] + 3, f.s39[0] + 12, { bahu_x: -150, bahu_y: -10, siku: -20 }).toleh(f.s39[0], f.s39[0] + 1, { z: 0, x: 0 });
  LAKI.forEach((r, i) => { turun(r, 's40'); muncul(r, 's40', [[-6.8, -1.6], [-6.4, 1.6], [-7.6, 0.2], [-4.5, 1.6], [-4.5, -1.6]][i], [90, 110, 80, 160, 20][i]); r.gerak.lengan_ke(0, f.s40[0] + i * 3, f.s40[0] + 10 + i * 3, { bahu_x: -80, siku: -30 }).lengan_ke(1, f.s40[0] + i * 3, f.s40[0] + 10 + i * 3, { bahu_x: -80, siku: -30 }); });
  // s41 Lala di kaki tembok ; s42 perempuan menumpuk
  muncul(lala, 's41', [1.0, -0.8], -90); turun(lala, 's41'); lala.gerak.toleh(f.s41[0], f.s41[0] + 15, { z: 60, x: 10 }).lengan_ke(0, f.s41[0], f.s41[0] + 10, { bahu_x: -100, bahu_y: 20, siku: -40 });
  PEREMPUAN.forEach((r, i) => { turun(r, 's42'); muncul(r, 's42', [[6.8, -1.6], [6.4, 1.6], [7.6, 0.2], [4.5, 1.6], [4.5, -1.6]][i], [-90, -110, -80, -160, -20][i]); r.gerak.lengan_ke(0, f.s42[0] + i * 3, f.s42[0] + 10 + i * 3, { bahu_x: -80, siku: -30 }).lengan_ke(1, f.s42[0] + i * 3, f.s42[0] + 10 + i * 3, { bahu_x: -80, siku: -30 }); });
  // s44-s47 di puncak tembok: Arga dan Lala bertatap muka, tertawa
  const TP = TINGGI;
  for (const r of ANAK) turun(r, 's43');
  muncul(arga, 's44', [-0.75, 0.3], 90); muncul(lala, 's44', [0.75, 0.3], -90); muncul(raka, 's44', [-1.6, 0.9], 90); muncul(sari, 's44', [1.6, -0.4], -90);
  muncul(dodi, 's44', [-2.4, -0.4], 90); muncul(g1, 's44', [2.4, 0.8], -90);
  arga.gerak.toleh(f.s44[0], f.s44[0] + 1, { x: 0, z: 0 }); lala.gerak.toleh(f.s44[0], f.s44[0] + 1, { x: 0, z: 0 });
  raka.gerak.lengan_ke(1, f.s46[0] + 5, f.s46[0] + 15, { bahu_x: -165, bahu_y: -30, siku: -90 }).toleh(f.s46[0], f.s46[0] + 10, { x: -15, z: 20 });
  for (const r of [arga, lala, raka, sari, dodi, g1]) for (let k = 0; k < 5; k++) r.gerak.angguk(f.s47[0] + 4 + k * 12 + (r === lala ? 3 : 0), 8, 12);
  // s48-s50 menyeberang dan memegangi tangga
  muncul(dodi, 's49', [-6.3, -1.5], 90); muncul(b1, 's49', [-6.3, 1.5], 90); muncul(b2, 's49', [-5.2, -1.4], 60);
  for (const r of [dodi, b1, b2]) r.gerak.lengan_ke(0, f.s49[0], f.s49[0] + 6, { bahu_x: -80, siku: -20 }).lengan_ke(1, f.s49[0], f.s49[0] + 6, { bahu_x: -80, siku: -20 }).toleh(f.s49[0], f.s49[0] + 1, { x: 30 });
  // s51 semua berteduh di kelas kiri
  ANAK.forEach((r, i) => { turun(r, 's51'); muncul(r, 's51', [-8.8 + (i % 5) * 1.0, 4.9 + Math.floor(i / 5) * 1.3], i % 2 ? 80 : 100); r.gerak.toleh(f.s51[0] + i * 3, f.s51[0] + 20 + i * 3, { z: (i % 3 - 1) * 25 }); });
  // s52-s55 Bu Kepala Sekolah datang dengan payung
  kepsek.gerak.lengan_ke(1, 1, 2, { bahu_x: -60, bahu_y: -10, siku: -60 });
  kepsek.gerak.jalan(f.s52[0], f.s52[1] - 20, [-6.5, -9], [-5.4, -4.8], { langkah: 24, ayun: 10 }).toleh(f.s52[1] - 30, f.s52[1] - 10, { x: 35 });
  muncul(kepsek, 's53', [-5.4, -4.8], 20); kepsek.gerak.toleh(f.s53[0], f.s53[0] + 1, { x: 30 }).toleh(f.s53[0] + 40, f.s53[0] + 60, { x: 0 });
  muncul(kepsek, 's54', [-4.6, 5.6], -90); kepsek.gerak.toleh(f.s54[0], f.s54[0] + 1, { x: 0, z: 0 }).lengan_ke(0, f.s54[0] + 10, f.s54[0] + 20, { bahu_x: -50, bahu_y: 20, siku: -40 }).gestur(0, [f.s54[0] + 40, f.s54[0] + 80], 16);
  ANAK.forEach((r, i) => { muncul(r, 's54', [-7.4 - (i % 4) * 0.75, 4.4 + Math.floor(i / 4) * 1.1 + (i % 2) * 0.2], 90); r.gerak.toleh(f.s54[0], f.s54[0] + 1, { x: 0, z: 0 }); });
  for (const r of ANAK) for (let k = 0; k < 2; k++) r.gerak.angguk(f.s55[0] + 10 + k * 20 + ANAK.indexOf(r) * 2, 10, 10);
  // s56 besoknya: membongkar tembok bersama, membawa balok
  ANAK.forEach((r, i) => { turun(r, 's56'); const a = [-3.2 + (i % 2) * 6.4 - (i % 2 ? 0 : 0), -8 + i * 1.4]; r.gerak.jalan(f.s56[0], f.s56[1], a, [a[0] + (i % 2 ? 1.6 : -1.6), a[1] + 0.6], { langkah: 18, ayun: 6 }); r.gerak.lengan_ke(0, f.s56[0], f.s56[0] + 1, { bahu_x: -70, siku: -50 }).lengan_ke(1, f.s56[0], f.s56[0] + 1, { bahu_x: -70, siku: -50 }); });
  // s57 taman bermain ; s58 bermain bola bersama
  ANAK.forEach((r, i) => { turun(r, 's57'); muncul(r, 's57', [[-1.5, -3.2], [-0.5, -4.8], [0.5, -3.0], [2.4, -5.0], [1.2, -6.0], [0, 3.0], [0.4, 4.2], [-0.6, 5.4], [1.0, 8.2], [-1.2, 7.4]][i], [0, 20, -20, 0, 30, 180, 160, 200, 90, -90][i]); r.gerak.lengan_ke(1, f.s57[0] + i * 3, f.s57[0] + 10 + i * 3, { bahu_x: -150, siku: -10 }); });
  ANAK.forEach((r, i) => { turun(r, 's58'); const a = [-6 + (i % 5) * 3, -10 + Math.floor(i / 5) * 3.5]; r.gerak.jalan(f.s58[0], f.s58[1], a, [a[0] + (i % 2 ? 2.0 : -1.6), a[1] + (i % 3) * 0.8 + 0.6], { langkah: 11, ayun: 32 }); });
  ANAK.forEach((r, i) => { turun(r, 's59'); muncul(r, 's59', [-4 + i * 0.9, -3 + (i % 2) * 0.8], 0); r.gerak.lengan_ke(1, f.s59[0] + i * 4, f.s59[0] + 12 + i * 4, { bahu_x: -165, siku: -10 }); for (let k = 0; k < 4; k++) r.gerak.gestur(1, [f.s59[0] + 30 + k * 22 + i * 2], 18); });

  // ---------------------------------------------------------------- kamera per shot: lapisan depan-tengah-belakang, gerak pelan, fokus tajam pada sasaran
  const K = {
    s01: [[-26, -30, 24], [0, 2, 2], 24, [-22, -26, 20], [0, 2, 2.5]],
    s02: [[0, -15.2, 8.2], [0, -1, 1.4], 24, [0, -14.6, 7.6], [0, 0, 1.6]],
    s03: [[-1.6, -6, 1.2], [-0.4, -3, 1.6], 30, [-1.5, -5.6, 1.5], [-0.4, -3, 3.2]],
    s04: [[-7, -15, 0.8], [-1.5, -10, 4.4], 24, [-6.6, -14.6, 0.9], [-1.5, -10, 5.2]],
    s05: [[-2.2, 3, 1.6], [-0.4, 5.5, 1.4], 30, [-1.9, 3.6, 1.6], [-0.4, 5.5, 1.5]],
    s06: [[-2.6, -8, 0.6], [0, -4, 6.2], 26, [-2.4, -7, 0.7], [0, -2, 6.4]],
    s07: [[-10.0, 7.4, 3.1], [-6.4, 5.6, 1.0], 22, [-9.9, 6.8, 3.0], [-6.4, 5.6, 1.0]],
    s08: [[-6, -14, 1.2], [-10.5, -8, 1.0], 26, [-7, -13.5, 1.2], [-9.5, -8, 1.0]],
    s09: [[10.0, 4.6, 3.1], [6.4, 6.4, 0.8], 22, [9.9, 5.2, 3.0], [6.4, 6.4, 0.8]],
    s10: [[9.0, -11.5, 1.4], [5.2, -6.5, 1.2], 26, [9.4, -10.8, 1.4], [5.2, -6.5, 1.2]],
    s11: [[0, -9.5, 9.8], [0, -3.1, 0.8], 22, [0, -9.0, 9.4], [0, -3.1, 0.9]],
    s12: [[1.8, 9.2, 0.9], [0, 16.6, 9.5], 24, [1.6, 9.7, 1.0], [0, 16.6, 9.9]],
    s13: [[-2.8, -6.0, 0.9], [-4.4, -3, 1.1], 26, [-2.9, -5.8, 0.9], [-4.4, -3, 1.2]],
    s14: { benda: bolaPolos, rel: [-3.0, -4.6, -1.4], lensa: 26 },
    s15: [[2.4, -6.4, 1.0], [4.8, -2.2, 1.1], 26, [2.6, -6.0, 1.0], [4.8, -2.2, 1.0]],
    s16: [[-1.8, -2.6, 1.6], [-6.0, -3.2, 1.7], 30, [-1.9, -2.4, 1.6], [-6.0, -3.2, 1.7]],
    s17: [[-11, -6, 0.7], [-0.4, -2.5, 4.0], 24, [-10.6, -5.6, 0.8], [-0.4, -2.5, 4.2]],
    s18: [[-9.8, -6.8, 1.0], [-1.0, -2.2, 4.6], 24, [-9.6, -6.6, 1.0], [-2.0, -2.4, 3.6]],
    s19: { benda: bolaPesan, rel: [0.05, -0.95, 0.14], lensa: 34 },
    s20: [[1.2, -4.2, 1.5], [2.2, -1.2, 1.8], 30, [1.25, -4.0, 1.5], [2.2, -1.2, 1.8]],
    s21: [[-1.5, -2.1, 2.2], [-4.0, -2.5, 1.8], 24, [-1.6, -1.9, 2.2], [-4.0, -2.5, 1.8]],
    s22: [[-2.0, -2.3, 2.0], [-4.0, -2.5, 1.9], 28, [-2.05, -2.2, 2.0], [-4.0, -2.5, 1.9]],
    s23: [[-6.8, -5.8, 1.0], [-3.4, -2.0, 3.4], 24, [-6.6, -5.6, 1.0], [-2.4, -2.0, 4.6]],
    s24: [[0, -13, 2.0], [0, -2, 4.4], 26, [0.6, -12, 2.2], [0, -2, 4.6]],
    s25: { benda: kTebak, rel: [0.1, -0.55, 0.25], lensa: 34 },
    s26: [[-4.0, -6.4, 2.0], [-4.3, -2.4, 1.7], 26, [-4.0, -6.0, 2.0], [-4.3, -2.4, 1.7]],
    s27: [[8.8, 6.2, 2.3], [6.3, 7.3, 1.2], 28, [8.7, 6.4, 2.25], [6.3, 7.3, 1.2]],
    s28: [[4.2, -6.4, 2.0], [4.2, -2.4, 1.6], 26, [4.2, -6.0, 2.0], [4.2, -2.4, 1.6]],
    s29: [[-3.4, -5.8, 2.0], [-4.0, -2.4, 2.0], 28, [-3.45, -5.5, 2.0], [-4.0, -2.4, 2.0]],
    s30: [[-14, -18, 9], [0, 6, 6], 24, [-13, -17, 9.5], [0, 6, 7]],
    s31: [[-3.2, -6.6, 0.4], [-5, 1, 1.4], 24, [-3.4, -6.2, 0.45], [-6, 3, 1.4]],
    s32: [[4, 17.5, 3.4], [-2, 26, 0.0], 24, [3.6, 18, 3.5], [-2, 26, 0.2]],
    s33: [[13, 18, 1.4], [7, 10, 0.0], 24, [12.6, 17.4, 1.4], [7, 9, 0.0]],
    s34: [[10.2, 8.8, 2.4], [6.6, 6.0, 1.5], 22, [10.0, 8.6, 2.4], [6.6, 6.0, 1.6]],
    s35: [[19.8, 3.0, 1.9], [15.2, 2.0, 1.4], 26, [19.6, 2.9, 1.9], [15.2, 2.0, 1.4]],
    s36: [[-1.4, 2.8, 2.2], [-4.8, 5.0, 1.7], 24, [-1.5, 3.1, 2.2], [-4.8, 5.0, 1.7]],
    s37: [[-0.7, -4.4, 1.4], [-1.7, -0.6, 2.6], 22, [-0.75, -4.2, 1.4], [-1.6, -0.5, 3.2]],
    s38: [[-9.3, 5.4, 2.3], [-6.2, 4.6, 1.8], 24, [-9.2, 5.2, 2.3], [-6.2, 4.6, 1.8]],
    s39: [[-3.9, 4.4, 2.0], [-5.2, 4.6, 2.0], 36, [-4.0, 4.45, 2.0], [-5.2, 4.6, 2.0]],
    s40: [[-9.6, -4.4, 2.4], [-2.6, 0, 2.6], 24, [-9.2, -4.0, 2.6], [-2.6, 0, 3.2]],
    s41: [[1.1, -4.2, 1.7], [0.9, -0.8, 1.8], 30, [1.15, -4.0, 1.7], [0.9, -0.8, 1.8]],
    s42: [[9.6, -4.4, 2.4], [2.6, 0, 2.4], 24, [9.2, -4.0, 2.6], [2.6, 0, 3.0]],
    s43: [[0, -11, 2.5], [0, 0, 3.6], 24, [0, -10, 3.2], [0, 0, 4.2]],
    s44: [[0, -2.8, 7.4], [0, 0.3, 7.2], 26, [0, -2.6, 7.4], [0, 0.3, 7.2]],
    s45: [[-1.6, -1.3, 7.7], [0.75, 0.3, 7.3], 32, [-1.55, -1.25, 7.7], [0.75, 0.3, 7.3]],
    s46: [[-0.4, 2.6, 6.9], [-1.6, 0.9, 6.5], 28, [-0.45, 2.5, 6.9], [-1.6, 0.9, 6.5]],
    s47: [[0, -6.4, 7.4], [0, 0.3, 6.0], 24, [0, -6.0, 7.2], [0, 0.3, 6.1]],
    s48: [[-3.6, -5.4, 4.2], [0, 0.5, 5.8], 24, [-3.4, -5.0, 4.3], [0, 0.5, 5.8]],
    s49: [[-10.5, -5.5, 1.6], [-4.5, 0, 3.0], 24, [-10.3, -5.3, 1.6], [-4.5, 0, 3.2]],
    s50: [[-2.8, -4.4, 5.4], [0.1, -0.2, 6.6], 24, [-2.7, -4.2, 5.4], [-0.1, -0.2, 6.6]],
    s51: [[-4.4, 2.6, 1.9], [-7.2, 5.6, 1.6], 26, [-4.6, 2.9, 1.9], [-7.2, 5.6, 1.6]],
    s52: [[-6.4, -10.8, 1.9], [-4.0, -1.0, 3.2], 24, [-6.2, -10.0, 1.9], [-4.0, -1.0, 3.4]],
    s53: [[-4.6, -7.1, 2.0], [-5.4, -4.8, 2.0], 32, [-4.62, -7.0, 2.0], [-5.4, -4.8, 2.0]],
    s54: [[-6.8, 3.6, 2.6], [-4.6, 5.6, 2.0], 28, [-6.7, 3.7, 2.6], [-4.6, 5.6, 2.0]],
    s55: [[-4.4, 5.4, 2.2], [-7.6, 5.0, 1.6], 26, [-4.5, 5.6, 2.2], [-7.6, 5.0, 1.6]],
    s56: [[-7, -13, 2.4], [0, -3, 1.6], 24, [-6.5, -12, 2.6], [0, -3, 1.8]],
    s57: [[6, -9, 2.6], [0, 0, 1.4], 24, [5.5, -8.5, 2.8], [0, 1, 1.6]],
    s58: [[2, -16, 1.4], [0, -8, 1.2], 24, [1, -15, 1.6], [0, -8, 1.2]],
    s59: [[0, -8, 1.8], [0, -2, 2.0], 24, [-12, -34, 26], [0, 4, 2]],
  };
  const KAM = {}; for (const k in K) { const v = K[k]; KAM[k] = Array.isArray(v) ? kamera(v[0], v[1], v[2]) : kamera([0, 0, 0], [0, 1, 0], v.lensa); KAM[k].near = 0.05; KAM[k].far = 420; KAM[k].updateProjectionMatrix(); }
  const _h = new THREE.Vector3(), _v = new THREE.Vector3();
  let fokusJarak = 6;
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k];
    const goy = Math.sin(fr / 30 * 1.1) * 0.01, goy2 = Math.sin(fr / 30 * 0.8 + 1) * 0.008;
    if (!Array.isArray(v)) {
      let p = v.benda; while (p.parent) p = p.parent; p.updateMatrixWorld(true); v.benda.getWorldPosition(_h);
      geserKamera(c, [_h.x + v.rel[0], _h.y + v.rel[1], _h.z + v.rel[2] + goy], [_h.x, _h.y, _h.z]);
      fokusJarak = Math.hypot(...v.rel); return c;
    }
    const pos = v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 2 ? goy : i === 0 ? goy2 : 0)), sas = v[1].map((x, i) => x + (v[4][i] - x) * t);
    geserKamera(c, pos, sas); fokusJarak = Math.hypot(pos[0] - sas[0], pos[1] - sas[1], pos[2] - sas[2]);
    if (BOKEH) { BOKEH.camera = c; BOKEH.uniforms.focus.value = fokusJarak; BOKEH.uniforms.aperture.value = (k === 's01' || k === 's30' || k === 's59') ? 0.0002 : 0.006 / Math.max(1, fokusJarak / 4); BOKEH.uniforms.maxblur.value = 0.011; }
    return c;
  }
  // kedalaman ruang: depth of field (bokeh) dipasang ke komposer mesin pada frame pertama
  let BOKEH = null, bokehDipasang = false;
  function pasangBokeh() {
    if (bokehDipasang || !M.composer) return; bokehDipasang = true;
    BOKEH = new BokehPass(S, KAM.s01, { focus: 6, aperture: 0.002, maxblur: 0.006 });
    M.composer.insertPass(BOKEH, 1);
  }

  // ---------------------------------------------------------------- per frame
  const fase = i => i < 30 ? 'siang' : i <= 55 ? 'badai' : 'pagi';
  const arc = (t, a, b, puncak) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) + Math.sin(Math.PI * t) * puncak];
  function setiapFrame(fr) {
    pasangBokeh();
    const k = shotDi(fr), i = +k.slice(1), det = fr / 30, [a, b] = F[k], t = t01(fr, a, b);
    // cuaca dan cahaya
    let fs = fase(i), campur = 0;
    if (i === 30) campur = hl(t); else if (fs === 'badai') campur = 1;
    const ls = fs === 'pagi' ? 'pagi' : (campur > 0.5 ? 'badai' : 'siang'); kubahM.map = LANGIT[ls];
    BADAI.visible = campur > 0.3; AWAN.visible = campur < 0.6; matahari.visible = campur < 0.4;
    const L0 = fs === 'pagi' ? { pos: [-25, -30, 30], warna: [1, 0.95, 0.85], kuat: 2.8, hemi: 1.0, kab: KABUT.pagi } : { pos: [-30, -22, 14], warna: [1, 0.8, 0.55], kuat: 3.2, hemi: 0.75, kab: KABUT.siang };
    const L1 = { pos: [-10, -10, 40], warna: [0.55, 0.62, 0.75], kuat: 0.55, hemi: 0.55, kab: KABUT.badai };
    const mx = (p, q) => p.map((x, j) => lerp(x, q[j], campur));
    const pos = fs === 'pagi' ? L0.pos : mx(L0.pos, L1.pos);
    kunci.position.set(...pos); kunci.target.position.set(0, 2, 0); kunci.color = lin(...(fs === 'pagi' ? L0.warna : mx(L0.warna, L1.warna))); kunci.intensity = fs === 'pagi' ? L0.kuat : lerp(L0.kuat, L1.kuat, campur);
    hemi.intensity = fs === 'pagi' ? L0.hemi : lerp(L0.hemi, L1.hemi, campur);
    isi.position.set(20, 15, 8); isi.intensity = fs === 'badai' ? 0.35 : 0.5;
    const kb = fs === 'pagi' ? L0.kab : mx(L0.kab, L1.kab);
    S.fog = new THREE.Fog(lin(kb[0], kb[1], kb[2]), kb[3], kb[4]);
    matahari.position.set(...(fs === 'pagi' ? [-60, -90, 50] : [-110, -80, 30]));
    Object.assign(kunci.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 0.5, far: 160 }); kunci.shadow.camera.updateProjectionMatrix();
    // kilat lembut sesekali saat badai (tanpa bunyi menakutkan)
    if (fs === 'badai' && i >= 31 && i <= 35 && (fr % 97) < 3) hemi.intensity += 1.6;
    // lampu kelas menyala saat badai
    const nyalaLampu = fs === 'badai' && i >= 31 ? 6 : 0; lampuL.intensity = nyalaLampu; lampuP.intensity = nyalaLampu; lampuGantung.forEach(g => g.visible = nyalaLampu > 0);
    // hujan
    const hujanOn = fs === 'badai' && (i > 30 || t > 0.6);
    hujan.visible = hujanOn;
    if (hujanOn) {
      const c = kameraDi(fr); c.getWorldDirection(_v); const cx = c.position.x + _v.x * 8, cy = c.position.y + _v.y * 8;
      for (let n = 0; n < NH; n++) { const d = hujanData[n]; const z = (d[2] - det * 14 * d[3]) % 16; const zz = z < 0 ? z + 16 : z; const x = cx + d[0], y = cy + d[1];
        hp[n * 6] = x; hp[n * 6 + 1] = y; hp[n * 6 + 2] = zz; hp[n * 6 + 3] = x + 0.04; hp[n * 6 + 4] = y + 0.02; hp[n * 6 + 5] = zz + 0.45; }
      hujanGeo.attributes.position.needsUpdate = true;
      CIPRAT.forEach((o, n) => { const s = ((det * 2 + n * 0.37) % 1); o.visible = true; o.position.set(cx + Math.sin(n * 12.9) * 8, cy + Math.cos(n * 7.3) * 8, (cx + Math.sin(n * 12.9) * 8 > 0.4 ? airP.position.z : 0) + 0.02); o.scale.setScalar(0.5 + s * 2); o.material.opacity = 0.6 * (1 - s); });
    } else CIPRAT.forEach(o => o.visible = false);
    // air banjir
    const naik = i < 33 ? 0 : i === 33 ? t * 0.25 : i === 34 ? 0.25 + t * 0.2 : i <= 49 ? Math.min(0.55, 0.45 + (fr - F.s35[0]) / 3000) : i === 50 ? 0.55 + t * 0.1 : i <= 55 ? 0.65 : 0;
    airP.visible = naik > 0; rumputP.visible = naik < 0.12; rumputL.visible = !(naik > 0.15 && i <= 55); airL.visible = naik > 0.15 && i <= 55; airP.position.z = -0.27 + naik; airL.position.z = -0.12 + naik * 0.3;
    if (airP.visible) { const p = airP.geometry.attributes.position; for (let n = 0; n < p.count; n++) p.setZ(n, Math.sin(airPA[n * 3] * 2.1 + det * 3) * 0.025 + Math.sin(airPA[n * 3 + 1] * 1.7 - det * 2.3) * 0.025); p.needsUpdate = true; airP.geometry.computeVertexNormals(); }
    // sungai: meluap saat badai
    const ps = sungaiG.attributes.position; for (let n = 0; n < ps.count; n++) ps.setZ(n, Math.sin(sAsal[n * 3] * 0.4 - det * (fs === 'badai' ? 5 : 1.5)) * (fs === 'badai' ? 0.12 : 0.03)); ps.needsUpdate = true;
    sungai.position.z = fs === 'badai' && i >= 32 ? -0.3 + Math.min(0.55, (fr - F.s32[0]) / 100) : -0.3; sungaiM.color = lin(...(fs === 'badai' ? [0.45, 0.38, 0.28] : [0.35, 0.45, 0.4]));
    // tembok: utuh, dibongkar (s56), hilang jadi taman (s57+)
    temG.visible = i <= 56; temG.scale.z = i === 56 ? lerp(0.55, 0.4, t) : 1; RUNTUH.visible = i === 56; TAMAN.visible = i >= 57;
    mnr.ayun.rotation.y = i === 12 ? Math.sin(det * 4) * R(18) : Math.sin(det * 0.7) * R(1);
    // tangga meja: tumbuh lapis demi lapis
    const lapisL = i < 40 ? 0 : i === 40 ? Math.floor(t * 8) : i <= 55 ? 7 : 0, lapisP = i < 42 ? 0 : i === 42 ? Math.floor(t * 8) : i === 43 ? 7 : i <= 55 ? 7 : 0;
    tgL.LAPIS.forEach((l, j) => l.visible = j < lapisL); tgP.LAPIS.forEach((l, j) => l.visible = j < lapisP);
    // meja di kelas hilang setelah dipakai jadi tangga
    kelasL.MEJA.forEach(m => m.visible = !(i >= 40 && i <= 55)); kelasP.MEJA.forEach(m => m.visible = !(i >= 42 && i <= 55));
    // gerbang macet: bergetar saat didorong
    gerP.daun.forEach((d, j) => d.rotation.z = i === 35 ? Math.sin(det * 14 + j) * R(1.2) : 0);
    // tokoh: tampil per shot, sisi perempuan lebih rendah 0.25, posisi di atas tangga dan puncak tembok
    const TAMPIL = {
      2: ANAK, 7: LAKI, 8: LAKI, 9: PEREMPUAN, 10: PEREMPUAN, 11: [raka, sari], 13: [arga, raka, dodi, b1, b2], 14: [dodi, arga, raka], 15: PEREMPUAN, 16: [arga, raka, dodi, b1, b2], 17: [arga, raka, dodi, b1, b2], 18: [arga, raka, dodi, b1, b2],
      20: [lala], 21: [arga, raka, dodi], 22: [arga, raka, dodi], 23: [arga, raka, dodi], 24: [arga, raka, dodi, lala, sari, g1], 26: [arga, raka, dodi, b1], 27: [sari], 28: [lala, sari, g1], 29: [raka],
      31: LAKI, 34: PEREMPUAN, 35: PEREMPUAN, 36: LAKI, 37: [raka], 38: [arga], 39: [arga], 40: LAKI, 41: [lala], 42: PEREMPUAN, 43: ANAK,
      44: [arga, lala, raka, sari, dodi, g1], 45: [arga, lala], 46: [arga, lala, raka, sari], 47: [arga, lala, raka, sari, dodi, g1], 48: ANAK, 49: ANAK, 50: ANAK, 51: ANAK, 52: [kepsek], 53: [kepsek], 54: [...ANAK, kepsek], 55: [...ANAK, kepsek], 56: ANAK, 57: ANAK, 58: ANAK, 59: ANAK,
    }[i] || [];
    for (const r of [...ANAK, kepsek]) r.root.visible = TAMPIL.includes(r);
    for (const r of ANAK) { r.root.updateMatrixWorld(); if (r.root.position.x > 0.45 && !(i >= 57) && r.root.position.z === 0) r.root.position.z = -0.25; }
    // di atas tangga / tembok (s43-s50)
    const naikTangga = (r, x, y, z, put) => { r.root.position.set(x, y, z); if (put !== undefined) r.root.rotation.z = R(put); };
    if (i === 43) { naikTangga(arga, -0.8, 0.3, TP, 90); naikTangga(raka, -2.4, -0.4, TP - 1.6, 90); naikTangga(dodi, -4.1, 0.5, TP - 3.2, 90); naikTangga(lala, 0.8, 0.3, TP, -90); naikTangga(sari, 2.4, 0.4, TP - 1.6 + 0.0, -90); naikTangga(g1, 4.1, -0.5, TP - 3.2 - 0.04, -90);
      for (const r of [b1, b2]) r.root.position.z = 0; for (const r of [g2, g3]) r.root.position.z = -0.25; naikTangga(b1, -6.6, -1.5, 0, 90); naikTangga(b2, -6.6, 1.5, 0, 90); naikTangga(g2, 6.6, -1.5, -0.25, -90); naikTangga(g3, 6.6, 1.5, -0.25, -90); }
    if (i >= 44 && i <= 47) { arga.root.position.z = TP; lala.root.position.z = TP; raka.root.position.z = TP - 0.8; sari.root.position.z = TP - 0.8; dodi.root.position.z = TP - 1.6; g1.root.position.z = TP - 1.6; }
    if (i === 48 || i === 50) {   // perempuan menyeberang satu per satu lewat puncak tembok
      const urut = i === 48 ? [lala, sari, g1, g2] : [g3];
      urut.forEach((r, j) => { const s = Math.min(1, Math.max(0, (i === 48 ? t * 1.6 : t * 1.2) - j * 0.18)); const x = s < 0.5 ? lerp(1.2, -0.2, s * 2) : lerp(-0.2, -2.6, (s - 0.5) * 2); const z = x > 0.4 ? TP - (x - 0.8) * 0.95 : x > -0.4 ? TP : TP - (-0.4 - x) * 0.95; naikTangga(r, x, -0.3 + j * 0.25, Math.min(TP, z), -90); });
      if (i === 48) { naikTangga(g3, 3.0, 0.4, TP - 2.3, -90); naikTangga(arga, -1.2, 0.6, TP - 0.8, 90); naikTangga(raka, -2.0, -0.6, TP - 1.6, 90); }
      if (i === 50) { naikTangga(arga, -1.4, 0.6, TP - 0.8, 90); [lala, sari, g1, g2].forEach((r, j) => naikTangga(r, -5 - j * 0.7, -2.6 - j * 0.2, 0, 0)); }
    }
    if (i === 49) { naikTangga(sari, -2.4, 0.2, TP - 1.6, -90); naikTangga(g1, -0.6, -0.3, TP, -90); naikTangga(arga, -3.3, 0.6, TP - 2.4, 90); naikTangga(raka, -4.9, -0.6, TP - 4.0, 90); naikTangga(lala, -5.6, -2.8, 0, 30); naikTangga(g2, 0.9, 0.3, TP - 0.1, -90); naikTangga(g3, 2.4, -0.3, TP - 1.6, -90); }
    // benda: bola, kertas, pensil, balok, payung
    bolaPolos.visible = false; bolaPesan.visible = false; for (const kk of [kNaga, kKupu, kTebak]) { kk.visible = false; if (kk.parent !== S) S.attach(kk); } pensil.visible = false;
    const putar = det * 8;
    if (i === 8) { bolaPolos.visible = true; const s = (det * 0.6) % 1; bolaPolos.position.set(-11 + s * 4, -8 + Math.sin(s * 6.28) * 1.5, 0.2 + Math.abs(Math.sin(s * 12)) * 0.6); bolaPolos.rotation.set(putar, putar * 0.5, 0); }
    if (i === 13) { bolaPolos.visible = true; const kena = fr > a + 30; const tt = kena ? t01(fr, a + 30, b + 40) : 0; bolaPolos.position.set(...(kena ? arc(tt, [-4.0, -3, 0.2], [-1.2, -3.0, 2.6], 0.4) : [-4.1, -3, 0.2])); }
    if (i === 14) { bolaPolos.visible = true; bolaPolos.position.set(...arc(t, [-1.8, -3, 2.0], [2.8, -2.6, 2.0], 5.2)); bolaPolos.rotation.set(putar, 0, 0); }
    if (i === 15) { bolaPolos.visible = true; const tt = Math.min(1, t * 2.2); bolaPolos.position.set(lerp(3.0, 4.6, tt), lerp(-2.6, -2.2, tt), -0.05 + Math.abs(Math.sin(tt * Math.PI * 2)) * 1.5 * (1 - tt)); }
    if (i === 18) { bolaPesan.visible = true; bolaPesan.position.set(...arc(t, [2.6, -2.0, 1.0], [-3.2, -2.6, 0.2], 7.0)); bolaPesan.rotation.set(putar, putar * 0.3, 0); }
    if (i === 19) { bolaPesan.visible = true; bolaPesan.position.set(-3.2, -2.6, 0.2); bolaPesan.rotation.order = 'ZYX'; bolaPesan.rotation.set(R(90), 0, R(BOLA_Z)); }
    if (i === 23) { bolaPesan.visible = true; const tt = t01(fr, a + 22, b); bolaPesan.position.set(...(tt > 0 ? arc(tt, [-3.4, -2.0, 2.4], [2.4, -2.0, 1.0], 6.0) : (() => { tArga.updateMatrixWorld(true); tArga.getWorldPosition(_v); return [_v.x, _v.y, _v.z]; })())); }
    if (i === 24) { bolaPesan.visible = true; const s = (t * 3) % 1, arah = Math.floor(t * 3) % 2; bolaPesan.position.set(...arc(s, arah ? [3, -2, 0.8] : [-3, -2, 0.8], arah ? [-3, -2, 0.8] : [3, -2, 0.8], 6.5)); bolaPesan.rotation.set(putar, 0, 0); kTebak.visible = true; kTebak.position.set(0, -2, 20); }
    if (i === 25) { kTebak.visible = true; kTebak.position.set(-3.0, -2.6, 0.05); kTebak.rotation.set(0, 0, R(-10)); bolaPesan.visible = true; bolaPesan.position.set(-2.7, -2.4, 0.2); }
    if (i === 26) { kNaga.visible = true; tArga.attach(kNaga); kNaga.position.set(0.45, -0.2, 0); kNaga.rotation.set(R(10), 0, 0); }
    if (i === 27) { kNaga.visible = true; kNaga.position.set(6.8, 7.3, 0.8); kNaga.rotation.set(0, 0, R(90)); kNaga.scale.setScalar(1); pensil.visible = true; tSari.updateMatrixWorld(true); tSari.getWorldPosition(_v); pensil.position.copy(_v); pensil.rotation.set(R(30), 0, 0); }
    if (i === 28) { kKupu.visible = true; tLala.attach(kKupu); kKupu.position.set(0.45, -0.2, 0); kKupu.rotation.set(R(10), 0, 0); }
    if (i === 29) { kKupu.visible = true; tangan(raka, 0).attach(kKupu); kKupu.position.set(0, -0.25, 0); kKupu.rotation.set(R(10), 0, R(-20)); }
    if (i === 57 || i === 58 || i === 59) { bolaPolos.visible = i === 58; if (i === 58) { const s = (det * 0.5) % 1; bolaPolos.position.set(-4 + s * 8, -9 + Math.sin(s * 6.28) * 2, 0.2 + Math.abs(Math.sin(s * 10)) * 0.5); bolaPolos.rotation.set(putar, 0, 0); } }
    balokDiBawa.forEach(o => o.visible = i === 56);
    payung.visible = kepsek.root.visible && i <= 53;
    ayunan.rotation.x = Math.sin(det * 2) * R(25); tali.visible = i === 10; tali.rotation.y = det * 7;
    if (i === 10) { const lomp = Math.abs(Math.sin(det * 3.5)); lala.root.position.z = -0.25 + lomp * 0.45; }
    if (i === 34) for (const r of PEREMPUAN) r.root.position.z = -0.25 + 0.5;
    // angin: daun, kelapa, rumput (lebih kencang saat badai)
    const angin = fs === 'badai' ? 1 : 0.25;
    for (const p of POHON3D) { p.daun.rotation.x = Math.sin(det * 1.4 + p.fase) * R(1.5) * angin; p.daun.rotation.y = Math.sin(det * 1.1 + p.fase * 2) * R(1.5) * angin; }
    for (const a3 of AWAN3D) a3.g.position.x += Math.sin(det * 0.05 + a3.fase) * 0.01;
    for (const p of KELAPA) { p.mahkota.rotation.x = Math.sin(det * 1.6 + p.fase) * R(4) * angin; p.mahkota.rotation.y = Math.sin(det * 1.2 + p.fase) * R(5) * angin; }
    for (const a2 of API) { const s = 1 + Math.sin(det * 17 + a2.fase) * 0.12; a2.lapis.forEach(o => o.scale.set(1, 1, s)); }
  }

  // ---------------------------------------------------------------- sampul: dua tangga meja bertemu di puncak tembok, hujan, Arga dan Lala bertatap muka
  const SAMPUL = kamera([0, -3.9, 7.0], [0, 0.3, 7.7], 26); SAMPUL.near = 0.05; SAMPUL.far = 420; SAMPUL.updateProjectionMatrix();
  return {
    render: { ao: true, pendar: 0.2, vignet: 0.35 },
    kamera: kameraDi, setiapFrame,
    sampul: () => ({
      frame: F.s47[0] + 20, kamera: SAMPUL,
      siapkan: () => { setiapFrame(F.s47[0] + 20); arga.root.rotation.z = R(35); lala.root.rotation.z = R(-35); arga.root.position.x = -0.6; lala.root.position.x = 0.6; arga.bahu[1].rotation.set(R(-160), R(-10), 0); lala.bahu[0].rotation.set(R(-160), R(10), 0); if (BOKEH) { BOKEH.camera = SAMPUL; BOKEH.uniforms.focus.value = 5.5; BOKEH.uniforms.aperture.value = 0.002; } },
      judul: { baris1: 'PAGAR TINGGI', baris2: 'DI SEKOLAH' },
    }),
  };
}
