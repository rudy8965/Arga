// Kesatria Naga Terkecil (file baru 31 Des 2026). Cerita gelap-epik, tamat, narator orang ketiga, VO rekaman Xb (2:33).
// Dunia baru bergaya sinematik: Kota Argatoon bertembok batu dengan menara, lapangan latihan naga, hutan, pegunungan utara;
// siang (latihan), malam (perang naga, langit utara merah, bulan, obor berkedip), fajar. Naga dari mesin_game/naga.js.
import { THREE, R, lin, polos, kain, kotak, silinder, kerucut, bola, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';
import * as SIN from '/mesin_game/sinematik.js';
import { buatNaga, semburApi } from '/mesin_game/naga.js';

const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/kesatria_naga/shot.json')).json();
const F = Object.fromEntries(SHOT.map(([k, a, b]) => [k, [a, b]]));
const shotDi = f => (SHOT.find(([, a, b]) => f >= a && f <= b) || SHOT[SHOT.length - 1])[0];
const t01 = (f, a, b) => Math.min(1, Math.max(0, (f - a) / Math.max(1, b - a)));
const hl = t => t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const L3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

// ---------------------------------------------------------------- api berkedip (obor, lentera)
const API = [];
function apiKedip(induk, pos, besar = 1, cahaya = 0, jarak = 10) {
  const g = grup(pos, induk), lapis = [];
  [[1, 0.32, 0.04], [1, 0.58, 0.12], [1, 0.86, 0.45]].forEach((c, i) => {
    const m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 3.2 - i * 0.6, transparent: true, opacity: 0.92 - i * 0.1, depthWrite: false });
    const o = new THREE.Mesh(new THREE.ConeGeometry((0.16 - i * 0.04) * besar, (0.55 - i * 0.12) * besar, 10), m); o.rotation.x = Math.PI / 2; o.position.z = (0.25 - i * 0.04) * besar; o.castShadow = false; g.add(o); lapis.push(o);
  });
  let l = null; if (cahaya) { l = new THREE.PointLight(lin(1, 0.6, 0.25), cahaya, jarak, 1.6); l.position.z = 0.4 * besar; g.add(l); }
  API.push({ g, lapis, l, kuat: cahaya, fase: Math.random() * 10 }); return g;
}
function obor(induk, pos, cahaya = 0) {
  const g = grup(pos, induk);
  silinder([0.07, 0.07, 0.8], [0, 0, 0.4], polos([0.3, 0.18, 0.1], 0.8), g, 0.01);
  silinder([0.13, 0.13, 0.16], [0, 0, 0.85], polos([0.2, 0.2, 0.2], 0.4, 0.7), g, 0.01);
  apiKedip(g, [0, 0, 0.9], 1.1, cahaya, 12); return g;
}

// ---------------------------------------------------------------- baju zirah (baju baru untuk video ini)
function zirah({ logam = [0.55, 0.57, 0.6], lambang = [0.8, 0.15, 0.1], jubah = [0.55, 0.08, 0.06], helm = true, jambul = null, tanduk = false, kulit = false } = {}) {
  const PL = polos(logam, 0.32, 0.85), KL = polos([0.28, 0.17, 0.1], 0.7), LB = polos(lambang, 0.4, 0.3), JB = kain(jubah, 0.9), EM = polos([0.95, 0.78, 0.3], 0.3, 0.9);
  const badanM = kulit ? kain([0.42, 0.28, 0.16], 0.85) : PL;
  return {
    baju: badanM, lengan: badanM, manset: KL, celana: kain([0.18, 0.15, 0.14], 0.9), sepatu: polos([0.2, 0.13, 0.08], 0.6), sol: polos([0.12, 0.08, 0.05], 0.7), lipatan: null,
    detail(at, zb) {
      kotak([W * 0.82, 0.07, H * 0.55], [0, -D / 2 - 0.025, zb + H * 0.12], kulit ? PL : polos(logam.map(v => v * 1.12), 0.28, 0.9), 0.05, at);
      kotak([0.2, 0.03, 0.24], [0, -D / 2 - 0.07, zb + H * 0.14], LB, 0.03, at, [0, R(45), 0]);
      kotak([0.08, 0.035, 0.08], [0, -D / 2 - 0.085, zb + H * 0.14], EM, 0.01, at, [0, R(45), 0]);
      kotak([W + 0.03, D + 0.03, 0.11], [0, 0, zb - H / 2 + 0.12], KL, 0.02, at);
      kotak([0.12, 0.04, 0.1], [0, -D / 2 - 0.03, zb - H / 2 + 0.12], EM, 0.01, at);
      for (const sx of [-1, 1]) { bola([0.27, 0.3, 0.17], [sx * (W / 2 + 0.16), 0, zb + H / 2 + 0.02], PL, at); bola([0.05, 0.05, 0.05], [sx * (W / 2 + 0.16), -0.2, zb + H / 2 + 0.06], EM, at); }
      kotak([W * 0.96, 0.04, H + 0.75], [0, D / 2 + 0.04, zb - 0.3], JB, 0.02, at, [R(-5), 0, 0]);
      for (let i = 0; i < 4; i++) kotak([W * 0.18, 0.08, H * 0.45], [-W * 0.33 + i * W * 0.22, -D / 2 + 0.02, zb - H / 2 - 0.18], kulit ? KL : PL, 0.03, at);
    },
    ...(helm ? { rambut(kp, zk) {
      const HW = 0.56, HD = 0.52, HH = 0.5, HM = polos(logam.map(v => v * 1.08), 0.3, 0.9);
      kotak([HW + 0.1, HD + 0.1, 0.2], [0, 0.01, zk + HH / 2 + 0.02], HM, 0.08, kp);
      for (const sx of [-1, 1]) kotak([0.07, HD + 0.08, HH * 0.85], [sx * (HW / 2 + 0.045), 0.01, zk - 0.02], HM, 0.03, kp);
      kotak([HW + 0.1, 0.07, HH * 0.95], [0, HD / 2 + 0.05, zk], HM, 0.03, kp);
      kotak([HW + 0.12, 0.06, 0.05], [0, -HD / 2 - 0.04, zk + HH / 2 - 0.04], EM, 0.01, kp);
      if (jambul) for (let i = 0; i < 7; i++) bola([0.07, 0.12, 0.09], [0, -0.12 + i * 0.07, zk + HH / 2 + 0.16 + Math.sin(i / 6 * Math.PI) * 0.12], kain(jambul, 0.9), kp);
      if (tanduk) for (const sx of [-1, 1]) { const g = grup([sx * 0.26, 0.05, zk + HH / 2 + 0.05], kp, [0, sx * R(35), 0]); kerucut(0.07, 0.01, 0.55, [0, 0, 0.27], polos([0.1, 0.08, 0.08], 0.4, 0.5), g); }
    } } : {}),
  };
}
function pedang(induk) {
  const g = grup([0, 0, 0], induk);
  kotak([0.06, 0.02, 1.2], [0, 0, -0.75], polos([0.85, 0.88, 0.92], 0.15, 1), 0.01, g);
  kotak([0.32, 0.06, 0.06], [0, 0, -0.12], polos([0.85, 0.65, 0.25], 0.3, 0.9), 0.02, g);
  kotak([0.06, 0.06, 0.24], [0, 0, 0.02], polos([0.25, 0.15, 0.1], 0.7), 0.02, g);
  return g;
}

