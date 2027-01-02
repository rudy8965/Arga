import { THREE, M, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera } from '/mesin_game/mesin.js';
import { buatTokoh } from '/mesin_game/tokoh.js';
import { rumputTex, ubinTex, kayuTex, bahan, batuTex, gentengTex, dindingTex, awanVolume, pohon3d, rumput, pasangBokeh, aturBokeh, teksTex, puffTex, POHON3D, kelapa } from '/mesin_game/sinematik.js';


// ---------------------------------------------------------------- aset baru
function langit(induk, pos, stops, rad = 170) {
  const t = kanvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, [1, 1]);
  const m = new THREE.Mesh(new THREE.SphereGeometry(rad, 32, 16), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
  m.rotation.x = Math.PI / 2; m.position.set(...pos); induk.add(m); return m;
}
function piramida(r0, r1, h, pos, m, induk) {   // atap limas (4 sisi)
  const g = new THREE.CylinderGeometry(r1, r0, h, 4, 1); g.rotateY(Math.PI / 4); g.rotateX(Math.PI / 2);
  const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return pasang(o, pos, induk);
}
const TERAKOTA = (rep) => new THREE.MeshStandardMaterial({ map: gentengTex(rep, [168, 74, 44]), roughness: 0.7 });
function joglo(induk, x, y, w, rot = 0, seed = 1, tiang = 0.34) {   // rumah joglo: lantai batu, soko kayu, atap bertingkat
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]), kayu = bahan(kayuTex([112, 64, 36], [1, 3], seed), 0.7);
  kotak([w + 1.2, w + 1.2, 0.5], [0, 0, 0.25], bahan(batuTex([2, 2], seed, 0.1), 0.9), 0.04, g);
  const h = 2.8;
  for (const sx of [-1, -0.33, 0.33, 1]) for (const sy of [-1, 1]) kotak([tiang, tiang, h], [sx * w / 2, sy * w / 2, 0.5 + h / 2], kayu, 0.02, g);
  kotak([w * 0.7, w * 0.6, h * 0.9], [0, 0.15 * w, 0.5 + h * 0.45], new THREE.MeshStandardMaterial({ map: dindingTex([214, 190, 150], [2, 1], seed), roughness: 0.9 }), 0.03, g);
  for (let i = 0; i < 3; i++) kotak([w * 0.16, 0.08, h * 0.7], [(-1 + i) * w * 0.2, -0.15 * w + 0.15 * w - w * 0.3 - 0.02, 0.5 + h * 0.38], kayu, 0.02, g);   // pintu gebyok
  kotak([w + 0.3, w + 0.3, 0.2], [0, 0, 0.5 + h + 0.1], kayu, 0.02, g);
  piramida(w * 1.05, w * 0.55, 1.2, [0, 0, 0.5 + h + 0.8], TERAKOTA([4, 2]), g);
  piramida(w * 0.56, w * 0.14, 2.6, [0, 0, 0.5 + h + 2.7], TERAKOTA([3, 3]), g);
  silinder([0.25, 0.25, w * 0.28], [0, 0, 0.5 + h + 4.05], polos([0.5, 0.2, 0.12], 0.6), g, 0.04, [0, R(90), 0]);
  return g;
}
function figuran(induk, x, y, rot, seed, tinggi = 1) {   // warga balok sederhana untuk kerumunan
  const r = acak(seed), g = grup([x, y, 0], induk, [0, 0, R(rot)]); g.scale.setScalar(tinggi);
  const BAJU = [[0.55, 0.16, 0.1], [0.12, 0.25, 0.48], [0.62, 0.45, 0.15], [0.2, 0.38, 0.22], [0.42, 0.2, 0.36], [0.75, 0.7, 0.6]];
  const bj = kain(BAJU[Math.floor(r(0, BAJU.length))]), cl = kain([r(0.08, 0.3), r(0.08, 0.22), r(0.08, 0.2)]), kl = polos([0.55 + r(-0.08, 0.08), 0.33, 0.21], 0.6);
  for (const s of [-1, 1]) kotak([0.42, 0.44, 0.92], [s * 0.22, 0, 0.46], cl, 0.03, g);
  kotak([0.9, 0.46, 0.88], [0, 0, 1.36], bj, 0.04, g);
  for (const s of [-1, 1]) kotak([0.4, 0.42, 0.86], [s * 0.66, 0, 1.36 + r(-0.05, 0.05)], bj, 0.04, g, [R(r(-20, 30)), 0, 0]);
  kotak([0.56, 0.52, 0.52], [0, 0, 2.08], kl, 0.08, g);
  if (r(0, 1) < 0.55) kotak([0.62, 0.58, 0.18], [0, 0.02, 2.38], polos([0.06, 0.04, 0.03], 0.5), 0.05, g);   // rambut
  else kerucut(0.55, 0.05, 0.3, [0, 0, 2.5], polos([0.75, 0.6, 0.32], 0.8), g);   // caping
  return g;
}
function palu(induk, pos, rot = [0, 0, 0], sk = 1) {   // palu tua bergagang retak, kepala emas menyala
  const g = grup(pos, induk, rot); g.scale.setScalar(sk);
  silinder([0.07, 0.07, 0.75], [0, 0, 0.37], bahan(kayuTex([110, 70, 40], [1, 1], 41), 0.7), g, 0.01);
  kotak([0.36, 0.17, 0.17], [0, 0, 0.78], new THREE.MeshStandardMaterial({ color: lin(1, 0.7, 0.2), emissive: lin(1, 0.62, 0.15), emissiveIntensity: 2.2, metalness: 0.6, roughness: 0.3 }), 0.03, g);
  const l = new THREE.PointLight(lin(1, 0.7, 0.3), 6, 5, 1.6); l.position.set(0, 0, 0.8); g.add(l);
  return g;
}
function lampuMinyak(induk, pos, kuat = 8) {   // lampu teplok: kaca, sumbu, nyala lancip (bukan lingkaran putih)
  const g = grup(pos, induk);
  silinder([0.22, 0.22, 0.12], [0, 0, 0.06], polos([0.5, 0.35, 0.15], 0.35, 0.8), g, 0.02);
  bola([0.26, 0.26, 0.22], [0, 0, 0.2], polos([0.3, 0.45, 0.35], 0.2, 0.1), g);
  const kaca = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.14, 0.4, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.25, roughness: 0.05 }));
  kaca.rotation.x = Math.PI / 2; kaca.position.set(0, 0, 0.5); g.add(kaca);
  for (const [c, L, t, i] of [[[1, 0.45, 0.08], 0.2, 0.07, 3.5], [[1, 0.8, 0.35], 0.13, 0.045, 5]]) {
    const m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: i, transparent: true, opacity: 0.95, depthWrite: false });
    helai(g, [0, 0, 0.36], [0.05, 0, 1], L, t, m, 1, 0.92).castShadow = false;
  }
  const l = new THREE.PointLight(lin(1, 0.62, 0.3), kuat, 9, 1.6); l.position.set(0, 0, 0.55); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.003; g.add(l);
  return g;
}
function balokTerbang(induk, pusat, n, seed, rad, tinggi) {
  const r = acak(seed), WARNA = [[0.7, 0.28, 0.15], [0.3, 0.42, 0.6], [0.78, 0.62, 0.3], [0.4, 0.55, 0.3], [0.6, 0.6, 0.58]];
  for (let i = 0; i < n; i++) {
    const a = r(0, 6.28), z = r(0.5, tinggi), rr = rad * (0.35 + z / tinggi) * r(0.7, 1.2), s = r(0.25, 0.7);
    kotak([s, s, s * r(0.5, 1)], [pusat[0] + Math.cos(a) * rr, pusat[1] + Math.sin(a) * rr, z], polos(WARNA[i % 5], 0.7), 0.03, induk, [r(0, 6), r(0, 6), r(0, 6)]);
  }
}
function pusaran(induk, pos, tinggi = 40) {   // pusaran angin: ratusan gumpalan debu berputar spiral, melebar ke atas, dengan kilat
  const g = grup(pos, induk), r = acak(5);
  for (let i = 0; i < 46; i++) {
    const t = i / 45, z = t * tinggi, rad = 1.0 + Math.pow(t, 1.7) * 15, k = 10 + Math.floor(t * 18);
    for (let j = 0; j < k; j++) {
      const a = j / k * 6.283 + z * 0.35, gel = Math.sin(z * 0.18) * 1.6;
      const gelap = 0.16 + 0.2 * Math.abs(Math.sin(a + 1.2)) + r(-0.04, 0.04);
      const m = new THREE.SpriteMaterial({ map: puffTex, color: lin(gelap * 1.25, gelap * 0.95, gelap * 0.9), transparent: true, depthWrite: false, opacity: r(0.55, 0.9) });
      const sp = new THREE.Sprite(m); sp.position.set(Math.cos(a) * rad + gel, Math.sin(a) * rad * 0.8, z + r(-0.5, 0.5));
      const sk = (1.6 + rad * 0.55) * r(0.8, 1.2); sp.scale.set(sk, sk * 0.75, 1); sp.material.rotation = r(0, 6.28); g.add(sp);
    }
  }
  for (let j = 0; j < 30; j++) { const a = r(0, 6.28), d = r(1, 7); const m = new THREE.SpriteMaterial({ map: puffTex, color: lin(0.42, 0.3, 0.24), transparent: true, depthWrite: false, opacity: 0.7 }); const sp = new THREE.Sprite(m); sp.position.set(Math.cos(a) * d, Math.sin(a) * d, r(0.2, 1.5)); sp.scale.set(r(4, 7), r(2, 3.5), 1); g.add(sp); }   // debu di kaki pusaran
  const KM = new THREE.MeshStandardMaterial({ color: lin(0.8, 0.85, 1), emissive: lin(0.7, 0.78, 1), emissiveIntensity: 5 });
  for (const [x0, z0, n] of [[-9, 38, 9], [11, 34, 7]]) { let x = x0, z = z0; for (let k = 0; k < n; k++) { const x1 = x + r(-1.6, 1.6), z1 = z - r(2, 3.5); const L = Math.hypot(x1 - x, z1 - z); kotak([0.12, 0.12, L], [(x + x1) / 2, -3, (z + z1) / 2], KM, 0.02, g, [0, Math.atan2(x1 - x, z1 - z), 0]); x = x1; z = z1; } }
  return g;
}
// tekstur kain baru: lurik (garis), batik ceplok buatan sendiri, tambalan
const POLA = {};
function lurikTex(dasar, garis, rep = [2, 2], seed = 1) {
  return kanvasTex(256, 256, (g, w, h) => { const r = acak(seed); g.fillStyle = dasar; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 32) { g.fillStyle = garis[0]; g.fillRect(x + 4, 0, 9, h); g.fillStyle = garis[1]; g.fillRect(x + 18, 0, 3, h); g.fillRect(x + 24, 0, 2, h); }
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${r(0.02, 0.08)})`; g.fillRect(r(0, w), r(0, h), 1, r(2, 6)); } }, rep);
}
function ceplokTex(dasar, motif, isi, rep = [2, 2]) {
  return kanvasTex(256, 256, (g, w, h) => { g.fillStyle = dasar; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const cx = x * 64 + 32, cy = y * 64 + 32; g.fillStyle = motif;
      for (let k = 0; k < 4; k++) { g.beginPath(); g.ellipse(cx + Math.cos(k * 1.57) * 14, cy + Math.sin(k * 1.57) * 14, 11, 6, k * 1.57, 0, 6.3); g.fill(); }
      g.fillStyle = isi; g.beginPath(); g.arc(cx, cy, 5, 0, 6.3); g.fill(); g.fillRect(x * 64, y * 64, 3, 3); }
    g.strokeStyle = motif; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } }, rep);
}
const kainPola = (tex, rough = 0.85) => new THREE.MeshStandardMaterial({ map: tex, roughness: rough, bumpMap: M.derau, bumpScale: 0.5 });
function siapPola() {
  if (POLA.baju) return POLA;
  POLA.baju = [
    kainPola(lurikTex('#d9cfb8', ['#3b5a8a', '#7a3a22'], [2, 2], 1)), kainPola(lurikTex('#2c3a5a', ['#c9a35a', '#e8e0cc'], [2, 2], 2)),
    kainPola(ceplokTex('#6a2a1a', '#d9a94a', '#f0e2c0')), kainPola(ceplokTex('#1f3a4a', '#d8c08a', '#a0442a')),
    kainPola(lurikTex('#8a4a22', ['#e0c080', '#2a1a10'], [2, 2], 3)), kainPola(ceplokTex('#e8dcc0', '#5a3a22', '#2a4a6a')),
    kain([0.15, 0.3, 0.2]), kain([0.6, 0.55, 0.45]), kainPola(lurikTex('#5a6a3a', ['#2a2a1a', '#d0c090'], [2, 2], 4)),
  ];
  POLA.celana = [kain([0.1, 0.12, 0.2]), kain([0.2, 0.14, 0.1]), kain([0.08, 0.08, 0.09]), kainPola(ceplokTex('#3a2a1a', '#c0904a', '#e0c080'), 0.9), kain([0.3, 0.26, 0.2])];
  POLA.kulit = [[0.6, 0.37, 0.23], [0.52, 0.31, 0.19], [0.66, 0.42, 0.29], [0.47, 0.27, 0.16]].map(c => polos(c, 0.6));
  POLA.rambut = polos([0.05, 0.035, 0.03], 0.45); POLA.mata = polos([0.04, 0.03, 0.03], 0.3); POLA.putih = polos([0.95, 0.94, 0.9], 0.4);
  POLA.kulitTali = polos([0.35, 0.2, 0.1], 0.6); POLA.emas = polos([0.85, 0.65, 0.25], 0.35, 0.7); POLA.caping = kainPola(kanvasTex(128, 128, (g, w, h) => { g.fillStyle = '#c9a060'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(90,60,20,0.5)'; for (let i = 0; i < w; i += 6) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); } }, [4, 1]));
  POLA.peci = polos([0.05, 0.05, 0.06], 0.5);
  return POLA;
}
function figuranDetail(induk, x, y, rot, seed, tinggi = 1, lengan = null) {   // warga balok dengan baju bermotif, wajah, sabuk, penutup kepala
  const P = siapPola(), r = acak(seed), g = grup([x, y, 0], induk, [0, 0, R(rot)]); g.scale.setScalar(tinggi);
  const bj = P.baju[Math.floor(r(0, P.baju.length))], cl = P.celana[Math.floor(r(0, P.celana.length))], kl = P.kulit[Math.floor(r(0, 4))];
  const sarung = r(0, 1) < 0.3;
  if (sarung) kotak([0.94, 0.5, 0.95], [0, 0, 0.5], P.baju[Math.floor(r(0, 6))], 0.04, g);
  else for (const s of [-1, 1]) kotak([0.42, 0.44, 0.92], [s * 0.22, 0, 0.46], cl, 0.03, g);
  for (const s of [-1, 1]) kotak([0.44, 0.56, 0.12], [s * 0.22, -0.05, 0.06], polos([0.12, 0.08, 0.06], 0.5), 0.03, g);
  kotak([0.9, 0.46, 0.88], [0, 0, 1.36], bj, 0.04, g);
  kotak([0.92, 0.48, 0.1], [0, 0, 0.98], P.kulitTali, 0.02, g); kotak([0.12, 0.02, 0.1], [0.1, -0.245, 0.98], P.emas, 0.01, g);   // sabuk dan gesper
  if (r(0, 1) < 0.5) kotak([0.2, 0.1, 0.22], [0.3, -0.27, 0.9], P.kulitTali, 0.03, g);   // kantong
  if (r(0, 1) < 0.45) kotak([0.16, 0.5, 0.9], [0.05, 0, 1.38], P.baju[Math.floor(r(0, P.baju.length))], 0.02, g, [0, R(38), 0]);   // selendang miring
  const a0 = lengan ?? r(-15, 25);
  for (const s of [-1, 1]) { const b = grup([s * 0.66, 0, 1.78], g, [R(s > 0 ? a0 : r(-10, 20)), 0, 0]); kotak([0.4, 0.42, 0.62], [0, 0, -0.3], bj, 0.04, b); kotak([0.38, 0.4, 0.24], [0, 0, -0.72], kl, 0.04, b); }
  kotak([0.24, 0.24, 0.08], [0, 0, 1.83], kl, 0.02, g);
  const kp = grup([0, 0, 1.86], g);
  kotak([0.56, 0.52, 0.52], [0, 0, 0.26], kl, 0.09, kp);
  for (const s of [-1, 1]) { kotak([0.09, 0.02, 0.11], [s * 0.12, -0.262, 0.3], P.mata, 0.02, kp); kotak([0.13, 0.02, 0.03], [s * 0.12, -0.262, 0.4], P.rambut, 0.01, kp, [0, R(s * (r(0, 1) < 0.5 ? 8 : -12)), 0]); }
  kotak([0.14, 0.02, 0.025], [0, -0.262, 0.16], polos([0.3, 0.12, 0.1], 0.5), 0.01, kp);
  const t = r(0, 1);
  if (t < 0.35) { kotak([0.62, 0.58, 0.16], [0, 0.02, 0.56], P.rambut, 0.06, kp); kotak([0.62, 0.12, 0.36], [0, 0.26, 0.38], P.rambut, 0.04, kp); }
  else if (t < 0.6) { kerucut(0.62, 0.04, 0.32, [0, 0, 0.62], P.caping, kp); }
  else if (t < 0.8) { kotak([0.58, 0.54, 0.2], [0, 0, 0.6], P.peci, 0.04, kp); }
  else { kotak([0.6, 0.56, 0.12], [0, 0, 0.5], P.baju[2], 0.03, kp); kotak([0.14, 0.1, 0.14], [0, 0.3, 0.52], P.baju[2], 0.02, kp); }   // iket
  return g;
}
function gunung(induk, x, y, s, warna) { const o = kerucut(s, s * 0.08, s * 0.55, [x, y, s * 0.27], polos(warna, 0.95), induk); o.castShadow = false; return o; }

// ================================================================ AKU CUMA PEMBAWA TOMBAK (1 Jan 2027), gaya gasular
const SHOT = await (await fetch('/video/pembawa_tombak/shot.json')).json();   // [kode, awal, akhir, kunci adegan]
const F = Object.fromEntries(SHOT.map(([k, a, b, c]) => [c || k, [a, b]]));
const shotDi = f => { const s = SHOT.find(([, a, b]) => f >= a && f <= b) || SHOT[SHOT.length - 1]; return s[3] || s[0]; };
const t01 = (f, a, b) => Math.min(1, Math.max(0, (f - a) / Math.max(1e-6, b - a)));
const hl = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const L3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const no = k => k[0] === 's' ? +k.slice(1) : -1;
const antara = (k, a, b) => no(k) >= a && no(k) <= b;
const XB = 0, XL = 600;
const arahKe = (dari, ke) => Math.atan2(ke[0] - dari[0], -(ke[1] - dari[1])) * 180 / Math.PI;   // putar supaya menghadap titik


// ---------------------------------------------------------------- tekstur HD (2 Jan 2027, permintaan Xb: detail, tekstur, HD)
const TEX = {};
function batuVulkanikTex(seed = 5) {   // basalt hitam: lempeng tak beraturan, retak halus, bintik mineral
  const k = 'bv' + seed; if (TEX[k]) return TEX[k];
  const r = acak(seed);
  return TEX[k] = kanvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#35312f'; g.fillRect(0, 0, w, h);
    const titik = []; for (let i = 0; i < 70; i++) titik.push([r(0, w), r(0, h), r(-22, 22)]);
    const img = g.getImageData(0, 0, w, h), d = img.data;
    for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
      let b1 = 1e9, b2 = 1e9, kk = 0;
      for (const [px, py, c] of titik) { let dx = Math.abs(px - x), dy = Math.abs(py - y); dx = Math.min(dx, w - dx); dy = Math.min(dy, h - dy); const dd = dx * dx + dy * dy; if (dd < b1) { b2 = b1; b1 = dd; kk = c; } else if (dd < b2) b2 = dd; }
      const tepi = Math.sqrt(b2) - Math.sqrt(b1), v = 58 + kk + (tepi < 3 ? -34 : tepi < 7 ? -12 : Math.min(14, tepi * 0.4));
      for (const [ox, oy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const i = ((y + oy) * w + x + ox) * 4; const n = (Math.random() - 0.5) * 16; d[i] = v + n + 4; d[i + 1] = v + n; d[i + 2] = v + n - 2; d[i + 3] = 255; }
    }
    g.putImageData(img, 0, 0);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r(140, 200)},${r(130, 180)},${r(120, 170)},${r(0.1, 0.35)})`; g.fillRect(r(0, w), r(0, h), r(1, 3), r(1, 3)); }
    g.strokeStyle = 'rgba(10,8,8,0.55)'; for (let i = 0; i < 40; i++) { g.lineWidth = r(1, 2.5); g.beginPath(); let x = r(0, w), y = r(0, h); g.moveTo(x, y); for (let j = 0; j < 6; j++) { x += r(-30, 30); y += r(-30, 30); g.lineTo(x, y); } g.stroke(); }
  }, [1, 1]);
}
function perungguTex() {   // perunggu sikat dengan ukiran kawung, goresan dan patina
  if (TEX.pr) return TEX.pr;
  const r = acak(77);
  return TEX.pr = kanvasTex(512, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#b88a44'); gr.addColorStop(0.5, '#d8a858'); gr.addColorStop(1, '#a87a38'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1400; i++) { g.strokeStyle = `rgba(${r(0, 1) < 0.5 ? '255,230,180' : '90,60,20'},${r(0.04, 0.12)})`; g.lineWidth = 1; const y = r(0, h); g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + r(-4, 4)); g.stroke(); }
    g.strokeStyle = 'rgba(70,44,14,0.6)'; g.lineWidth = 3;
    for (let y = 32; y < h; y += 64) for (let x = 32; x < w; x += 64) for (const [a, b] of [[0, 1], [Math.PI / 2, 1], [Math.PI, 1], [Math.PI * 1.5, 1]]) { g.beginPath(); g.ellipse(x + Math.cos(a) * 14, y + Math.sin(a) * 14, 14, 8, a, 0, Math.PI * 2); g.stroke(); }
    for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r(40, 80)},${r(110, 140)},${r(90, 120)},${r(0.1, 0.3)})`; g.beginPath(); g.ellipse(r(0, w), r(0, h), r(3, 16), r(2, 10), r(0, 3), 0, 7); g.fill(); }
    for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(255,240,200,${r(0.2, 0.5)})`; g.lineWidth = 1; g.beginPath(); const x = r(0, w), y = r(0, h); g.moveTo(x, y); g.lineTo(x + r(-30, 30), y + r(-12, 12)); g.stroke(); }
  }, [1, 1]);
}
function kayuHalusTex(warna = [116, 76, 44], seed = 21) {
  const k = 'kh' + seed; if (TEX[k]) return TEX[k];
  const r = acak(seed);
  return TEX[k] = kanvasTex(256, 1024, (g, w, h) => {
    g.fillStyle = `rgb(${warna})`; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 180; i++) { const x = r(0, w), v = r(-40, 30); g.strokeStyle = `rgba(${warna[0] + v},${warna[1] + v * 0.7},${warna[2] + v * 0.5},${r(0.3, 0.8)})`; g.lineWidth = r(1, 4); g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= h; y += 32) g.lineTo(x + Math.sin(y * 0.01 + i) * r(1, 6), y); g.stroke(); }
    for (let i = 0; i < 6; i++) { g.strokeStyle = 'rgba(50,28,12,0.6)'; g.lineWidth = 2; const x = r(20, w - 20), y = r(40, h - 40); for (let k2 = 1; k2 < 5; k2++) { g.beginPath(); g.ellipse(x, y, k2 * 4, k2 * 10, 0, 0, 7); g.stroke(); } }
  }, [1, 1]);
}
function gunungBatu(induk, x, y, s, seed, atas = [0.42, 0.38, 0.4], bawah = [0.22, 0.3, 0.2]) {   // gunung bergerigi dari bola yang diacak, bertekstur batu
  const r = acak(seed), geo = new THREE.IcosahedronGeometry(1, 5), p = geo.attributes.position, col = [];
  const f = (a, b, c) => Math.sin(a * 2.1 + seed) * 0.5 + Math.sin(b * 3.7 + seed * 1.3) * 0.3 + Math.sin(c * 5.3 + a * 2.0) * 0.2 + Math.sin(a * 9.1 + b * 7.7) * 0.08;
  for (let i = 0; i < p.count; i++) {
    let vx = p.getX(i), vy = p.getY(i), vz = p.getZ(i);
    if (vz < 0) vz *= 0.1;
    const k = 1 + f(vx, vy, vz) * 0.28; vx *= k; vy *= k; vz = Math.max(0, vz) * k * (1.25 + 0.35 * Math.sin(vx * 1.7 + seed));
    p.setXYZ(i, vx, vy, vz);
    const t = Math.min(1, vz / 1.2); const c = t > 0.78 ? [0.86, 0.84, 0.82] : bawah.map((b, j) => b + (atas[j] - b) * t);
    col.push(...c);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: batuVulkanikTex(9), vertexColors: true, flatShading: true, roughness: 0.95 }));
  m.scale.set(s, s * r(0.6, 0.9), s * r(0.55, 0.8)); m.position.set(x, y, -0.5); m.rotation.z = r(0, 6.28); induk.add(m); return m;
}
const UMBUL = [];
function umbul(induk, x, y, tinggi, warna, seed, robek = false) {   // umbul-umbul: tiang bambu melengkung, kain panjang berkibar
  const g = grup([x, y, 0], induk), r = acak(seed);
  silinder([0.12, 0.12, tinggi], [0, 0, tinggi / 2], polos([0.6, 0.52, 0.3], 0.6), g, 0.01);
  for (let i = 1; i < 6; i++) silinder([0.14, 0.14, 0.05], [0, 0, tinggi * i / 6], polos([0.45, 0.38, 0.2], 0.6), g, 0.01);
  const L = tinggi * 0.55, geo = new THREE.PlaneGeometry(0.9, L, 4, 18);
  const tex = kanvasTex(64, 512, (c, w, h) => { warna.forEach((cl, i) => { c.fillStyle = cl; c.fillRect(0, i * h / warna.length, w, h / warna.length + 1); }); if (robek) { c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 14; i++) { c.beginPath(); c.moveTo(r(0, w), h); c.lineTo(r(0, w), h - r(20, 120)); c.lineTo(r(0, w), h); c.fill(); } for (let i = 0; i < 8; i++) { c.beginPath(); c.arc(r(0, w), r(0, h), r(3, 9), 0, 7); c.fill(); } } }, [1, 1]);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.9, transparent: robek, alphaTest: robek ? 0.5 : 0 }));
  m.rotation.x = Math.PI / 2; m.position.set(0.5, 0, tinggi - L / 2 - 0.1); g.add(m); m.castShadow = true;
  UMBUL.push({ m, asal: Float32Array.from(geo.attributes.position.array), L, fase: r(0, 6) });
  return g;
}
function kibarUmbul(det, kuat) {
  for (const u of UMBUL) { const p = u.m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x0 = u.asal[i * 3], y0 = u.asal[i * 3 + 1], t = (u.L / 2 - y0) / u.L; p.setZ(i, Math.sin(det * 3.2 * kuat + u.fase + t * 5 + x0 * 2) * 0.22 * t * kuat); p.setX(i, x0 + t * t * 0.4 * kuat); } p.needsUpdate = true; u.m.geometry.computeVertexNormals(); }
}
function tenda(induk, x, y, rot, seed) {
  const g = grup([x, y, 0], induk, [0, 0, R(rot)]), r = acak(seed);
  const kainT = kainPola(lurikTex(['#e8dcc0', '#c8b890', '#d8c8a0'][seed % 3], ['#8a2a1a', '#2a3a5a'], [3, 2], seed));
  piramida(2.6, 0.08, 2.8, [0, 0, 1.4], kainT, g);
  kotak([1.0, 0.05, 1.4], [0, -1.31, 0.7], polos([0.15, 0.1, 0.08], 0.9), 0.01, g);
  silinder([0.06, 0.06, 0.8], [0, 0, 3.0], polos([0.5, 0.4, 0.25], 0.7), g, 0.01);
  for (let i = 0; i < 3; i++) kotak([0.5, 0.5, 0.6], [1.6 + i * 0.55, r(-0.6, 0.6), 0.3], bahan(kayuHalusTex([120, 80, 46], 30 + i)), 0.04, g);
  return g;
}
function tong(induk, pos, seed) { const g = grup(pos, induk); silinder([0.7, 0.7, 0.9], [0, 0, 0.45], bahan(kayuHalusTex([110, 70, 40], 40 + seed)), g, 0.04); for (const z of [0.12, 0.45, 0.78]) silinder([0.74, 0.74, 0.06], [0, 0, z], polos([0.25, 0.22, 0.2], 0.4, 0.6), g, 0.01); return g; }
function jerami(induk, pos, rot) { const g = grup(pos, induk, [0, 0, R(rot)]); const m = new THREE.MeshStandardMaterial({ map: kanvasTex(128, 128, (c, w, h) => { c.fillStyle = '#c8a050'; c.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { c.strokeStyle = `rgba(${Math.random() < 0.5 ? '240,210,120' : '130,90,30'},0.6)`; c.beginPath(); const x = Math.random() * w, y = Math.random() * h; c.moveTo(x, y); c.lineTo(x + Math.random() * 20 - 10, y + 3); c.stroke(); } }, [2, 1]), roughness: 1 }); kotak([1.4, 0.8, 0.8], [0, 0, 0.4], m, 0.12, g); for (const x of [-0.35, 0.35]) kotak([0.06, 0.84, 0.84], [x, 0, 0.4], polos([0.4, 0.3, 0.15], 0.8), 0.01, g); return g; }
function gerobak(induk, pos, rot, seed) { const g = grup(pos, induk, [0, 0, R(rot)]), K2 = bahan(kayuHalusTex([100, 66, 38], 50 + seed)); kotak([2.2, 1.3, 0.5], [0, 0, 0.9], K2, 0.03, g); for (const sx of [-1, 1]) { silinder([1.1, 1.1, 0.12], [sx * 0.6, -0.72, 0.55], K2, g, 0.02, [0, 0, R(90)]); silinder([0.3, 0.3, 0.16], [sx * 0.6, -0.72, 0.55], polos([0.2, 0.2, 0.2], 0.4, 0.6), g, 0.02, [0, 0, R(90)]); } kotak([0.12, 2.2, 0.12], [0, 1.6, 0.8], K2, 0.01, g, [R(-8), 0, 0]); for (let i = 0; i < 3; i++) kotak([0.5, 0.5, 0.5], [-0.6 + i * 0.6, 0, 1.4], polos([[0.6, 0.3, 0.15], [0.5, 0.45, 0.3], [0.3, 0.3, 0.25]][i], 0.8), 0.05, g); g.rotation.x = R(seed % 2 ? 0 : 12); return g; }
function asap(induk, pos, tinggi, seed) {   // tiang asap dari kejauhan (bukan api)
  const g = grup(pos, induk), r = acak(seed), m = new THREE.SpriteMaterial({ map: puffTex, color: lin(0.42, 0.36, 0.34), transparent: true, opacity: 0.35, depthWrite: false });
  for (let i = 0; i < 18; i++) { const s = new THREE.Sprite(m); const t = i / 18; s.position.set(Math.sin(t * 3 + seed) * t * 3, t * 2, t * tinggi); s.scale.setScalar(2 + t * 8); s.userData.t = t; g.add(s); }
  return g;
}
// ---------------------------------------------------------------- bahan
const BATU_H = () => new THREE.MeshStandardMaterial({ map: batuVulkanikTex(5), bumpMap: batuVulkanikTex(5), bumpScale: 3, color: lin(0.62, 0.6, 0.64), roughness: 0.82 });
const BARA = (k = 3) => new THREE.MeshStandardMaterial({ color: lin(1, 0.35, 0.06), emissive: lin(1, 0.32, 0.05), emissiveIntensity: k });
const PERUNGGU = () => new THREE.MeshStandardMaterial({ map: perungguTex(), bumpMap: perungguTex(), bumpScale: 1.5, metalness: 0.78, roughness: 0.38 });
const KAYU = () => new THREE.MeshStandardMaterial({ map: kayuHalusTex(), bumpMap: kayuHalusTex(), bumpScale: 1.2, roughness: 0.75 });

