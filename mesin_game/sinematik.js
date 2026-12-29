// Modul aset sinematik untuk video Arga (dibuat 29 Des 2026 dari video Pagar Tinggi, atas permintaan Xb: "Terus pakai update ini untuk video selanjutnya").
// Berisi alat pembuat aset yang bisa dipakai di adegan baru: tembok balok batu, genteng, dinding plester, jendela berkusen, atap pelana,
// gedung sekolah dua lantai, rumah kota, awan volumetrik (sprite), pohon berlapis (kartu daun instanced), rumput helai, kelapa berpelepah,
// dan depth of field (pasangBokeh). Tiap video tetap membuat dunia, tempat dan bajunya sendiri; modul ini hanya cara membuatnya.
// Pakai: import * as SIN from '/mesin_game/sinematik.js'; lalu SIN.pohon3d(induk, x, y, ...); di setiapFrame panggil SIN.pasangBokeh(M, scene, kamera)
// dan SIN.aturBokeh(kamera, jarakFokus, bukaan). Lihat video/pagar_tinggi/adegan_game.js untuk contoh lengkap.
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex } from '/mesin_game/mesin.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

// ---------------------------------------------------------------- tekstur dan bahan baru
export function teksTex(teks, latar, warna, w = 1024, h = 256, ukuran = 150, bingkai = null) {
  return kanvasTex(w, h, (g) => {
    g.fillStyle = latar; g.fillRect(0, 0, w, h);
    if (bingkai) { g.strokeStyle = bingkai; g.lineWidth = h * 0.07; g.strokeRect(h * 0.06, h * 0.06, w - h * 0.12, h - h * 0.12); }
    let u = ukuran; do { g.font = `bold ${u}px Georgia, 'DejaVu Serif', serif`; u -= 4; } while (g.measureText(teks).width > w * 0.86 && u > 10);
    g.fillStyle = warna; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 6; g.shadowOffsetY = 4; g.fillText(teks, w / 2, h / 2 + 6);
  }, [1, 1]);
}
export function papan(teks, latar, warna, uk, pos, induk, rot = [0, 0, 0], ukuran = 150, bingkai = '#f0d080') {
  const t = teksTex(teks, latar, warna, 1024, Math.round(1024 * uk[2] / uk[0]), ukuran, bingkai); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const g = new THREE.PlaneGeometry(uk[0], uk[2]); g.rotateX(Math.PI / 2);
  return pasang(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, side: THREE.DoubleSide })), pos, induk, rot);
}
export function ubinTex(dasar, rep, seed, bentuk = 'bulat') {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#4a3f36'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) {
      const k = r(-20, 20), off = y % 2 ? 32 : 0; g.fillStyle = `rgb(${dasar[0] + k},${dasar[1] + k},${dasar[2] + k})`;
      g.beginPath(); if (bentuk === 'bulat') g.ellipse(x * 64 + off + 32, y * 64 + 32, 28, 26, r(0, 3), 0, 6.3); else g.roundRect(x * 64 + off + 3, y * 64 + 3, 58, 58, 6); g.fill();
    }
  }, rep);
}
export function kayuTex(dasar, rep, seed = 5) {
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
export const bahan = (tex, rough = 0.85) => new THREE.MeshStandardMaterial({ map: tex, roughness: rough });

export const lampu = (induk, pos, warna, kuat, jarak) => { const l = new THREE.PointLight(lin(...warna), kuat, jarak, 1.6); l.position.set(...pos); induk.add(l); return l; };

// ---------------------------------------------------------------- aset baru Pagar Tinggi
// tembok balok batu tua: tekstur balok dengan nat, lumut dan noda
export function batuTex(rep, seed = 3, lumut = 0.25) {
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

// pohon kelapa
export const KELAPA = [];
export function kelapa(induk, x, y, tinggi = 4.6, seed = 1, miring = 8) {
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

// ---------------------------------------------------------------- aset sinematik tambahan: genteng, dinding plester, jendela berkusen, atap pelana, awan volumetrik
export const gentengTex = (rep, warna = [176, 82, 52]) => kanvasTex(512, 512, (g, w, h) => {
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
export const dindingTex = (warna, rep, seed = 4) => kanvasTex(512, 512, (g, w, h) => {
  const r = acak(seed); g.fillStyle = `rgb(${warna[0]},${warna[1]},${warna[2]})`; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) { const k = r(-14, 14); g.fillStyle = `rgba(${warna[0] + k},${warna[1] + k},${warna[2] + k},0.5)`; g.fillRect(r(0, w), r(0, h), r(2, 10), r(2, 10)); }
  for (let i = 0; i < 14; i++) { const x = r(0, w); const gr = g.createLinearGradient(0, h * 0.55, 0, h); gr.addColorStop(0, 'rgba(70,60,50,0)'); gr.addColorStop(1, 'rgba(70,60,50,0.25)'); g.fillStyle = gr; g.fillRect(x, h * 0.55, r(10, 40), h * 0.45); }
  g.fillStyle = 'rgba(60,50,40,0.25)'; g.fillRect(0, h - 26, w, 26);
}, rep);
export const KACA_M = new THREE.MeshStandardMaterial({ color: lin(0.35, 0.48, 0.58), roughness: 0.05, metalness: 0.6, envMapIntensity: 1 });
export const KUSEN_M = new THREE.MeshStandardMaterial({ map: kanvasTex(64, 256, (g, w, h) => { g.fillStyle = '#e9e4d6'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(120,110,90,0.12)'; g.fillRect(Math.random() * w, Math.random() * h, 2, 20); } }, [1, 1]), roughness: 0.6 });
// jendela berkusen menghadap -y lokal; rot memutar arah hadap
export function jendela(induk, pos, w = 1.0, h = 1.2, rot = 0, krepyak = null) {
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
export function atapPelana(induk, pos, w, d, tinggi, rot = 0, warna = [176, 82, 52], dindingM = null) {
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
export function gedung(induk, x, y, w, d, hadap, teks, warna = [236, 226, 204]) {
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
export function rumahKecil(induk, x, y, w, d, h, warna, rot, seed) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]), DM = new THREE.MeshStandardMaterial({ map: dindingTex(warna, [1, 1], seed), roughness: 0.9 });
  kotak([w, d, h], [0, 0, h / 2], DM, 0.04, g);
  for (let i = 0; i < Math.max(1, Math.floor(w / 2)); i++) for (let lt = 0; lt < Math.max(1, Math.floor(h / 2.8)); lt++) jendela(g, [-w / 2 + (i + 0.5) * w / Math.max(1, Math.floor(w / 2)), -d / 2 - 0.02, 1.4 + lt * 2.8], 0.8, 1.0, 0);
  atapPelana(g, [0, 0, h], w, d, Math.min(1.8, d * 0.45), 0, [150 + (seed % 3) * 20, 70, 50], DM);
  return g;
}
// awan volumetrik: puluhan gumpalan lembut (sprite) dengan sisi bawah lebih gelap
export const puffTex = (() => kanvasTex(256, 256, (g, w, h) => {
  g.clearRect(0, 0, w, h); const r = acak(13);
  for (let i = 0; i < 26; i++) { const x = w / 2 + r(-60, 60), y = h / 2 + r(-50, 50), rad = r(30, 70); const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 6.3); g.fill(); }
}, [1, 1]))();
puffTex.wrapS = puffTex.wrapT = THREE.ClampToEdgeWrapping;
export const AWAN3D = [];
export function awanVolume(induk, pos, uk = 1, seed = 1, atas = [1, 1, 1], bawah = [0.72, 0.76, 0.84], n = 34) {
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
export const daunTex = (() => kanvasTex(256, 256, (g, w, h) => {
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
export const kulitKayuTex = (() => kanvasTex(256, 512, (g, w, h) => {
  const r = acak(5); g.fillStyle = '#4a3424'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { const x = r(0, w); g.strokeStyle = `rgba(${r(20, 40)},${r(12, 24)},${r(6, 14)},${r(0.4, 0.8)})`; g.lineWidth = r(2, 7); g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= h; y += 32) g.lineTo(x + r(-6, 6), y); g.stroke(); }
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r(110, 150)},${r(90, 120)},${r(70, 90)},${r(0.15, 0.35)})`; g.fillRect(r(0, w), r(0, h), r(3, 10), r(8, 30)); }
}, [2, 2]))();
export const DAUN_M = new THREE.MeshStandardMaterial({ map: daunTex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.75 });
export const KULIT_M = new THREE.MeshStandardMaterial({ map: kulitKayuTex, roughness: 0.95 });
export const POHON3D = [];
export function batangGeo(r0, r1, h, seed) {
  const geo = new THREE.CylinderGeometry(r1, r0, h, 12, 10, true); geo.rotateX(Math.PI / 2); geo.translate(0, 0, h / 2);
  const p = geo.attributes.position, r = acak(seed);
  const ph = [r(0, 6), r(0, 6)];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(y, x); const s = 1 + 0.12 * Math.sin(a * 5 + z * 3 + ph[0]) + 0.06 * Math.sin(z * 7 + ph[1]) + (z < 0.4 ? (0.4 - z) * 0.8 : 0); p.setXYZ(i, x * s + Math.sin(z * 1.3 + ph[0]) * 0.05 * z, y * s, z); }
  geo.computeVertexNormals(); return geo;
}
export function pohon3d(induk, x, y, sk = 1, seed = 1, jenis = 'rimbun') {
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
export function rumput(induk, x0, x1, y0, y1, n, seed = 1, z = 0, hindar = null) {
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
export const rumputTex = (rep, seed = 9) => kanvasTex(512, 512, (g, w, h) => {
  const r = acak(seed); g.fillStyle = '#4f8a36'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) { const k = r(-30, 30); g.fillStyle = `rgba(${70 + k},${130 + k},${45 + k * 0.4},${r(0.4, 0.9)})`; g.fillRect(r(0, w), r(0, h), r(1, 3), r(4, 10)); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${r(90, 120)},${r(80, 100)},${r(50, 70)},${r(0.12, 0.25)})`; g.beginPath(); g.ellipse(r(0, w), r(0, h), r(10, 40), r(8, 30), 0, 0, 6.3); g.fill(); }
}, rep);


// ---------------------------------------------------------------- depth of field: disisipkan ke komposer mesin pada frame pertama
let BOKEH = null;
export function pasangBokeh(M, scene, kamera) {
  if (BOKEH || !M.composer) return BOKEH;
  BOKEH = new BokehPass(scene, kamera, { focus: 6, aperture: 0.002, maxblur: 0.011 }); M.composer.insertPass(BOKEH, 1); return BOKEH;
}
export function aturBokeh(kamera, fokus, bukaan = null) {
  if (!BOKEH) return; BOKEH.camera = kamera; BOKEH.uniforms.focus.value = fokus;
  BOKEH.uniforms.aperture.value = bukaan ?? 0.006 / Math.max(1, fokus / 4); BOKEH.uniforms.maxblur.value = 0.011;
}