export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.05;
  const hemi = new THREE.HemisphereLight(lin(0.75, 0.82, 1), lin(0.4, 0.33, 0.25), 0.8); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.85, 0.65), 3.0); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 3; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.03;
  const isi = new THREE.DirectionalLight(lin(0.6, 0.7, 1), 0.5); S.add(isi);
  const lampuKam = new THREE.PointLight(lin(0.6, 0.7, 1), 0, 30, 1.2); S.add(lampuKam);
  const merah = new THREE.DirectionalLight(lin(1, 0.25, 0.12), 0); merah.position.set(0, 200, 30); S.add(merah);
  const langitTex = (a, b, c, d) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, a); gr.addColorStop(0.4, b); gr.addColorStop(0.5, c); gr.addColorStop(1, d); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { siang: langitTex('#3c7fd0', '#a8cdee', '#f2dcb8', '#d8c3a0'), malam: langitTex('#03050c', '#101a33', '#2b2140', '#15131c'), fajar: langitTex('#35538e', '#e79a72', '#ffd59c', '#c9926c') };
  const KABUT = { siang: [0.85, 0.8, 0.7, 50, 320], malam: [0.012, 0.016, 0.035, 40, 300], fajar: [0.93, 0.7, 0.55, 50, 320] };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.siang, side: THREE.BackSide, depthWrite: false, fog: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; M.latarG.add(kubah);
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(12, 24, 12), new THREE.MeshBasicMaterial({ color: lin(1, 0.9, 0.65), fog: false })); M.latarG.add(matahari);
  const bulanTex = kanvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e8e6dc'; g.fillRect(0, 0, w, h); const r = acak(4); for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(150,150,140,${r(0.2, 0.5)})`; g.beginPath(); g.arc(r(0, w), r(0, h), r(6, 30), 0, 6.3); g.fill(); } });
  const bulan = new THREE.Mesh(new THREE.SphereGeometry(14, 32, 16), new THREE.MeshBasicMaterial({ map: bulanTex, fog: false })); bulan.position.set(-40, 330, 120); M.latarG.add(bulan);
  const sinar = kanvasTex(256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const haloBulan = new THREE.Sprite(new THREE.SpriteMaterial({ map: sinar, color: lin(0.6, 0.7, 1), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); haloBulan.scale.set(110, 110, 1); haloBulan.position.copy(bulan.position); M.latarG.add(haloBulan);
  const nyalaUtara = new THREE.Sprite(new THREE.SpriteMaterial({ map: sinar, color: lin(1, 0.12, 0.04), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending, opacity: 0 })); nyalaUtara.scale.set(520, 200, 1); nyalaUtara.position.set(0, 330, 20); M.latarG.add(nyalaUtara);
  // bintang
  const bg = new THREE.BufferGeometry(), bp = []; { const r = acak(77); for (let i = 0; i < 2500; i++) { const a = r(0, 6.28), e = r(0.12, 1.45); bp.push(Math.cos(a) * Math.cos(e) * 380, Math.sin(a) * Math.cos(e) * 380, Math.sin(e) * 380); } }
  bg.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3));
  const bintang = new THREE.Points(bg, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.85 })); M.latarG.add(bintang);
  const AWAN = grup([0, 0, 0]); M.latarG.add(AWAN);
  [[-120, 160, 70], [90, 200, 80], [180, 60, 60], [-200, 40, 55], [20, 260, 95], [-60, -200, 70], [-220, -80, 60], [200, -120, 66]].forEach(([x, y, z], i) => SIN.awanVolume(AWAN, [x, y, z], 2.6, i + 3));
  const AWAN_M = grup([0, 0, 0]); M.latarG.add(AWAN_M);
  [[-90, 140, 60], [70, 170, 70], [150, 80, 55], [-170, 60, 50], [10, 230, 80], [-40, -170, 60], [180, -60, 55], [40, 90, 48]].forEach(([x, y, z], i) => SIN.awanVolume(AWAN_M, [x, y, z], 2.4, i + 50, [0.32, 0.3, 0.42], [0.07, 0.07, 0.12], 30));
  const AWAN_BAWAH = grup([0, 0, 0]); M.latarG.add(AWAN_BAWAH);   // lautan awan tempat Ratu Kelam jatuh
  for (let i = 0; i < 10; i++) SIN.awanVolume(AWAN_BAWAH, [(i % 5 - 2) * 30, 80 + Math.floor(i / 5) * 25, 12], 2.2, i + 90, [0.35, 0.33, 0.45], [0.1, 0.1, 0.16], 26);

  // ---------- tanah
  const dunia = grup([0, 0, 0]);
  const tanahM = SIN.bahan(SIN.rumputTex([60, 60], 9), 0.95), jalanM = SIN.bahan(SIN.ubinTex([170, 160, 145], [8, 30], 5, 'bulat'), 0.9);
  kotak([800, 800, 0.2], [0, 0, -0.1], tanahM, 0, dunia);
  const pasirM = SIN.bahan(kanvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b89a6e'; g.fillRect(0, 0, w, h); const r = acak(3); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r(120, 200)},${r(100, 160)},${r(70, 110)},0.35)`; g.fillRect(r(0, w), r(0, h), 2, 2); } }, [8, 6]), 0.95);
  kotak([30, 18, 0.06], [0, -16, 0.03], pasirM, 0.02, dunia);    // lapangan latihan naga
  kotak([4, 60, 0.05], [0, -36, 0.02], jalanM, 0.01, dunia);       // jalan utama ke gerbang
  // ---------- tembok kota di y = 0, luar = +Y, tinggi 7
  const TT = 7, tbTex = SIN.batuTex([24, 1.6], 3, 0.25); const tbM = SIN.bahan(tbTex, 0.95), tbM2 = SIN.bahan(SIN.batuTex([2, 2], 6, 0.2), 0.95), tutupM = SIN.bahan(SIN.batuTex([30, 0.5], 8, 0.4), 0.95);
  for (const [x0, x1] of [[-44, -2.8], [2.8, 44]]) {
    const L = x1 - x0, cx = (x0 + x1) / 2;
    kotak([L, 2.2, TT], [cx, 0, TT / 2], tbM, 0.03, dunia);
    kotak([L, 2.5, 0.25], [cx, 0, TT + 0.12], tutupM, 0.04, dunia);
    for (let x = x0 + 0.6; x < x1 - 0.4; x += 1.4) for (const sy of [-1, 1]) kotak([0.8, 0.4, 0.8], [x, sy * 1.05, TT + 0.65], tbM2, 0.04, dunia);
  }
  // gerbang: dua menara bulat, lengkung dan pintu kayu
  const kayuM = SIN.bahan(SIN.kayuTex([110, 70, 40], [2, 2]), 0.8), atapM = polos([0.45, 0.13, 0.1], 0.7);
  for (const sx of [-1, 1]) { silinder([3.4, 3.4, 10], [sx * 4.4, 0, 5], tbM2, dunia, 0.05); kerucut(2.6, 0.1, 4.5, [sx * 4.4, 0, 12.2], atapM, dunia); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28; kotak([0.7, 0.4, 0.7], [sx * 4.4 + Math.cos(a) * 1.6, Math.sin(a) * 1.6, 10.3], tbM2, 0.04, dunia, [0, 0, a]); } }
  kotak([5.6, 2.4, 2.2], [0, 0, TT - 0.6], tbM, 0.03, dunia);
  kotak([4.4, 0.3, 5.6], [0, -0.2, 2.8], kayuM, 0.03, dunia);
  SIN.papan('ARGATOON', '#5a0f0c', '#f2c86a', [8.4, 0.05, 1.7], [0, 1.4, TT - 0.4], dunia, [0, 0, R(180)], 170, '#e0b050');
  SIN.papan('ARGATOON', '#5a0f0c', '#f2c86a', [8.4, 0.05, 1.7], [0, -1.4, TT - 0.4], dunia, [0, 0, 0], 170, '#e0b050');
  // menara bulat sepanjang tembok
  for (const x of [-30, -18, 18, 30, -42, 42]) { silinder([3.0, 3.0, 9], [x, 0, 4.5], tbM2, dunia, 0.05); kerucut(2.3, 0.1, 3.6, [x, 0, 10.8], atapM, dunia); }
  // panji-panji naga di menara
  const PANJI = [];
  for (const x of [-30, -18, 18, 30, -4.4, 4.4]) {
    silinder([0.08, 0.08, 3], [x, 0, x === 4.4 || x === -4.4 ? 15.8 : 14.1], polos([0.3, 0.25, 0.2], 0.5), dunia, 0.01);
    const geo = new THREE.PlaneGeometry(2.2, 1.0, 14, 3); geo.rotateX(Math.PI / 2); geo.translate(1.1, 0, 0);
    const tex = kanvasTex(256, 128, (g, w, h) => { g.fillStyle = '#7a1410'; g.fillRect(0, 0, w, h); g.fillStyle = '#f0c060'; g.font = 'bold 54px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ARGATOON', w / 2, h / 2 + 3); g.strokeStyle = '#f0c060'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); });
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide }));
    m.position.set(x + 0.05, 0, (x === 4.4 || x === -4.4 ? 15.8 : 14.1) + 1.0); m.userData.asal = geo.attributes.position.array.slice(); dunia.add(m); PANJI.push({ m, fase: x });
  }
  // obor di tembok (sisi dalam dan luar) dan di gerbang
  const OBOR = [];
  for (let x = -40; x <= 40; x += 6) if (Math.abs(x) > 5) for (const sy of [-1, 1]) OBOR.push(obor(dunia, [x, sy * 1.3, TT + 0.3], (Math.abs(x) <= 22 && sy < 0 && x % 12 === 0) ? 8 : 0));
  for (const sx of [-1, 1]) OBOR.push(obor(dunia, [sx * 2.7, 1.5, 4.0], 12), obor(dunia, [sx * 2.7, -1.5, 4.0], 10));
  // ---------- menara jaga (Raka menonton dari sini) di (14,-5): ruang atas terbuka dengan lentera
  const MJ = grup([14, -6, 0], dunia);
  silinder([4.2, 4.2, 15], [0, 0, 7.5], tbM2, MJ, 0.05);
  kotak([5.4, 5.4, 0.4], [0, 0, 15.2], tbM2, 0.05, MJ);
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) kotak([0.6, 0.6, 3.2], [sx * 2.3, sy * 2.3, 17], tbM2, 0.04, MJ);
  kotak([5.4, 0.3, 1.0], [0, 2.4, 15.9], tbM2, 0.04, MJ); kotak([0.3, 5.4, 1.0], [2.4, 0, 15.9], tbM2, 0.04, MJ); kotak([0.3, 5.4, 1.0], [-2.4, 0, 15.9], tbM2, 0.04, MJ);
  kotak([6.0, 6.0, 0.35], [0, 0, 18.7], polos([0.35, 0.22, 0.14], 0.8), 0.04, MJ);
  kerucut(4.4, 0.1, 4.2, [0, 0, 20.9], atapM, MJ).rotation.z = R(45);
  const lentera = grup([1.6, 1.6, 17.6], MJ); kotak([0.03, 0.03, 1.0], [0, 0, 0.5], polos([0.15, 0.15, 0.15], 0.5), 0, lentera);
  silinder([0.32, 0.32, 0.42], [0, 0, -0.1], new THREE.MeshStandardMaterial({ color: lin(1, 0.9, 0.7), transparent: true, opacity: 0.3, roughness: 0.1 }), lentera, 0.02);
  apiKedip(lentera, [0, 0, -0.25], 0.5, 14, 11);
  const ATAS_MJ = [14, -6, 15.4];
  // ---------- menara lonceng di (-14,-6)
  const ML = grup([-14, -6, 0], dunia);
  silinder([3.6, 3.6, 14], [0, 0, 7], tbM2, ML, 0.05);
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) kotak([0.5, 0.5, 3.4], [sx * 1.5, sy * 1.5, 15.7], tbM2, 0.04, ML);
  kotak([4.2, 4.2, 0.35], [0, 0, 17.5], polos([0.35, 0.22, 0.14], 0.8), 0.04, ML);
  kerucut(3.2, 0.1, 3.4, [0, 0, 19.3], atapM, ML).rotation.z = R(45);
  const lonceng = grup([0, 0, 17.2], ML);
  { const o = kerucut(1.0, 0.45, 1.4, [0, 0, -0.85], polos([0.75, 0.55, 0.22], 0.25, 0.95), lonceng); o.rotation.x = Math.PI; bola([0.18, 0.18, 0.18], [0, 0, -1.6], polos([0.4, 0.3, 0.15], 0.4, 0.8), lonceng); }
  apiKedip(ML, [1.3, -1.3, 14.3], 0.7, 10, 10);
  // ---------- kastel dan rumah kota
  const KS = grup([0, -46, 0], dunia);
  kotak([16, 10, 14], [0, 0, 7], tbM, 0.04, KS);
  for (const [x, y] of [[-8, -5], [8, -5], [-8, 5], [8, 5]]) { silinder([3.2, 3.2, 19], [x, y, 9.5], tbM2, KS, 0.05); kerucut(2.5, 0.1, 5, [x, y, 21.5], atapM, KS); }
  for (let x = -7; x <= 7; x += 1.4) kotak([0.7, 0.4, 0.8], [x, -5, 14.4], tbM2, 0.04, KS);
  SIN.papan('ARGATOON', '#5a0f0c', '#f2c86a', [9, 0.05, 1.8], [0, -5.1, 10.5], KS, [0, 0, 0], 170, '#e0b050');
  for (const sx of [-1, 1]) for (let lt = 0; lt < 2; lt++) apiKedip(KS, [sx * 3.5, -5.3, 4 + lt * 4], 0.6, lt ? 0 : 8, 10);
  const RUMAH = grup([0, 0, 0], dunia); { const r = acak(21); const W8 = [[236, 220, 190], [220, 196, 160], [200, 186, 170], [240, 230, 210], [214, 180, 150]];
    for (let y = -30; y >= -64; y -= 7) for (let x = -40; x <= 40; x += 7.5) { if (Math.abs(x) < 9 && y < -38) continue; if (Math.abs(x) < 4) continue; const w = r(4, 5.5), d = r(4, 5.2), h = r(3.5, 6.5); SIN.rumahKecil(RUMAH, x + r(-1, 1), y + r(-1, 1), w, d, h, W8[Math.floor(r(0, 5))], 0, Math.floor(r(1, 99))); SIN.atapPelana(RUMAH, [x, y, h], w + 0.6, d + 0.6, 2.2, 0, [150 + r(-20, 20), 60, 40]); }
    for (const [x, y] of [[-26, -12], [-26, -20], [26, -12], [26, -20], [-34, -16], [34, -16]]) { const h = r(4, 6); SIN.rumahKecil(RUMAH, x, y, 5, 5, h, W8[Math.floor(r(0, 5))], 0, Math.floor(r(1, 99))); SIN.atapPelana(RUMAH, [x, y, h], 5.6, 5.6, 2.2, 0, [150, 60, 40]); } }
  // boneka jerami dan tiang latihan di lapangan
  for (const [x, y] of [[-16, -24], [-14.5, -26], [16, -24], [14.5, -26]]) { silinder([0.12, 0.12, 2.4], [x, y, 1.2], polos([0.35, 0.22, 0.12], 0.8), dunia, 0.01); bola([0.5, 0.4, 0.7], [x, y, 2.2], polos([0.8, 0.66, 0.35], 0.95), dunia); }
  // ---------- luar tembok: hutan, bukit, pegunungan
  for (let i = 0; i < 140; i++) { const r = acak(i + 300); const x = r(-90, 90), y = r(12, 110); if (Math.abs(x) < 6 && y < 30) continue; SIN.pohon3d(dunia, x, y, r(1.2, 2.0), i + 5, i % 3 ? 'tinggi' : 'rimbun'); }
  for (let i = 0; i < 40; i++) { const r = acak(i + 500); const x = r(-80, 80), y = r(-90, -70); SIN.pohon3d(dunia, x, y, r(1.2, 1.8), i + 200, 'rimbun'); }
  const GUNUNG = grup([0, 0, 0], dunia), batuG = polos([0.11, 0.1, 0.11], 0.95), saljuG = polos([0.62, 0.64, 0.7], 0.7);
  for (const [x, y, rr, h] of [[0, 210, 70, 85], [-90, 230, 60, 70], [95, 225, 65, 78], [-170, 240, 70, 60], [170, 250, 75, 65], [-45, 270, 55, 95], [55, 280, 60, 90]]) {
    const g = new THREE.ConeGeometry(rr, h, 9, 4); const p = g.attributes.position; const r = acak(x + 999); for (let i = 0; i < p.count; i++) { const yy = p.getY(i); if (yy < h / 2 - 1) { p.setX(i, p.getX(i) * r(0.85, 1.15)); p.setZ(i, p.getZ(i) * r(0.85, 1.15)); } } g.computeVertexNormals();
    const m = new THREE.Mesh(g, batuG); m.rotation.x = Math.PI / 2; m.position.set(x, y, h / 2 - 2); GUNUNG.add(m);
    const s = new THREE.Mesh(new THREE.ConeGeometry(rr * 0.3, h * 0.3, 9, 1), saljuG); s.rotation.x = Math.PI / 2; s.position.set(x, y, h - 2 - h * 0.15 + 0.3); GUNUNG.add(s);
  }
  const rumputD = SIN.rumput(dunia, -16, 16, -30, -3, 26000, 3, 0, (x, y) => (Math.abs(x) < 15.2 && y > -25.2 && y < -6.8) || Math.abs(x) < 2.2);
  SIN.rumput(dunia, -30, 30, 2, 14, 18000, 4, 0, (x, y) => Math.abs(x) < 2.6);

  // ---------------------------------------------------------------- naga
  const SANG = buatNaga(S, { skala: 1.3, sisik: [160, 38, 24], gelap: '#3a0b06', perut: [0.92, 0.66, 0.36], membran: [0.6, 0.14, 0.08], mata: [1, 0.8, 0.15], seed: 2 });
  const BIRU = buatNaga(S, { skala: 1.05, sisik: [40, 80, 160], gelap: '#0b1530', perut: [0.7, 0.8, 0.9], membran: [0.18, 0.32, 0.6], mata: [0.6, 0.9, 1], seed: 3 });
  const HIJAU = buatNaga(S, { skala: 1.0, sisik: [50, 130, 60], gelap: '#0c240f', perut: [0.85, 0.85, 0.55], membran: [0.25, 0.5, 0.2], mata: [1, 0.9, 0.3], seed: 5 });
  const EMAS = buatNaga(S, { skala: 1.1, sisik: [190, 150, 60], gelap: '#3a2a08', perut: [0.95, 0.88, 0.65], membran: [0.7, 0.5, 0.18], mata: [1, 0.4, 0.1], seed: 6 });
  const UNGU = buatNaga(S, { skala: 0.95, sisik: [110, 60, 140], gelap: '#1d0c26', perut: [0.85, 0.75, 0.9], membran: [0.4, 0.2, 0.5], mata: [0.9, 1, 0.5], seed: 8 });
  const ABU = buatNaga(S, { skala: 0.46, sisik: [125, 122, 118], gelap: '#2a2a2a', perut: [0.78, 0.76, 0.7], membran: [0.45, 0.44, 0.46], mata: [0.35, 0.85, 1], seed: 4 });
  const MURKA = buatNaga(S, { skala: 4.6, sisik: [36, 30, 42], gelap: '#07050a', perut: [0.2, 0.17, 0.22], membran: [0.13, 0.08, 0.15], mata: [1, 0.12, 0.05], tanduk: [0.16, 0.12, 0.12], duri: [0.12, 0.1, 0.12], seed: 7 });
  const NAGA = [SANG, BIRU, HIJAU, EMAS, UNGU, ABU, MURKA], ARMADA = [SANG, BIRU, HIJAU, EMAS, UNGU];
  const apiSang = semburApi(SANG.mulut, { warna: [1, 0.35, 0.05], inti: [1, 0.85, 0.45], panjang: 6 });
  const apiBiru = semburApi(BIRU.mulut, { warna: [0.15, 0.4, 1], inti: [0.7, 0.9, 1], panjang: 6, seed: 4 });
  const apiHijau = semburApi(HIJAU.mulut, { warna: [0.2, 1, 0.25], inti: [0.8, 1, 0.6], panjang: 6, seed: 5 });
  const apiEmas = semburApi(EMAS.mulut, { warna: [1, 0.6, 0.1], inti: [1, 0.95, 0.6], panjang: 6, seed: 6 });
  const apiUngu = semburApi(UNGU.mulut, { warna: [0.7, 0.2, 1], inti: [0.95, 0.8, 1], panjang: 6, seed: 7 });
  const apiMurka = semburApi(MURKA.mulut, { hitam: true, panjang: 7.5, lebar: 1.6, n: 110, seed: 9 });
  const asapAbu = semburApi(ABU.mulut, { asap: true, panjang: 6, n: 30, seed: 11 });
  const APIARMADA = [apiSang, apiBiru, apiHijau, apiEmas, apiUngu], SEMUA_API = [...APIARMADA, apiMurka, asapAbu];
  // batu merah dan rantai di dada Murka
  const batu = grup([0, -0.12, 0], MURKA.dada);
  bola([0.32, 0.22, 0.36], [0, 0, 0], new THREE.MeshStandardMaterial({ color: lin(1, 0.05, 0.03), emissive: lin(1, 0.05, 0.03), emissiveIntensity: 3, roughness: 0.15 }), batu);
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28; kotak([0.08, 0.06, 0.08], [Math.cos(a) * 0.38, 0.04, Math.sin(a) * 0.4], polos([0.3, 0.3, 0.32], 0.4, 0.9), 0.01, batu); }
  const haloBatu = new THREE.Sprite(new THREE.SpriteMaterial({ map: sinar, color: lin(1, 0.1, 0.05), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); haloBatu.scale.set(2.2, 2.2, 1); batu.add(haloBatu);
  const lampuBatu = new THREE.PointLight(lin(1, 0.1, 0.05), 40, 30, 1.6); batu.add(lampuBatu);
  const MATA_MERAH = lin(1, 0.12, 0.05), MATA_EMAS = lin(1, 0.78, 0.15);
  const RANTAI = [], rantaiM = polos([0.5, 0.48, 0.5], 0.3, 0.95, [0.25, 0.05, 0.03], 0.6);
  for (let i = 0; i < 34; i++) { const o = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.14, 6, 12), rantaiM); o.castShadow = true; S.add(o); RANTAI.push({ o, jatuh: [Math.sin(i * 7.1) * 2, Math.cos(i * 3.3) * 2, Math.random() * 2] }); }

  // ---------------------------------------------------------------- tokoh: para kesatria (baju zirah baru)
  const raka = buatTokoh('dodi', { id: 'raka', pakaian: zirah({ kulit: true, helm: false, lambang: [0.55, 0.55, 0.58], jubah: [0.3, 0.32, 0.36] }) });
  const bayu = buatTokoh('abah', { id: 'bayu', pakaian: zirah({ lambang: [0.85, 0.12, 0.08], jubah: [0.6, 0.06, 0.05], jambul: [0.85, 0.1, 0.06], logam: [0.62, 0.6, 0.55] }) });
  const k1 = buatTokoh('arga', { id: 'k1', pakaian: zirah({ lambang: [0.2, 0.4, 0.95], jubah: [0.12, 0.22, 0.5] }) });
  const k2 = buatTokoh('pakrt', { id: 'k2', pakaian: zirah({ lambang: [0.2, 0.75, 0.3], jubah: [0.12, 0.35, 0.15] }) });
  const k3 = buatTokoh('nayla', { id: 'k3', pakaian: zirah({ lambang: [0.95, 0.7, 0.2], jubah: [0.55, 0.4, 0.1], helm: false }) });
  const k4 = buatTokoh('lala', { id: 'k4', pakaian: zirah({ lambang: [0.6, 0.25, 0.85], jubah: [0.3, 0.12, 0.42] }) });
  const k5 = buatTokoh('busri', { id: 'k5', pakaian: zirah({ lambang: [0.85, 0.85, 0.85], jubah: [0.25, 0.25, 0.28] }) });
  const ratu = buatTokoh('buwati', { id: 'ratu', pakaian: zirah({ logam: [0.12, 0.1, 0.12], lambang: [0.7, 0.05, 0.05], jubah: [0.35, 0.02, 0.04], tanduk: true }) });
  const KESATRIA = [k1, k2, k3, k4, k5], SEMUA = [raka, bayu, ...KESATRIA, ratu];
  const PENUNGGANG = new Map([[SANG, bayu], [BIRU, k1], [HIJAU, k2], [EMAS, k3], [UNGU, k4]]);
  const tangan = (r, k) => grup([0, -0.05, -0.62], r.siku[k]);
  const tRaka = tangan(raka, 0), tRatu = tangan(ratu, 1);
  const pdg = pedang(tRaka); pdg.rotation.set(R(-90), 0, 0); pdg.position.set(0, -0.05, 0);
  const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _e = new THREE.Euler();

  // ---------------------------------------------------------------- kamera per shot: [pos, sasaran, lensa, posAkhir, sasaranAkhir]
  const K = {
    s01: [[0, -95, 46], [0, -10, 8], 24, [0, -78, 30], [0, -10, 10]],
    s02: [[-18, -27, 6.5], [-8, -14, 1.8], 28, [16, -27, 5.5], [8, -14, 1.4]],
    s03: [[3, -11, 13.5], [-14, 0, 8.8], 28, [1, -11.5, 13.2], [-14, 0, 8.6]],
    s04: [[6, 24, 3], [0, 0, 7], 24, [-4, 24, 3.2], [0, 0, 8]],
    s05: [[7, -27, 1.2], [0, -16, 4.5], 26, [5, -26.5, 1.0], [0, -16, 3]],
    s06: [[-5.5, -24, 5.0], [0, -18.4, 4.6], 40, [-4.6, -23.2, 4.8], [0, -18.4, 4.6]],
    s07: [[-4, -27, 3.0], [6, -18, 2.0], 30, [3, -26, 2.6], [12, -16, 1.6]],
    s08: [[11, -21.5, 1.8], [12.6, -15.6, 1.5], 34, [11.6, -20.4, 1.7], [12.6, -15.6, 1.5]],
    s09: [[13.6, -18.6, 1.4], [12.4, -15.8, 1.3], 45, [13.3, -18.2, 1.35], [12.4, -15.8, 1.3]],
    s10: [[9.8, -18.2, 1.5], [11.8, -16.0, 1.3], 38, [10.0, -18.0, 1.4], [11.8, -16.0, 1.3]],
    s11: [[7.5, -23, 2.4], [0.5, -18.6, 1.9], 30, [7.2, -22, 2.3], [0.5, -18.6, 1.9]],
    s12: [[26, -30, 27], [0, 60, 14], 24, [24, -27, 26], [0, 60, 20]],
    s13: [[-6, 2, 9.5], [0, 240, 80], 70, [-6, 2, 9.5], [0, 240, 105]],
    s14: [[10, 16, 1.5], [0, 120, 60], 22, [8, 18, 1.5], [0, 120, 66]],
    s15: [[0, 0, 0], [0, 0, 0], 32],
    s16: [[0, 0, 0], [0, 0, 0], 45],
    s17: [[-9.6, -6.4, 15.8], [-14, -6, 16.1], 28, [-9.9, -6.2, 15.9], [-14, -6, 16.1]],
    s18: [[12, -12, 10], [-4, 30, 16], 26, [12, -9, 11], [-4, 40, 22]],
    s19: [[30, 8, 24], [0, 60, 34], 28, [26, 12, 26], [0, 60, 36]],
    s20: [[0, 0, 0], [0, 0, 0], 32],
    s21: [[-22, 26, 30], [0, 44, 30], 30, [-20, 28, 31], [0, 44, 30]],
    s22: [[0, -2, 9], [0, 50, 12], 30, [0, -2, 9], [0, 50, 8]],
    s23: [[0, 0, 0], [0, 0, 0], 34],
    s24: [[-14, 18, 10], [-6, 38, 18], 30, [-14, 18, 10], [-6, 38, 8]],
    s25: [[15.4, 5, 18.2], [14.3, -4.4, 16.9], 34, [15.1, 3.6, 18.0], [14.3, -4.4, 16.9]],
    s26: [[18.6, 0.4, 17.6], [13.6, -5.2, 16.6], 30, [18.2, 0.0, 17.5], [13.6, -5.2, 16.6]],
    s27: [[15.0, -1.4, 17.9], [14.4, -4.2, 17.6], 50, [14.9, -1.9, 17.8], [14.4, -4.2, 17.6]],
    s28: [[0, 0, 0], [0, 0, 0], 70],
    s29: [[0, 0, 0], [0, 0, 0], 32],
    s30: [[0, 0, 0], [0, 0, 0], 40],
    s31: [[19.4, 1.4, 18.2], [13.4, -5.4, 16.4], 28, [19.0, 1.0, 18.0], [13.4, -5.4, 16.4]],
    s32: [[30, -20, 20], [12, 10, 22], 24, [28, -18, 21], [8, 30, 25]],
    s33: [[0, 0, 0], [0, 0, 0], 30],
    s34: [[0, 0, 0], [0, 0, 0], 28],
    s35: [[0, 0, 0], [0, 0, 0], 22],
    s36: [[0, 0, 0], [0, 0, 0], 28],
    s37: [[0, 0, 0], [0, 0, 0], 40],
    s38: [[0, 0, 0], [0, 0, 0], 30],
    s39: [[0, 0, 0], [0, 0, 0], 24],
    s40: [[0, 0, 0], [0, 0, 0], 60],
    s41: [[0, 0, 0], [0, 0, 0], 28],
    s42: [[0, -3, 17], [0, 120, 70], 26, [0, -3, 17], [0, 160, 90]],
    s43: [[-30, -80, 30], [0, -10, 8], 26, [-20, -72, 26], [0, -8, 8]],
    s44: [[3, 33, 2.4], [-3, 45, 2.6], 28, [2, 33.5, 2.6], [-3, 45, 3]],
    s45: [[-0.4, -22.5, 3.0], [0, -14.5, 1.3], 34, [0, -21.8, 2.8], [0, -14.5, 1.2]],
    s46: [[0, -21.5, 2.8], [0, -13.8, 1.6], 28, [1.2, -20.5, 2.6], [0, -13.8, 1.6]],
    s47: [[-14, -27, 10], [2, -14, 2], 26, [-11, -27, 9], [2, -14, 2]],
    s48: [[19, -13, 15], [14, -6, 16.5], 28, [26, -20, 24], [14, -4, 19]],
  };
  const KAM = Object.fromEntries(Object.entries(K).map(([k, v]) => { const c = kamera(v[0], v[1], v[2]); c.far = 900; c.updateProjectionMatrix(); return [k, c]; }));
  const ikut = {};   // kamera yang mengikuti benda: diisi di setiapFrame sebelum kameraDi
  let fokusJarak = 6, guncang = 0;
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k];
    const goy = Math.sin(fr / 30 * 1.1) * 0.02, goy2 = Math.sin(fr / 30 * 0.8 + 1) * 0.015, g1 = (Math.sin(fr * 2.3) + Math.sin(fr * 3.7)) * guncang, g2 = (Math.cos(fr * 2.9) + Math.sin(fr * 1.7)) * guncang;
    let pos, sas;
    if (ikut[k]) { [pos, sas] = ikut[k]; }
    else { pos = v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 2 ? goy : i === 0 ? goy2 : 0)); sas = v[1].map((x, i) => x + (v[4][i] - x) * t); }
    pos = [pos[0] + g1, pos[1], pos[2] + g2];
    geserKamera(c, pos, sas); fokusJarak = Math.hypot(pos[0] - sas[0], pos[1] - sas[1], pos[2] - sas[2]);
    const lebar = ['s01', 's12', 's13', 's14', 's18', 's19', 's22', 's32', 's42', 's43', 's47'].includes(k);
    SIN.aturBokeh(c, fokusJarak, lebar ? 0.0002 : 0.006 / Math.max(1, fokusJarak / 4));
    return c;
  }

  // ---------------------------------------------------------------- bantuan pose
  const tempat = (N, pos, putar, o = {}, fr = 0, miring = [0, 0]) => { N.g.visible = true; N.g.position.set(...pos); N.g.rotation.set(R(miring[0]), R(miring[1]), R(putar), 'ZXY'); N.atur(fr, o); };
  const berdiri = (r, pos, putar) => { r.root.visible = true; r.root.position.set(...pos); r.root.rotation.set(0, 0, R(putar)); };
  function naik(r, N, condong = 0) {
    r.root.visible = true; N.g.updateMatrixWorld(true); N.pelana.getWorldPosition(_v); N.pelana.getWorldQuaternion(_q);
    _w.set(0, 0, -0.98 + 0.12).applyQuaternion(_q); r.root.position.copy(_v).add(_w); r.root.quaternion.copy(_q);
    r.kaki[0].rotation.set(R(-75), R(28), 0); r.kaki[1].rotation.set(R(-75), R(-28), 0);
    r.atas.rotation.x = R(condong);
  }
  const lengan = (r, k, bx, by = 0, siku = -10) => { r.bahu[k].rotation.set(R(bx), R(by), 0); r.siku[k].rotation.x = R(siku); };
  const posisiDunia = (o) => { let p = o; while (p.parent) p = p.parent; p.updateMatrixWorld(true); o.getWorldPosition(_v); return [_v.x, _v.y, _v.z]; };
  const titikDepan = (N, d, dz = 0) => { const a = N.g.rotation.z; return [N.g.position.x + Math.sin(a) * d, N.g.position.y - Math.cos(a) * d, N.g.position.z + dz]; };

  // jalur terbang: lingkaran
  const lingkar = (det, cx, cy, cz, rr, laju, fase) => { const a = det * laju + fase; return { pos: [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, cz + Math.sin(a * 2) * 1.5], putar: Math.atan2(-Math.sin(a), -Math.cos(a)) * 180 / Math.PI + (laju > 0 ? 90 : -90) }; };

  // ---------------------------------------------------------------- per frame
  const fase = i => i <= 11 ? 'siang' : i <= 42 ? 'malam' : 'fajar';
  function setiapFrame(fr) {
    SIN.pasangBokeh(M, S, KAM.s01);
    const k = shotDi(fr), i = +k.slice(1), det = fr / 30, [a, b] = F[k], t = t01(fr, a, b), th = hl(t);
    const fs = fase(i);
    // ---- langit dan cahaya
    kubahM.map = LANGIT[fs]; AWAN.visible = fs !== 'malam'; AWAN_M.visible = fs === 'malam'; bintang.visible = fs === 'malam'; bulan.visible = haloBulan.visible = fs === 'malam';
    matahari.visible = fs !== 'malam'; AWAN_BAWAH.visible = i === 41;
    const merahKuat = fs !== 'malam' ? 0 : i === 12 ? th : i >= 40 ? Math.max(0, 1 - (i - 40 + t) * 0.6) : 1;
    nyalaUtara.material.opacity = merahKuat * 0.75; merah.intensity = merahKuat * 0.9;
    if (fs === 'siang') { kunci.color = lin(1, 0.84, 0.62); kunci.intensity = 3.0; hemi.intensity = 0.85; hemi.color = lin(0.75, 0.82, 1); hemi.groundColor = lin(0.4, 0.33, 0.25); isi.intensity = 0.5; matahari.position.set(-220, -200, 110); M.renderer.toneMappingExposure = 1.05; }
    if (fs === 'malam') { kunci.color = lin(0.55, 0.65, 1); kunci.intensity = 0.95; hemi.intensity = 0.3; hemi.color = lin(0.35, 0.42, 0.7); hemi.groundColor = lin(0.12, 0.08, 0.08); isi.intensity = 0.2; M.renderer.toneMappingExposure = 1.12; }
    if (fs === 'fajar') { kunci.color = lin(1, 0.7, 0.45); kunci.intensity = 2.6; hemi.intensity = 0.75; hemi.color = lin(0.85, 0.75, 0.8); hemi.groundColor = lin(0.4, 0.3, 0.25); isi.intensity = 0.45; matahari.position.set(320, 60, 40 + t * 6); M.renderer.toneMappingExposure = 1.1; }
    const kb = KABUT[fs]; S.fog = new THREE.Fog(lin(kb[0], kb[1], kb[2]), kb[3], kb[4]);
    // lampu obor hanya malam
    for (const ap of API) { const s = 1 + Math.sin(det * 17 + ap.fase) * 0.14 + Math.sin(det * 29 + ap.fase * 2) * 0.08; ap.lapis.forEach((o, n) => { o.scale.set(1 + (s - 1) * 0.5, s, 1 + (s - 1) * 0.5); }); ap.g.visible = fs !== 'siang' || ap.kuat === 0 ? true : true; if (ap.l) ap.l.intensity = (fs === 'malam' ? 1 : fs === 'fajar' ? 0.25 : 0.0) * ap.kuat * (0.85 + Math.sin(det * 23 + ap.fase) * 0.15); }
    // ---- sembunyikan semua lalu tampilkan per shot
    for (const N of NAGA) N.g.visible = false; for (const r of SEMUA) r.root.visible = false; for (const A of SEMUA_API) A.atur(fr, 0);
    for (const L of RANTAI) L.o.visible = false; pdg.visible = false; guncang = 0; delete ikut[k];
    MURKA.mataM.color = MATA_MERAH; MURKA.mataM.emissive = MATA_MERAH; batu.visible = true;
    lonceng.rotation.x = 0;
    const lingkarArmada = (cx, cy, cz, rr, laju) => ARMADA.forEach((N, n) => { const L = lingkar(det, cx, cy, cz + n * 1.2, rr + n * 2.5, laju, n * 1.26); tempat(N, L.pos, L.putar, { terbang: 1, kepak: 1, lipat: 0 }, fr, [0, (laju > 0 ? -18 : 18)]); naik(PENUNGGANG.get(N), N); });
    // kesatria di lapangan (siang)
    const LAP = { naga: [[SANG, -12, -14.6], [BIRU, -6.5, -14.4], [HIJAU, -1.5, -14.4], [EMAS, 3.4, -14.4], [UNGU, 8, -14.4], [ABU, 12.4, -15.4]] };
    const barisLapangan = (pandang = 0) => { for (const [N, x, y] of LAP.naga) tempat(N, [x, y, 0], pandang, { toleh: Math.sin(det * 0.6 + x) * 14 }, fr); };
    switch (k) {
      case 's01': { lingkarArmada(0, -12, 26, 14, 0.35); break; }
      case 's02': { barisLapangan(0); KESATRIA.forEach((r, n) => berdiri(r, [LAP.naga[n + 1][1] + 2.3, -16.2, 0], -20)); berdiri(bayu, [-9.4, -16.6, 0], -20); berdiri(raka, [14, -16.4, 0], -20); break; }
      case 's03': { [[SANG, -12], [BIRU, -4], [HIJAU, 6], [EMAS, 14], [UNGU, 22]].forEach(([N, x]) => tempat(N, [x, 0.0, TT + 0.15 - 1.25 * N.skala * 0.0], 180, { toleh: Math.sin(det + x) * 20 }, fr)); for (const N of ARMADA) { N.g.position.z = TT + 0.25; naik(PENUNGGANG.get(N), N); } break; }
      case 's04': { tempat(SANG, [lerp(-26, 26, t), 6, lerp(12, 15, t)], -90, { terbang: 1, kepak: 1, lipat: 0 }, fr, [0, -10]); naik(bayu, SANG); tempat(BIRU, [lerp(-34, 18, t), 12, lerp(16, 19, t)], -90, { terbang: 1, kepak: 1, lipat: 0 }, fr, [0, -6]); naik(k1, BIRU); break; }
      case 's05': { const z = lerp(9, 0, hl(Math.min(1, t * 1.4))); tempat(SANG, [0, -16, z], 0, { terbang: z > 0.3 ? 1 : 0, kepak: 1, lipat: z > 0.3 ? 0 : 1 - Math.min(1, (t - 0.7) * 3), laju: 3 }, fr); naik(bayu, SANG); for (const N of [BIRU, HIJAU]) tempat(N, [N === BIRU ? -8 : 8, -14, 0], N === BIRU ? 20 : -20, {}, fr); break; }
      case 's06': { tempat(SANG, [0, -16, 0], 0, { buka: 0.7, angguk: -14, toleh: -6 }, fr); naik(bayu, SANG); apiSang.atur(fr, t > 0.25 && t < 0.85 ? 1 : 0); { const p = posisiDunia(SANG.kepala); ikut[k] = [[p[0] - 5.5, p[1] - 6.5, p[2] - 0.2], [p[0] - 0.3, p[1] - 0.8, p[2] - 0.6]]; } break; }
      case 's07': { barisLapangan(0); KESATRIA.forEach((r, n) => berdiri(r, [-6 + n * 2.6, -19.5 + Math.sin(n) * 0.6, 0], 0)); berdiri(bayu, [-9, -20.5, 0], 0); berdiri(raka, [14, -17.6, 0], 0); break; }
      case 's08': case 's09': case 's10': {
        tempat(ABU, [12.4, -15.4, 0], -30, { toleh: k === 's10' ? 10 : -20, buka: k === 's10' ? 0.6 : undefined, angguk: k === 's10' ? -10 : undefined }, fr);
        berdiri(raka, [13.8, -16.2, 0], -60); if (k === 's09') { lengan(raka, 1, -70, 0, -20); } if (k === 's10') { asapAbu.atur(fr, t > 0.3 ? 1 : 0); }
        if (k !== 's08') { const p = posisiDunia(ABU.kepala); ikut[k] = k === 's09' ? [[p[0] - 1.6, p[1] - 2.2, p[2] + 0.2], [p[0] + 0.1, p[1] + 0.1, p[2] - 0.1]] : [[p[0] - 3.0, p[1] - 1.4, p[2] + 0.4], [p[0] + 0.3, p[1] + 0.3, p[2] - 0.2]]; }
        if (k === 's08') { berdiri(k1, [8, -13, 0], 120); berdiri(k2, [6.5, -14, 0], 100); tempat(EMAS, [4, -11, 0], 30, {}, fr); }
        break; }
      case 's11': { barisLapangan(0); KESATRIA.forEach((r, n) => { berdiri(r, [-3 + n * 1.7, -18.6 - Math.abs(n - 2) * 0.4, 0], 75 + n * 6); }); berdiri(bayu, [-5, -19.5, 0], 80); berdiri(raka, [13.8, -16.2, 0], -60);
        for (const [n, r] of [k1, k2, k4, k5].entries()) { r.atas.rotation.x = R(-10 + Math.sin(det * 9 + n) * 6); lengan(r, n % 2, -70 - Math.sin(det * 6 + n) * 20, 0, -30); } lengan(bayu, 0, -40, 0, -40); break; }
      case 's12': { break; }
      case 's13': { const z = lerp(20, 118, th); tempat(MURKA, [0, 250, z], 0, { terbang: 1, kepak: 0.6, lipat: 0.2, laju: 1.2 }, fr); naik(ratu, MURKA); break; }
      case 's14': { tempat(MURKA, [0, lerp(120, 95, th), 58], 0, { terbang: 1, kepak: 1, lipat: 0, laju: 1.0, buka: 0.3 }, fr, [-10, 0]); naik(ratu, MURKA); break; }
      case 's15': case 's16': {
        tempat(MURKA, [0, lerp(100, 92, t), 52], 0, { terbang: 1, kepak: 0.8, lipat: 0, laju: 1.0, toleh: 0, angguk: 2 }, fr); naik(ratu, MURKA, -5); lengan(ratu, 1, -50, 0, -40);
        const p = posisiDunia(ratu.kepala);
        ikut[k] = k === 's15' ? [[p[0] + 7, p[1] + 3, p[2] + 3.5], [p[0], p[1] - 1, p[2] - 0.6]] : [[p[0] + 2.4, p[1] + 3.2, p[2] + 1.5], [p[0] - 1, p[1] - 30, p[2] - 3]];
        break; }
      case 's17': { lonceng.rotation.x = Math.sin(det * 4.2) * R(32); break; }
      case 's18': { ARMADA.forEach((N, n) => { const tt = Math.min(1, Math.max(0, t * 1.6 - n * 0.15)); tempat(N, [-16 + n * 8, lerp(0, 26, hl(tt)), lerp(TT + 0.25, 22 + n, hl(tt))], 180, { terbang: tt > 0.02 ? 1 : 0, kepak: 1, lipat: tt > 0.02 ? 0 : 1 }, fr, [-lerp(0, 18, Math.min(1, tt * 3)), 0]); naik(PENUNGGANG.get(N), N, -10); }); break; }
      case 's19': { tempat(MURKA, [0, 92, 40], 0, { terbang: 1, kepak: 0.8, lipat: 0, laju: 1.0, buka: 0.4 }, fr); naik(ratu, MURKA);
        ARMADA.forEach((N, n) => { const x = -18 + n * 9, y = 50 + Math.sin(det + n) * 3, z = 26 + (n % 2) * 8; tempat(N, [x, y, z], 180 + (x > 0 ? 20 : -20), { terbang: 1, kepak: 1, lipat: 0, buka: 0.7, angguk: -6 }, fr); naik(PENUNGGANG.get(N), N, -8); APIARMADA[n].atur(fr, 1); }); break; }
      case 's20': { tempat(MURKA, [0, 88, 40], 0, { terbang: 1, kepak: 0.8, lipat: 0, laju: 1.0, buka: 0.85, angguk: -8 }, fr); naik(ratu, MURKA); apiMurka.atur(fr, t > 0.15 ? 1 : 0);
        const p = posisiDunia(MURKA.kepala); ikut[k] = [[p[0] - 14, p[1] - 22, p[2] - 4], [p[0], p[1] - 10, p[2] - 3]]; break; }
      case 's21': { tempat(MURKA, [10, 74, 34], 20, { terbang: 1, kepak: 0.8, lipat: 0, laju: 1.0, buka: 0.85, angguk: -4 }, fr); naik(ratu, MURKA); apiMurka.atur(fr, 1);
        tempat(BIRU, [-4, 38, 30], 160, { terbang: 1, kepak: 1, lipat: 0, buka: 0.7 }, fr); naik(k1, BIRU); apiBiru.atur(fr, Math.max(0, 1 - th * 1.5)); tempat(HIJAU, [6, 34, 24], 175, { terbang: 1, kepak: 1, lipat: 0, buka: 0.7 }, fr); naik(k2, HIJAU); apiHijau.atur(fr, Math.max(0, 1 - th * 1.2)); break; }
      case 's22': { [BIRU, HIJAU, EMAS, UNGU].forEach((N, n) => { const tt = Math.min(1, Math.max(0, t * 1.5 - n * 0.18)); tempat(N, [-18 + n * 12, 40 + n * 6, lerp(28 + n * 2, 4, tt * tt)], 180 + tt * 120 * (n % 2 ? 1 : -1), { terbang: 1, kepak: 0.3, lipat: 0.2 }, fr, [tt * 40, tt * 70 * (n % 2 ? 1 : -1)]); naik(PENUNGGANG.get(N), N); }); break; }
      case 's23': case 's24': {
        const tt = k === 's23' ? 0 : th;
        tempat(SANG, [-6, 38, lerp(20, 6, tt)], 160, { terbang: 1, kepak: k === 's23' ? 1 : 0.3, lipat: 0, buka: 0.9, angguk: 20 }, fr, [tt * 30, tt * 50]);
        if (k === 's23') { naik(bayu, SANG); apiMurka.atur(fr, 1); tempat(MURKA, [8, 70, 30], 20, { terbang: 1, kepak: 0.8, lipat: 0, buka: 0.85, angguk: -4 }, fr); naik(ratu, MURKA); const p = posisiDunia(SANG.badan); ikut[k] = [[p[0] - 12, p[1] - 10, p[2] + 2], [p[0], p[1], p[2]]]; }
        else { bayu.root.visible = true; bayu.root.position.set(-6 + tt * 2, 36 - tt * 4, lerp(22, 4, tt * tt)); bayu.root.rotation.set(tt * 6, tt * 3, R(160)); lengan(bayu, 0, -150, 30, -10); lengan(bayu, 1, -140, -30, -10); }
        break; }
      case 's25': case 's26': case 's27': case 's31': {
        berdiri(raka, [14.4, -4.2, 15.4], 180); tempat(ABU, [12.6, -6.2, 15.4], 160, { toleh: k === 's26' ? 40 : 0, buka: k === 's26' ? (Math.sin(det * 9) > 0 ? 0.5 : 0.1) : undefined, angguk: -6 }, fr);
        if (k === 's25' || k === 's27') { tempat(MURKA, [10, 74, 34], 20, { terbang: 1, kepak: 0.8, lipat: 0, buka: 0.85 }, fr); naik(ratu, MURKA); apiMurka.atur(fr, 0.8); }
        if (k === 's25') { lengan(raka, 0, -30, 0, -60); lengan(raka, 1, -30, 0, -60); }
        if (k === 's31') { const tt = th; ABU.g.rotation.z = R(180); ABU.atur(fr, { lipat: 0.4, angguk: -10 }); if (tt > 0.45) naik(raka, ABU); else { raka.root.position.set(lerp(14.4, 12.6, tt / 0.45), lerp(-4.2, -6.0, tt / 0.45), 15.4 + Math.sin(tt / 0.45 * Math.PI) * 1.0); raka.root.rotation.z = R(180); } }
        break; }
      case 's28': case 's29': case 's30': {
        tempat(MURKA, [0, 80, 36], 0, { terbang: 1, kepak: 0.7, lipat: 0, laju: 1.0, buka: 0.2, toleh: k === 's30' ? 20 : 0 }, fr); naik(ratu, MURKA); lengan(ratu, 1, -95, 0, -15);
        const pb = posisiDunia(batu), ph = posisiDunia(MURKA.kepala);
        if (k === 's28') ikut[k] = [[pb[0] + 8, pb[1] - 60, pb[2] + 2], pb];
        if (k === 's29') { const pr = posisiDunia(tRatu); ikut[k] = [[pb[0] + 22, pb[1] - 12, pb[2] + 4], [pb[0], pb[1] - 4, (pb[2] + pr[2]) / 2]]; }
        if (k === 's30') ikut[k] = [[ph[0] + 9, ph[1] - 7, ph[2] + 1], [ph[0] + 1.5, ph[1] - 1, ph[2] + 0.5]];
        break; }
      case 's32': case 's33': case 's34': case 's35': case 's36': case 's37': case 's38': case 's39': case 's40': case 's41': {
        const lepas = i >= 38;
        tempat(MURKA, [0, 78, 36], 0, { terbang: 1, kepak: i >= 39 ? 1 : 0.7, lipat: 0, laju: 1.0, buka: i === 39 ? 1 : 0.3, angguk: i === 39 ? -25 : 0, toleh: i === 39 ? Math.sin(det * 3) * 12 : 0 }, fr);
        if (i === 40) { const m = MATA_MERAH.clone().lerp(MATA_EMAS, th); MURKA.mataM.color = m; MURKA.mataM.emissive = m; }
        if (i === 39) guncang = 0.12;
        const pb = posisiDunia(batu), ph = posisiDunia(MURKA.kepala);
        if (i <= 40) { naik(ratu, MURKA); lengan(ratu, 1, -95, 0, -15); }
        if (i === 41) { const tt = th; ratu.root.visible = true; const p0 = posisiDunia(MURKA.pelana); ratu.root.position.set(p0[0] + 4 + tt * 16, p0[1] - tt * 4, p0[2] + 2 + Math.sin(tt * 3) * 3 - tt * tt * 26); ratu.root.rotation.set(tt * 5, tt * 2, R(180)); lengan(ratu, 0, -160, 30, 0); lengan(ratu, 1, -150, -30, 0); }
        // Abu dan Raka
        if (i === 32) { const tt = th; tempat(ABU, [lerp(14, 6, tt), lerp(-6, 30, tt), lerp(16, 24, tt)], 190, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr, [-10, 0]); naik(raka, ABU, -15); }
        if (i === 33) { tempat(ABU, [lerp(4, 0, th), lerp(34, 50, th), lerp(24, 22, th)], 180, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr, [-6, -10]); naik(raka, ABU, -15); const p = posisiDunia(ABU.badan); ikut[k] = [[p[0] + 5.5, p[1] - 4.0, p[2] + 1.6], [p[0] + 0.2, p[1] + 0.8, p[2] + 0.6]]; }
        if (i === 34) { tempat(ABU, [Math.sin(det) * 1.5, lerp(50, 62, th), 12 + Math.sin(det * 2) * 0.6], 180, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr, [0, 12 * Math.sin(det)]); naik(raka, ABU, -20); const p = posisiDunia(ABU.badan); ikut[k] = [[p[0] - 1.2, p[1] - 6, p[2] + 1.6], [p[0], p[1] + 2, p[2] + 0.4]]; asapAbu.atur(fr, 0); }
        if (i === 35) { tempat(ABU, [pb[0] + 6, pb[1] + 4 - th * 3, pb[2] - 9 + th * 2], 200, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr); naik(raka, ABU, -15); ikut[k] = [[pb[0] + 16, pb[1] - 6, pb[2] - 16], [pb[0] + 2, pb[1] + 6, pb[2] + 2]]; }
        if (i === 36) { tempat(ABU, [pb[0] + 3.5, pb[1] - 2, pb[2] - 2], 210, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr); const tt = th; raka.root.visible = true; raka.root.position.set(lerp(pb[0] + 3.4, pb[0] - 0.2, tt), lerp(pb[1] - 2, pb[1] - 1.7, tt), lerp(pb[2] - 1.6, pb[2] - 2.0, tt) + Math.sin(tt * Math.PI) * 1.6); raka.root.rotation.set(0, 0, R(lerp(-90, 180, tt))); lengan(raka, 0, -120, 0, -20); lengan(raka, 1, -120, 0, -20); ikut[k] = [[pb[0] + 9, pb[1] - 9, pb[2] - 1], [pb[0] + 2, pb[1] - 1.5, pb[2] - 0.5]]; }
        if (i === 37 || i === 38) {
          tempat(ABU, [pb[0] + 7, pb[1] - 5, pb[2] - 5], 210, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr);
          raka.root.visible = true; raka.root.position.set(pb[0] + 0.3, pb[1] - 1.8, pb[2] - 2.0); raka.root.rotation.set(0, 0, R(140)); pdg.visible = true;
          if (i === 37) { lengan(raka, 0, lerp(-10, -165, th), 0, -20); lengan(raka, 1, -90, 0, -40); ikut[k] = [[pb[0] + 4.2, pb[1] - 2.0, pb[2] + 0.5], [pb[0] + 0.3, pb[1] - 1.8, pb[2] + 0.1]]; }
          else { const tb = Math.min(1, t * 3); lengan(raka, 0, lerp(-165, -20, hl(tb)), lerp(0, 50, tb), -10); ikut[k] = [[pb[0] + 6.5, pb[1] - 3.5, pb[2] + 0.8], [pb[0] + 0.2, pb[1] - 0.9, pb[2] - 0.8]]; if (t > 0.3) batu.visible = false; }
        }
        if (i === 39) { tempat(ABU, [pb[0] + 10, pb[1] - 6, pb[2] - 8 - th * 3], 210, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr); naik(raka, ABU, -10); ikut[k] = [[ph[0] - 22, ph[1] - 30, ph[2] - 12], [ph[0], ph[1] - 4, ph[2] - 2]]; }
        if (i === 40) ikut[k] = [[ph[0] + 9, ph[1] - 6.5, ph[2] + 1.5], [ph[0] + 1.2, ph[1] - 0.6, ph[2] + 0.4]];
        if (i === 41) { const p = posisiDunia(ratu.kepala); ikut[k] = [[p[0] + 7, p[1] - 9, p[2] - 7], [p[0], p[1], p[2]]]; }
        if (i === 32) ikut[k] = null;
        if (i === 34 || i === 33) {}
        if (lepas) batu.visible = false;
        // rantai: dari batu ke tangan Ratu (utuh) atau berhamburan (putus)
        const pr = posisiDunia(tRatu);
        if (!lepas || (i === 38 && t < 0.3)) RANTAI.forEach((L, n) => { const u = n / (RANTAI.length - 1), cm = [pb[0] - 5, pb[1] - 5, (pb[2] + pr[2]) / 2 + 1], p = [0, 1, 2].map(j => (1 - u) * (1 - u) * pb[j] + 2 * (1 - u) * u * cm[j] + u * u * pr[j]); L.o.visible = true; L.o.position.set(...p); L.o.rotation.set(n % 2 ? R(90) : 0, 0, Math.atan2(pr[0] - pb[0], pr[1] - pb[1])); });
        else if (i <= 39) { const tt = i === 38 ? (t - 0.3) / 0.7 : 1 + t; RANTAI.forEach((L, n) => { const u = n / (RANTAI.length - 1), p = L3(pb, pr, u); L.o.visible = true; L.o.position.set(p[0] + L.jatuh[0] * tt * 3, p[1] + L.jatuh[1] * tt * 3, p[2] - Math.sin(u * Math.PI) * 2.5 + L.jatuh[2] * tt * 2 - tt * tt * 12); L.o.rotation.set(tt * 6 + n, tt * 4, n); }); }
        if (i === 32 || i === 33 || i === 34) { for (const N of [SANG]) { } }
        delete ikut.s32;
        break; }
      case 's42': { const tt = th; tempat(MURKA, [lerp(0, -30, tt), lerp(90, 230, tt), lerp(40, 90, tt)], 180, { terbang: 1, kepak: 1, lipat: 0, laju: 1.2 }, fr, [-15, 0]); MURKA.mataM.color = MATA_EMAS; MURKA.mataM.emissive = MATA_EMAS; batu.visible = false;
        tempat(ABU, [6, 30, lerp(20, 14, tt)], 160, { terbang: 1, kepak: 1, lipat: 0, laju: 7 }, fr); naik(raka, ABU); break; }
      case 's43': { break; }
      case 's44': { [[SANG, -6, 44, 30], [BIRU, 8, 46, -20], [HIJAU, -14, 52, 60]].forEach(([N, x, y, p], n) => { const tt = Math.min(1, Math.max(0, t * 1.6 - n * 0.2)); tempat(N, [x, y, 0], p, { angguk: lerp(40, 0, hl(tt)), toleh: lerp(-30, 0, tt) }, fr); });
        [[bayu, -3, 41, 30], [k1, 5, 42, -20], [k2, -10, 49, 60]].forEach(([r, x, y, p], n) => { const tt = Math.min(1, Math.max(0, t * 1.6 - n * 0.2)); berdiri(r, [x, y, 0], p); r.atas.rotation.x = R(lerp(60, 0, hl(tt))); r.root.position.z = lerp(-0.6, 0, hl(tt)); }); break; }
      case 's45': { berdiri(raka, [1.3, -14.6, 0], -90); tempat(ABU, [2.8, -13.6, 0], -60, { angguk: -10, toleh: -20 }, fr); berdiri(bayu, [-1.4, -14.6, 0], 90);
        const tt = hl(Math.min(1, t * 2)); bayu.root.position.z = -0.42 * tt; bayu.kaki[0].rotation.x = R(-85 * tt); bayu.kaki[1].rotation.x = R(10 * tt); bayu.kepala.rotation.x = R(-18 * tt); bayu.atas.rotation.x = R(-6 * tt);
        tempat(SANG, [-7.5, -11, 0], -20, { angguk: 10 }, fr); KESATRIA.forEach((r, n) => berdiri(r, [-5 + n * 2.4, -10.5 - (n % 2) * 0.6, 0], 0)); break; }
      case 's46': { tempat(ABU, [0, -13.8, 0], 0, { angguk: -12 + Math.sin(det * 4) * 5, toleh: Math.sin(det * 2) * 25 }, fr); berdiri(raka, [1.4, -13.2, 0], 0);
        KESATRIA.forEach((r, n) => { const a = R(15 + n * 37); berdiri(r, [Math.cos(a) * 3.6, -13.8 + Math.sin(a) * 3.6, 0], (Math.atan2(-Math.cos(a), Math.sin(a)) * 180 / Math.PI)); lengan(r, n % 2, -160 + Math.sin(det * 8 + n) * 15, 0, -10); r.root.position.z = Math.abs(Math.sin(det * 6 + n)) * 0.25; }); berdiri(bayu, [-3.4, -12.6, 0], 120); lengan(bayu, 1, -150, 0, -10); break; }
      case 's47': { barisLapangan(0); ABU.g.position.set(1.2, -13.0, 0); KESATRIA.forEach((r, n) => berdiri(r, [LAP.naga[n + 1][1] + 2.4, -17.6, 0], 0)); berdiri(bayu, [-9, -18, 0], 0); berdiri(raka, [2.6, -13.8, 0], 0); for (const N of [SANG, BIRU, HIJAU, EMAS, UNGU]) N.atur(fr, { toleh: 30 }); break; }
      case 's48': { berdiri(raka, [14.4, -5.0, 15.4], 210); tempat(ABU, [13.2, -6.6, 15.4], 200, { toleh: 10 }, fr); break; }
    }
    // panji berkibar
    const angin = fs === 'malam' ? 1 : 0.5;
    for (const p of PANJI) { const pos = p.m.geometry.attributes.position, asal = p.m.userData.asal; for (let n = 0; n < pos.count; n++) { const x = asal[n * 3]; pos.setY(n, asal[n * 3 + 1] + Math.sin(x * 2.4 - det * 6 * angin + p.fase) * 0.12 * (x / 2.2)); } pos.needsUpdate = true; p.m.geometry.computeVertexNormals(); }
    for (const p of SIN.POHON3D) { p.daun.rotation.x = Math.sin(det * 1.2 + p.fase) * R(1.0) * angin; p.daun.rotation.y = Math.sin(det * 0.9 + p.fase * 2) * R(1.0) * angin; }
    for (const a3 of SIN.AWAN3D) a3.g.position.x += Math.sin(det * 0.05 + a3.fase) * 0.01;
    // bayangan mengikuti sasaran kamera
    const c = kameraDi(fr), sas = c.userData.sasaran;
    const arahCahaya = fs === 'siang' ? [-0.55, -0.5, 0.67] : fs === 'malam' ? [-0.2, 0.75, 0.62] : [0.85, 0.2, 0.45];
    const fokus = new THREE.Vector3().copy(c.position).lerp(sas, 0.5);
    kunci.position.set(fokus.x + arahCahaya[0] * 120, fokus.y + arahCahaya[1] * 120, fokus.z + arahCahaya[2] * 120); kunci.target.position.copy(fokus);
    const lb = Math.min(90, Math.max(24, fokusJarak * 1.2));
    Object.assign(kunci.shadow.camera, { left: -lb, right: lb, top: lb, bottom: -lb, near: 1, far: 320 }); kunci.shadow.camera.updateProjectionMatrix();
    lampuKam.position.copy(c.position).lerp(sas, 0.25); lampuKam.position.z += 1.5; lampuKam.position.copy(c.position); lampuKam.intensity = fs === 'malam' ? Math.min(20, 0.3 * Math.pow(fokusJarak, 1.3)) : 0; lampuKam.distance = fokusJarak * 3 + 8;
    isi.position.set(fokus.x - arahCahaya[0] * 50, fokus.y - arahCahaya[1] * 50, fokus.z + 30); isi.target = kunci.target;
  }

  // ---------------------------------------------------------------- sampul: Raka di atas Abu menghunus pedang di depan Murka yang raksasa
  const SAMPUL = kamera([0, 0, 0], [0, 0, 0], 26); SAMPUL.far = 900; SAMPUL.updateProjectionMatrix();
  return {
    render: { ao: true, pendar: 0.28, vignet: 0.38 },
    kamera: kameraDi, setiapFrame,
    sampul: () => ({
      frame: F.s35[0] + 30, kamera: SAMPUL,
      siapkan: () => {
        setiapFrame(F.s35[0] + 30);
        tempat(MURKA, [0, 78, 36], 0, { terbang: 1, kepak: 0.7, lipat: 0, buka: 0.9, angguk: -10 }, F.s35[0] + 30);
        const pb = posisiDunia(batu);
        tempat(ABU, [pb[0] + 3, pb[1] - 16, pb[2] - 7], -15, { terbang: 1, kepak: 1, lipat: 0, laju: 7, toleh: -15 }, F.s35[0] + 30, [-8, 10]); naik(raka, ABU, -5); pdg.visible = true; lengan(raka, 0, -165, 0, -10); raka.kepala.rotation.set(R(10), 0, R(-15));
        const pa = posisiDunia(ABU.badan); geserKamera(SAMPUL, [pa[0] + 1.3, pa[1] - 4.8, pa[2] - 0.1], [pa[0] - 0.3, pa[1] + 7, pa[2] + 4.2]); lampuKam.position.copy(SAMPUL.position); lampuKam.intensity = 6; lampuKam.distance = 18;
        SIN.aturBokeh(SAMPUL, 9, 0.0015);
      },
      judul: { baris1: 'KESATRIA NAGA', baris2: 'TERKECIL' },
    }),
  };
}