function tombak(induk, pos, rot = [0, 0, 0], panjang = 3.2, jumbai = [0.75, 0.1, 0.08]) {   // sumbu panjang = y lokal
  const g = grup(pos, induk, rot);
  silinder([0.07, 0.07, panjang], [0, 0, 0], KAYU(), g, 0.01, [R(90), 0, 0]);
  const mata = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.55, 4), PERUNGGU()); mata.rotation.x = 0; mata.position.set(0, panjang / 2 + 0.27, 0); g.add(mata);
  kotak([0.22, 0.06, 0.08], [0, panjang / 2 - 0.02, 0], PERUNGGU(), 0.01, g);
  for (let i = 0; i < 5; i++) kotak([0.05, 0.22, 0.05], [Math.cos(i * 1.26) * 0.08, panjang / 2 - 0.16, Math.sin(i * 1.26) * 0.08], polos(jumbai, 0.9), 0.01, g, [R(12), 0, R(i * 72)]);
  return g;
}
function perisai(induk, pos, rot = [0, 0, 0], r = 0.62, warna = [0.55, 0.16, 0.1]) {   // perisai bundar, muka ke -y lokal
  const g = grup(pos, induk, rot);
  silinder([r * 2, r * 2, 0.1], [0, 0, 0], polos(warna, 0.7), g, 0.03, [R(90), 0, 0]);
  silinder([r * 2 + 0.06, r * 2 + 0.06, 0.06], [0, 0.02, 0], PERUNGGU(), g, 0.02, [R(90), 0, 0]);
  silinder([r * 0.55, r * 0.55, 0.16], [0, -0.06, 0], PERUNGGU(), g, 0.03, [R(90), 0, 0]);
  for (let i = 0; i < 8; i++) kotak([0.07, 0.03, r * 0.5], [Math.sin(i * 0.785) * r * 0.62, -0.06, Math.cos(i * 0.785) * r * 0.62], polos([0.9, 0.75, 0.35], 0.4, 0.6), 0.01, g, [0, R(-i * 45), 0]);
  return g;
}
function ksatria(induk, x, y, rot, seed, lengan = null, tinggi = 1) {   // prajurit Argatoon: helm perunggu berjambul, zirah dada, perisai, tombak
  const g = figuranDetail(induk, x, y, rot, seed, tinggi, lengan), r = acak(seed + 7);
  g.children.forEach(o => { if (o.isGroup && o.position.z > 1.8) o.children.slice(8).forEach(c => c.visible = false); });   // sembunyikan caping/peci
  const kp = g.children.find(o => o.isGroup && o.position.z > 1.8);
  if (kp) { kotak([0.64, 0.6, 0.24], [0, 0, 0.56], PERUNGGU(), 0.06, kp); kotak([0.1, 0.5, 0.3], [0, 0.05, 0.78], polos([0.7, 0.12, 0.08], 0.8), 0.03, kp); kotak([0.64, 0.08, 0.12], [0, -0.3, 0.46], PERUNGGU(), 0.02, kp); }
  kotak([0.94, 0.5, 0.5], [0, 0, 1.5], PERUNGGU(), 0.05, g);
  kotak([0.5, 0.02, 0.2], [0, -0.26, 1.52], polos([0.75, 0.15, 0.08], 0.6), 0.01, g);
  if (r(0, 1) < 0.85) tombak(g, [0.68, -0.28, 1.6 + r(-0.1, 0.3)], [R(r(-8, 8)), 0, 0], 3.0);
  if (r(0, 1) < 0.8) perisai(g, [-0.62, -0.42, 1.25], [0, 0, R(r(-15, 15))], 0.55, [[0.55, 0.16, 0.1], [0.2, 0.3, 0.5], [0.6, 0.45, 0.15]][Math.floor(r(0, 3))]);
  return g;
}
function prajuritBatu(induk, x, y, rot, seed, sk = 1) {   // prajurit batu hitam bermata bara
  const r = acak(seed), g = grup([x, y, 0], induk, [0, 0, R(rot)]); g.scale.setScalar(sk * r(0.95, 1.12));
  const B = BATU_H(), b = g.userData.badan = grup([0, 0, 0], g);
  for (const s of [-1, 1]) kotak([0.42, 0.48, 1.0], [s * 0.24, 0, 0.5], B, 0.06, b);
  kotak([1.0, 0.56, 1.0], [0, 0, 1.45], B, 0.08, b);
  for (const s of [-1, 1]) { kotak([0.52, 0.64, 0.3], [s * 0.66, 0, 1.92], B, 0.06, b, [0, R(s * 12), 0]); kerucut(0.14, 0.02, 0.36, [s * 0.78, 0, 2.2], B, b); }
  kotak([0.4, 0.42, 0.86], [-0.7, 0, 1.38], B, 0.06, b); kotak([0.4, 0.42, 0.86], [0.7, -0.12, 1.45], B, 0.06, b, [R(-30), 0, 0]);
  kotak([0.1, 0.02, 0.5], [r(-0.2, 0.2), -0.29, 1.4], BARA(1.6), 0.01, b, [0, R(r(-30, 30)), 0]);   // retakan bara di dada
  const kp = grup([0, 0, 2.0], b);
  kotak([0.6, 0.56, 0.58], [0, 0, 0.3], B, 0.08, kp);
  kotak([0.66, 0.2, 0.14], [0, -0.22, 0.46], B, 0.04, kp);
  for (const s of [-1, 1]) kotak([0.16, 0.04, 0.05], [s * 0.14, -0.29, 0.36], BARA(4), 0.01, kp, [0, R(s * -14), 0]);
  kerucut(0.1, 0.01, 0.34, [-0.2, 0, 0.72], B, kp); kerucut(0.1, 0.01, 0.34, [0.2, 0, 0.72], B, kp);
  const tb = grup([0.72, -0.45, 1.2], b, [R(-30), 0, 0]);
  silinder([0.09, 0.09, 3.2], [0, 0, 0.6], B, tb, 0.01); kerucut(0.14, 0.01, 0.6, [0, 0, 2.5], BARA(2.2), tb);
  kotak([0.9, 0.14, 1.2], [-0.78, -0.3, 1.3], B, 0.08, b, [0, 0, R(r(-10, 10))]);
  const pasir = kerucut(1.1, 0.05, 0.55, [0, 0, 0.27], polos([0.22, 0.2, 0.2], 0.95), g); pasir.visible = false; g.userData.pasir = pasir;
  return g;
}
function aturRuntuh(g, p) {   // 0 utuh .. 1 jadi gundukan pasir
  const b = g.userData.badan; if (!b) return;
  b.scale.z = Math.max(0.02, 1 - hl(t01(p, 0.2, 1)));
  b.rotation.x = Math.sin(g.id) * 0.15 * t01(p, 0, 0.3);
  g.userData.pasir.visible = p > 0.3; g.userData.pasir.scale.set(0.5 + p * 0.5, 0.5 + p * 0.5, Math.max(0.01, hl(t01(p, 0.3, 1))));
}
function gajahBatu(induk, pos, rot) {
  const g = grup(pos, induk, [0, 0, R(rot)]), B = BATU_H();
  kotak([2.8, 5.2, 2.8], [0, 0, 3.4], B, 0.3, g);
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) silinder([1.1, 1.1, 2.4], [sx * 0.9, sy * 1.7, 1.2], B, g, 0.1);
  const k = grup([0, -2.9, 3.9], g); kotak([2.2, 1.8, 2.0], [0, -0.4, 0], B, 0.25, k);
  for (const s of [-1, 1]) { kotak([0.2, 1.6, 1.9], [s * 1.25, 0.1, 0.1], B, 0.08, k, [0, 0, R(s * 25)]); kotak([0.22, 0.05, 0.08], [s * 0.55, -1.32, 0.4], BARA(4), 0.01, k); }
  for (let i = 0; i < 6; i++) kotak([0.6 - i * 0.05, 0.6 - i * 0.05, 0.55], [0, -1.35 - i * 0.12, -0.4 - i * 0.5], B, 0.06, k, [R(-i * 8), 0, 0]);
  for (const s of [-1, 1]) silinder([0.22, 0.22, 1.5], [s * 0.6, -1.7, -0.6], polos([0.75, 0.7, 0.6], 0.5), k, 0.03, [R(-60), 0, 0]);
  kotak([2.4, 2.4, 1.2], [0, 0.3, 5.4], polos([0.15, 0.1, 0.1], 0.7), 0.06, g); kotak([2.6, 2.6, 0.12], [0, 0.3, 4.85], PERUNGGU(), 0.02, g);
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) silinder([0.12, 0.12, 1.6], [sx * 1.1, 0.3 + sy * 1.1, 6.6], PERUNGGU(), g, 0.02);
  piramida(1.9, 0.2, 1.0, [0, 0.3, 7.6], polos([0.35, 0.08, 0.06], 0.7), g);
  kotak([2.9, 4.0, 0.1], [0, 0.6, 4.85], polos([0.45, 0.08, 0.06], 0.8), 0.02, g);
  return g;
}
function rajaKala(induk) {   // raksasa batu hitam setinggi 3 orang
  const g = grup([0, 0, 0], induk), B = BATU_H(), Z = polos([0.11, 0.1, 0.12], 0.55, 0.3), P = PERUNGGU(), bag = [];
  const K = (uk, pos, m, bv, ind, rt) => { const o = kotak(uk, pos, m, bv, ind, rt); bag.push(o); return o; };
  const badan = grup([0, 0, 0], g);
  const kaki = [];
  for (const s of [-1, 1]) { const kk = grup([s * 0.8, 0, 2.8], badan); kaki.push(kk); K([1.1, 1.2, 2.2], [0, 0, -1.4], B, 0.12, kk); K([1.25, 1.35, 0.9], [0, -0.1, -2.4], Z, 0.08, kk); K([1.2, 1.3, 0.5], [0, -0.05, -0.55], P, 0.05, kk); }
  const at = grup([0, 0, 2.8], badan);
  for (let i = 0; i < 5; i++) K([0.55, 0.2, 1.3], [-1.1 + i * 0.55, -0.72, 0.1], i % 2 ? Z : polos([0.35, 0.07, 0.05], 0.8), 0.04, at, [R(8), 0, 0]);
  K([2.9, 1.6, 2.6], [0, 0, 1.9], Z, 0.2, at);
  K([2.5, 0.2, 1.4], [0, -0.82, 2.2], B, 0.08, at); K([0.5, 0.2, 2.2], [0, -0.86, 1.6], P, 0.05, at);
  K([3.0, 1.7, 0.3], [0, 0, 0.75], P, 0.05, at);
  const celah = kotak([0.14, 0.8, 0.22], [-1.47, 0.0, 2.05], BARA(0.9), 0.01, at); celah.userData.celah = true;   // celah selebar dua jari di bawah lengan kanan
  kotak([0.14, 0.9, 0.36], [-1.45, 0.0, 2.05], polos([0.02, 0.02, 0.02], 0.9), 0.01, at);
  K([0.2, 1.7, 2.4], [0, 0.9, 1.6], polos([0.4, 0.06, 0.05], 0.85), 0.02, at);   // jubah
  const bahu = [];
  for (const s of [-1, 1]) {
    const b = grup([s * 1.75, 0, 3.0], at); bahu.push(b);
    K([1.2, 1.5, 0.7], [s * 0.15, 0, 0.2], B, 0.1, b, [0, R(s * 14), 0]);
    for (let i = 0; i < 3; i++) { const o = kerucut(0.14, 0.01, 0.6, [s * 0.15 + (i - 1) * 0.35, 0, 0.75], Z, b); bag.push(o); }
    K([0.85, 0.95, 1.5], [0, 0, -0.8], B, 0.1, b);
    const siku = grup([0, 0, -1.55], b); b.userData.siku = siku;
    K([0.8, 0.9, 1.4], [0, 0, -0.7], Z, 0.1, siku); K([0.9, 1.0, 0.35], [0, 0, -0.3], P, 0.04, siku); K([0.95, 0.95, 0.75], [0, -0.05, -1.5], B, 0.12, siku);
  }
  const gada = grup([0, -0.1, -1.55], bahu[0].userData.siku, [R(-90), 0, 0]);
  silinder([0.26, 0.26, 4.2], [0, 0, 1.7], polos([0.16, 0.12, 0.1], 0.7), gada, 0.03);
  const kg = grup([0, 0, 4.0], gada); K([1.6, 1.6, 1.8], [0, 0, 0], B, 0.18, kg); K([1.7, 1.7, 0.2], [0, 0, 0.5], P, 0.03, kg); K([1.7, 1.7, 0.2], [0, 0, -0.5], P, 0.03, kg);
  for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const z of [-0.45, 0.45]) { const o = kerucut(0.18, 0.01, 0.5, [x * 0.95, y * 0.95, z], Z, kg); o.rotation.set(y * R(-90), x * R(90), 0); bag.push(o); }
  K([0.26, 0.26, 0.2], [0, 0, 5.0], Z, 0.02, at);
  const kp = grup([0, 0, 3.55], at);
  K([1.5, 1.35, 1.55], [0, 0, 0.75], B, 0.16, kp);
  K([1.6, 0.35, 0.3], [0, -0.58, 1.15], Z, 0.06, kp, [R(-10), 0, 0]);   // alis tebal
  for (const s of [-1, 1]) { const m = kotak([0.36, 0.06, 0.1], [s * 0.34, -0.69, 0.98], BARA(6), 0.02, kp, [0, R(s * -16), 0]); m.userData.mata = true; K([0.3, 0.12, 0.2], [s * 0.34, -0.7, 0.84], Z, 0.03, kp); }
  K([0.3, 0.3, 0.45], [0, -0.72, 0.68], B, 0.05, kp);
  const mulut = kotak([0.6, 0.06, 0.08], [0, -0.69, 0.36], BARA(3), 0.01, kp); mulut.userData.mulut = true;
  for (let i = 0; i < 6; i++) K([0.38, 0.34, 0.5 + (i % 2) * 0.2], [-0.55 + (i % 3) * 0.55, -0.62 + Math.floor(i / 3) * 0.1, 0.08 - (i % 2) * 0.15], Z, 0.06, kp);   // janggut batu
  K([1.65, 1.5, 0.28], [0, 0, 1.6], P, 0.05, kp);
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; const o = kerucut(0.16, 0.02, 0.6 + (i === 0 ? 0.4 : 0), [Math.sin(a) * 0.68, -Math.cos(a) * 0.62, 2.0], P, kp); bag.push(o); }
  kotak([0.2, 0.08, 0.24], [0, -0.78, 1.62], BARA(5), 0.02, kp);
  const retak = grup([0, 0, 0], at); retak.visible = false;
  const GARIS = [[-1.45, -0.82, 2.6, 0.9, 30], [-1.0, -0.82, 2.9, 0.8, -20], [-0.5, -0.83, 2.6, 0.9, 50], [0, -0.84, 2.1, 1.0, -35], [0.5, -0.83, 1.7, 0.8, 20], [-0.6, -0.83, 1.3, 0.9, -60], [0.8, -0.83, 2.5, 0.7, 70], [1.1, -0.82, 1.2, 0.8, -25]];
  const RG = GARIS.map(([x, y, z, l, a]) => kotak([l, 0.06, 0.07], [x, y, z], BARA(7), 0.01, retak, [0, R(a), 0]));
  for (let i = 0; i < 6; i++) RG.push(kotak([0.08, 0.06, 0.6], [-1.75 - i * 0.02, -0.5 + (i % 2) * 0.4, 2.9 + i * 0.18], BARA(7), 0.01, retak, [R(i * 9), 0, 0]));
  for (let i = 0; i < 6; i++) RG.push(kotak([0.5, 0.06, 0.07], [-0.5 + (i % 3) * 0.5, -0.77, 0.5 + Math.floor(i / 3) * 0.6], BARA(7), 0.01, kp, [0, R(i * 37), 0]));
  RG.slice(-6).forEach(o => o.visible = false);
  bag.forEach(o => { o.userData.asal = o.position.clone(); o.userData.putar = o.rotation.clone(); o.userData.acak = [Math.sin(o.id * 12.9) , Math.cos(o.id * 7.3), Math.sin(o.id * 3.1)]; });
  const lampu = new THREE.PointLight(lin(1, 0.35, 0.1), 0, 9, 1.5); lampu.position.set(-1.0, -1.6, 5.2); g.add(lampu);
  return { g, badan, at, kp, bahu, kaki, gada, kg, retak, RG, bag, celah, lampu };
}

// ---------------------------------------------------------------- bangun
export async function bangun(MM) {
  const S = MM.scene, LG = MM.latarG;
  const HEMI = new THREE.HemisphereLight(lin(1, 0.9, 0.8), lin(0.3, 0.2, 0.15), 0.9); S.add(HEMI);
  const K = new THREE.DirectionalLight(lin(1, 0.8, 0.6), 3); K.castShadow = true; K.shadow.mapSize.set(4096, 4096); K.shadow.bias = -0.0004; K.shadow.normalBias = 0.02; S.add(K, K.target);
  const TEPI = new THREE.DirectionalLight(lin(0.3, 0.5, 1), 1.2); S.add(TEPI, TEPI.target);
  const P0 = siapPola();
  const langitTex = stops => kanvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, [1, 1]);
  const LANGIT = {
    pagi: langitTex([[0, '#3a6aa8'], [0.38, '#8ab4dc'], [0.5, '#f2d2a0'], [0.56, '#ffe6b8'], [1, '#3a2a1e']]),
    malam: langitTex([[0, '#04060d'], [0.38, '#0e1630'], [0.5, '#1c2446'], [0.56, '#232040'], [1, '#0a0808']]),
    fajar: langitTex([[0, '#27304f'], [0.36, '#7a5a78'], [0.48, '#e8907a'], [0.55, '#ffc890'], [1, '#2a1e1a']]),
    perang: langitTex([[0, '#1e1420'], [0.33, '#6a2420'], [0.47, '#c8502a'], [0.55, '#f09a4a'], [1, '#2a1812']]),
    muram: langitTex([[0, '#120c12'], [0.35, '#3e1a1a'], [0.48, '#7a3222'], [0.55, '#a8582e'], [1, '#1a100c']]),
    senja: langitTex([[0, '#4a5a9a'], [0.34, '#d07a6a'], [0.47, '#ffa050'], [0.55, '#ffe09a'], [1, '#3a2418']]),
  };
  const kubah = (g, x) => { const m = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 16), new THREE.MeshBasicMaterial({ map: LANGIT.pagi, side: THREE.BackSide, fog: false })); m.rotation.x = Math.PI / 2; m.position.set(x, 0, 0); g.add(m); return m; };
  const SET = {};

  // ---------------- pakaian tokoh (baru untuk video ini)
  const ROMPI = kainPola(lurikTex('#7a4a26', ['#e2c27a', '#2a160a'], [1.5, 1.5], 71)), LENGAN = kain([0.86, 0.8, 0.66]);
  const SABUK_M = kainPola(ceplokTex('#8a1c14', '#e8b850', '#f6e6c0', [1, 3]));
  const pakaianArga = { baju: ROMPI, lengan: LENGAN, celana: kain([0.26, 0.17, 0.1]), celana_pendek: 0.62, manset: kain([0.45, 0.28, 0.14]), sepatu: polos([0.3, 0.2, 0.12], 0.7), sol: null,
    detail(at, zb) {
      kotak([0.2, 0.5, 1.0], [-0.05, 0, zb + 0.02], SABUK_M, 0.02, at, [0, R(34), 0]);
      kotak([0.92, 0.48, 0.12], [0, 0, zb - 0.38], P0.kulitTali, 0.02, at); kotak([0.13, 0.02, 0.12], [0.12, -0.245, zb - 0.38], P0.emas, 0.01, at);
      const lb = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.09), new THREE.MeshStandardMaterial({ map: teksTex('ARGATOON', '#3a1a0a', '#ffd45a', 512, 128, 84), roughness: 0.8 })); lb.rotation.x = Math.PI / 2; lb.position.set(0.2, -0.236, zb + 0.24); at.add(lb);
      kotak([0.5, 0.1, 0.08], [0, -0.2, zb + 0.44], kain([0.45, 0.28, 0.14]), 0.02, at);
    } };
  const arga = buatTokoh('arga', { posisi: [XB + 8, -2], putar: 0, id: 'arga', pakaian: pakaianArga });
  kotak([0.62, 0.58, 0.11], [0, 0, 0.33], SABUK_M, 0.03, arga.kepala); kotak([0.16, 0.12, 0.2], [0.14, 0.31, 0.34], SABUK_M, 0.03, arga.kepala, [0, R(25), 0]);
  const lumpur = []; const LM = polos([0.2, 0.13, 0.08], 0.95);
  for (const [o, p, u] of [[arga.atas, [0.2, -0.24, 0.3], [0.3, 0.02, 0.22]], [arga.atas, [-0.25, -0.24, 0.6], [0.2, 0.02, 0.16]], [arga.kaki[0], [0, -0.236, -0.6], [0.3, 0.02, 0.3]], [arga.kaki[1], [0.05, -0.236, -0.3], [0.24, 0.02, 0.2]], [arga.kepala, [0.18, -0.265, 0.22], [0.14, 0.02, 0.08]], [arga.bahu[1], [0, -0.235, -0.5], [0.3, 0.02, 0.3]]]) { const m = kotak(u, p, LM, 0.01, o); m.visible = false; lumpur.push(m); }
  const ZIRAH = kainPola(ceplokTex('#2a1a12', '#c89040', '#e8c878', [1, 1]));
  const wira = buatTokoh('pakrt', { posisi: [XB + 3, 0], putar: 0, id: 'wira', pakaian: { baju: ZIRAH, lengan: kain([0.55, 0.12, 0.08]), celana: kain([0.12, 0.1, 0.12]), skala: 1.1, detail(at, zb) {
    kotak([0.96, 0.52, 0.66], [0, 0, zb + 0.12], PERUNGGU(), 0.06, at); kotak([0.4, 0.02, 0.4], [0, -0.27, zb + 0.16], polos([0.8, 0.15, 0.08], 0.5), 0.02, at);
    kotak([0.98, 0.5, 0.12], [0, 0, zb - 0.4], P0.kulitTali, 0.02, at); kotak([0.98, 0.12, 1.5], [0, 0.32, zb - 0.2], polos([0.62, 0.08, 0.06], 0.85), 0.02, at);
    for (const s of [-1, 1]) kotak([0.5, 0.6, 0.24], [s * 0.62, 0, zb + 0.5], PERUNGGU(), 0.05, at, [0, R(s * 18), 0]);
  } } });
  kotak([0.66, 0.62, 0.3], [0, 0, 0.5], PERUNGGU(), 0.06, wira.kepala); kotak([0.12, 0.62, 0.5], [0, 0.08, 0.78], polos([0.75, 0.1, 0.06], 0.8), 0.03, wira.kepala); kotak([0.66, 0.1, 0.12], [0, -0.32, 0.38], PERUNGGU(), 0.02, wira.kepala);
  // properti di tangan kanan (siku[0]); sumbu tombak = y lokal lengan bawah
  const tombakA = tombak(arga.siku[0], [0, -0.05, -0.38], [0, 0, 0], 3.2);
  const bambu = grup([0, -0.05, -0.38], arga.siku[0]); silinder([0.08, 0.08, 2.4], [0, 0, 0], polos([0.62, 0.58, 0.3], 0.6), bambu, 0.01, [R(90), 0, 0]); for (let i = 0; i < 5; i++) silinder([0.095, 0.095, 0.04], [0, -1 + i * 0.5, 0], polos([0.45, 0.42, 0.2], 0.6), bambu, 0.01, [R(90), 0, 0]);
  const ikat = grup([0, 0.34, 0.5], arga.atas, [R(-12), R(25), 0]); for (let i = 0; i < 5; i++) tombak(ikat, [(i - 2) * 0.1, 0, 0], [R(90), 0, 0], 3.0 + (i % 2) * 0.2); kotak([0.6, 0.14, 0.1], [0, 0, 0.3], P0.kulitTali, 0.01, ikat); kotak([0.6, 0.14, 0.1], [0, 0, -0.5], P0.kulitTali, 0.01, ikat);
  const perisaiA = perisai(arga.siku[1], [0, -0.32, -0.3], [0, 0, 0], 0.5, [0.35, 0.2, 0.12]);
  const tombakW = tombak(wira.siku[0], [0, -0.05, -0.38], [0, 0, 0], 3.4, [0.9, 0.75, 0.2]);
  const perisaiW = perisai(wira.siku[1], [0, -0.32, -0.3], [0, 0, 0], 0.6, [0.6, 0.1, 0.08]);
  const TOKOH = [arga, wira];

  // ================================================================ SET BARAK (markas kesatria)
  { const X = XB, g = SET.barak = grup([0, 0, 0], LG); g.kubah = kubah(g, X);
    kotak([300, 300, 0.2], [X, 0, -0.1], bahan(rumputTex([70, 70], 5), 0.95), 0, g);
    { const tt = kanvasTex(1024, 1024, (c, w, h) => { const r = acak(12); c.fillStyle = '#8a6a48'; c.fillRect(0, 0, w, h); for (let i = 0; i < 12000; i++) { const v = r(-40, 40); c.fillStyle = `rgba(${150 + v},${116 + v},${82 + v * 0.8},${r(0.2, 0.6)})`; c.beginPath(); c.ellipse(r(0, w), r(0, h), r(1, 6), r(1, 4), r(0, 3), 0, 7); c.fill(); } for (let i = 0; i < 220; i++) { const v = r(-20, 30); c.fillStyle = `rgb(${120 + v},${112 + v},${104 + v})`; c.beginPath(); c.ellipse(r(0, w), r(0, h), r(4, 12), r(3, 9), r(0, 3), 0, 7); c.fill(); c.strokeStyle = 'rgba(40,30,20,0.5)'; c.stroke(); } for (let i = 0; i < 60; i++) { c.strokeStyle = 'rgba(70,50,30,0.35)'; c.lineWidth = r(2, 5); c.beginPath(); const x = r(0, w), y = r(0, h); c.moveTo(x, y); c.quadraticCurveTo(x + r(-60, 60), y + r(-60, 60), x + r(-120, 120), y + r(-120, 120)); c.stroke(); } }, [6, 6]);
      kotak([40, 40, 0.1], [X, 4, 0.0], new THREE.MeshStandardMaterial({ map: tt, bumpMap: tt, bumpScale: 2, roughness: 0.95 }), 0, g);
      kotak([3.2, 30, 0.12], [X, 0, 0.01], new THREE.MeshStandardMaterial({ map: batuTex([1, 9], 8, 0.15), bumpMap: batuTex([1, 9], 8, 0.15), bumpScale: 2, roughness: 0.9 }), 0, g); }
    const TB = bahan(batuTex([8, 1], 3, 0.2), 0.9);
    for (const [x, y, w, d] of [[0, 24, 44, 1.4], [-22, 4, 1.4, 40], [22, 4, 1.4, 40], [-13, -16, 18, 1.4], [13, -16, 18, 1.4]]) { kotak([w, d, 4.4], [X + x, y, 2.2], TB, 0.05, g); const n = Math.round(Math.max(w, d) / 1.6); for (let i = 0; i < n; i++) kotak([w > d ? 0.8 : w * 1.02, w > d ? d * 1.02 : 0.8, 0.6], [X + x + (w > d ? -w / 2 + 0.8 + i * 1.6 : 0), y + (w > d ? 0 : -d / 2 + 0.8 + i * 1.6), 4.7], TB, 0.03, g); }
    for (const [x, y] of [[-22, 24], [22, 24], [-22, -16], [22, -16], [-5, -16], [5, -16]]) { kotak([3.2, 3.2, 7.5], [X + x, y, 3.75], TB, 0.08, g); piramida(2.6, 0.3, 2.2, [X + x, y, 8.6], TERAKOTA([1, 1]), g); }
    joglo(g, X, 16, 13, 0, 2, 0.45);
    for (let i = 0; i < 3; i++) { joglo(g, X - 16, 12 - i * 9, 7, 90, 10 + i); joglo(g, X + 16, 12 - i * 9, 7, -90, 20 + i); }
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(7, 1.2), new THREE.MeshStandardMaterial({ map: teksTex('ARGATOON', '#8a1f1a', '#ffd45a', 1024, 176, 150, '#ffd45a'), side: THREE.DoubleSide, roughness: 0.8 })); sp.rotation.x = Math.PI / 2; sp.position.set(X, 9.3, 5.6); g.add(sp);
    for (const sx of [-1, 1]) { silinder([0.16, 0.16, 9], [X + sx * 9, -12, 4.5], KAYU(), g, 0.02); const bd = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 4.2), new THREE.MeshStandardMaterial({ map: kanvasTex(128, 384, (c, w, h) => { c.fillStyle = '#8a1f1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffd45a'; c.fillRect(8, 8, w - 16, 10); c.fillRect(8, h - 18, w - 16, 10); c.font = 'bold 64px sans-serif'; c.textAlign = 'center'; 'ARGA'.split('').forEach((ch, i) => c.fillText(ch, w / 2, 90 + i * 74)); }), side: THREE.DoubleSide })); bd.rotation.x = Math.PI / 2; bd.position.set(X + sx * 9 + 0.75, -12, 6.4); g.add(bd); }
    // rak tombak dan orang-orangan jerami latihan
    for (const [x, y, rt] of [[-8, 9, 0], [8, 9, 0]]) { const rk = grup([X + x, y, 0], g, [0, 0, R(rt)]); for (const s of [-1, 1]) kotak([0.2, 0.3, 2.2], [s * 1.6, 0, 1.1], KAYU(), 0.02, rk); kotak([3.6, 0.3, 0.2], [0, 0, 1.9], KAYU(), 0.02, rk); kotak([3.6, 0.3, 0.2], [0, 0, 0.5], KAYU(), 0.02, rk); for (let i = 0; i < 7; i++) tombak(rk, [-1.35 + i * 0.45, -0.2, 1.6], [R(80), 0, 0], 3.0); }
    const JERAMI = polos([0.78, 0.64, 0.32], 0.95), KARUNG = polos([0.6, 0.5, 0.36], 0.95);
    SET.barak.jerami = []; for (let i = 0; i < 4; i++) { const d = grup([X - 12.5, -3 + i * 3, 0], g, [0, 0, R(90)]); silinder([0.14, 0.14, 2.6], [0, 0, 1.3], KAYU(), d, 0.02); kotak([0.8, 0.5, 1.0], [0, 0, 1.6], JERAMI, 0.1, d); kotak([1.6, 0.2, 0.2], [0, 0, 1.9], KAYU(), 0.02, d); kotak([0.5, 0.45, 0.5], [0, 0, 2.45], KARUNG, 0.1, d); for (let k = 0; k < 6; k++) helai(d, [0, 0, 1.1], [Math.sin(k) * 0.3, -0.2, -1], 0.35, 0.05, JERAMI, 0.5, 0.7); SET.barak.jerami.push(d); }
    // kesatria berlatih berpasangan (siang)
    SET.barak.latih = []; { const rl = acak(41); for (let i = 0; i < 14; i++) { const x = X - 9 + (i % 7) * 3, y = 4.5 + Math.floor(i / 7) * 3.4, hadap = i % 2 ? 180 : 0; SET.barak.latih.push(ksatria(g, x + rl(-0.3, 0.3), y + (i % 2 ? 0.9 : -0.9), hadap + rl(-20, 20), 200 + i, rl(-70, -20))); } }
    // tiang lampu minyak (terlihat, sumber cahaya malam)
    SET.barak.lampu = []; for (const [x, y] of [[1.9, 2.5], [-6, 8], [6, 8], [-3, -6], [5, -4]]) { silinder([0.14, 0.14, 2.6], [X + x, y, 1.3], KAYU(), g, 0.02); kotak([0.5, 0.5, 0.1], [X + x, y, 2.62], KAYU(), 0.02, g); SET.barak.lampu.push(lampuMinyak(g, [X + x, y, 2.67], x === 1.9 ? 12 : 4)); }
    SET.barak.lampu.forEach((l, i) => l.children.forEach(o => { if (o.isPointLight) o.castShadow = i === 0; }));
    const bulan = new THREE.Mesh(new THREE.SphereGeometry(6, 24, 12), new THREE.MeshBasicMaterial({ color: lin(1, 0.97, 0.85), fog: false })); bulan.position.set(X + 30, 150, 60); g.add(bulan); SET.barak.bulan = bulan;
    const bls = new THREE.Mesh(new THREE.SphereGeometry(11, 24, 12), new THREE.MeshBasicMaterial({ color: lin(0.5, 0.6, 0.9), transparent: true, opacity: 0.18, fog: false })); bls.position.copy(bulan.position); g.add(bls); SET.barak.bulanHalo = bls;
    for (let i = 0; i < 10; i++) pohon3d(g, X - 40 + i * 9, 34 + (i % 3) * 5, 1.3, 40 + i, i % 2 ? 'rimbun' : 'tinggi');
    for (const [x, y] of [[-3.5, -14], [3.5, -14], [-19, 20], [19, 20], [-19, -12], [19, -12]]) umbul(g, X + x, y, 8, ['#c81e14', '#f4f0e8'], 800 + x * 7 + y);
    for (const [x, y, r2] of [[12, -8, 10], [13.4, -6.2, 80], [12.2, -5.6, 30], [-13, 18, 0], [-11.4, 18.6, 60]]) jerami(g, [X + x, y, 0], r2);
    for (let i = 0; i < 6; i++) tong(g, [X + 11 + (i % 3) * 0.8, 2 + Math.floor(i / 3) * 0.8, 0], i);
    gerobak(g, [X + 13, -11, 0], 200, 3); gerobak(g, [X - 14, -9, 0], 20, 4);
    { const sm = grup([X - 8, -10, 0], g); silinder([1.6, 1.6, 0.9], [0, 0, 0.45], bahan(batuTex([2, 1], 61, 0.3), 0.9), sm, 0.08); for (const sx of [-1, 1]) silinder([0.12, 0.12, 2.2], [sx * 0.7, 0, 1.1], KAYU(), sm, 0.01); kotak([1.7, 0.14, 0.14], [0, 0, 2.2], KAYU(), 0.01, sm); piramida(1.4, 0.1, 0.7, [0, 0, 2.6], TERAKOTA([1, 1]), sm); }
    for (let i = 0; i < 6; i++) gunung(g, X - 90 + i * 36, 130 + (i % 2) * 20, 60 + (i % 3) * 14, [0.26, 0.36, 0.3]);
    awanVolume(g, [X - 40, 110, 60], 2.4, 3, [1, 0.96, 0.92], [0.72, 0.76, 0.84]); awanVolume(g, [X + 50, 120, 70], 2.6, 7, [1, 0.96, 0.92], [0.72, 0.76, 0.84]);
  }

  // ================================================================ SET LEMBAH SEMBILAN KABUT (medan perang)
  { const X = XL, g = SET.lembah = grup([0, 0, 0], LG); g.kubah = kubah(g, X);
    kotak([400, 400, 0.2], [X, 0, -0.1], bahan(rumputTex([80, 80], 11), 0.95), 0, g);
    const lumpurTex = kanvasTex(1024, 1024, (c, w, h) => { const r = acak(5); c.fillStyle = '#4a3222'; c.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = r(30, 110); c.fillStyle = `rgba(${v},${v * 0.72},${v * 0.5},${r(0.2, 0.6)})`; c.beginPath(); c.ellipse(r(0, w), r(0, h), r(2, 14), r(1, 6), r(0, 3), 0, 7); c.fill(); } for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(20,14,10,${r(0.2, 0.5)})`; c.beginPath(); c.ellipse(r(0, w), r(0, h), r(10, 40), r(4, 14), r(0, 3), 0, 7); c.fill(); } }, [10, 8]);
    const lp = new THREE.Mesh(new THREE.CircleGeometry(36, 48), new THREE.MeshStandardMaterial({ map: lumpurTex, bumpMap: lumpurTex, bumpScale: 2, roughness: 0.78 })); lp.scale.set(1.3, 1, 1); lp.position.set(X, 2, 0.02); lp.receiveShadow = true; g.add(lp);
    rumput(g, X - 80, X + 80, -60, 80, 11000, 61, 0, (x, y) => ((x - X) / 47) ** 2 + ((y - 2) / 36) ** 2 < 1);
    for (let i = 0; i < 9; i++) gunungBatu(g, X - 150 + i * 38, 125 + (i % 2) * 28, 44 + (i % 3) * 12, 300 + i);
    for (const sx of [-1, 1]) for (let i = 0; i < 5; i++) gunungBatu(g, X + sx * (78 + i * 8), -40 + i * 40, 34 + (i % 2) * 8, 320 + i + (sx > 0 ? 10 : 0), [0.4, 0.38, 0.34], [0.2, 0.28, 0.18]);
    awanVolume(g, [X - 50, 110, 48], 2.6, 13, [1, 0.72, 0.55], [0.5, 0.3, 0.3]); awanVolume(g, [X + 55, 125, 56], 2.8, 17, [1, 0.7, 0.52], [0.5, 0.3, 0.3]); awanVolume(g, [X, 150, 64], 3.0, 19, [1, 0.74, 0.58], [0.52, 0.32, 0.3]);
    for (let i = 0; i < 18; i++) pohon3d(g, X - 70 + i * 8 + (i % 3) * 2, -48 - (i % 4) * 5, 1.2, 500 + i, i % 2 ? 'rimbun' : 'tinggi');
    for (let i = 0; i < 8; i++) { tenda(g, X - 30 + i * 8.5, -38 - (i % 2) * 4, 180 + (i % 3) * 15, 60 + i); }
    for (let i = 0; i < 4; i++) gerobak(g, [X - 26 + i * 17, -31 - (i % 2) * 2, 0], i * 40, i);
    for (let i = 0; i < 10; i++) tong(g, [X - 28 + i * 6.1, -33.5 + (i % 3), 0], i);
    for (let i = 0; i < 12; i++) umbul(g, X - 30 + i * 5.4, -16 - (i % 3) * 3, 9 + (i % 2) * 1.5, ['#c81e14', '#f4f0e8'], 700 + i);
    for (let i = 0; i < 12; i++) umbul(g, X - 32 + i * 5.8, 30 + (i % 3) * 4, 10 + (i % 2) * 2, ['#1a1416', '#8a1410', '#1a1416'], 720 + i, true);
    SET.lembah.asap = [asap(g, [X - 60, 80, 0], 40, 1), asap(g, [X + 40, 95, 0], 46, 2), asap(g, [X + 80, 60, 0], 34, 3)];
    { const gen = new THREE.MeshStandardMaterial({ color: lin(0.12, 0.1, 0.09), roughness: 0.05, metalness: 0.2 }); const rg = acak(91); for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(rg(0.5, 1.6), 20), gen); m.scale.set(1, rg(0.4, 0.8), 1); m.position.set(X + rg(-24, 24), rg(-10, 12), 0.03); m.rotation.z = rg(0, 3); g.add(m); } }
    { const rp = acak(93); for (let i = 0; i < 60; i++) { const pn = grup([X + rp(-26, 26), rp(-12, 16), 0], g, [R(rp(-30, 30)), R(rp(-30, 30)), 0]); silinder([0.04, 0.04, 1.1], [0, 0, 0.4], KAYU(), pn, 0.005); kotak([0.16, 0.02, 0.12], [0, 0, 0.92], polos([0.9, 0.9, 0.85], 0.7), 0.005, pn); } }
    for (let k = 0; k < 12; k++) { const r = acak(70 + k); const m = new THREE.Mesh(new THREE.PlaneGeometry(r(40, 70), r(6, 12)), new THREE.MeshBasicMaterial({ map: puffTex, color: lin(1, 0.86, 0.76), transparent: true, opacity: 0.28, depthWrite: false })); m.rotation.x = Math.PI / 2; m.position.set(X + r(-60, 60), r(25, 110), r(1, 6)); g.add(m); }
    const rb = acak(81); for (let i = 0; i < 40; i++) { const a = rb(0, 6.28), d = rb(12, 60); kotak([rb(0.6, 2.2), rb(0.6, 2), rb(0.4, 1.4)], [X + Math.cos(a) * d * 1.3, 2 + Math.sin(a) * d, rb(0, 0.3)], new THREE.MeshStandardMaterial({ map: batuVulkanikTex(40 + (i % 3)), bumpMap: batuVulkanikTex(40 + (i % 3)), bumpScale: 3, color: lin(1.3, 1.22, 1.12), roughness: 0.92 }), 0.2, g, [rb(-0.3, 0.3), rb(-0.3, 0.3), rb(0, 3)]); }
    for (let i = 0; i < 22; i++) { const r = acak(120 + i); tombak(g, [X + r(-22, 22), r(-14, 18), 1.0], [R(90 + r(-30, 30)), R(r(-30, 30)), 0], 3.0); }
    for (let i = 0; i < 10; i++) { const r = acak(150 + i); perisai(g, [X + r(-18, 18), r(-12, 14), 0.08], [R(90), 0, R(r(0, 360))], 0.55, [0.55, 0.16, 0.1]); }
    // batu besar yang dihancurkan gada (s25)
    SET.lembah.batu = []; { const BB = new THREE.MeshStandardMaterial({ map: batuVulkanikTex(33), bumpMap: batuVulkanikTex(33), bumpScale: 3, color: lin(1.2, 1.15, 1.1), roughness: 0.9 }); for (let i = 0; i < 9; i++) { const o = kotak([0.7, 0.7, 0.6], [X - 2.3 + (i % 3) * 0.66, -0.2 + Math.floor(i / 3) * 0.0, 0.3 + Math.floor(i / 3) * 0.55], BB, 0.15, g); o.userData.asal = o.position.clone(); SET.lembah.batu.push(o); } }
    // pasukan Argatoon (selatan, menghadap utara) dan pasukan batu hitam (utara)
    SET.lembah.pasA = grup([0, 0, 0], g); SET.lembah.pasB = grup([0, 0, 0], g);
    { const r = acak(300); let n = 0; for (let yy = -3; yy > -26; yy -= 1.6) for (let xx = -26; xx <= 26; xx += 1.5) { const x = xx + r(-0.35, 0.35), y = yy + r(-0.4, 0.4); if (Math.hypot(x / 1.3, y) < 8.5 || r(0, 1) < 0.35) continue; ksatria(SET.lembah.pasA, X + x, y, 180 + r(-25, 25), 400 + n++, r(-80, -20), r(0.95, 1.05)); if (n > 110) break; } }
    SET.lembah.prajurit = []; { const r = acak(500); let n = 0; for (let yy = 5; yy < 42; yy += 1.9) for (let xx = -28; xx <= 28; xx += 1.8) { const x = xx + r(-0.4, 0.4), y = yy + r(-0.4, 0.4); if (Math.hypot(x / 1.3, y - 2) < 8 || r(0, 1) < 0.3) continue; SET.lembah.prajurit.push(prajuritBatu(SET.lembah.pasB, X + x, y, r(-25, 25), 600 + n++)); if (n > 150) break; } }
    // kesatria yang sudah jatuh (s17 dst)
    SET.lembah.jatuh = grup([0, 0, 0], g); { const r = acak(700); for (let i = 0; i < 14; i++) { const a = r(0, 6.28), d = r(3.5, 10); const k = ksatria(SET.lembah.jatuh, X + Math.cos(a) * d * 1.3, -2 + Math.sin(a) * d * 0.6 - 1.5, r(0, 360), 720 + i, r(-40, 20)); k.rotation.x = R(r(80, 95)); k.position.z = 0.3; } }
    // pasukan bersorak melingkar (akhir)
    SET.lembah.sorak = grup([0, 0, 0], g); { const r = acak(900); let n = 0; for (let ring = 0; ring < 4; ring++) { const rad = 7 + ring * 2.2, m = Math.round(rad * 2.6); for (let i = 0; i < m; i++) { const a = i / m * Math.PI * 2 + ring * 0.3; const x = X - 1.5 + Math.cos(a) * rad * 1.25, y = 0.3 + Math.sin(a) * rad; if (y < -4.2 && Math.abs(x - X + 1.5) < 4.5) continue; const k = ksatria(SET.lembah.sorak, x, y, arahKe([x, y], [X - 1.5, 0.3]) + r(-15, 15), 1000 + n++, -160 + r(-15, 15)); k.children.forEach(o => { if (o.isGroup && o.children.length > 3 && o.position.z > 1.4 && o.position.z < 2.2 && Math.abs(o.position.x) < 0.9 && o.position.y < -0.2 && o.position.x > 0) { o.rotation.x = R(-170); o.position.set(0.66, 0, 2.1); } }); } } }
    // menara pengawas dan peniup terompet (s08)
    const mn = grup([X - 14, -28, 0], g); for (const sx of [-1, 1]) for (const sy of [-1, 1]) silinder([0.22, 0.22, 6.2], [sx * 1.1, sy * 1.1, 3.1], KAYU(), mn, 0.02); kotak([3, 3, 0.25], [0, 0, 6.1], KAYU(), 0.03, mn); for (const s of [-1, 1]) { kotak([3, 0.12, 0.9], [0, s * 1.45, 6.7], KAYU(), 0.02, mn); kotak([0.12, 3, 0.9], [s * 1.45, 0, 6.7], KAYU(), 0.02, mn); } piramida(2.4, 0.2, 1.6, [0, 0, 9.2], TERAKOTA([1, 1]), mn); for (const sx of [-1, 1]) for (const sy of [-1, 1]) silinder([0.12, 0.12, 2.2], [sx * 1.3, sy * 1.3, 7.3], KAYU(), mn, 0.02);
    const pt = figuranDetail(mn, 0.2, 0.2, 40, 77, 1.0, -100); pt.position.z = 6.2; SET.lembah.peniup = pt;
    const trp = grup([0.66, -0.9, 1.9], pt, [R(-70), 0, 0]); kerucut(0.08, 0.3, 1.6, [0, 0, 0.8], P0.emas, trp); kerucut(0.3, 0.42, 0.18, [0, 0, 1.65], P0.emas, trp);
    const bendera = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshStandardMaterial({ color: lin(0.7, 0.1, 0.06), side: THREE.DoubleSide, roughness: 0.9 })); bendera.rotation.x = Math.PI / 2; bendera.position.set(X - 14 + 0.9, -28 + 1.3, 10.6); g.add(bendera); silinder([0.06, 0.06, 3], [X - 14, -28 + 1.3, 9.9], KAYU(), g, 0.01); SET.lembah.bendera = bendera;
    SET.lembah.gajah = gajahBatu(g, [X + 6, 14, 0], 10);
    SET.lembah.raja = rajaKala(g);
    // reruntuhan batu hitam tempat raja jatuh
    SET.lembah.puing = grup([X - 1.5, 0.3, 0], g); { const r = acak(31), B = BATU_H(); for (let i = 0; i < 46; i++) { const a = r(0, 6.28), d = r(0, 1.5) * (1 - i / 60); kotak([r(0.5, 1.4), r(0.5, 1.3), r(0.4, 1.0)], [Math.cos(a) * d, Math.sin(a) * d, Math.max(0.2, 1.2 - d * 0.5 + r(-0.2, 0.2))], B, 0.1, SET.lembah.puing, [r(-0.5, 0.5), r(-0.5, 0.5), r(0, 3)]); } kotak([1.8, 1.6, 0.5], [0.6, 0.6, 1.0], PERUNGGU(), 0.05, SET.lembah.puing, [0.3, 0.2, 0.6]); kerucut(2.0, 0.5, 1.0, [0, 0, 0.5], B, SET.lembah.puing); }
    // debu, pecahan perisai, percik
    SET.lembah.pecahan = grup([0, 0, 0], g); for (let i = 0; i < 12; i++) kotak([0.35, 0.08, 0.35], [0, 0, 0], polos([0.6, 0.1, 0.08], 0.7), 0.01, SET.lembah.pecahan);
    const debuM = new THREE.SpriteMaterial({ map: puffTex, color: lin(0.75, 0.6, 0.48), transparent: true, opacity: 0.55, depthWrite: false });
    SET.lembah.debu = grup([0, 0, 0], g); for (let i = 0; i < 26; i++) { const s = new THREE.Sprite(debuM); s.userData.a = [Math.sin(i * 2.1), Math.cos(i * 1.7), (i % 5) / 5]; SET.lembah.debu.add(s); }
    const bunga = new THREE.SpriteMaterial({ map: puffTex, color: lin(1, 0.72, 0.3), transparent: true, opacity: 1, fog: false, blending: THREE.AdditiveBlending });
    SET.lembah.percik = grup([0, 0, 0], g); for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(bunga); s.userData.a = [Math.sin(i * 3.7), Math.cos(i * 2.3), Math.sin(i * 1.3) * 0.5 + 0.6]; s.scale.setScalar(0.06 + (i % 4) * 0.02); SET.lembah.percik.add(s); }
    SET.lembah.kilatan = new THREE.PointLight(lin(1, 0.7, 0.35), 0, 8, 1.5); g.add(SET.lembah.kilatan);
    const bara = new THREE.SpriteMaterial({ color: lin(1, 0.5, 0.15), transparent: true, opacity: 0.9, fog: false, blending: THREE.AdditiveBlending });
    SET.lembah.bara = grup([X, 4, 0], g); { const r = acak(44); for (let i = 0; i < 120; i++) { const s = new THREE.Sprite(bara); s.position.set(r(-30, 30), r(-20, 30), r(0.5, 9)); s.scale.setScalar(r(0.04, 0.1)); s.userData.f = r(0, 6); SET.lembah.bara.add(s); } }
  }
  const RJ = SET.lembah.raja, Lb = SET.lembah;
  Lb.tumbang = [[-6.6, -2.4, 60, 50], [-3.5, -2.6, -40, -55], [-4.0, 0.6, 160, 40]].map(([x, y, r, m], i) => { const p = prajuritBatu(SET.lembah, XL + x, y, r, 880 + i); p.userData.miring = m; return p; });
  // ---------------------------------------------------------------- pose tokoh per shot
  const DIAM = [0, 0, -6];
  const CAST = {};
  const ANTRE = [];
  function adeg(r, kode, pos, putar, o = {}) { if (F[kode]) ANTRE.push([r, kode, pos, putar, o]); }
  function adegJalan(r, kode, pos, putar, o = {}) {
    const [a, b] = F[kode];
    r.gerak.pindah(a, a, pos); r.gerak.putar_ke(a, a, putar); r.gerak.toleh(a, a, o.toleh || { z: 0, x: 0 });
    for (let k = 0; k < 2; k++) { const L = (o.lengan && o.lengan[k]) || DIAM; r.gerak.lengan_ke(k, a, a, { bahu_x: L[0], bahu_y: L[1], siku: L[2] }); }
    if (o.jalan) r.gerak.jalan(a + 1, b, pos, o.jalan, { lari: !!o.lari });
    if (o.putar2 != null) r.gerak.putar_ke(Math.round(lerp(a, b, 0.3)), Math.round(lerp(a, b, 0.6)), o.putar2);
    if (o.toleh2) r.gerak.toleh(Math.round(lerp(a, b, 0.3)), Math.round(lerp(a, b, 0.7)), o.toleh2);
    if (o.lengan2) for (let k = 0; k < 2; k++) if (o.lengan2[k]) { const L = o.lengan2[k]; r.gerak.lengan_ke(k, Math.round(lerp(a, b, 0.2)), Math.round(lerp(a, b, 0.45)), { bahu_x: L[0], bahu_y: L[1], siku: L[2] }); }
    CAST[kode] = CAST[kode] || []; CAST[kode].push(r);
    if (o.khusus) KHUSUS[kode + r.id] = o.khusus;
  }
  const KHUSUS = {};   // timpa pose setelah gerak: condong, rebah, melayang
  const C = [XL, 0];
  // --- barak
  adeg(arga, 's01', [XB + 7.5, -3], 160, { lengan: [[-10, 0, -40], DIAM], jalan: [XB + 6.5, -1] });
  adeg(arga, 's02', [XB + 8, -2], 15, { lengan: [[-14, 0, -60], DIAM], toleh: { z: 10, x: 8 }, toleh2: { z: -12, x: 4 } });
  adeg(wira, 's03', [XB + 3, 1.5], 0, { jalan: [XB + 3, -2.5], lengan: [[-20, 0, -60], [-30, 0, -70]] });
  adeg(arga, 's03', [XB + 3.7, 3.9], 0, { jalan: [XB + 3.7, 0.0], lengan: [[-14, 0, -60], DIAM] });
  adeg(arga, 's04', [XB - 5.2, 12.2], 38, { lengan: [[-14, 0, -60], [-40, 0, -50]], toleh: { z: -10, x: 5 }, toleh2: { z: 14, x: 2 } });
  adeg(arga, 's05', [XB, 4], 25, { lengan: [[-150, 0, -40], [-20, 0, -30]], lengan2: [[-40, 0, -10], null], toleh: { x: -5 } });
  adeg(arga, 's06', [XB, 4], 15, { lengan: [[-110, 0, -20], [-20, 0, -30]], lengan2: [[-30, 0, -10], null], toleh: { x: -15 } });
  adeg(arga, 's07', [XB, 4], 200, { lengan: [[-160, 0, -40], [-10, 0, -20]] });
  // --- lembah
  adeg(wira, 's12', [XL - 5, -1.2], 215, { lengan: [[-95, 20, -10], [-60, 0, -70]], putar2: 220, khusus: { condong: 14 } });
  adeg(arga, 's13', [XL - 2.5, -8.5], 200, { jalan: [XL - 4.2, -3.8], lari: true, lengan: [[-40, 0, -70], [-30, 0, -40]], toleh: { z: 0, x: -5 } });
  adeg(wira, 's13', [XL - 6.2, -1.0], 150, { lengan: [[-100, 0, -10], [-60, 0, -70]], khusus: { condong: 10 } });
  adeg(wira, 's16', [XL, 0.5], 180, { lengan: [[-40, 0, -40], [-120, 0, -60]], toleh: { x: -25 }, khusus: { condong: -12 } });
  adeg(wira, 's17', [XL - 2.8, -2.6], 200, { lengan: [[-160, 0, -20], [-100, 0, -40]], khusus: { rebah: 'telentang' } });
  for (const k of ['s18', 's19', 's20', 's21', 's22', 's23', 's24', 's25', 's26', 's27', 's28', 's29', 's30', 's31', 's32', 's33', 's34', 's36', 's37', 's38', 's39', 's40', 's41'])
    adeg(wira, k, [XL - 2.8, -2.6], 200, { lengan: [[-160, 0, -20], [-100, 0, -40]], khusus: { rebah: 'telentang' } });
  adeg(arga, 's18', [XL - 4.6, -5.5], 200, { lengan: [[-40, 0, -70], [-30, 0, -40]], toleh: { z: 30, x: -10 } });
  adeg(arga, 's20', [XL - 3.2, -5.2], 170, { lengan: [DIAM, DIAM], toleh: { z: 35, x: -8 }, toleh2: { z: -35, x: -8 } });
  adeg(arga, 's21', [XL - 2.0, -4.0], 200, { lengan: [[-40, 0, -20], DIAM], toleh: { x: 25 }, khusus: { condong: 40, jongkok: 0.35 } });
  adeg(arga, 's22', [XL - 0.3, 1.2], 180, { lengan: [[-165, 10, -20], [-165, 10, -20]], toleh: { x: -25 }, khusus: { condong: -8, tombak: 'atas' } });
  adeg(arga, 's23', [XL - 0.3, 1.2], 180, { lengan: [[-160, 10, -25], [-160, 10, -25]], toleh: { x: -20 }, khusus: { condong: -6, tombak: 'atas', gemetar: 1 } });
  adeg(arga, 's24', [XL - 0.3, 1.0], 180, { lengan: [[-40, 0, -60], [-50, 0, -60]], toleh: { x: -30 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's25', [XL - 0.6, 1.0], 180, { lengan: [[-50, 0, -50], [-60, 0, -60]], toleh: { x: -10 }, khusus: { condong: 35, jongkok: 0.45, tombak: 'depan' } });
  adeg(arga, 's26', [XL + 0.7, 2.8], 200, { lengan: [[-95, 0, -5], [-50, 0, -60]], khusus: { condong: 30, jongkok: 0.5, tombak: 'depan' } });
  adeg(arga, 's27', [XL + 0.7, 2.8], 200, { lengan: [[-95, 0, -5], [-50, 0, -60]], khusus: { condong: 30, jongkok: 0.5, tombak: 'depan' } });
  adeg(arga, 's28', [XL + 0.5, 2.0], 180, { lengan: [[-40, 0, -60], [-60, 0, -60]], toleh: { x: -25 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's29', [XL - 0.8, -0.4], 180, { lengan: [[-120, 0, -20], [-100, 0, -30]], khusus: { melayang: 1, tombak: 'lepas' } });
  adeg(arga, 's30', [XL - 2.6, -4.6], 170, { lengan: [[-160, 0, -10], [-20, 0, -30]], khusus: { rebah: 'telentang' } });
  adeg(arga, 's31', [XL - 2.6, -4.6], 170, { lengan: [[-160, 0, -10], [-20, 0, -30]], khusus: { rebah: 'telentang' } });
  adeg(arga, 's32', [XL - 2.6, -4.6], 170, { lengan: [[-160, 0, -10], [-20, 0, -30]], khusus: { rebah: 'telentang' } });
  adeg(arga, 's34', [XL - 3.6, -3.9], 210, { lengan: [[-70, 0, -10], [-40, 0, -40]], toleh: { x: 20 }, khusus: { condong: 45, jongkok: 0.5, tombak: 'depan' } });
  adeg(arga, 's35', [XB, 4], -45, { lengan: [[-60, 0, -10], [-20, 0, -30]], toleh: { x: 5 } });
  adeg(arga, 's36', [XL - 3.2, -1.6], 190, { lengan: [[-150, 0, -5], [-130, 0, -20]], toleh: { x: -35 }, khusus: { condong: -5, tombak: 'dorong' } });
  adeg(arga, 's37', [XL - 3.2, -1.6], 190, { lengan: [[-150, 0, -5], [-130, 0, -20]], toleh: { x: -35 }, khusus: { condong: -5, tombak: 'dorong' } });
  adeg(arga, 's38', [XL - 3.6, -2.6], 190, { lengan: [[-60, 0, -40], [-40, 0, -40]], toleh: { x: -25 }, khusus: { tombak: 'depan' } });
  adeg(arga, 's39', [XL - 3.8, -3.4], 190, { lengan: [[-30, 0, -70], [-30, 0, -40]], toleh: { x: -30 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's40', [XL - 3.8, -3.4], 160, { lengan: [[-30, 0, -70], DIAM], toleh: { z: 20, x: -5 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's41', [XL - 3.8, -3.4], 180, { lengan: [[-30, 0, -70], DIAM], toleh: { x: 0 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's42', [XL - 1.8, -2.6], 180, { lengan: [[-30, 0, -70], DIAM], toleh: { z: 20 }, toleh2: { z: -20 }, khusus: { tombak: 'tegak' } });
  adeg(wira, 's43', [XL - 3.6, -4.6], 140, { lengan: [[-30, 0, -40], [-40, 0, -60]], toleh: { x: 20 }, khusus: { condong: 12 } });
  adeg(arga, 's43', [XL - 2.0, -2.8], -40, { lengan: [[-30, 0, -70], DIAM], toleh: { x: 10 }, khusus: { tombak: 'tegak' } });
  adeg(wira, 's44', [XL - 3.0, -4.0], 140, { lengan: [[-70, 0, -20], DIAM], toleh: { x: 25 } });
  adeg(arga, 's44', [XL - 2.0, -2.8], -40, { lengan: [[-45, 0, -60], DIAM], toleh: { x: 15 }, khusus: { tombak: 'tegak' } });
  adeg(wira, 's45', [XL - 3.0, -4.0], 140, { lengan: [[-60, 0, -40], DIAM], toleh: { x: 10 } });
  adeg(arga, 's45', [XL - 2.0, -2.8], -40, { lengan: [[-30, 0, -70], DIAM], toleh: { x: 10 }, khusus: { tombak: 'tegak' } });
  adeg(arga, 's46', [XL - 1.6, -2.4], 180, { lengan: [[-175, 0, -10], DIAM], toleh: { x: -20 }, khusus: { tombak: 'angkat' } });
  adeg(wira, 's46', [XL - 3.8, -3.4], 150, { lengan: [[-170, 0, -10], DIAM], toleh: { x: -15 } });
  adeg(arga, 's47', [XL - 1.5, 0.1], 180, { lengan: [[-175, 0, -10], [-20, 0, -20]], toleh: { x: -15 }, khusus: { tombak: 'angkat', naik: 0.95 } });
  // raja: [x, y, z], putar, lengan kanan [bahu, siku], lengan kiri, kepala [x, z], condong
  const RAJA = {
    s09: { p: [XL + 2, 36.2, 4.4], r: 0, ka: [-30, -30], ki: [-20, -20], kp: [8, 0] },
    s14: { p: [XL + 3.6, 9.8, 0], r: -20, ka: [-20, -20], ki: [-30, -20], kp: [12, -10], c: 6, langkah: 1 },
    s15: { p: [XL + 1.5, 6.5, 0], r: -10, ka: [-175, -30], ki: [-40, -30], kp: [-5, 0], c: -6 },
    s16: { p: [XL + 0.4, 4.2, 0], r: 0, ka: [-70, -10], ki: [-30, -20], kp: [15, 0], c: 14 },
    s17: { p: [XL + 0.4, 4.2, 0], r: 0, ka: [-40, -10], ki: [-30, -20], kp: [10, 0], c: 8 },
    s18: { p: [XL + 0.6, 5.0, 0], r: 10, ka: [-110, -20], ki: [-30, -20], kp: [5, 20] },
    s19: { p: [XL + 0.2, 4.6, 0], r: 0, ka: [-175, -30], ki: [-40, -30], kp: [0, 0], c: -6, langkah: 1 },
    s20: { p: [XL - 0.2, 3.4, 0], r: 0, ka: [-175, -30], ki: [-40, -30], kp: [0, 0], c: -6 },
    s21: { p: [XL - 0.2, 3.4, 0], r: 0, ka: [-175, -30], ki: [-40, -30], kp: [0, 0], c: -6 },
    s22: { p: [XL - 0.2, 3.6, 0], r: 0, ka: [-115, -10], ki: [-40, -30], kp: [15, 0], c: 14 },
    s23: { p: [XL - 0.2, 3.6, 0], r: 0, ka: [-118, -10], ki: [-40, -30], kp: [15, 0], c: 14 },
    s24: { p: [XL - 0.2, 4.4, 0], r: 0, ka: [-30, -20], ki: [-20, -60], kp: [-28, 0], c: -10 },
    s25: { p: [XL - 0.2, 4.0, 0], r: 25, ka: [-90, 60], ki: [-40, -30], kp: [10, -20], c: 10 },
    s26: { p: [XL - 0.2, 4.2, 0], r: -15, ka: [-100, -70], ki: [-40, -30], kp: [15, 20], c: 8 },
    s27: { p: [XL - 0.2, 4.2, 0], r: -15, ka: [-100, -70], ki: [-40, -30], kp: [15, 20], c: 8 },
    s28: { p: [XL - 0.2, 4.4, 0], r: 0, ka: [-40, -20], ki: [-30, -30], kp: [10, 0] },
    s29: { p: [XL - 0.2, 3.2, 0], r: 15, ka: [-80, -10], ki: [-40, -30], kp: [15, -10], c: 14 },
    s30: { p: [XL - 1.5, 0.3, 0], r: 0, ka: [-60, -20], ki: [-30, -30], kp: [20, 0] },
    s31: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-178, -25], ki: [-40, -30], kp: [25, 0], c: -8 },
    s32: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-178, -25], ki: [-40, -30], kp: [25, 0], c: -8 },
    s33: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-178, -25], ki: [-40, -30], kp: [25, 0], c: -8 },
    s34: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-70, -5], ki: [-40, -30], kp: [25, 0], c: 18 },
    s36: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-160, -25], ki: [-40, -30], kp: [15, 0], c: -4, retak: 0.15 },
    s37: { p: [XL - 1.5, 0.3, 0], r: 10, ka: [-150, -25], ki: [-50, -30], kp: [-10, 0], c: -6, retak: 0.6 },
    s38: { p: [XL - 1.5, 0.6, 0], r: 20, ka: [-40, -30], ki: [-70, -40], kp: [-20, 10], c: -14, retak: 0.8, gadaJatuh: 1 },
    s39: { p: [XL - 1.5, 0.6, 0], r: 20, ka: [-30, -30], ki: [-60, -40], kp: [-25, 10], c: -10, retak: 1, runtuh: 0.55, gadaJatuh: 1 },
  };
  // ---------------------------------------------------------------- kamera per shot
  const K_ = (set, s, a0, t0, l0, a1 = null, t1 = null, l1 = null, fokus = 6, bukaan = null) => ({ set, s, a0, t0, l0, a1: a1 || a0, t1: t1 || t0, l1: l1 || l0, fokus, bukaan });
  const X = XL;
  const KAM = {
    s01: K_('barak', 'pagi', [XB + 9, -11, 3.4], [XB, 8, 2.0], 24, [XB + 7.5, -10, 3.2], [XB, 8, 2.0], 24, 14),
    s02: K_('barak', 'pagi', [XB + 8.7, -5.0, 2.2], [XB + 7.9, -1.9, 2.1], 38, [XB + 8.4, -4.7, 2.1], [XB + 7.9, -1.9, 2.1], 40, 3.1),
    s03: K_('barak', 'pagi', [XB + 5.6, -8.5, 2.0], [XB + 3.3, -0.8, 2.0], 30, [XB + 5.2, -7.5, 2.0], [XB + 3.3, -1.5, 2.0], 30, 7),
    s04: K_('barak', 'pagi', [XB - 7.5, 15.8, 3.2], [XB - 2, 7, 1.6], 24, [XB - 7.3, 15.5, 3.1], [XB - 1.5, 7, 1.6], 24, 6),
    s05: K_('barak', 'malam', [XB - 3.2, 0.8, 1.5], [XB, 4, 2.0], 28, [XB - 2.8, 1.2, 1.5], [XB, 4, 2.0], 28, 4.6),
    s06: K_('barak', 'malam', [XB + 0.9, 2.5, 0.6], [XB + 0.1, 4.2, 2.6], 28, [XB + 0.7, 2.3, 0.6], [XB + 0.1, 4.2, 2.6], 28, 2.3),
    s07: K_('barak', 'malam', [XB + 8, -9, 5], [XB, 4, 1.0], 24, [XB + 7, -8, 4.6], [XB, 4, 1.0], 24, 12),
    s08: K_('lembah', 'fajar', [X - 16.5, -31.2, 7.6], [X - 13.6, -27.6, 8.0], 30, [X - 16.2, -31.4, 7.9], [X - 13.6, -27.6, 8.1], 30, 4.5),
    s09: K_('lembah', 'perang', [X + 4, -10, 2.6], [X + 2, 34, 6], 26, [X + 4, -8, 2.6], [X + 2, 34, 6.5], 28, 40, 0.0003),
    s10: K_('lembah', 'perang', [X + 24, -18, 14], [X, 2, 1], 24, [X + 21, -15, 12], [X, 2, 1], 24, 30, 0.0003),
    s11: K_('lembah', 'perang', [X + 14, -7.5, 4.2], [X + 10, 0.5, 1.4], 26, [X + 13.6, -7.1, 4.0], [X + 10, 0.5, 1.4], 26, 8),
    s12: K_('lembah', 'perang', [X - 7.4, 2.8, 1.7], [X - 5, -1, 1.9], 26, [X - 7.0, 3.0, 1.7], [X - 5, -1, 1.9], 26, 4.6),
    s13: K_('lembah', 'perang', [X + 0.8, -8.8, 1.6], [X - 3.2, -6.2, 1.6], 26, [X + 0.2, -6.6, 1.6], [X - 4, -3.9, 1.6], 26, 4.4),
    s14: K_('lembah', 'perang', [X - 0.5, 1.2, 0.5], [X + 3.5, 9.5, 5], 22, [X - 0.2, 1.6, 0.5], [X + 3.5, 9.5, 5.5], 22, 9),
    s15: K_('lembah', 'perang', [X + 0.8, 0.6, 0.35], [X + 1.5, 6.5, 7.5], 20, [X + 0.8, 0.8, 0.35], [X + 1.5, 6.5, 8.2], 20, 7),
    s16: K_('lembah', 'perang', [X + 3.6, -1.6, 1.8], [X + 0.1, 1.5, 2.2], 26, null, null, null, 4.4),
    s17: K_('lembah', 'perang', [X - 1.5, -3.8, 2.7], [X - 2.8, -1.3, 0.4], 28, [X - 1.6, -3.9, 2.6], [X - 2.8, -1.3, 0.4], 28, 3),
    s18: K_('lembah', 'perang', [X + 9, -12, 4.5], [X - 1, 2, 1.5], 24, [X + 8, -12.5, 4.0], [X - 1, 2, 1.5], 24, 14),
    s19: K_('lembah', 'perang', [X + 3.6, -5.2, 0.9], [X, 3, 4.2], 22, [X + 3.2, -5.6, 0.9], [X, 3, 4.6], 22, 8),
    s20: K_('lembah', 'muram', [X - 2.6, -8.6, 2.0], [X - 3.2, -5.2, 1.9], 32, [X - 4.6, -8.2, 2.0], [X - 3.2, -5.2, 1.9], 32, 3.6),
    s21: K_('lembah', 'muram', [X + 0.6, -6.8, 1.7], [X - 2.0, -3.8, 1.1], 28, [X + 0.4, -6.6, 1.7], [X - 2.0, -3.8, 1.1], 28, 3.9),
    s22: K_('lembah', 'perang', [X + 3.4, -0.8, 1.5], [X - 0.2, 2.2, 3.2], 22, [X + 3.2, -0.6, 1.5], [X - 0.2, 2.2, 3.2], 22, 3.8),
    s23: K_('lembah', 'perang', [X + 0.9, 2.9, 1.9], [X - 0.3, 1.2, 2.6], 30, [X + 0.8, 2.7, 1.9], [X - 0.3, 1.2, 2.6], 32, 2.1),
    s24: K_('lembah', 'perang', [X + 1.8, -1.8, 1.6], [X - 0.2, 4.4, 6.2], 24, [X + 1.7, -1.6, 1.6], [X - 0.2, 4.4, 6.3], 24, 7),
    s25: K_('lembah', 'perang', [X + 4.2, -1.8, 1.0], [X - 1.0, 1.0, 1.5], 22, [X + 4.0, -1.6, 1.0], [X - 1.0, 1.0, 1.5], 22, 5.2),
    s26: K_('lembah', 'perang', [X + 3.8, 0.6, 0.6], [X + 0.4, 3.4, 1.4], 24, [X + 3.6, 0.9, 0.6], [X + 0.4, 3.4, 1.4], 24, 4.2),
    s27: K_('lembah', 'perang', [X + 3.2, 2.2, 0.9], [X - 0.2, 4.0, 1.3], 28, null, null, null, 3.5),
    s28: K_('lembah', 'perang', [X + 0.8, 3.7, 2.2], [X + 0.5, 2.0, 2.3], 40, [X + 0.7, 3.5, 2.2], [X + 0.5, 2.0, 2.3], 42, 1.75),
    s29: K_('lembah', 'perang', [X + 3.8, -3.4, 1.5], [X - 0.9, 0, 1.8], 22, null, null, null, 5.5),
    s30: K_('lembah', 'muram', [X - 3.4, -6.0, 2.6], [X - 2.6, -2.9, 0.4], 28, [X - 3.4, -5.9, 2.5], [X - 2.6, -2.9, 0.4], 28, 3.2),
    s31: K_('lembah', 'muram', [X - 2.5, -2.9, 0.55], [X - 1.4, 0.8, 7.0], 20, [X - 2.5, -2.9, 0.55], [X - 1.4, 0.8, 7.5], 20, 6, 0.0012),
    s32: K_('lembah', 'perang', [X - 6.6, -3.6, 2.6], [X - 3.0, 0.3, 6.5], 26, [X - 6.4, -3.4, 2.7], [X - 3.0, 0.3, 6.6], 26, 5.5),
    s33: K_('lembah', 'perang', [X - 6.5, -2.2, 4.6], [X - 2.95, 0.3, 5.2], 30, [X - 6.3, -2.0, 4.6], [X - 2.95, 0.3, 5.2], 32, 4.4),
    s34: K_('lembah', 'muram', [X - 6.4, -6.6, 1.3], [X - 3.2, -3.0, 1.0], 24, [X - 6.2, -6.4, 1.2], [X - 3.2, -3.0, 1.0], 24, 4.6),
    s35: K_('barak', 'kilas', [XB - 2.7, 1.3, 1.8], [XB, 4, 2.0], 32, [XB - 2.5, 1.5, 1.8], [XB, 4, 2.0], 32, 3.6),
    s36: K_('lembah', 'muram', [X - 6.4, -3.6, 1.8], [X - 3.0, 0, 3.9], 22, [X - 6.2, -3.4, 1.9], [X - 3.0, 0, 3.9], 22, 4.6),
    s37: K_('lembah', 'muram', [X - 1.4, -4.8, 4.0], [X - 1.6, 0.3, 4.9], 26, [X - 1.2, -4.4, 4.2], [X - 1.6, 0.3, 4.9], 26, 5),
    s38: K_('lembah', 'perang', [X + 5.6, -6.5, 2.4], [X - 1.5, 0.5, 3.6], 24, [X + 5.2, -6.2, 2.4], [X - 1.5, 0.5, 3.6], 24, 9),
    s39: K_('lembah', 'perang', [X + 2.2, -8.6, 2.8], [X - 1.5, 0.5, 3.4], 24, [X + 2.0, -8.0, 2.8], [X - 1.5, 0.5, 3.0], 24, 9),
    s40: K_('lembah', 'senja', [X + 16, -14, 8], [X, 14, 1], 24, [X + 14, -13, 7], [X, 14, 1], 24, 24, 0.0003),
    s41: K_('lembah', 'senja', [X - 22, -30, 16], [X, 6, 0], 22, [X - 20, -28, 15], [X, 6, 0], 22, 38, 0.0002),
    s42: K_('lembah', 'senja', [X + 1, -9.5, 4.5], [X - 1.8, -2.6, 1.6], 26, [X + 0.8, -8.8, 4.2], [X - 1.8, -2.6, 1.7], 26, 7.5),
    s43: K_('lembah', 'senja', [X + 1.6, -6.9, 2.3], [X - 2.6, -3.3, 1.9], 28, [X + 1.3, -6.7, 2.3], [X - 2.6, -3.3, 1.9], 28, 5.5),
    s44: K_('lembah', 'senja', [X + 0.3, -5.8, 1.9], [X - 2.5, -3.4, 1.6], 40, null, null, null, 3.7),
    s45: K_('lembah', 'senja', [X - 0.2, -6.9, 2.5], [X - 3.0, -4.0, 2.4], 36, [X - 0.3, -6.7, 2.5], [X - 3.0, -4.0, 2.4], 38, 4.0),
    s46: K_('lembah', 'senja', [X + 1.6, -10.2, 0.8], [X - 1.6, -2.2, 3.0], 22, [X + 1.2, -9.8, 0.8], [X - 1.6, -2.2, 3.2], 22, 8),
    s47: K_('lembah', 'senja', [X - 0.5, -6.6, 1.0], [X - 1.5, 0.1, 3.8], 22, [X - 0.6, -6.2, 1.0], [X - 1.5, 0.1, 4.0], 22, 6.8),
  };
  const CAM = {}; for (const k in KAM) { const q = KAM[k]; CAM[k] = kamera(q.a0, q.t0, q.l0); CAM[k].far = 450; CAM[k].updateProjectionMatrix(); }
  const SUASANA = {
    pagi: { kunci: [[50, -40, 40], [1, 0.9, 0.76], 3.2], tepi: [[-30, 40, 12], [0.5, 0.65, 1], 0.8], kabut: [0xd8c8b0, 55, 260], hemi: [[0.9, 0.92, 1], [0.35, 0.28, 0.2], 1.1] },
    malam: { kunci: [[30, 150, 60], [0.45, 0.55, 0.95], 0.5], tepi: [[20, 60, 20], [0.4, 0.55, 1], 0.7], kabut: [0x0c1020, 14, 90], hemi: [[0.35, 0.4, 0.6], [0.1, 0.08, 0.06], 0.6] },
    kilas: { kunci: [[30, 150, 60], [0.5, 0.6, 1], 0.6], tepi: [[20, 60, 20], [0.5, 0.65, 1], 1.0], kabut: [0x1a2440, 10, 70], hemi: [[0.4, 0.45, 0.65], [0.1, 0.08, 0.08], 0.5] },
    fajar: { kunci: [[70, 30, 10], [1, 0.62, 0.42], 2.6], tepi: [[-40, 60, 20], [0.55, 0.55, 0.9], 0.9], kabut: [0xd8a090, 20, 160], hemi: [[0.85, 0.72, 0.75], [0.3, 0.2, 0.18], 0.9] },
    perang: { kunci: [[45, -40, 22], [1, 0.6, 0.32], 3.7], tepi: [[-20, 70, 14], [0.45, 0.5, 1], 1.4], kabut: [0x8a4a30, 26, 170], hemi: [[1, 0.68, 0.52], [0.32, 0.18, 0.12], 1.2] },
    muram: { kunci: [[45, -40, 18], [1, 0.5, 0.26], 2.9], tepi: [[-20, 70, 14], [0.5, 0.45, 1], 1.5], kabut: [0x4a2420, 18, 130], hemi: [[0.9, 0.55, 0.45], [0.24, 0.13, 0.1], 1.0] },
    senja: { kunci: [[-50, -60, 16], [1, 0.76, 0.46], 3.8], tepi: [[20, 80, 10], [1, 0.6, 0.35], 1.8], kabut: [0xc08060, 40, 220], hemi: [[1, 0.8, 0.66], [0.34, 0.22, 0.15], 1.3] },
  };
  // ================================================================ NASKAH v2 (2 Jan 2027): desa senjata, upacara seribu senjata, dan adegan baru
  const XD = 1200, XU = 1800;
  const NYALA = (c, k = 2.5) => new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: k, metalness: 0.4, roughness: 0.3 });
  function keris(induk, pos, rot, c = [1, 0.75, 0.3]) { const g = grup(pos, induk, rot); for (let i = 0; i < 7; i++) kotak([0.09 - i * 0.008, 0.03, 0.14], [Math.sin(i * 1.6) * 0.035, 0, 0.18 + i * 0.12], NYALA(c, 1.6), 0.005, g); kotak([0.22, 0.05, 0.06], [0, 0, 0.1], PERUNGGU(), 0.01, g); silinder([0.06, 0.06, 0.22], [0, 0, -0.03], KAYU(), g, 0.01); return g; }
  function pedang(induk, pos, rot, c = [0.8, 0.85, 1]) { const g = grup(pos, induk, rot); kotak([0.11, 0.03, 0.95], [0, 0, 0.62], NYALA(c, 1.4), 0.005, g); kerucut(0.06, 0.005, 0.14, [0, 0, 1.16], NYALA(c, 1.4), g); kotak([0.34, 0.06, 0.06], [0, 0, 0.13], PERUNGGU(), 0.01, g); silinder([0.06, 0.06, 0.22], [0, 0, -0.02], KAYU(), g, 0.01); return g; }
  function busur(induk, pos, rot, c = [0.5, 0.75, 1]) { const g = grup(pos, induk, rot); const t = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.035, 8, 24, Math.PI * 0.9), NYALA(c, 1.6)); t.rotation.set(Math.PI / 2, 0, Math.PI * 0.55); t.position.set(-0.25, 0, 0.6); g.add(t); kotak([0.01, 0.01, 1.16], [0.03, 0, 0.6], polos([0.95, 0.95, 0.9], 0.5), 0, g); return g; }
  function gadaKecil(induk, pos, rot, c = [1, 0.55, 0.25]) { const g = grup(pos, induk, rot); silinder([0.07, 0.07, 0.8], [0, 0, 0.4], KAYU(), g, 0.01); kotak([0.26, 0.26, 0.3], [0, 0, 0.88], NYALA(c, 1.2), 0.05, g); return g; }
  const BUAT = [(i, p, r, c) => keris(i, p, r, c), (i, p, r, c) => tombak(i, p, [R(90), 0, 0], 1.6, [0.75, 0.1, 0.08]), (i, p, r, c) => pedang(i, p, r, c), (i, p, r, c) => busur(i, p, r, c), (i, p, r, c) => gadaKecil(i, p, r, c)];
  const WARNA_SJ = [[1, 0.75, 0.3], [1, 0.45, 0.2], [0.5, 0.8, 1], [0.6, 1, 0.6], [0.9, 0.6, 1]];
  // ---------------- SET DESA (pembuka)
  { const X = XD, g = SET.desa = grup([0, 0, 0], LG); g.kubah = kubah(g, X);
    kotak([400, 400, 0.2], [X, 0, -0.1], bahan(rumputTex([80, 80], 21), 0.95), 0, g);
    const AIR = new THREE.MeshStandardMaterial({ color: lin(0.3, 0.45, 0.5), roughness: 0.06, metalness: 0.3, transparent: true, opacity: 0.92 });
    for (let j = 0; j < 6; j++) for (let i = 0; i < 5; i++) { const x = X - 22 + i * 9, y = 4 + j * 6.5, z = j * 0.35; kotak([8.6, 6.1, 0.3], [x, y, z + 0.05], bahan(rumputTex([4, 3], 30 + i + j), 0.95), 0.05, g); const a = kotak([8.0, 5.5, 0.05], [x, y, z + 0.22], AIR, 0, g); a.receiveShadow = true; }
    rumput(g, X - 26, X + 24, 1.5, 40, 9000, 71, 0.27, (x, y) => ((y - 1) % 6.5) < 0.8 || ((x - X + 26) % 9) < 0.8);
    const sungai = new THREE.Mesh(new THREE.PlaneGeometry(200, 8), AIR); sungai.position.set(X, -8, 0.04); g.add(sungai);
    for (const sy of [-1, 1]) kotak([200, 0.8, 0.3], [X, -8 + sy * 4.2, 0.1], bahan(batuTex([40, 1], 44, 0.4), 0.9), 0.05, g);
    const pr = SET.desa.perahu = grup([X + 6, -8, 0.1], g); kotak([1.4, 4.2, 0.5], [0, 0, 0.25], bahan(kayuHalusTex([96, 62, 36], 61)), 0.15, pr); kotak([1.2, 3.8, 0.1], [0, 0, 0.45], bahan(kayuHalusTex([120, 80, 46], 62)), 0.02, pr);
    SET.desa.ikan = []; for (let i = 0; i < 6; i++) { const ik = kotak([0.16, 0.5, 0.18], [X + 6 + Math.cos(i) * 1.6, -8 - 1.2 + Math.sin(i * 1.3) * 1.6, 0.6], polos([1, 0.55, 0.15], 0.4, 0.2), 0.05, g); SET.desa.ikan.push(ik); }
    SET.desa.riak = []; { const rm = new THREE.MeshBasicMaterial({ color: lin(0.9, 0.95, 1), transparent: true, opacity: 0.5 }); for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 32), rm); m.position.set(X + 2, 12.2, 0.6); g.add(m); SET.desa.riak.push(m); } }
    for (let i = 0; i < 12; i++) kelapa(g, X - 44 + i * 8, -13 - (i % 2) * 2, 4.4 + (i % 3) * 0.4, 80 + i, 6 + (i % 4) * 3);
    for (let i = 0; i < 7; i++) joglo(g, X - 36 + i * 11, -20 - (i % 2) * 4, 7, 180, 90 + i);
    for (let i = 0; i < 6; i++) gunungBatu(g, X - 100 + i * 42, 110 + (i % 2) * 20, 46 + (i % 3) * 10, 400 + i, [0.34, 0.44, 0.3], [0.18, 0.3, 0.16]);
    awanVolume(g, [X - 40, 100, 52], 2.4, 23, [1, 0.96, 0.92], [0.72, 0.76, 0.84]); awanVolume(g, [X + 50, 115, 60], 2.6, 27, [1, 0.96, 0.92], [0.72, 0.76, 0.84]);
    // bengkel pandai besi
    const bk = grup([X - 10, -18, 0], g); for (const sx of [-1, 1]) for (const sy of [-1, 1]) silinder([0.2, 0.2, 3], [sx * 2.2, sy * 1.6, 1.5], KAYU(), bk, 0.02); piramida(3.6, 0.3, 1.6, [0, 0, 3.8], TERAKOTA([2, 1]), bk);
    kotak([1.2, 0.6, 0.35], [0, 0.2, 0.95], polos([0.18, 0.18, 0.2], 0.35, 0.8), 0.04, bk); kotak([0.6, 0.5, 0.75], [0, 0.2, 0.38], bahan(batuTex([1, 1], 63, 0.1)), 0.05, bk);
    const tk = grup([1.6, 1.0, 0], bk); kotak([1.4, 1.2, 1.4], [0, 0, 0.7], bahan(batuTex([1, 1], 64, 0.1)), 0.1, tk); kotak([0.8, 0.1, 0.5], [0, -0.58, 0.7], menyala([1, 0.45, 0.1], 3), 0.02, tk); silinder([0.5, 0.5, 2.2], [0, 0.2, 2.2], bahan(batuTex([1, 2], 65, 0.1)), tk, 0.04);
    const lt = new THREE.PointLight(lin(1, 0.5, 0.2), 8, 6, 1.6); lt.position.set(1.6, 0.2, 0.9); bk.add(lt);
    for (let i = 0; i < 5; i++) BUAT[i % 5](bk, [-1.8 + i * 0.4, 1.4, 1.2], [0, 0, 0], WARNA_SJ[i]);
    SET.desa.percik = grup([0, 0, 0], g); { const pm = new THREE.SpriteMaterial({ map: puffTex, color: lin(1, 0.7, 0.3), transparent: true, blending: THREE.AdditiveBlending, fog: false }); for (let i = 0; i < 30; i++) { const sp = new THREE.Sprite(pm); sp.userData.a = [Math.sin(i * 2.1), Math.cos(i * 1.3), Math.abs(Math.sin(i * 0.7))]; sp.scale.setScalar(0.05); SET.desa.percik.add(sp); } }
    SET.desa.warga = []; { const rw = acak(131); for (let i = 0; i < 18; i++) { const w = figuranDetail(g, X - 20 + rw(0, 40), rw(3, 36), rw(0, 360), 1300 + i, rw(0.9, 1.0), rw(-60, -20)); BUAT[i % 5](w, [0.68, -0.4, 1.0], [R(-60), 0, 0], WARNA_SJ[i % 5]); w.position.z = Math.floor((w.position.y - 1) / 6.5) * 0.35 + 0.3; SET.desa.warga.push(w); } }
  }
  // ---------------- SET UPACARA (alun-alun seribu senjata)
  { const X = XU, g = SET.upacara = grup([0, 0, 0], LG); g.kubah = kubah(g, X);
    kotak([400, 400, 0.2], [X, 0, -0.1], bahan(rumputTex([80, 80], 31), 0.95), 0, g);
    kotak([48, 44, 0.12], [X, 6, 0.0], new THREE.MeshStandardMaterial({ map: batuTex([10, 10], 71, 0.15), bumpMap: batuTex([10, 10], 71, 0.15), bumpScale: 2, roughness: 0.9 }), 0, g);
    SET.upacara.senjata = []; const TB2 = new THREE.MeshStandardMaterial({ map: batuVulkanikTex(77), bumpMap: batuVulkanikTex(77), bumpScale: 2, color: lin(1.6, 1.5, 1.4), roughness: 0.9 });
    { let n = 0; for (let ring = 0; ring < 4; ring++) { const rad = 7 + ring * 2.6, m = 10 + ring * 5; for (let i = 0; i < m; i++) { const a = Math.PI * (0.12 + 0.76 * i / (m - 1)); const x = X + Math.cos(a) * rad * 1.3, y = 3 + Math.sin(a) * rad; const ped = kotak([0.9, 0.9, 0.9 + ring * 0.25], [x, y, (0.9 + ring * 0.25) / 2], TB2, 0.06, g); const tp = [x, y, 0.95 + ring * 0.25]; const sj = BUAT[n % 5](g, tp, [0, 0, R(a * 57)], WARNA_SJ[n % 5]); sj.userData.asal = sj.position.clone(); sj.userData.rot = sj.rotation.clone(); SET.upacara.senjata.push(sj); n++; } } }
    joglo(g, X, 30, 14, 0, 7, 0.5); const sp2 = new THREE.Mesh(new THREE.PlaneGeometry(8, 1.3), new THREE.MeshStandardMaterial({ map: teksTex('ARGATOON', '#8a1f1a', '#ffd45a', 1024, 176, 150, '#ffd45a'), side: THREE.DoubleSide })); sp2.rotation.x = Math.PI / 2; sp2.position.set(X, 23.3, 5.8); g.add(sp2);
    for (let i = 0; i < 10; i++) umbul(g, X - 22 + i * 4.9, 20 + (i % 2) * 2, 9, ['#c81e14', '#f4f0e8'], 900 + i);
    for (let i = 0; i < 5; i++) { joglo(g, X - 30, 0 + i * 9, 7, 90, 110 + i); joglo(g, X + 30, 0 + i * 9, 7, -90, 120 + i); }
    for (let i = 0; i < 6; i++) gunungBatu(g, X - 110 + i * 44, 120 + (i % 2) * 20, 46 + (i % 3) * 10, 420 + i, [0.34, 0.44, 0.3], [0.18, 0.3, 0.16]);
    awanVolume(g, [X - 40, 100, 52], 2.4, 33, [1, 0.96, 0.92], [0.72, 0.76, 0.84]); awanVolume(g, [X + 50, 115, 60], 2.6, 37, [1, 0.96, 0.92], [0.72, 0.76, 0.84]);
    // panggung panglima
    kotak([4, 3, 0.8], [X - 8, 1.5, 0.4], bahan(kayuHalusTex([110, 72, 42], 81)), 0.05, g); kotak([4.2, 3.2, 0.1], [X - 8, 1.5, 0.82], polos([0.6, 0.1, 0.08], 0.85), 0.02, g);
    // anak-anak berbaris dan penonton
    SET.upacara.anak = []; { const ra = acak(141); for (let i = 0; i < 14; i++) { const x = X - 6.5 + (i % 7) * 2.1 + ra(-0.2, 0.2), y = -3.5 - Math.floor(i / 7) * 1.5; if ((Math.abs(x - X) < 0.9 || Math.abs(x - X + 2.5) < 1.0 || Math.abs(x - X - 2.5) < 1.0) && y > -5.5) continue; const a = figuranDetail(g, x, y, 180 + ra(-10, 10), 1400 + i, 0.78, ra(-40, -10)); const sj = BUAT[i % 5](a, [0.72, -0.45, 1.1], [R(-70), 0, 0], WARNA_SJ[i % 5]); sj.visible = false; a.userData.sj = sj; SET.upacara.anak.push(a); } }
    SET.upacara.penonton = []; { const rp = acak(151); for (let i = 0; i < 70; i++) { const a = rp(0, Math.PI * 2), d = rp(19, 24); const x = X + Math.cos(a) * d * 1.1, y = 5 + Math.sin(a) * d * 0.8; if (y > 20) continue; SET.upacara.penonton.push(figuranDetail(g, x, y, arahKe([x, y], [X, 3]), 1500 + i, rp(0.9, 1.02), rp(-60, 20))); } }
    SET.upacara.terbang = []; for (let i = 0; i < 10; i++) { const sj = BUAT[i % 5](g, [0, 0, 0], [0, 0, 0], WARNA_SJ[i % 5]); SET.upacara.terbang.push(sj); }
    SET.upacara.jejak = []; { const jm = new THREE.SpriteMaterial({ map: puffTex, color: lin(1, 0.8, 0.4), transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, fog: false }); for (let i = 0; i < 60; i++) { const sp = new THREE.Sprite(jm); sp.scale.setScalar(0.25); g.add(sp); SET.upacara.jejak.push(sp); } }
  }
  // ---------------- tokoh baru
  const bajuTani = kainPola(lurikTex('#4a5a3a', ['#d8c8a0', '#2a2010'], [1.5, 1.5], 91)), bajuNelayan = kainPola(lurikTex('#2a4a6a', ['#e8e0c8', '#1a2a3a'], [1.5, 1.5], 92)), celemek = kainPola(ceplokTex('#5a3a22', '#c8953c', '#e8d0a0', [1, 1]));
  const petani = buatTokoh('busri', { posisi: [XD + 2, 12], putar: 0, id: 'petani', pakaian: { baju: bajuTani, lengan: bajuTani, rok: kain([0.3, 0.22, 0.14]), detail: null } });
  kerucut(0.62, 0.04, 0.32, [0, 0, 0.62], siapPola().caping, petani.kepala);
  const nelayan = buatTokoh('dodi', { posisi: [XD + 6, -8], putar: 0, id: 'nelayan', pakaian: { baju: bajuNelayan, lengan: bajuNelayan, celana: kain([0.2, 0.18, 0.15]), celana_pendek: 0.5, skala: 1.18, lebar: 1.1, detail: null } });
  kotak([0.62, 0.58, 0.11], [0, 0, 0.35], kainPola(ceplokTex('#1f3a4a', '#d8c08a', '#a0442a', [1, 1])), 0.03, nelayan.kepala);
  const pandai = buatTokoh('buwati', { posisi: [XD - 10, -19], putar: 0, id: 'pandai', pakaian: { baju: kain([0.45, 0.35, 0.28]), lengan: kain([0.45, 0.35, 0.28]), detail(at, zb) { kotak([0.86, 0.05, 1.1], [0, -0.25, zb - 0.1], celemek, 0.02, at); } } });
  const anakApi = buatTokoh('dodi', { posisi: [XU - 2.5, -1.5], putar: 0, id: 'anak1', pakaian: { baju: kainPola(lurikTex('#8a3a1e', ['#e0c080', '#2a1a10'], [1.5, 1.5], 93)), lengan: kain([0.85, 0.8, 0.66]), celana: kain([0.15, 0.12, 0.1]), detail: null } });
  const anakPetir = buatTokoh('lala', { posisi: [XU + 2.5, -1.5], putar: 0, id: 'anak2', pakaian: { baju: kainPola(ceplokTex('#1f3a6a', '#d8c08a', '#ffffff', [1, 1])), rok: kainPola(ceplokTex('#1f3a6a', '#d8c08a', '#ffffff', [1, 1])) } });
  const cangkul = grup([0, -0.05, -0.38], petani.siku[0]); silinder([0.06, 0.06, 1.8], [0, 0, 0], KAYU(), cangkul, 0.01, [R(90), 0, 0]); kotak([0.5, 0.06, 0.4], [0, 0.95, -0.15], NYALA([0.6, 1, 0.5], 2.2), 0.02, cangkul);
  const tombakN = tombak(nelayan.siku[0], [0, -0.05, -0.38], [0, 0, 0], 2.6, [0.3, 0.6, 0.9]); tombakN.children.forEach(o => { if (o.geometry && o.geometry.type === 'ConeGeometry') o.material = NYALA([0.5, 0.85, 1], 3); });
  const paluP = grup([0, -0.05, -0.38], pandai.siku[0]); silinder([0.06, 0.06, 0.7], [0, 0.2, 0], KAYU(), paluP, 0.01, [R(90), 0, 0]); kotak([0.36, 0.2, 0.2], [0, 0.55, 0], NYALA([1, 0.7, 0.3], 2.4), 0.03, paluP);
  const pedangApi = pedang(anakApi.siku[0], [0, -0.05, -0.38], [R(-90), 0, 0], [1, 0.45, 0.1]); const api = []; { const am = new THREE.MeshStandardMaterial({ color: lin(1, 0.5, 0.1), emissive: lin(1, 0.45, 0.08), emissiveIntensity: 3, transparent: true, opacity: 0.85, depthWrite: false }); for (let i = 0; i < 8; i++) { const h = helai(pedangApi, [Math.sin(i) * 0.05, 0, 0.3 + i * 0.11], [0.2, 0, 1], 0.35, 0.08, am, 1, 0.9); h.castShadow = false; api.push(h); } }
  const busurP = busur(anakPetir.siku[1], [0, -0.1, -0.4], [R(-90), 0, 0], [0.5, 0.8, 1]);
  const petirBusur = grup([0, 0, 0], busurP); for (let i = 0; i < 6; i++) kotak([0.03, 0.03, 0.3], [-0.35 + (i % 2) * 0.1, 0, 0.3 + i * 0.16], NYALA([0.7, 0.9, 1], 4), 0, petirBusur, [0, R((i % 2 ? 30 : -30)), 0]);
  TOKOH.push(petani, nelayan, pandai, anakApi, anakPetir);
  // properti tambahan: lumpur barak, prajurit batu khusus, kesatria pedang api, panah petir
  { const lm = new THREE.Mesh(new THREE.CircleGeometry(2.4, 32), new THREE.MeshStandardMaterial({ color: lin(0.22, 0.15, 0.09), roughness: 0.35 })); lm.scale.set(1.3, 1, 1); lm.position.set(XB + 4, -4.4, 0.09); SET.barak.add(lm); }
  const tombakLepas = grup([0, 0, 0], SET.barak); for (let i = 0; i < 5; i++) { const tb = tombak(tombakLepas, [XB + 3 + i * 0.5, -4.2 + Math.sin(i) * 0.6, 0.1], [0, R(90), R(20 + i * 25)], 3.0); }
  SET.barak.penendang = ksatria(SET.barak, XB + 4.4, -1.2, 190, 1601, -20); SET.barak.penawa = [ksatria(SET.barak, XB + 6.4, -1.4, 220, 1602, -100), ksatria(SET.barak, XB + 1.8, -1.0, 150, 1603, -110), ksatria(SET.barak, XB + 7.2, -2.6, 250, 1604, -90)];
  Lb.batuApi = prajuritBatu(SET.lembah, XL + 7, 0.7, 0, 1701); Lb.batuPetir = prajuritBatu(SET.lembah, XL + 5.2, 1.4, 20, 1702);
  Lb.kApi = ksatria(SET.lembah, XL + 7.1, -0.9, 180, 1703, -100); { const pd = pedang(Lb.kApi, [0.66, -0.9, 2.0], [R(-60), 0, 0], [1, 0.45, 0.1]); pd.scale.setScalar(1.6); Lb.pedangKApi = pd; }
  Lb.asapPadam = asap(SET.lembah, [XL + 7.05, 0.1, 1.8], 3, 9); Lb.asapPadam.children.forEach(s2 => { s2.scale.multiplyScalar(0.15); s2.material = s2.material.clone(); s2.material.color = lin(0.6, 0.58, 0.56); });
  Lb.panah = grup([0, 0, 0], SET.lembah); silinder([0.03, 0.03, 1.0], [0, 0, 0], NYALA([0.7, 0.9, 1], 4), Lb.panah, 0.005, [R(90), 0, 0]); for (let i = 0; i < 5; i++) kotak([0.02, 0.2, 0.02], [Math.sin(i * 2) * 0.08, -0.4 + i * 0.2, Math.cos(i * 2) * 0.08], NYALA([0.8, 0.95, 1], 5), 0, Lb.panah, [0, 0, R(i * 40)]);
  Lb.jejakPetir = []; { for (let i = 0; i < 14; i++) { const o = kotak([0.05, 0.5, 0.05], [0, 0, 0], NYALA([0.75, 0.9, 1], 5), 0, SET.lembah); Lb.jejakPetir.push(o); } }
  // ---------------- pose dan kamera adegan baru
  const SU = [XU, 3];
  adeg(petani, 'b01', [XD + 2, 12], 20, { lengan: [[-120, 0, -20], [-60, 0, -40]] });
  adeg(nelayan, 'b01', [XD + 6, -8], 0, { lengan: [[-150, 0, -10], DIAM] });
  adeg(petani, 'b02', [XD + 2, 12], 10, { lengan: [[-140, 0, -20], [-100, 0, -30]], lengan2: [[-40, 0, -10], [-50, 0, -20]], toleh: { x: 15 }, khusus: { naik: 0.35 } });
  adeg(nelayan, 'b03', [XD + 6, -8], -20, { lengan: [[-160, 0, -10], [-30, 0, -20]], toleh: { x: -20 }, khusus: { naik: 0.55 } });
  adeg(pandai, 'b04', [XD - 10, -19.1], 0, { lengan: [[-140, 0, -40], [-50, 0, -50]], lengan2: [[-60, 0, -20], null], toleh: { x: 25 } });
  adeg(arga, 'b05', [XU, -3.3], 180, { toleh: { z: -20, x: 5 }, toleh2: { z: 20 } });
  adeg(anakApi, 'b05', [XU - 2.5, -3.5], 180); adeg(anakPetir, 'b05', [XU + 2.5, -3.5], 180);
  adeg(arga, 'b06', [XU, -3.3], 180); adeg(anakApi, 'b06', [XU - 2.5, -3.5], 180); adeg(anakPetir, 'b06', [XU + 2.5, -3.5], 180);
  adeg(anakApi, 'b08', [XU - 2.5, -3.5], 180, { lengan: [[-100, 0, -10], DIAM] }); adeg(anakPetir, 'b08', [XU + 2.5, -3.5], 180, { lengan: [DIAM, [-100, 0, -10]] }); adeg(arga, 'b08', [XU, -3.3], 180, { toleh: { x: -20 } });
  adeg(anakApi, 'b09', [XU - 2.5, -2.0], 0, { lengan: [[-130, 0, -20], DIAM], toleh: { x: -10 } });
  adeg(anakPetir, 'b10', [XU + 2.5, -2.0], 0, { lengan: [[-90, 0, -10], [-90, 0, -40]], toleh: { z: 10 } });
  adeg(arga, 'b11', [XU, -3.3], 180, { jalan: [XU, 1.6] });
  adeg(arga, 'b12', [XU, 1.8], 180, { toleh: { x: -10 } });
  adeg(arga, 'b14', [XU, 1.8], 180, { toleh: { x: -15 }, toleh2: { z: -15, x: -5 } });
  adeg(wira, 'b15', [XU - 8, 1.5], arahKe([XU - 8, 1.5], [XU, 1.8]), { lengan: [[-20, 0, -90], [-20, 0, -90]], toleh: { x: -6, z: 0 }, khusus: { naik: 0.82, condong: -6 } });
  adeg(arga, 'b15', [XU, 1.8], 260, { toleh: { x: 5 } });
  adeg(wira, 'b16', [XU - 8, 1.5], arahKe([XU - 8, 1.5], [XU, 1.8]), { lengan: [[-95, 20, -5], [-20, 0, -90]], toleh: { x: -5 }, khusus: { naik: 0.82 } });
  adeg(arga, 'b16', [XU, 1.8], 260, { toleh: { x: 10 } });
  adeg(arga, 'b17', [XB + 4.1, -2.8], 180, { lengan: [[-60, 0, -10], [-60, 0, -10]], khusus: { jatuh: 1 } });
  adeg(arga, 'b18', [XB + 4, -3.4], 190, { lengan: [[-50, 0, -20], [-30, 0, -40]], toleh: { x: 25 }, khusus: { condong: 35, jongkok: 0.6 } });
  adeg(arga, 'b21', [XL - 3.2, -5.2], 0, { toleh: { x: -10 }, toleh2: { z: 10, x: -15 } });
  adeg(arga, 'b22', [XB + 4.1, -2.8], 180, { lengan: [[-60, 0, -10], [-60, 0, -10]], khusus: { jatuh: 1 } });
  adeg(wira, 'b23', [XL - 3.2, -4.0], 140, { lengan: [[-20, 0, -20], DIAM], toleh: { x: 25 }, khusus: { berlutut: 1 } });
  adeg(arga, 'b23', [XL - 2.0, -2.8], -40, { lengan: [[-30, 0, -70], DIAM], toleh: { x: 20 }, khusus: { tombak: 'tegak' } });
  Object.assign(KAM, {
    b01: K_('desa', 'pagi', [XD + 28, -38, 20], [XD, 6, 1], 24, [XD + 24, -34, 17], [XD, 8, 1], 24, 40, 0.0002),
    b02: K_('desa', 'pagi', [XD + 4.6, 8.6, 2.1], [XD + 2, 12, 1.9], 30, [XD + 4.3, 8.9, 2.1], [XD + 2, 12, 1.9], 30, 4.4),
    b03: K_('desa', 'pagi', [XD + 9.4, -11.8, 1.6], [XD + 6, -8, 2.3], 28, [XD + 9.1, -11.5, 1.6], [XD + 6, -8, 2.3], 28, 5),
    b04: K_('desa', 'pagi', [XD - 7.8, -22.2, 1.9], [XD - 10, -18.8, 1.5], 28, [XD - 7.6, -22, 1.9], [XD - 10, -18.8, 1.5], 28, 4),
    b05: K_('upacara', 'pagi', [XU + 3.5, -9.5, 1.9], [XU, -3.5, 1.5], 26, [XU + 3, -9, 1.9], [XU, -3.5, 1.5], 26, 6.5),
    b06: K_('upacara', 'pagi', [XU + 17, -15, 14], [XU, 8, 1], 24, [XU + 15, -13, 13], [XU, 8, 1], 24, 28, 0.0002),
    b07: K_('upacara', 'pagi', [XU - 7.5, 5.0, 1.5], [XU - 6, 9.2, 1.3], 30, [XU + 2, 5.2, 1.5], [XU + 4, 9.5, 1.3], 30, 4.2),
    b08: K_('upacara', 'pagi', [XU + 6.5, -6.5, 2.3], [XU, 0, 2.4], 24, [XU + 6, -6, 2.3], [XU, 0, 2.4], 24, 8),
    b09: K_('upacara', 'pagi', [XU - 2.0, -5.0, 2.0], [XU - 2.5, -2.0, 2.1], 34, [XU - 2.1, -4.8, 2.0], [XU - 2.5, -2.0, 2.1], 36, 3),
    b10: K_('upacara', 'pagi', [XU + 3.0, -5.0, 1.9], [XU + 2.5, -2.0, 1.8], 34, [XU + 2.9, -4.8, 1.9], [XU + 2.5, -2.0, 1.8], 36, 3),
    b11: K_('upacara', 'pagi', [XU + 3.2, -6.8, 2.0], [XU, 0, 1.8], 26, [XU + 2.8, -5.8, 2.0], [XU, 1.2, 1.8], 26, 6),
    b12: K_('upacara', 'pagi', [XU + 0.4, -4.0, 3.4], [XU, 10, 1.4], 24, [XU + 0.3, -3.6, 3.2], [XU, 10, 1.4], 24, 6),
    b13: K_('upacara', 'pagi', [XU + 1.6, 6.4, 1.4], [XU + 0.6, 9.5, 1.2], 36, [XU + 1.4, 6.6, 1.4], [XU + 0.6, 9.5, 1.2], 38, 3),
    b14: K_('upacara', 'pagi', [XU + 0.2, 4.4, 2.2], [XU, 1.8, 2.3], 42, [XU + 0.2, 4.2, 2.2], [XU, 1.8, 2.3], 44, 2.6),
    b15: K_('upacara', 'pagi', [XU - 3.6, 0.4, 2.7], [XU - 8, 1.5, 2.5], 26, [XU - 3.9, 0.5, 2.7], [XU - 8, 1.5, 2.5], 26, 5),
    b16: K_('upacara', 'pagi', [XU - 4.0, -1.8, 2.5], [XU - 7.4, 1.5, 2.6], 26, [XU - 4.2, -1.6, 2.5], [XU - 7.4, 1.5, 2.6], 26, 5),
    b17: K_('barak', 'pagi', [XB + 7.6, -8.0, 1.5], [XB + 4, -4.4, 0.8], 28, [XB + 7.4, -7.8, 1.4], [XB + 4, -4.8, 0.5], 28, 5),
    b18: K_('barak', 'pagi', [XB + 7.0, -7.0, 2.2], [XB + 4.1, -3.6, 0.8], 28, [XB + 6.8, -6.9, 2.1], [XB + 4.1, -3.6, 0.8], 28, 4.5),
    b19: K_('lembah', 'perang', [XL + 10.0, -2.0, 2.0], [XL + 7, 0, 2.0], 30, [XL + 9.8, -1.8, 2.0], [XL + 7, 0, 2.0], 30, 3.6),
    b20: K_('lembah', 'perang', [XL + 8.0, -2.6, 1.7], [XL + 5.2, 1.0, 1.9], 28, [XL + 7.8, -2.4, 1.7], [XL + 5.2, 1.0, 1.9], 28, 4.4),
    b21: K_('lembah', 'muram', [XL - 3.0, -7.0, 1.2], [XL - 3.2, -5.2, 2.4], 30, [XL - 3.0, -6.9, 1.15], [XL - 3.2, -5.2, 2.4], 32, 1.9),
    b22: K_('barak', 'kenang', [XB + 1.2, -7.6, 1.1], [XB + 4, -4.6, 0.5], 32, [XB + 1.3, -7.5, 1.1], [XB + 4, -4.6, 0.5], 32, 4.2),
    b23: K_('lembah', 'senja', [XL + 0.6, -6.6, 2.0], [XL - 2.6, -3.4, 1.4], 28, [XL + 0.4, -6.4, 2.0], [XL - 2.6, -3.4, 1.4], 28, 4.6),
  });
  for (const k in KAM) if (!CAM[k]) { const q = KAM[k]; CAM[k] = kamera(q.a0, q.t0, q.l0); CAM[k].far = 450; CAM[k].updateProjectionMatrix(); }
  SUASANA.kenang = { kunci: [[50, -40, 40], [1, 0.82, 0.62], 2.6], tepi: [[-30, 40, 12], [0.8, 0.7, 0.6], 0.8], kabut: [0x8a7a68, 20, 120], hemi: [[0.85, 0.78, 0.7], [0.3, 0.25, 0.2], 0.9] };
  LANGIT.kenang = LANGIT.pagi;
  // jalankan semua gerak urut waktu supaya tidak saling menimpa
  ANTRE.sort((a, b) => F[a[1]][0] - F[b[1]][0]).forEach(x => adegJalan(...x));
  function frameBaru(f, kode, t, det, q) {
    const D = SET.desa, U = SET.upacara;
    ikat.visible = false; bambu.visible = false; tombakA.visible = false; perisaiA.visible = false; lumpur.forEach(m => m.visible = false);
    if (q.set === 'lembah') {
      const perang = ['b19', 'b20', 'b21'].includes(kode);
      Lb.pasA.visible = true; Lb.pasA.position.y = ['b19', 'b20'].includes(kode) ? 0.8 : -1.0;
      Lb.pasB.visible = true; Lb.pasB.position.y = ['b19', 'b20'].includes(kode) ? -1.8 : 1.5;
      Lb.prajurit.forEach(p => aturRuntuh(p, kode === 'b23' ? 1 : 0));
      Lb.jatuh.visible = kode === 'b21' || kode === 'b23'; Lb.puing.visible = kode === 'b23'; Lb.puing.scale.setScalar(1); Lb.sorak.visible = false;
      if (kode === 'b23') { lumpur.forEach(m => m.visible = true); tombakA.visible = true; }
      if (kode === 'b21') lumpur.forEach(m => m.visible = false);
      Lb.gadaTanah.visible = kode === 'b23';
    }
    if (D.visible) {
      D.ikan.forEach((o, i) => { const u = (t * 2 + i / 6) % 1; o.position.z = 0.3 + Math.sin(u * Math.PI) * 1.3; o.rotation.x = u * 6; o.visible = kode === 'b03' || kode === 'b01'; });
      D.riak.forEach((m, i) => { const u = (t * 1.5 + i / 4) % 1; m.scale.setScalar(0.3 + u * 2.5); m.material.opacity = 0.5 * (1 - u); m.visible = kode === 'b02'; });
      D.percik.visible = kode === 'b04'; if (kode === 'b04') { pandai.root.updateMatrixWorld(true); const p = paluP.localToWorld(new THREE.Vector3(0, 0.55, 0)); const u = (t * 3) % 1; D.percik.children.forEach(sp => { const [a, b, c] = sp.userData.a; sp.position.set(p.x + a * u * 0.8, p.y + b * u * 0.8, p.z - 0.1 + c * u * 0.6 - u * u * 0.4); sp.material.opacity = 1 - u; }); }
      D.perahu.rotation.x = Math.sin(det * 1.3) * 0.03; D.perahu.position.z = 0.1 + Math.sin(det * 1.1) * 0.03;
    }
    if (U.visible) {
      const terbang = kode === 'b08', diam = antara(kode, 0, 0) || ['b11', 'b12', 'b13', 'b14', 'b15', 'b16'].includes(kode);
      U.senjata.forEach((sj, i) => { sj.position.copy(sj.userData.asal); sj.rotation.copy(sj.userData.rot); if (!diam && kode !== 'b05') { sj.position.z += Math.sin(det * 2 + i) * 0.06; sj.rotation.z += det * 0.3; } sj.visible = !(terbang && i % 6 === 0 && t > 0.2); });
      U.terbang.forEach((sj, i) => { sj.visible = terbang; if (!terbang) return; const anak = U.anak[i % U.anak.length], s0 = U.senjata[i * 6 % U.senjata.length].userData.asal; const u = hl(t01(t, 0.1 + i * 0.05, 0.75 + i * 0.02)); const tujuan = anak.position.clone().add(new THREE.Vector3(0.6, -0.3, 1.4)); sj.position.lerpVectors(s0, tujuan, u); sj.position.z += Math.sin(u * Math.PI) * 3; sj.rotation.set(det * 4, det * 3, 0); });
      U.jejak.forEach((sp, j) => { sp.visible = terbang; if (!terbang) return; const sj = U.terbang[j % 10], k = Math.floor(j / 10); sp.position.copy(sj.position).add(new THREE.Vector3(0, 0, -0.05 * k)); sp.position.x -= k * 0.15; sp.material.opacity = 0.5; sp.scale.setScalar(0.3 - k * 0.04); });
      U.anak.forEach(a => { a.userData.sj.visible = ['b08', 'b11', 'b12', 'b15', 'b16'].includes(kode) && (kode !== 'b08' || t > 0.8); });
      U.penonton.forEach((w, i) => { w.position.z = ['b15', 'b16'].includes(kode) ? Math.abs(Math.sin(det * 8 + i)) * 0.1 : 0; });
    }
    api.forEach((h, i) => { h.scale.z = 0.8 + Math.sin(det * 14 + i * 2) * 0.25; });
    petirBusur.children.forEach((o, i) => { o.visible = Math.sin(det * 20 + i * 3) > -0.2; });
    // lembah: pedang api padam dan panah petir memantul
    Lb.batuApi.visible = Lb.kApi.visible = kode === 'b19'; Lb.asapPadam.visible = kode === 'b19' && t > 0.45;
    Lb.pedangKApi.children.forEach(o => { if (o.material && o.material.emissive) o.material.emissiveIntensity = kode === 'b19' ? lerp(3, 0.05, hl(t01(t, 0.35, 0.7))) : 2; });
    Lb.batuPetir.visible = Lb.panah.visible = kode === 'b20'; Lb.jejakPetir.forEach(o => o.visible = kode === 'b20');
    if (kode === 'b20') { const a0 = new THREE.Vector3(XL + 2.5, -4, 2.2), kena = new THREE.Vector3(XL + 5.1, 1.0, 2.0), pantul = new THREE.Vector3(XL + 8, 1.5, 5.5); const u = t; const p = u < 0.45 ? a0.clone().lerp(kena, u / 0.45) : kena.clone().lerp(pantul, (u - 0.45) / 0.55); Lb.panah.position.copy(p); const arah = (u < 0.45 ? kena.clone().sub(a0) : pantul.clone().sub(kena)).normalize(); Lb.panah.rotation.set(0, 0, Math.atan2(-arah.x, arah.y)); Lb.panah.rotation.x = Math.asin(arah.z) ; Lb.jejakPetir.forEach((o, i) => { const q2 = Math.max(0, u - i * 0.025); const pp = q2 < 0.45 ? a0.clone().lerp(kena, q2 / 0.45) : kena.clone().lerp(pantul, (q2 - 0.45) / 0.55); o.position.copy(pp).add(new THREE.Vector3(Math.sin(i * 7) * 0.1, 0, Math.cos(i * 5) * 0.1)); o.rotation.set(i, i * 2, 0); o.visible = q2 > 0; }); }
    if (kode === 'b20') { SET.lembah.percik.visible = t > 0.4 && t < 0.8; SET.lembah.kilatan.intensity = t > 0.4 && t < 0.7 ? 14 : 0; SET.lembah.kilatan.position.set(XL + 5.1, 1.0, 2.0); SET.lembah.percik.children.forEach((sp, i) => { const [u2, v, w] = sp.userData.a, d = ((t * 3 + i * 0.13) % 1); sp.position.set(XL + 5.1 + u2 * d, 1.0 + v * d * 0.6, 2.0 + w * d - d * d * 0.5); sp.material.opacity = 1 - d; }); }
    // barak: penendang dan penawa
    const Br = SET.barak; const adegBarak = ['b17', 'b18', 'b22'].includes(kode);
    Br.penendang.visible = ['b17', 'b22'].includes(kode); Br.penawa.forEach(k => { k.visible = adegBarak; k.position.z = adegBarak ? Math.abs(Math.sin(det * 8 + k.id)) * 0.08 : 0; });
    tombakLepas.visible = adegBarak; if (adegBarak) Br.latih.forEach(k => k.visible = false);
    if (['b17', 'b22'].includes(kode)) Br.penendang.children.forEach(o => { if (o.isGroup && o.position.z < 0.5) o.rotation.x = R(-50); });
    if (adegBarak) { ikat.visible = false; bambu.visible = false; tombakA.visible = false; }
    if (kode === 'b18' && tombakLepas.children[0]) { tombakLepas.children.slice(0, 2).forEach(o => o.visible = t < 0.5); }
  }
  const kedip = (f, s) => 0.6 + 0.4 * Math.abs(Math.sin(f * 0.9 + s));
  const _v = new THREE.Vector3();

  function setiapFrame(f) {
    const kode = shotDi(f), [a, b] = F[kode], t = t01(f, a, b), q = KAM[kode], cam = CAM[kode], det = f / 30, nk = no(kode);
    const mood = SUASANA[q.s];
    for (const k in SET) SET[k].visible = k === q.set;
    for (const r of TOKOH) r.root.visible = (CAST[kode] || []).includes(r);
    const e = hl(t); cam.position.set(...L3(q.a0, q.a1, e)); cam.userData.sasaran.set(...L3(q.t0, q.t1, e)); cam.fov = 2 * Math.atan(18 / lerp(q.l0, q.l1, e)) * 180 / Math.PI; cam.updateProjectionMatrix(); cam.lookAt(cam.userData.sasaran);
    const xs = q.set === 'barak' ? XB : XL;
    K.position.set(cam.userData.sasaran.x + mood.kunci[0][0], cam.userData.sasaran.y + mood.kunci[0][1], mood.kunci[0][2]); K.target.position.set(cam.userData.sasaran.x, cam.userData.sasaran.y, 0); K.color.copy(lin(...mood.kunci[1])); K.intensity = mood.kunci[2];
    const luas = Math.min(50, Math.max(10, q.fokus * 1.5));
    Object.assign(K.shadow.camera, { left: -luas, right: luas, top: luas, bottom: -luas, near: 1, far: 300 }); K.shadow.camera.updateProjectionMatrix();
    TEPI.position.set(cam.userData.sasaran.x + mood.tepi[0][0], cam.userData.sasaran.y + mood.tepi[0][1], mood.tepi[0][2]); TEPI.target.position.copy(K.target.position); TEPI.color.copy(lin(...mood.tepi[1])); TEPI.intensity = mood.tepi[2];
    HEMI.color.copy(lin(...mood.hemi[0])); HEMI.groundColor.copy(lin(...mood.hemi[1])); HEMI.intensity = mood.hemi[2];
    S.fog = new THREE.Fog(mood.kabut[0], mood.kabut[1], mood.kabut[2]); S.background = new THREE.Color(mood.kabut[0]);
    SET[q.set].kubah.material.map = LANGIT[q.s === 'kilas' ? 'malam' : q.s];
    pasangBokeh(MM, S, cam); aturBokeh(cam, q.fokus, q.bukaan ?? (q.fokus > 20 ? 0.0002 : 0.0006));
    // ---- pose khusus tokoh
    for (const r of TOKOH) {
      if (!r.root.visible) continue;
      const kh = KHUSUS[kode + r.id] || {}; r.root.rotation.x = 0;
      if (kh.condong) r.atas.rotation.x += R(-kh.condong);
      if (kh.jongkok) { r.root.position.z -= kh.jongkok; r.kaki.forEach(k => k.rotation.x -= R(kh.jongkok * 90)); }
      if (kh.naik) r.root.position.z += kh.naik;
      if (kh.melayang) { r.root.position.z += 0.8 + Math.sin(t * Math.PI) * 0.6; r.root.position.y -= t * 1.5; r.root.rotation.x = R(-25 - t * 30); }
      if (kh.rebah === 'telentang') { r.root.rotation.x = R(-88); r.root.position.z = 0.32; }
      if (kh.jatuh) { const u = hl(t01(t, 0.1, 0.8)); r.root.rotation.x = R(15 + u * 70); r.root.position.y -= u * 1.1; r.root.position.z = Math.max(0.3, r.root.position.z + 0.3 * (1 - u)); }
      if (kh.berlutut) { r.root.position.z -= 0.62 * r.skala; r.kaki[0].rotation.x = R(-85); r.kaki[1].rotation.x = R(15); r.atas.rotation.x += R(-12); r.kepala.rotation.x += R(12); }
      if (kh.gemetar) { r.bahu.forEach((bb, i) => bb.rotation.x += R(Math.sin(f * 2.7 + i) * 2.5)); }
    }
    // ---- properti Arga
    const kA = KHUSUS[kode + 'arga'] || {};
    ikat.visible = nk <= 3 || nk === 13; bambu.visible = antara(kode, 5, 7) || nk === 35;
    tombakA.visible = (antara(kode, 21, 28) || nk === 34 || nk >= 36) && kA.tombak !== 'lepas';
    perisaiA.visible = antara(kode, 22, 29);
    const [bx, , sk] = arga.gerak.lengan[0].nilai(f); const th = bx + sk;
    const SUDUT = { tegak: [90 - th, 0], depan: [(kode === 's27' || kode === 's26' ? 196 : 180) - th, 0], dorong: [150 - th, 0], angkat: [90 - th, 0], atas: [0, 90] };
    const sd = SUDUT[kA.tombak] || [90 - th, 0]; tombakA.rotation.set(R(sd[0]), 0, R(sd[1])); tombakA.position.set(0, -0.05, kA.tombak === 'dorong' ? -0.38 : -0.38);
    if (kode === 's21') tombakA.rotation.set(R(180 - th), 0, 0);
    tombakW.visible = nk === 3 || nk === 12 || nk === 13 || nk === 16; perisaiW.visible = nk === 3 || nk === 12 || nk === 13 || (nk === 16 && t < 0.35);
    for (const m of lumpur) m.visible = nk >= 30 && q.set === 'lembah';
    // ---- barak
    const Br = SET.barak;
    Br.latih.forEach((k, i) => { k.visible = antara(kode, 1, 4); k.rotation.y = Math.sin(det * 3 + i) * 0.05; });
    const malam = q.s === 'malam' || q.s === 'kilas';
    Br.bulan.visible = Br.bulanHalo.visible = malam;
    Br.lampu.forEach(l => l.children.forEach(o => { if (o.isPointLight) o.intensity = malam ? (o.castShadow ? 10 : 4) * kedip(f, o.id) : 0; }));
    // ---- lembah
    const sb = antara(kode, 10, 18) ? 1 : 0;
    Lb.pasA.visible = antara(kode, 10, 45); Lb.pasA.position.y = sb ? 0.8 : -1.0;
    Lb.pasB.visible = antara(kode, 9, 47); Lb.pasB.position.y = nk === 9 ? 16 : sb ? -1.8 : 1.5;
    const pR = kode === 's40' ? hl(t01(t, 0.15, 0.95)) : nk > 40 ? 1 : 0;
    Lb.prajurit.forEach((p, i) => { aturRuntuh(p, Math.min(1, Math.max(0, pR * 1.4 - (i % 7) * 0.06))); if (!pR) { p.userData.badan.rotation.y = Math.sin(det * 2 + i) * 0.04 * (sb ? 3 : 1); } });
    Lb.jatuh.visible = antara(kode, 17, 45);
    Lb.tumbang.forEach(p => { p.visible = antara(kode, 10, 13); p.rotation.x = R(p.userData.miring * (kode === 's12' ? hl(t01(t, 0.3, 0.8)) : nk > 12 ? 1 : 0)); });
    Lb.sorak.visible = nk >= 46; Lb.sorak.children.forEach((k, i) => { k.position.z = nk >= 46 ? Math.abs(Math.sin(det * 7 + i)) * 0.18 : 0; });
    Lb.peniup.visible = true; Lb.bendera.rotation.y = Math.sin(det * 3) * 0.15;
    Lb.gajah.visible = antara(kode, 9, 18); if (nk === 9) { Lb.gajah.position.set(XL + 2, 38, 0); Lb.gajah.rotation.z = 0; } else { Lb.gajah.position.set(XL + 6.5, 13.5, 0); Lb.gajah.rotation.z = R(15); }
    Lb.puing.visible = nk >= 39; Lb.puing.scale.setScalar(kode === 's39' ? Math.max(0.01, hl(t01(t, 0.2, 1)) * 0.8) : 1);
    Lb.bara.visible = q.set === 'lembah' && q.s !== 'fajar'; Lb.bara.children.forEach((s, i) => { s.position.z = ((s.userData.f * 3 + det * 0.6) % 9) + 0.3; });
    // batu yang dihancurkan gada
    Lb.batu.forEach((o, i) => { o.position.copy(o.userData.asal); o.rotation.set(0, 0, 0); if (kode === 's25' && t > 0.4 || (nk > 25)) { const u = kode === 's25' ? hl(t01(t, 0.4, 1)) : 1; o.position.x += Math.sin(i * 2.3) * u * 2.5; o.position.y += (Math.cos(i * 1.9) - 0.6) * u * 2; o.position.z = Math.max(0.2, o.userData.asal.z + Math.sin(u * Math.PI) * 1.2 - u * o.userData.asal.z * 0.8); o.rotation.set(u * i, u * i * 0.7, 0); } });
    // pecahan perisai Panglima
    Lb.pecahan.visible = kode === 's16' && t >= 0.35; if (Lb.pecahan.visible) { const u = t01(t, 0.35, 1); Lb.pecahan.children.forEach((o, i) => { const a = i / 12 * 6.28; o.position.set(XL - 0.2 + Math.cos(a) * u * 2.2, 0.2 + Math.sin(a) * u * 1.2 - u, 2.0 + Math.sin(u * Math.PI) * 0.8 - u * 1.2); o.rotation.set(u * i, u * 3, i); }); }
    // debu dan percik
    const DEBU = { s10: [[XL, 1.5, 0.6], 6], s16: [[XL, 1.2, 1.0], 1.6], s25: [[XL - 1.7, 0.2, 0.8], 2], s29: [[XL - 1.5, -1.5, 0.4], 1.8], s34: [[XL - 2.5, -2.8, 0.3], 2], s39: [[XL - 1.5, 0.5, 1.0], 4], s40: [[XL, 14, 0.8], 20], s41: [[XL, 8, 0.8], 22] };
    const D = DEBU[kode]; Lb.debu.visible = !!D;
    if (D) Lb.debu.children.forEach(s => { const [u, v, w] = s.userData.a; s.position.set(D[0][0] + u * D[1], D[0][1] + v * D[1] * 0.6, D[0][2] + w * D[1] * 0.4 + t * 0.4); s.scale.setScalar(D[1] * (0.35 + w * 0.3)); s.material.opacity = kode === 's41' ? 0.35 : 0.55; });
    const PERCIK = { s11: [XL + 10.1, -0.6, 1.8], s22: [XL - 0.3, 1.7, 4.2], s23: [XL - 0.3, 1.7, 4.1], s27: [0, 0, 0], s36: [XL - 3.0, 0.3, 4.6] };
    const Pc = PERCIK[kode]; Lb.percik.visible = !!Pc; Lb.kilatan.intensity = Pc ? 14 : 0;
    if (Pc) { Lb.kilatan.position.set(...Pc); Lb.percik.children.forEach((s, i) => { const [u, v, w] = s.userData.a, d = ((t * 2 + i * 0.13) % 1); s.position.set(Pc[0] + u * d * 1.2, Pc[1] + v * d * 1.2 - 0.3, Pc[2] + w * d * 1.0 - d * d * 0.6); s.material.opacity = 1 - d; }); }
    // ---- raja
    const Rq = RAJA[kode]; RJ.g.visible = !!Rq && q.set === 'lembah';
    if (Rq) {
      RJ.g.position.set(...Rq.p); RJ.g.rotation.z = R(Rq.r);
      RJ.at.rotation.x = R(-(Rq.c || 0) + Math.sin(det * 1.6) * 1.2);
      RJ.bahu[0].rotation.set(R(Rq.ka[0]), 0, 0); RJ.bahu[0].userData.siku.rotation.x = R(Rq.ka[1]);
      RJ.bahu[1].rotation.set(R(Rq.ki[0]), 0, 0); RJ.bahu[1].userData.siku.rotation.x = R(Rq.ki[1]);
      RJ.kp.rotation.set(R(Rq.kp[0]), 0, R(Rq.kp[1] + Math.sin(det * 0.8) * 3));
      RJ.kaki[0].rotation.x = Rq.langkah ? R(-25) : 0; RJ.kaki[1].rotation.x = Rq.langkah ? R(18) : 0;
      const rt = kode === 's36' ? hl(t01(t, 0.4, 1)) * 0.25 : kode === 's37' ? lerp(0.25, 0.75, hl(t)) : kode === 's38' ? 0.85 : (Rq.retak || 0);
      RJ.retak.visible = rt > 0; RJ.RG.forEach((o, i) => { o.visible = i >= 8 && i < 14 ? rt > 0 : i < 8 ? rt > 0.2 + i * 0.06 : rt > 0.82; o.material.emissiveIntensity = 5 + Math.sin(f * 0.7 + i) * 2; });
      RJ.lampu.intensity = rt * 10;
      RJ.celah.material.emissiveIntensity = nk === 33 ? 7 + Math.sin(f * 0.5) * 1.5 : 0.9;
      const ru = kode === 's39' ? hl(t01(t, 0.15, 0.9)) : 0;
      RJ.bag.forEach(o => { const [u, v, w] = o.userData.acak; o.position.copy(o.userData.asal); o.rotation.copy(o.userData.putar); if (ru) { o.position.x += u * ru * 0.9; o.position.y += v * ru * 0.9; o.position.z += (w - 1.2) * ru * 1.2; o.rotation.x += u * ru * 2; o.rotation.y += v * ru * 2; } });
      RJ.g.position.z = (Rq.p[2] || 0) - ru * 2.5; RJ.g.scale.setScalar(1 - ru * 0.15);
      RJ.gada.visible = !Rq.gadaJatuh; 
    }
    Lb.gadaTanah.visible = antara(kode, 38, 47) && q.set === 'lembah'; if (kode === 's38') { const u = hl(t01(t, 0.3, 0.8)); Lb.gadaTanah.position.set(XL - 3.8, 0.2 - u * 0.5, lerp(4.5, 0.8, u)); Lb.gadaTanah.rotation.set(R(90) * u, 0, R(30)); } else { Lb.gadaTanah.position.set(XL - 4.2, -0.5, 0.8); Lb.gadaTanah.rotation.set(R(90), 0, R(30)); }
    Lb.tombakTanah.visible = antara(kode, 17, 20) || antara(kode, 30, 33); if (antara(kode, 30, 33)) { Lb.tombakTanah.position.set(XL - 4.0, -4.3, 0.12); Lb.tombakTanah.rotation.set(0, 0, R(60)); } else { Lb.tombakTanah.position.set(XL - 2.0, -3.6, 0.12); Lb.tombakTanah.rotation.set(0, 0, R(110)); }
    if (kode[0] === 'b') frameBaru(f, kode, t, det, q);
    // ---- kamera dekat yang mengikuti benda: goresan tombak (s27) dan celah zirah (s33)
    Lb.gores.visible = kode === 's27';
    if (kode === 's27') {
      arga.root.updateMatrixWorld(true); RJ.g.updateMatrixWorld(true);
      const ujung = tombakA.localToWorld(new THREE.Vector3(0, 1.95, 0)), pangkal = tombakA.localToWorld(new THREE.Vector3(0, -0.6, 0));
      const kaki = RJ.kaki[1].getWorldPosition(new THREE.Vector3());
      RJ.g.position.x += ujung.x - kaki.x; RJ.g.position.y += ujung.y - (kaki.y - 0.66); RJ.g.updateMatrixWorld(true);
      const d = ujung.clone().sub(pangkal).setZ(0).normalize(), sisi = new THREE.Vector3(-d.y, d.x, 0);
      Lb.gores.position.copy(ujung).add(d.clone().multiplyScalar(-0.02)); Lb.gores.rotation.z = Math.atan2(d.y, d.x) + Math.PI / 2; Lb.gores.scale.x = 0.4 + t * 0.8;
      const pos = ujung.clone().add(sisi.clone().multiplyScalar(1.45)).add(d.clone().multiplyScalar(-0.75)); pos.z = ujung.z + 0.35 + t * 0.05;
      const sas = ujung.clone().add(d.clone().multiplyScalar(-0.45)); sas.z = ujung.z + 0.1;
      cam.position.copy(pos); cam.userData.sasaran.copy(sas); cam.fov = 2 * Math.atan(18 / 30) * 180 / Math.PI; cam.updateProjectionMatrix(); cam.lookAt(sas);
      aturBokeh(cam, pos.distanceTo(sas), 0.0012);
      Lb.kilatan.position.copy(ujung); Lb.percik.children.forEach((sp, i) => { const [u, v, w] = sp.userData.a, dd = ((t * 2 + i * 0.13) % 1); sp.position.set(ujung.x + (u * 0.6 - d.x * 0.5) * dd, ujung.y + (v * 0.6 - d.y * 0.5) * dd, ujung.z + w * dd * 0.9 - dd * dd * 0.5); sp.material.opacity = 1 - dd; });
    }
    if (kode === 's33') {
      RJ.g.updateMatrixWorld(true);
      const c = RJ.celah.getWorldPosition(new THREE.Vector3()), q4 = RJ.at.getWorldQuaternion(new THREE.Quaternion());
      const luar = new THREE.Vector3(-1, 0, 0).applyQuaternion(q4), depan = new THREE.Vector3(0, -1, 0).applyQuaternion(q4);
      const pos = c.clone().add(luar.clone().multiplyScalar(2.3 - t * 0.35)).add(depan.clone().multiplyScalar(1.1)); pos.z -= 0.55;
      cam.position.copy(pos); cam.userData.sasaran.copy(c); cam.fov = 2 * Math.atan(18 / 30) * 180 / Math.PI; cam.updateProjectionMatrix(); cam.lookAt(c);
      aturBokeh(cam, pos.distanceTo(c), 0.0012);
      RJ.lampuCelah.intensity = 5 + Math.sin(f * 0.5) * 1.5;
    } else RJ.lampuCelah.intensity = 0;
    kibarUmbul(det, q.s === 'malam' || q.s === 'kilas' || q.s === 'pagi' ? 0.5 : 1);
    if (Lb.asap) Lb.asap.forEach(a => a.children.forEach((sp, i) => { const t2 = (sp.userData.t + det * 0.02) % 1; sp.position.z = t2 * 40; sp.scale.setScalar(2 + t2 * 8); sp.material.opacity = 0.35 * (1 - t2); }));
    // angin pelan pada pohon
    for (const p of POHON3D) { p.daun.rotation.x = Math.sin(det * 1.4 + p.fase) * R(1.2); p.daun.rotation.y = Math.sin(det * 1.1 + p.fase * 2) * R(1.2); }
  }
  // gada jatuh dan tombak di tanah
  { const gt = Lb.gadaTanah = grup([0, 0, 0], SET.lembah); silinder([0.26, 0.26, 4.2], [0, 0, 1.7], polos([0.16, 0.12, 0.1], 0.7), gt, 0.03); kotak([1.6, 1.6, 1.8], [0, 0, 4.0], BATU_H(), 0.18, gt); kotak([1.7, 1.7, 0.2], [0, 0, 4.5], PERUNGGU(), 0.03, gt); }
  Lb.tombakTanah = tombak(SET.lembah, [0, 0, 0], [0, 0, 0], 3.4, [0.9, 0.75, 0.2]);
  Lb.gores = kotak([0.5, 0.04, 0.06], [0, 0, 0], new THREE.MeshStandardMaterial({ color: lin(1, 0.9, 0.7), emissive: lin(1, 0.75, 0.4), emissiveIntensity: 6 }), 0.01, SET.lembah);
  RJ.lampuCelah = new THREE.PointLight(lin(1, 0.45, 0.12), 0, 3, 1.5); RJ.lampuCelah.position.set(-2.0, 0, 2.05); RJ.at.add(RJ.lampuCelah);
  for (const z of [-0.15, 0.15]) kotak([0.16, 0.86, 0.04], [-1.47, 0, 2.05 + z], PERUNGGU(), 0.01, RJ.at);
  const SAMPUL = kamera([XL - 0.5, -6.4, 1.0], [XL - 1.5, 0.1, 3.9], 22); SAMPUL.far = 450; SAMPUL.updateProjectionMatrix();
  const fS = Math.round((F.s47[0] + F.s47[1]) / 2);
  return {
    render: { ao: true, pendar: 0.34, vignet: 0.38 },
    kamera: f => CAM[shotDi(f)], setiapFrame,
    sampul: () => ({ frame: fS, kamera: SAMPUL, siapkan: () => { setiapFrame(fS); aturBokeh(SAMPUL, 6.8, 0.0009); }, judul: { baris1: 'CUMA PEMBAWA', baris2: 'TOMBAK?' } }),
  };
}
