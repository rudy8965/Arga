// Raja Kegelapan Akan Mematikan Matahari, bagian 1 (file baru 29 Des 2026).
// Dunia fantasi balok buatan sendiri: Kota Argatoon (alun-alun, menara kristal, menara lonceng, gerbang),
// kamar Arga dan bengkel besi Abah. Semua latar, aset, baju dan Raja Kegelapan dibuat baru di file ini.
// Tiap set ada di tempat terpisah (Kota di x=0, kamar x=60, bengkel x=120); setiapFrame() menyalakan set yang dipakai shot.
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';

const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/raja_kegelapan_1/shot.json')).json();   // [kode, awal, akhir, kalimat]
const F = Object.fromEntries(SHOT.map(([k, a, b]) => [k, [a, b]]));
const shotDi = f => (SHOT.find(([, a, b]) => f >= a && f <= b) || SHOT[SHOT.length - 1])[0];
const t01 = (f, a, b) => Math.min(1, Math.max(0, (f - a) / (b - a)));
const hl = t => t * t * (3 - 2 * t);

// ---------------------------------------------------------------- bahan dan tekstur baru
function teksTex(teks, latar, warna, w = 1024, h = 256, ukuran = 150, bingkai = null) {
  return kanvasTex(w, h, (g) => {
    g.fillStyle = latar; g.fillRect(0, 0, w, h);
    if (bingkai) { g.strokeStyle = bingkai; g.lineWidth = h * 0.07; g.strokeRect(h * 0.06, h * 0.06, w - h * 0.12, h - h * 0.12); }
    g.fillStyle = warna; let u = ukuran; do { g.font = `bold ${u}px Georgia, 'DejaVu Serif', serif`; u -= 4; } while (g.measureText(teks).width > w * 0.86 && u > 10); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 6; g.shadowOffsetY = 5;
    g.fillText(teks, w / 2, h / 2 + 6);
  }, [1, 1]);
}
const papan = (teks, latar, warna, uk, pos, induk, rot = [0, 0, 0], ukuran = 150, bingkai = '#e8c060') => {
  const t = teksTex(teks, latar, warna, 1024, Math.round(1024 * uk[2] / uk[0]), ukuran, bingkai);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const g = new THREE.PlaneGeometry(uk[0], uk[2]); g.rotateX(Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, side: THREE.DoubleSide });
  return pasang(new THREE.Mesh(g, m), pos, induk, rot);
};
function batuTex(dasar = [120, 112, 104], rep = [10, 10], seed = 3) {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#3a342f'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) {
      const k = r(-22, 22), off = y % 2 ? 32 : 0;
      g.fillStyle = `rgb(${dasar[0] + k},${dasar[1] + k},${dasar[2] + k})`;
      g.beginPath(); g.roundRect(x * 64 + off + 3, y * 64 + 3, 58, 58, 12); g.fill();
    }
  }, rep);
}
function papanKayuTex(dasar = [120, 78, 48], rep = [1, 1], seed = 5) {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    for (let x = 0; x < 8; x++) {
      const k = r(-18, 18); g.fillStyle = `rgb(${dasar[0] + k},${dasar[1] + k * 0.7},${dasar[2] + k * 0.5})`; g.fillRect(x * 64, 0, 62, h);
      g.strokeStyle = 'rgba(40,20,10,0.25)'; g.lineWidth = 2;
      for (let s = 0; s < 4; s++) { g.beginPath(); const xx = x * 64 + r(8, 56); g.moveTo(xx, 0); g.bezierCurveTo(xx + r(-8, 8), h / 3, xx + r(-8, 8), h * 2 / 3, xx, h); g.stroke(); }
      g.fillStyle = '#2a1a10'; g.fillRect(x * 64 + 62, 0, 2, h);
    }
  }, rep);
}
const bahanTex = (tex, rough = 0.85) => new THREE.MeshStandardMaterial({ map: tex, roughness: rough });

// api yang berkedip: beberapa helai menyala oranye-kuning (bukan lingkaran putih)
const API = [];
function api(induk, pos, besar = 1) {
  const g = grup(pos, induk), lapis = [];
  const warna = [[1, 0.35, 0.05], [1, 0.6, 0.12], [1, 0.85, 0.4]];
  warna.forEach((c, i) => {
    const m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 3 - i * 0.6, transparent: true, opacity: 0.92 - i * 0.1, depthWrite: false });
    const o = helai(g, [0, 0, 0], [0, 0, 1], (0.32 - i * 0.08) * besar, (0.12 - i * 0.03) * besar, m, 1, 0.9); o.castShadow = false;
    lapis.push(o);
  });
  API.push({ g, lapis, fase: Math.random() * 10 });
  return g;
}
function lampu(induk, pos, warna = [1, 0.7, 0.38], kuat = 8, jarak = 9) {
  const l = new THREE.PointLight(lin(...warna), kuat, jarak, 1.6); l.position.set(...pos); induk.add(l); return l;
}
// lentera tiang jalan: tiang, rumah kaca menyala, api di dalam, lampu titik
function lentera(induk, x, y, tinggi = 3.2) {
  const BESI = polos([0.08, 0.07, 0.07], 0.4, 0.7);
  silinder([0.12, 0.12, tinggi], [x, y, tinggi / 2], BESI, induk, 0.01);
  kotak([0.5, 0.5, 0.08], [x, y, tinggi + 0.04], BESI, 0.02, induk);
  kotak([0.42, 0.42, 0.55], [x, y, tinggi + 0.36], new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.5), emissive: lin(1, 0.62, 0.3), emissiveIntensity: 0.9, transparent: true, opacity: 0.55 }), 0.02, induk).castShadow = false;
  kerucut(0.36, 0.05, 0.3, [x, y, tinggi + 0.78], BESI, induk);
  api(induk, [x, y, tinggi + 0.14], 0.8);
  lampu(induk, [x, y, tinggi + 0.4], [1, 0.66, 0.34], 7, 9);
}
// rumah balok kota: dinding, rangka kayu, atap pelana, jendela menyala, pintu, papan/ spanduk opsional
function rumah(induk, x, y, w, d, h, warna, atap, rot = 0, spanduk = null, seed = 1) {
  const r = acak(seed), g = grup([x, y, 0], induk, [0, 0, R(rot)]);
  kotak([w, d, h], [0, 0, h / 2], polos(warna, 0.92), 0.05, g);
  const KAYU = polos([0.28, 0.16, 0.09], 0.7);
  for (const sx of [-1, 1]) kotak([0.22, 0.12, h], [sx * (w / 2 - 0.11), -d / 2 - 0.03, h / 2], KAYU, 0.02, g);
  kotak([w, 0.12, 0.2], [0, -d / 2 - 0.03, h * 0.5], KAYU, 0.02, g);
  kotak([w + 0.1, 0.14, 0.25], [0, -d / 2 - 0.03, h - 0.12], KAYU, 0.02, g);
  const ATAP = polos(atap, 0.75), ta = w * 0.38;
  for (const sx of [-1, 1]) kotak([w * 0.62, d + 0.6, 0.22], [sx * w * 0.23, 0, h + ta / 2], ATAP, 0.04, g, [0, sx * R(40), 0]);
  const tutup = new THREE.Shape(); tutup.moveTo(-w / 2, 0); tutup.lineTo(w / 2, 0); tutup.lineTo(0, ta * 1.05); tutup.lineTo(-w / 2, 0);
  for (const sy of [-1, 1]) { const o = pasang(new THREE.Mesh(new THREE.ExtrudeGeometry(tutup, { depth: 0.1, bevelEnabled: false }), polos(warna, 0.92)), [0, sy * (d / 2 - 0.05) - (sy > 0 ? 0.1 : 0), h], g, [R(90), 0, 0]); }
  kotak([1.0, 0.12, 1.9], [w * 0.22, -d / 2 - 0.02, 0.95], polos([0.35, 0.2, 0.11], 0.6), 0.03, g);
  const nj = Math.max(1, Math.floor(w / 2.2));
  for (let i = 0; i < nj; i++) {
    const jx = -w / 2 + (i + 0.5) * w / nj - (i === nj - 1 && nj > 1 ? 0.3 : 0);
    if (Math.abs(jx - w * 0.22) < 0.8) continue;
    const nyala = r() < 0.8;
    kotak([0.8, 0.1, 0.9], [jx, -d / 2 - 0.02, h * 0.72], nyala ? menyala([1, 0.72, 0.38], 1.4) : polos([0.1, 0.12, 0.18], 0.3), 0.01, g);
    kotak([0.95, 0.14, 0.1], [jx, -d / 2 - 0.04, h * 0.72 - 0.5], KAYU, 0.01, g);
    kotak([0.06, 0.12, 0.9], [jx, -d / 2 - 0.03, h * 0.72], KAYU, 0.005, g);
  }
  if (spanduk) {
    const s = grup([-w * 0.18, -d / 2 - 0.12, h * 0.42], g);
    papan(spanduk, '#7a1a1a', '#f3d27a', [1.6, 0.05, 0.6], [0, 0, 0], s, [0, 0, 0], 120);
    SPANDUK.push({ g: s, fase: r(0, 6) });
  }
  return g;
}
const SPANDUK = [], BENDERA = [], ASAP = [], PETIR = [];
// bendera di tiang: kain bertulisan, ikut angin
function bendera(induk, pos, teks, tinggiTiang = 3) {
  silinder([0.08, 0.08, tinggiTiang], [pos[0], pos[1], pos[2] + tinggiTiang / 2], polos([0.6, 0.5, 0.25], 0.3, 0.8), induk, 0.01);
  const g = grup([pos[0] + 0.05, pos[1], pos[2] + tinggiTiang - 0.5], induk);
  const t = teksTex(teks, '#8c1d1d', '#f5d580', 1024, 512, 170, '#e3b84a');
  const geo = new THREE.PlaneGeometry(1.8, 0.9, 16, 4); geo.rotateX(Math.PI / 2); geo.translate(0.9, 0, 0);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, roughness: 0.8, side: THREE.DoubleSide }));
  m.userData.asal = geo.attributes.position.array.slice(); m.castShadow = true; g.add(m);
  BENDERA.push({ m, fase: Math.random() * 6 });
}
function pohon(induk, x, y, sk = 1, seed = 2) {
  const r = acak(seed), g = grup([x, y, 0], induk);
  silinder([0.35 * sk, 0.35 * sk, 2.2 * sk], [0, 0, 1.1 * sk], polos([0.3, 0.18, 0.1], 0.8), g, 0.03);
  const DAUN = [polos([0.08, 0.22, 0.12], 0.8), polos([0.1, 0.28, 0.14], 0.8)];
  const daun = grup([0, 0, 2.2 * sk], g);
  for (let i = 0; i < 6; i++) kotak([r(1.1, 1.7) * sk, r(1.1, 1.7) * sk, r(0.9, 1.3) * sk], [r(-0.6, 0.6) * sk, r(-0.6, 0.6) * sk, r(0.2, 1.6) * sk], DAUN[i % 2], 0.25 * sk, daun, [0, 0, r(0, 1)]);
  POHON.push({ daun, fase: r(0, 6) });
}
const POHON = [];

// ---------------------------------------------------------------- baju baru keluarga (petualang)
function lambangArgatoon(at, zb, belakang = false) {
  const y = belakang ? D / 2 + 0.012 : -D / 2 - 0.012;
  papan('ARGATOON', '#1c2a55', '#ffd45a', [0.52, 0.01, 0.13], [0, y, zb + 0.14], at, [0, 0, belakang ? Math.PI : 0], 170, '#ffd45a');
}
const BAJU = {
  arga: () => {
    const tunik = kain([0.07, 0.14, 0.38]), kulit = polos([0.35, 0.2, 0.1], 0.6), emas = polos([0.95, 0.75, 0.3], 0.3, 0.8);
    return { baju: tunik, manset: kulit, celana: kain([0.22, 0.14, 0.08]), sepatu: polos([0.25, 0.14, 0.07], 0.5), sol: polos([0.12, 0.08, 0.05], 0.7),
      detail(at, zb) {
        for (const sx of [-1, 1]) kotak([0.17, D + 0.03, H * 0.72], [sx * (W / 2 - 0.08), 0, zb - 0.02], kulit, 0.02, at);
        kotak([W + 0.02, D + 0.03, 0.1], [0, 0, zb - H / 2 + 0.12], kulit, 0.015, at);
        kotak([0.12, 0.03, 0.1], [0, -D / 2 - 0.02, zb - H / 2 + 0.12], emas, 0.01, at);
        kotak([0.44, D + 0.06, 0.08], [0, 0, zb + H / 2 - 0.02], kain([0.5, 0.1, 0.08]), 0.03, at);
        lambangArgatoon(at, zb);
      } };
  },
  argaKamar: () => ({ baju: kain([0.55, 0.6, 0.66]), manset: kain([0.45, 0.5, 0.58]), celana: kain([0.2, 0.25, 0.38]), sepatu: kain([0.55, 0.6, 0.66]), sol: null,
    detail(at, zb) { kotak([0.3, 0.03, 0.05], [0, -D / 2 - 0.01, zb + H / 2 - 0.03], kain([0.4, 0.45, 0.55]), 0.01, at); papan('ARGATOON', '#6d7684', '#eef2f8', [0.42, 0.01, 0.1], [0, -D / 2 - 0.012, zb + 0.1], at, [0, 0, 0], 170, null); } }),
  abah: () => {
    const kem = kain([0.62, 0.58, 0.5]), cel = kain([0.3, 0.17, 0.09], 0.7, 0.4);
    return { baju: kem, lengan: kem, manset: kain([0.5, 0.46, 0.4]), kulit_lengan: 0.3, celana: kain([0.22, 0.2, 0.18]), sepatu: polos([0.15, 0.09, 0.05], 0.4),
      detail(at, zb) {
        kotak([W * 0.82, 0.04, H * 1.05], [0, -D / 2 - 0.02, zb - 0.12], cel, 0.02, at);
        kotak([0.24, 0.035, 0.14], [0.14, -D / 2 - 0.045, zb - 0.1], polos([0.22, 0.12, 0.06], 0.6), 0.01, at);
        for (const sx of [-1, 1]) kotak([0.05, D + 0.06, 0.05], [sx * 0.24, 0, zb + H / 2 - 0.04], cel, 0.01, at);
        kotak([W + 0.02, D + 0.02, 0.06], [0, 0, zb - H / 2 + 0.25], cel, 0.01, at);
        lambangArgatoon(at, zb, true);
      } };
  },
  bunda: () => {
    const jubah = kain([0.24, 0.4, 0.3]), ker = kain([0.86, 0.79, 0.62], 0.9), sab = polos([0.42, 0.25, 0.12], 0.6);
    return { baju: jubah, rok: kain([0.18, 0.3, 0.22]), motif_rok: polos([0.75, 0.6, 0.3], 0.4, 0.5), sepatu: polos([0.32, 0.2, 0.12], 0.5), kerudung: ker,
      detail(at, zb, c) {
        kotak([W + 0.03, D + 0.03, 0.34], [0, 0, zb - H / 2 - 0.15], c.baju, 0.03, at);
        kotak([W * 0.8, D + 0.08, 0.4], [0, 0, zb + H / 2 - 0.14], c.kerudung, 0.16, at);
        kotak([W + 0.03, D + 0.04, 0.08], [0, 0, zb - 0.12], sab, 0.015, at);
        kotak([0.18, 0.08, 0.16], [0.3, -D / 2 - 0.03, zb - 0.22], polos([0.5, 0.32, 0.16], 0.6), 0.03, at);
        kotak([0.07, 0.025, 0.07], [-0.16, -D / 2 - 0.04, zb + H / 2 - 0.14], polos([0.4, 0.85, 0.55], 0.2, 0.3), 0.01, at);
      } };
  },
  nayla: () => {
    const tun = kain([0.14, 0.32, 0.17]), kul = polos([0.33, 0.19, 0.09], 0.6);
    return { baju: tun, manset: kul, celana: kain([0.25, 0.17, 0.1]), lipatan: kul, sepatu: polos([0.28, 0.16, 0.08], 0.5), sol: polos([0.15, 0.1, 0.06], 0.7),
      detail(at, zb) {
        kotak([0.12, D + 0.04, H * 1.15], [0, 0, zb], kul, 0.02, at, [0, R(38), 0]);
        kotak([W + 0.02, D + 0.03, 0.08], [0, 0, zb - H / 2 + 0.1], kul, 0.015, at);
        silinder([0.2, 0.2, 0.75], [0.12, D / 2 + 0.1, zb + 0.18], polos([0.38, 0.22, 0.1], 0.6), at, 0.03, [0, R(-20), 0]);
        const BULU = polos([0.85, 0.25, 0.2], 0.8);
        for (let i = 0; i < 5; i++) { const ox = 0.05 + i * 0.03; helai(at, [ox + 0.08 + i * 0.012, D / 2 + 0.1 + (i % 2) * 0.04, zb + 0.55], [-0.35, 0, 1], 0.2, 0.05, BULU, 0.3, 0.6); }
        kotak([W * 0.95, 0.06, 0.12], [0, -D / 2 + 0.02, zb + H / 2 - 0.01], kain([0.1, 0.24, 0.12]), 0.04, at);
      } };
  },
  prajurit: () => {
    const zirah = polos([0.55, 0.57, 0.62], 0.35, 0.75), tab = kain([0.55, 0.08, 0.08]);
    return { baju: zirah, manset: zirah, celana: kain([0.25, 0.08, 0.08]), sepatu: polos([0.2, 0.2, 0.22], 0.35, 0.7),
      detail(at, zb) {
        kotak([W * 0.6, 0.035, H * 1.1], [0, -D / 2 - 0.015, zb - 0.12], tab, 0.02, at);
        papan('ARGATOON', '#8c1414', '#ffd45a', [0.46, 0.01, 0.11], [0, -D / 2 - 0.036, zb + 0.15], at, [0, 0, 0], 160, null);
        for (const sx of [-1, 1]) kotak([0.3, D + 0.1, 0.16], [sx * 0.42, 0, zb + H / 2 - 0.02], zirah, 0.05, at);
        kotak([W + 0.02, D + 0.03, 0.08], [0, 0, zb - H / 2 + 0.12], polos([0.25, 0.14, 0.07], 0.6), 0.015, at);
      },
      wajah: (kp, zk) => kotak([0.24, 0.035, 0.06], [0, -0.26 - 0.018, zk - 0.09], polos([0.03, 0.025, 0.02], 0.5), 0.025, kp),
      rambut(kp, zk) {
        const z = polos([0.6, 0.62, 0.67], 0.3, 0.8);
        silinder([0.66, 0.62, 0.32], [0, 0.0, zk + 0.27], z, kp, 0.12);
        kotak([0.7, 0.66, 0.06], [0, 0, zk + 0.13], z, 0.02, kp);
        kotak([0.05, 0.5, 0.18], [0, 0.04, zk + 0.48], polos([0.75, 0.1, 0.1], 0.7), 0.02, kp);
      } };
  },
};
const WARGA = {
  w_busri: { baju: kain([0.45, 0.3, 0.2]), rok: kain([0.3, 0.2, 0.15]), detail: (at, zb) => kotak([W * 0.7, 0.03, H * 0.7], [0, -D / 2 - 0.012, zb - 0.1], kain([0.85, 0.8, 0.7]), 0.02, at) },
  w_buwati: { baju: kain([0.55, 0.2, 0.3]), rok: kain([0.25, 0.12, 0.18]), kerudung: kain([0.7, 0.6, 0.4]),
    detail: (at, zb, c) => kotak([W * 0.8, D + 0.08, 0.36], [0, 0, zb + H / 2 - 0.12], c.kerudung, 0.15, at) },
  w_lala: { baju: kain([0.75, 0.55, 0.2]), rok: kain([0.6, 0.4, 0.15]), detail: null },
  w_nenek: { baju: kain([0.4, 0.35, 0.5]), rok: kain([0.25, 0.22, 0.3]), detail: (at, zb) => kotak([0.22, D + 0.05, H + 0.06], [-0.26, 0, zb + 0.02], kain([0.6, 0.55, 0.3]), 0.05, at, [0, R(14), 0]) },
  w_dodi: { baju: kain([0.3, 0.45, 0.6]), celana: kain([0.3, 0.22, 0.12]), detail: null },
};

// ---------------------------------------------------------------- dunia
export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.2;
  const hemi = new THREE.HemisphereLight(lin(0.6, 0.65, 0.9), lin(0.2, 0.15, 0.12), 0.5); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.85, 0.65), 2); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 4; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.02;
  M.kunci = kunci;

  // langit: kubah gradasi (cerah, gelap, asap ungu) + matahari
  const langitTex = (atas, tengah, bawah) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, atas); gr.addColorStop(0.45, tengah); gr.addColorStop(0.55, bawah); gr.addColorStop(1, bawah); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { cerah: langitTex('#3d78c7', '#f5b26b', '#f3c48a'), gelap: langitTex('#05060f', '#16183a', '#1c1b33'), asap: langitTex('#0b0612', '#2a1038', '#2b1830'), malam: langitTex('#070914', '#141a33', '#1a1f38') };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.cerah, side: THREE.BackSide, fog: false, depthWrite: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(180, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; kubah.renderOrder = -1; M.latarG.add(kubah);
  // bintang kecil di langit gelap
  const bintang = grup([0, 0, 0]); const rb = acak(77);
  const BM = new THREE.MeshBasicMaterial({ color: lin(0.9, 0.9, 1) });
  for (let i = 0; i < 160; i++) { const a = rb(0, 6.28), e = rb(0.25, 1.2), rr = 170; const o = new THREE.Mesh(new THREE.SphereGeometry(rb(0.15, 0.35), 6, 4), BM); o.position.set(Math.cos(a) * Math.cos(e) * rr, Math.sin(a) * Math.cos(e) * rr, Math.sin(e) * rr); bintang.add(o); }
  const MATAHARI = new THREE.MeshBasicMaterial({ color: lin(1, 0.85, 0.5) });
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(6, 32, 16), MATAHARI); matahari.position.set(-14, 90, 30); M.latarG.add(matahari);

  // ============ KOTA ARGATOON (x = 0)
  const kota = grup([0, 0, 0]);
  const batu = bahanTex(batuTex([118, 108, 98], [16, 16]), 0.9);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(90, 90, 0.1), batu), [0, 0, -0.05], kota);
  // menara kristal di ujung alun-alun
  const BATU_M = bahanTex(batuTex([150, 140, 125], [2, 6], 9), 0.85), BATU_G = bahanTex(batuTex([95, 88, 80], [3, 1], 4), 0.9);
  kotak([3.4, 3.4, 9.6], [0, 13, 4.8], BATU_M, 0.06, kota);
  kotak([4.4, 4.4, 0.5], [0, 13, 9.85], BATU_G, 0.05, kota);
  for (const [dx, dy] of [[-1.9, -1.9], [1.9, -1.9], [-1.9, 1.9], [1.9, 1.9]]) kotak([0.5, 0.5, 0.8], [dx, 13 + dy, 10.5], BATU_G, 0.04, kota);
  kotak([1.6, 1.0, 0.7], [0, 13, 10.45], polos([0.25, 0.2, 0.18], 0.6), 0.05, kota);
  kotak([1.0, 0.1, 1.4], [0, 11.27, 1.4], polos([0.3, 0.18, 0.1], 0.6), 0.03, kota);
  papan('MENARA KRISTAL', '#2a2240', '#ffd45a', [2.4, 0.05, 0.5], [0, 11.25, 3.4], kota, [0, 0, 0], 110);
  const KRISTAL = [];
  [-0.5, 0, 0.5].forEach((dx, i) => {
    const m = new THREE.MeshStandardMaterial({ color: lin(1, 0.45, 0.1), emissive: lin(1, 0.4, 0.05), emissiveIntensity: 3, roughness: 0.2, transparent: true, opacity: 0.95 });
    const o = new THREE.Mesh(new THREE.OctahedronGeometry(0.32, 0), m); o.scale.set(0.8, 0.8, 1.6); o.position.set(dx, 13, 11.25 + (i === 1 ? 0.15 : 0)); kota.add(o);
    const l = lampu(kota, [dx, 12.4, 11.3], [1, 0.5, 0.15], 6, 10);
    KRISTAL.push({ o, m, l });
  });
  // menara lonceng
  kotak([3, 3, 10], [-9, 9, 5], BATU_M, 0.06, kota);
  for (const [dx, dy] of [[-1.3, -1.3], [1.3, -1.3], [-1.3, 1.3], [1.3, 1.3]]) kotak([0.4, 0.4, 2.6], [-9 + dx, 9 + dy, 11.3], BATU_G, 0.03, kota);
  kotak([3.4, 3.4, 0.4], [-9, 9, 12.7], BATU_G, 0.04, kota);
  kerucut(2.4, 0.05, 2.6, [-9, 9, 14.2], polos([0.45, 0.12, 0.1], 0.7), kota);
  const lonceng = grup([-9, 9, 12.3], kota);
  const lg = new THREE.LatheGeometry([[0, -1.3], [0.75, -1.3], [0.68, -1.1], [0.55, -0.6], [0.45, -0.15], [0.2, 0], [0, 0]].map(([x, y]) => new THREE.Vector2(x, y)), 32); lg.rotateX(Math.PI / 2);
  pasang(new THREE.Mesh(lg, polos([0.85, 0.62, 0.22], 0.25, 0.85)), [0, 0, 0], lonceng);
  kotak([0.25, 0.25, 0.5], [0, 0, 0.2], polos([0.3, 0.2, 0.1], 0.6), 0.03, lonceng);
  bola([0.22, 0.22, 0.22], [0, 0, -1.25], polos([0.3, 0.22, 0.12], 0.4, 0.8), lonceng);
  kotak([3.0, 0.3, 0.3], [-9, 9, 12.55], polos([0.3, 0.18, 0.1], 0.6), 0.03, kota);
  lampu(kota, [-9, 8.0, 12.2], [1, 0.72, 0.4], 9, 5);
  api(kota, [-8.0, 7.8, 10.75], 0.7); api(kota, [-10.0, 7.8, 10.75], 0.7);
  for (const dx of [-1, 1]) kotak([0.25, 0.25, 0.08], [-9 + dx, 7.8, 10.67], polos([0.1, 0.08, 0.07], 0.4, 0.7), 0.02, kota);
  lampu(kota, [-9, 7.2, 11.2], [1, 0.7, 0.4], 5, 7);
  api(kota, [-9, 7.45, 10.7], 0.9); kotak([0.3, 0.3, 0.1], [-9, 7.45, 10.62], polos([0.1, 0.08, 0.07], 0.4, 0.7), 0.02, kota);
  bendera(kota, [-9, 9, 15.4], 'ARGATOON', 2.6);
  // rumah-rumah mengelilingi alun-alun
  const ATAP = [[0.55, 0.16, 0.12], [0.2, 0.3, 0.5], [0.3, 0.42, 0.2], [0.6, 0.35, 0.12]];
  const DIND = [[0.9, 0.82, 0.66], [0.85, 0.75, 0.6], [0.8, 0.7, 0.58], [0.92, 0.86, 0.75]];
  let sd = 1;
  for (const [x, y, w, h, rot, sp] of [
    [-8, -2, 4.5, 5.2, 90, 'ARGATOON'], [-8, -8, 4, 4.6, 90, null], [-8.5, 3.5, 4, 6, 90, null], [-8, -14, 4.5, 5, 90, 'PASAR ARGATOON'],
    [8, -2, 4.5, 5.6, -90, null], [8, -8, 4.2, 4.8, -90, 'ARGATOON'], [8.5, 3.5, 4.2, 5.4, -90, null], [8, -14, 4.5, 5, -90, null],
    [-5, 17, 5, 6, 0, null], [5.5, 17, 5, 5.5, 0, 'ARGATOON'], [-13, 14, 5, 6.5, 30, null], [13, 13, 5, 6, -30, null]]) {
    rumah(kota, x, y, w, 4, h, DIND[sd % 4], ATAP[sd % 4], rot, sp, sd); sd++;
  }
  // lentera jalan, pohon, untaian bendera kecil
  for (const [x, y] of [[-4.2, 4], [4.2, 4], [-4.2, -4], [4.2, -4], [-3.6, -11], [3.6, -11], [-3.8, 9.5], [3.8, 9.5]]) lentera(kota, x, y);
  pohon(kota, -5.5, 8.5, 1, 3); pohon(kota, 6, 8.2, 0.9, 4); pohon(kota, -5.2, -16.5, 0.9, 5); pohon(kota, 5.4, -16.8, 1, 6);
  const UNTAI = [polos([0.85, 0.15, 0.12], 0.8), polos([0.95, 0.75, 0.2], 0.8), polos([0.15, 0.3, 0.6], 0.8)];
  for (let i = 0; i < 14; i++) { const x = -6 + i * 12 / 13, z = 5.6 - Math.sin(i / 13 * Math.PI) * 0.8; kerucut(0.25, 0.0, 0.45, [x, 0, z - 0.2], UNTAI[i % 3], kota).rotation.x = Math.PI; }
  // sumur di tengah alun-alun
  silinder([2, 2, 0.9], [0, 2.5, 0.45], BATU_G, kota, 0.08); silinder([1.6, 1.6, 0.1], [0, 2.5, 0.88], polos([0.05, 0.08, 0.15], 0.1), kota, 0.01);
  // gerbang kota
  const gerbang = grup([0, -19, 0], kota);
  for (const sx of [-1, 1]) {
    kotak([3, 3, 8.5], [sx * 3.4, 0, 4.25], BATU_M, 0.06, gerbang);
    for (const dx of [-1.1, 0, 1.1]) kotak([0.6, 3.2, 0.7], [sx * 3.4 + dx, 0, 8.8], BATU_G, 0.04, gerbang);
    lampu(gerbang, [sx * 2.1, 1.4, 4.2], [1, 0.65, 0.32], 6, 7); api(gerbang, [sx * 2.1, 1.75, 3.6], 0.9);
    silinder([0.12, 0.12, 0.5], [sx * 2.1, 1.75, 3.35], polos([0.1, 0.08, 0.07], 0.4, 0.7), gerbang, 0.02);
    bendera(gerbang, [sx * 3.4, 0, 9.1], 'ARGATOON', 2.2);
  }
  kotak([4, 3, 1.4], [0, 0, 7.6], BATU_M, 0.05, gerbang);
  papan('ARGATOON', '#1c2a55', '#ffd45a', [3.4, 0.05, 0.9], [0, 1.55, 7.6], gerbang, [0, 0, Math.PI], 190);
  kotak([3.9, 0.3, 6.9], [0, -1.2, 3.45], polos([0.005, 0.005, 0.01], 0.95), 0.01, gerbang);   // gelap di balik gerbang
  const MATA_M = new THREE.MeshStandardMaterial({ color: lin(1, 0.05, 0.02), emissive: lin(1, 0.06, 0.02), emissiveIntensity: 0, roughness: 0.3 });
  const mataG = grup([0, -0.9, 2.7], gerbang);
  for (const sx of [-1, 1]) { const o = kotak([0.55, 0.05, 0.2], [sx * 0.5, 0, 0], MATA_M, 0.03, mataG, [0, sx * R(-14), 0]); o.castShadow = false; }
  const mataL = lampu(gerbang, [0, -0.3, 2.7], [1, 0.1, 0.05], 0, 4);
  // prajurit dan tombak
  // ============ RAJA KEGELAPAN di langit (asap hitam + kepala balok raksasa)
  const raja = grup([0, 46, 26], kota);
  const HITAM = polos([0.035, 0.025, 0.05], 0.5, 0.4), UNGU = polos([0.18, 0.06, 0.25], 0.5, 0.3), EMAS = polos([0.4, 0.28, 0.08], 0.3, 0.9);
  kotak([7, 6, 6.4], [0, 0, 0], HITAM, 0.5, raja);
  kotak([7.4, 6.2, 1.2], [0, 0, 2.4], UNGU, 0.3, raja);                           // dahi berpelindung
  for (const sx of [-1, 1]) {
    kotak([2.6, 0.8, 0.7], [sx * 1.6, -3.1, 1.0], UNGU, 0.15, raja, [0, sx * R(-20), 0]);   // alis tebal miring marah
    kotak([1.4, 0.6, 1.8], [sx * 2.6, -3.05, -1.4], UNGU, 0.2, raja);                   // tulang pipi
    const tanduk = kerucut(0.75, 0.05, 4.2, [sx * 3.6, 0, 3.8], HITAM, raja); tanduk.rotation.y = sx * R(-35);
  }
  const MATA_R = new THREE.MeshStandardMaterial({ color: lin(0.9, 0.02, 0.01), emissive: lin(1, 0.03, 0.01), emissiveIntensity: 2.5 });
  for (const sx of [-1, 1]) kotak([1.5, 0.3, 0.55], [sx * 1.55, -3.05, 0.25], MATA_R, 0.1, raja, [0, sx * R(-14), 0]).castShadow = false;
  const mulutG = grup([0, -3.05, -1.75], raja);
  const mulutR = kotak([2.6, 0.3, 0.5], [0, 0, 0], new THREE.MeshStandardMaterial({ color: lin(0.4, 0.02, 0.02), emissive: lin(0.6, 0.02, 0.01), emissiveIntensity: 1.2 }), 0.1, mulutG);
  for (let i = 0; i < 6; i++) kerucut(0.16, 0.0, 0.32, [-1.0 + i * 0.4, -0.05, 0.12], polos([0.85, 0.82, 0.75], 0.5), mulutG).rotation.x = Math.PI;
  for (let i = 0; i < 7; i++) kerucut(0.4, 0.02, 1.6 + (i === 3 ? 0.9 : 0), [-2.7 + i * 0.9, 0, 3.6], EMAS, raja);   // mahkota
  kotak([6.4, 5.6, 0.5], [0, 0, 3.1], EMAS, 0.1, raja);
  const ra = acak(31);
  const ASAP_M = [0, 1, 2].map(i => new THREE.MeshStandardMaterial({ color: lin(0.03 + i * 0.02, 0.02, 0.05 + i * 0.03), roughness: 1, transparent: true, opacity: 0.85 }));
  for (let i = 0; i < 70; i++) {
    const a = ra(0, 6.28), rr = ra(3.5, 10), o = bola([ra(1.2, 2.8), ra(1.2, 2.8), ra(1.0, 2.2)], [Math.cos(a) * rr, ra(-1, 4), Math.sin(a) * rr * 0.7 - 1], ASAP_M[i % 3], raja);
    o.castShadow = false; ASAP.push({ o, a, rr, z: o.position.z, fase: ra(0, 6), laju: ra(0.004, 0.012) });
  }
  const PETIR_M = new THREE.MeshBasicMaterial({ color: lin(0.75, 0.5, 1) });
  for (let i = 0; i < 4; i++) { const p = grup([ra(-12, 12), ra(-2, 2), ra(-6, 6)], raja); let z = 0, x = 0; for (let k = 0; k < 5; k++) { const nx = x + ra(-1, 1), nz = z - 1.3; const o = kotak([0.12, 0.12, 1.5], [(x + nx) / 2, 0, (z + nz) / 2], PETIR_M, 0, p, [0, Math.atan2(nx - x, -1.3), 0]); o.castShadow = false; x = nx; z = nz; } PETIR.push({ p, fase: i * 37 }); }
  const rajaL = lampu(raja, [0, -8, 0], [0.7, 0.2, 1], 0, 60);

  // ============ KAMAR ARGA (x = 60)
  const kamar = grup([60, 0, 0]);
  const KAYU_D = bahanTex(papanKayuTex([125, 82, 52], [3, 1]), 0.85);
  kotak([10, 10, 0.1], [0, 0, -0.05], bahanTex(papanKayuTex([105, 68, 42], [4, 4], 8), 0.6), 0.01, kamar);
  kotak([10, 0.2, 6], [0, 2.6, 3], KAYU_D, 0.02, kamar); kotak([0.2, 8, 6], [-3.6, -1, 3], KAYU_D, 0.02, kamar);
  // jendela gelap (langit pagi yang gelap) dengan kusen
  kotak([1.6, 0.08, 1.6], [-1.6, 2.48, 3.0], menyala([0.08, 0.1, 0.25], 0.6), 0.01, kamar);
  for (const dx of [-0.82, 0, 0.82]) kotak([0.1, 0.14, 1.75], [-1.6 + dx, 2.46, 3.0], polos([0.3, 0.18, 0.1], 0.6), 0.01, kamar);
  for (const dz of [-0.82, 0, 0.82]) kotak([1.75, 0.14, 0.1], [-1.6, 2.46, 3.0 + dz], polos([0.3, 0.18, 0.1], 0.6), 0.01, kamar);
  for (let i = 0; i < 6; i++) bola([0.03, 0.03, 0.03], [-1.6 + (i - 2.5) * 0.25, 2.43, 3.0 + Math.sin(i * 2.1) * 0.6], new THREE.MeshBasicMaterial({ color: lin(0.9, 0.9, 1) }), kamar).castShadow = false;
  const tirai = [];
  for (const sx of [-1, 1]) tirai.push(kotak([0.5, 0.08, 2.2], [-1.6 + sx * 1.05, 2.4, 2.9], kain([0.55, 0.2, 0.18]), 0.03, kamar));
  // kasur
  kotak([2.6, 1.7, 0.5], [0.6, 1.6, 0.25], polos([0.35, 0.2, 0.11], 0.7), 0.04, kamar);
  kotak([2.5, 1.6, 0.25], [0.6, 1.6, 0.62], kain([0.92, 0.9, 0.85]), 0.1, kamar);
  kotak([2.0, 1.4, 0.18], [0.85, 1.45, 0.8], kain([0.2, 0.32, 0.6]), 0.08, kamar);
  kotak([0.8, 0.5, 0.25], [-0.25, 2.1, 0.85], kain([0.95, 0.92, 0.85]), 0.1, kamar);
  kotak([2.7, 0.18, 1.4], [0.6, 2.5, 0.7], polos([0.35, 0.2, 0.11], 0.7), 0.04, kamar);
  // meja kecil, lampu minyak menyala (sumber cahaya yang terlihat)
  kotak([0.9, 0.8, 0.9], [2.5, -0.3, 0.45], polos([0.4, 0.24, 0.13], 0.7), 0.03, kamar);
  const LAMPU_KAMAR = [62.5, -0.3, 1.35];
  silinder([0.36, 0.36, 0.16], [2.5, -0.3, 0.98], polos([0.7, 0.5, 0.2], 0.3, 0.8), kamar, 0.03);
  silinder([0.3, 0.3, 0.45], [2.5, -0.3, 1.28], new THREE.MeshStandardMaterial({ color: lin(1, 0.85, 0.6), emissive: lin(1, 0.6, 0.3), emissiveIntensity: 0.6, transparent: true, opacity: 0.45, roughness: 0.1 }), kamar, 0.05).castShadow = false;
  api(kamar, [2.5, -0.3, 1.12], 0.55);
  lampu(kamar, [2.5, -0.3, 1.35], [1, 0.66, 0.34], 6, 9);
  // jam dinding menunjuk jam tujuh
  const jam = grup([1.9, 2.48, 3.6], kamar);
  silinder([0.75, 0.75, 0.08], [0, 0, 0], polos([0.4, 0.25, 0.12], 0.5), jam, 0.02, [R(90), 0, 0]);
  silinder([0.64, 0.64, 0.09], [0, -0.01, 0], polos([0.96, 0.93, 0.86], 0.6), jam, 0.01, [R(90), 0, 0]);
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; kotak([0.03, 0.02, i % 3 ? 0.06 : 0.1], [Math.sin(a) * 0.26, -0.065, Math.cos(a) * 0.26], polos([0.1, 0.08, 0.06]), 0.002, jam, [0, a, 0]); }
  kotak([0.04, 0.02, 0.24], [0, -0.07, 0.1], polos([0.08, 0.06, 0.05]), 0.005, jam);                 // jarum menit ke 12
  kotak([0.05, 0.02, 0.16], [Math.sin(R(210)) * 0.07, -0.075, Math.cos(R(210)) * 0.07], polos([0.08, 0.06, 0.05]), 0.005, jam, [0, R(210), 0]);   // jarum jam ke 7
  papan('ARGATOON', '#1c2a55', '#ffd45a', [1.5, 0.04, 0.5], [-3.48, 0.2, 3.4], kamar, [0, 0, R(90)], 170);
  kotak([0.9, 0.06, 1.2], [3.5, 2.48, 2.6], bahanTex(teksTex('PAHLAWAN', '#6b3f1d', '#f1d08a', 512, 680, 80, '#f1d08a')), 0.01, kamar);

  // ============ BENGKEL BESI ABAH (x = 120)
  const bengkel = grup([120, 0, 0]);
  const DIND_B = bahanTex(batuTex([110, 96, 84], [4, 2], 12), 0.9);
  kotak([16, 12, 0.1], [0, 0, -0.05], bahanTex(batuTex([80, 72, 64], [8, 6], 13), 0.95), 0.01, bengkel);
  kotak([18.6, 0.4, 6.5], [2.3, 4.3, 3.25], DIND_B, 0.04, bengkel); kotak([0.4, 10, 6.5], [-4.6, -0.6, 3.25], DIND_B, 0.04, bengkel); kotak([0.4, 10, 6.5], [9.6, -0.6, 3.25], DIND_B, 0.04, bengkel);
  for (const x of [-2, 2, 6]) kotak([0.35, 0.35, 6.5], [x, 4.0, 3.25], polos([0.3, 0.18, 0.1], 0.7), 0.02, bengkel);
  kotak([16, 0.35, 0.35], [0, 3.9, 5.5], polos([0.3, 0.18, 0.1], 0.7), 0.02, bengkel);
  papan('PANDAI BESI ARGATOON', '#3b2414', '#ffd45a', [3.2, 0.05, 0.55], [4, 4.08, 4.7], bengkel, [0, 0, 0], 95);
  // tungku menyala: sumber cahaya utama
  kotak([2.6, 1.8, 1.4], [-2.8, 3.2, 0.7], bahanTex(batuTex([120, 60, 45], [2, 1], 14), 0.9), 0.05, bengkel);
  kotak([1.4, 0.3, 0.6], [-2.8, 2.28, 0.95], menyala([1, 0.4, 0.08], 2.6), 0.03, bengkel);
  for (const dx of [-0.45, -0.15, 0.15, 0.45]) api(bengkel, [-2.8 + dx, 2.4, 1.42], 1.1);
  kotak([2.2, 1.6, 1.6], [-2.8, 3.3, 2.6], polos([0.15, 0.12, 0.1], 0.6, 0.4), 0.05, bengkel);
  kotak([0.8, 0.8, 3], [-2.8, 3.5, 4.8], polos([0.15, 0.12, 0.1], 0.6, 0.4), 0.04, bengkel);
  const tungkuL = lampu(bengkel, [-2.8, 1.8, 1.6], [1, 0.45, 0.12], 14, 12);
  // landasan tempa
  const BESI = polos([0.18, 0.18, 0.2], 0.35, 0.85);
  kotak([0.7, 0.7, 0.55], [-0.5, 0.4, 0.27], polos([0.35, 0.22, 0.12], 0.7), 0.04, bengkel);
  kotak([0.5, 0.4, 0.25], [-0.5, 0.4, 0.66], BESI, 0.03, bengkel);
  kotak([1.2, 0.5, 0.25], [-0.5, 0.4, 0.88], BESI, 0.05, bengkel);
  // rak alat
  kotak([2.6, 0.12, 1.4], [4.4, 4.05, 2.6], polos([0.3, 0.18, 0.1], 0.7), 0.02, bengkel);
  for (let i = 0; i < 5; i++) { kotak([0.08, 0.06, 0.9], [3.4 + i * 0.5, 3.95, 2.5], BESI, 0.01, bengkel); kotak([0.25, 0.08, 0.16], [3.4 + i * 0.5, 3.94, 2.95], BESI, 0.03, bengkel); }
  // peti tua bertepi emas
  const PETI = polos([0.3, 0.16, 0.08], 0.7), EMAS_P = polos([0.85, 0.62, 0.2], 0.3, 0.9);
  kotak([1.6, 0.9, 0.75], [1.8, 2.9, 0.38], PETI, 0.04, bengkel);
  for (const dx of [-0.6, 0.6]) kotak([0.1, 0.95, 0.8], [1.8 + dx, 2.9, 0.38], EMAS_P, 0.01, bengkel);
  const tutupP = grup([1.8, 3.35, 0.75], bengkel);
  kotak([1.62, 0.92, 0.25], [0, -0.45, 0.12], PETI, 0.06, tutupP); kotak([0.24, 0.06, 0.24], [0, -0.92, 0.0], EMAS_P, 0.02, tutupP);
  const sinarPeti = menyala([1, 0.8, 0.35], 0); const sinar = kotak([1.4, 0.7, 0.05], [1.8, 2.9, 0.74], sinarPeti, 0.01, bengkel); sinar.castShadow = false;
  const petiL = lampu(bengkel, [1.8, 2.6, 1.3], [1, 0.75, 0.35], 0, 5);
  // pedang retak dan perisai bertulisan Argatoon (di dalam peti, lalu dipegang)
  const pedang = grup([1.5, 2.85, 0.8], bengkel, [0, R(90), R(15)]);
  kotak([0.12, 0.03, 1.1], [0, 0, 0.55], polos([0.7, 0.72, 0.78], 0.2, 0.95), 0.01, pedang);
  for (let k = 0; k < 4; k++) kotak([0.025, 0.035, 0.12], [0.02 * (k % 2 ? 1 : -1), 0, 0.55 + k * 0.08], polos([0.05, 0.05, 0.06], 0.5), 0.003, pedang, [0, R(k % 2 ? 30 : -30), 0]);
  kotak([0.42, 0.06, 0.07], [0, 0, 0], EMAS_P, 0.02, pedang); kotak([0.08, 0.06, 0.3], [0, 0, -0.17], polos([0.3, 0.15, 0.08], 0.6), 0.02, pedang);
  const perisai = grup([2.15, 2.7, 0.95], bengkel, [R(-70), 0, 0]);
  kotak([0.8, 0.12, 0.95], [0, 0, 0], polos([0.12, 0.2, 0.45], 0.4, 0.3), 0.12, perisai);
  kotak([0.88, 0.1, 1.03], [0, 0.02, 0], EMAS_P, 0.14, perisai);
  papan('ARGATOON', '#12204a', '#ffd45a', [0.66, 0.01, 0.2], [0, -0.075, 0.05], perisai, [0, 0, 0], 170, '#ffd45a');
  bola([0.08, 0.04, 0.08], [0, -0.08, -0.25], EMAS_P, perisai);
  // meja ramuan Bunda
  kotak([2.2, 0.9, 0.08], [5.2, 1.4, 1.0], polos([0.38, 0.23, 0.12], 0.6), 0.02, bengkel);
  for (const [dx, dy] of [[-1, -0.35], [1, -0.35], [-1, 0.35], [1, 0.35]]) kotak([0.1, 0.1, 1.0], [5.2 + dx, 1.4 + dy, 0.5], polos([0.3, 0.18, 0.1], 0.6), 0.01, bengkel);
  const ramuan = [];
  [[0.4, 0.85, 0.5], [0.9, 0.3, 0.35], [0.3, 0.6, 0.95], [0.95, 0.75, 0.3]].forEach((c, i) => {
    const x = 4.5 + i * 0.45, m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 0.7, transparent: true, opacity: 0.85, roughness: 0.1 });
    silinder([0.22, 0.22, 0.32], [x, 1.25, 1.2], m, bengkel, 0.08).castShadow = false; silinder([0.08, 0.08, 0.16], [x, 1.25, 1.42], m, bengkel, 0.02);
    kotak([0.08, 0.08, 0.06], [x, 1.25, 1.53], polos([0.45, 0.3, 0.18], 0.8), 0.02, bengkel); ramuan.push(m);
  });
  lampu(bengkel, [5.0, 1.0, 1.4], [0.45, 0.95, 0.55], 2.5, 3);
  // lentera gantung
  silinder([0.03, 0.03, 1.2], [3.2, 1.0, 5.6], polos([0.1, 0.08, 0.07], 0.4, 0.7), bengkel, 0.005);
  kotak([0.4, 0.4, 0.5], [3.2, 1.0, 4.75], new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.5), emissive: lin(1, 0.62, 0.3), emissiveIntensity: 0.9, transparent: true, opacity: 0.55 }), 0.02, bengkel).castShadow = false;
  api(bengkel, [3.2, 1.0, 4.58], 0.7); lampu(bengkel, [3.2, 1.0, 4.8], [1, 0.68, 0.36], 7, 10);
  // palu Abah (dipegang, lalu jatuh)
  const paluJatuh = grup([-0.1, -0.3, 0], bengkel);
  silinder([0.07, 0.07, 0.7], [0, 0, 0.35], polos([0.4, 0.25, 0.12], 0.6), paluJatuh, 0.01);
  kotak([0.36, 0.18, 0.18], [0, 0, 0.72], BESI, 0.03, paluJatuh);

  // ---------------------------------------------------------------- tokoh dan baju baru
  const P = (nama, id, posisi, putar, pakaian) => buatTokoh(nama, { id, posisi, putar, pakaian });
  const argaK = P('arga', 'arga_kamar', [60.4, 0.75], 0, BAJU.argaKamar());
  const keluarga = {
    arga: P('arga', 'arga', [0.9, -4.5], 0, BAJU.arga()), abah: P('abah', 'abah', [-1.1, -4.0], 0, BAJU.abah()),
    bunda: P('bunda', 'bunda', [-2.7, -3.6], 0, BAJU.bunda()), nayla: P('nayla', 'nayla', [2.6, -3.8], 0, BAJU.nayla()),
  };
  const kelB = {
    abah: P('abah', 'abah_b', [119.5, 1.25], 0, BAJU.abah()), arga: P('arga', 'arga_b', [122.2, -0.6], -60, BAJU.arga()),
    bunda: P('bunda', 'bunda_b', [125.1, 2.15], 0, BAJU.bunda()), nayla: P('nayla', 'nayla_b', [126.6, 0.2], -20, BAJU.nayla()),
  };
  const prajurit = P('pakrt', 'prajurit', [4, 6.5], -19, BAJU.prajurit());
  const warga = [
    P('busri', 'w_busri', [-2.2, -5.2], 10, WARGA.w_busri), P('buwati', 'w_buwati', [0.2, -4.4], -5, WARGA.w_buwati),
    P('lala', 'w_lala', [1.3, -5.6], -12, WARGA.w_lala), P('nenek', 'w_nenek', [-0.9, -6.4], 15, WARGA.w_nenek), P('dodi', 'w_dodi', [2.7, -4.9], -20, WARGA.w_dodi),
  ];
  // perisai di punggung keluarga kota + busur Nayla + tombak prajurit + palu di tangan Abah
  const perisaiPunggung = grup([0, D / 2 + 0.09, H / 2 + 0.02], keluarga.arga.atas);
  kotak([0.72, 0.1, 0.84], [0, 0, 0], polos([0.12, 0.2, 0.45], 0.4, 0.3), 0.1, perisaiPunggung);
  kotak([0.8, 0.08, 0.92], [0, -0.02, 0], polos([0.85, 0.62, 0.2], 0.3, 0.9), 0.12, perisaiPunggung);
  papan('ARGATOON', '#12204a', '#ffd45a', [0.6, 0.01, 0.18], [0, 0.056, 0.05], perisaiPunggung, [0, 0, Math.PI], 170, '#ffd45a');
  // busur: dua bilah melengkung dari pegangan di tangan, ujungnya untuk tali (tali diperbarui per frame)
  const KAYU_B = polos([0.4, 0.22, 0.1], 0.5), BUSUR = [];
  const busur = (r) => {
    const g = grup([0, 0, -0.47], r.siku[0]), titik = [[0, 0, 0], [0, -0.38, 0.05], [0, -0.68, 0.2]];
    for (const sy of [1, -1]) for (let i = 0; i < 2; i++) {
      const p0 = new THREE.Vector3(titik[i][0], titik[i][1] * sy, titik[i][2]), p1 = new THREE.Vector3(titik[i + 1][0], titik[i + 1][1] * sy, titik[i + 1][2]);
      const o = kotak([0.05, p0.distanceTo(p1) + 0.04, 0.05], [0, (p0.y + p1.y) / 2, (p0.z + p1.z) / 2], KAYU_B, 0.015, g);
      o.rotation.x = Math.atan2(p1.z - p0.z, p1.y - p0.y);
    }
    kotak([0.08, 0.14, 0.08], [0, 0, 0], polos([0.2, 0.1, 0.05], 0.6), 0.02, g);
    const ujung = [grup([0, -0.68, 0.2], g), grup([0, 0.68, 0.2], g)];
    BUSUR.push({ r, ujung });
    return g;
  };
  busur(kelB.nayla); busur(keluarga.nayla);
  const TALI_M = polos([0.92, 0.9, 0.82], 0.8);
  const taliGaris = [0, 1].map(() => { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 1, 6), TALI_M); M.scene.add(o); return o; });
  const tanganTarik = grup([0, 0, -0.47], kelB.nayla.siku[1]);
  const anak = grup([0, 0, 0], M.scene);
  silinder([0.03, 0.03, 0.95], [0, 0, 0], polos([0.55, 0.35, 0.18], 0.6), anak, 0.005);
  kerucut(0.05, 0.0, 0.12, [0, 0, 0.53], polos([0.7, 0.72, 0.78], 0.3, 0.9), anak);
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
  function garis(o, p, q) { o.position.copy(p).add(q).multiplyScalar(0.5); o.scale.set(1, p.distanceTo(q), 1); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), _c.copy(q).sub(p).normalize()); }
  const tombak = grup([0, -0.05, -0.42], prajurit.siku[1]);
  silinder([0.06, 0.06, 2.8], [0, 0, 0.3], polos([0.4, 0.25, 0.12], 0.6), tombak, 0.01); kerucut(0.1, 0.0, 0.45, [0, 0, 1.9], polos([0.75, 0.77, 0.82], 0.2, 0.9), tombak);
  const paluTangan = grup([0, -0.08, -0.42], kelB.abah.siku[0]);
  silinder([0.06, 0.06, 0.6], [0, -0.25, 0], polos([0.4, 0.25, 0.12], 0.6), paluTangan, 0.01, [R(90), 0, 0]);
  kotak([0.18, 0.18, 0.34], [0, -0.55, 0], BESI, 0.03, paluTangan);
  const botol = kotak([0.16, 0.16, 0.3], [0, -0.05, -0.47], new THREE.MeshStandardMaterial({ color: lin(0.4, 0.9, 0.5), emissive: lin(0.4, 0.9, 0.5), emissiveIntensity: 0.9, transparent: true, opacity: 0.85 }), 0.06, kelB.bunda.siku[1]);

  // ---------------------------------------------------------------- gerak per shot
  const f = F;
  // kamar: Arga duduk di tepi kasur, menoleh ke jendela, lalu ke jam
  argaK.gerak.duduk_di(0, 0, 0.68).toleh(0, 0, { z: 0, x: -8 }).toleh(f.k2a[0] + 10, f.k2a[0] + 26, { z: 40, x: 8 }).toleh(f.k2b[0], f.k2b[0] + 10, { z: -38, x: 18 });
  argaK.gerak.lengan_ke(1, f.k2a[0] + 30, f.k2a[0] + 42, { bahu_x: -25, bahu_y: 10, siku: -40 });
  // warga menengadah ke menara lonceng
  warga.forEach((w, i) => { w.gerak.toleh(f.k3b[0] - 10, f.k3b[0] + 8 + i * 3, { z: -20 + i * 6, x: 26 }); if (i === 2) w.gerak.lengan_ke(1, f.k3b[0] + 5, f.k3b[0] + 15, { bahu_x: -140, siku: -10 }); });
  // prajurit berlari ke kamera sambil berteriak
  prajurit.gerak.jalan(f.k4[0], f.k4[0] + 45, [4, 6.5], [1.4, -1.2], { lari: true }).putar_ke(f.k4[0], f.k4[0], -19).putar_ke(f.k4[0] + 44, f.k4[0] + 54, 0);
  prajurit.gerak.lengan_ke(0, f.k4[0] + 44, f.k4[0] + 54, { bahu_x: -150, bahu_y: 8, siku: -20 }).toleh(f.k4[0] + 44, f.k4[0] + 54, { x: 12 });
  // bengkel: Abah menempa, palu jatuh, menoleh ke Arga, membuka peti
  const POSE = window.POSE || { busur: { bahu_x: -90, bahu_y: 0, siku: 0 }, tarik: { bahu_x: 80, bahu_y: 0, siku: -150 }, toleh: 0 };
  const AB = kelB.abah.gerak, AR = kelB.arga.gerak, BU = kelB.bunda.gerak, NA = kelB.nayla.gerak;
  AB.lengan_ke(0, 0, 0, { bahu_x: -100, bahu_y: 6, siku: -40 });
  for (let k = 0; k < 3; k++) { const a = f.k7a[0] + k * 22; AB.lengan_ke(0, a, a + 8, { bahu_x: -150, bahu_y: 6, siku: -60 }).lengan_ke(0, a + 8, a + 14, { bahu_x: -75, bahu_y: 6, siku: -20 }); }
  AB.lengan_ke(0, f.k7b[0], f.k7b[0] + 6, { bahu_x: -20, bahu_y: 6, siku: -10 }).toleh(f.k7b[0], f.k7b[0] + 10, { z: 25, x: 6 });
  AB.putar_ke(f.k8[0], f.k8[0] + 20, 55).toleh(f.k8[0], f.k8[0] + 20, { z: 10, x: -6 }).gestur(1, [f.k8[0] + 40, f.k8[0] + 75], 14);
  AB.jalan(f.k9a[0] - 5, f.k9a[0] + 22, null, [120.55, 2.7]).putar_ke(f.k9a[0] + 18, f.k9a[0] + 28, 90).lengan_ke(1, f.k9a[0] + 28, f.k9a[0] + 40, { bahu_x: -95, bahu_y: -10, siku: -25 });
  AR.toleh(f.k7b[0], f.k7b[0] + 8, { z: 15, x: -4 }).jalan(f.k9a[0], f.k9a[0] + 30, null, [123.1, 2.4]).putar_ke(f.k9a[0] + 25, f.k9a[0] + 35, -95).toleh(f.k9a[0] + 30, f.k9a[0] + 40, { x: -15 });
  AR.lengan_ke(0, f.k9b[0] + 20, f.k9b[0] + 34, { bahu_x: -60, bahu_y: 8, siku: -40 });
  BU.lengan_ke(1, f.k10a[0], f.k10a[0] + 16, { bahu_x: -70, bahu_y: -18, siku: -55 }).lengan_ke(0, f.k10a[0] + 10, f.k10a[0] + 26, { bahu_x: -55, bahu_y: 12, siku: -60 }).toleh(f.k10a[0], f.k10a[0] + 12, { x: -18 });
  NA.putar_ke(f.k10b[0], f.k10b[0] + 8, 90).lengan_ke(0, f.k10b[0], f.k10b[0] + 12, POSE.busur).lengan_ke(1, f.k10b[0] + 6, f.k10b[0] + 24, POSE.tarik).toleh(f.k10b[0], f.k10b[0] + 10, { z: POSE.toleh, x: 0 });
  NA.putar_ke(f.k11[0], f.k11[0] + 1, -20).lengan_ke(1, f.k11[0], f.k11[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.k11[0], f.k11[0] + 14, { bahu_x: -35, bahu_y: -8, siku: -30 }).toleh(f.k11[0], f.k11[0] + 12, { z: -30, x: 0 }).angguk(f.k11[0] + 40, 10, 10);
  // keluarga berangkat ke gerbang
  const jalanKe = (r, dari, ke, f0, f1) => r.gerak.jalan(f0, f1, dari, ke);
  jalanKe(keluarga.abah, [-1.4, -4.0], [-1.4, -15.4], f.k12[0], f.k13a[1] - 10);
  jalanKe(keluarga.bunda, [-2.8, -3.4], [-2.8, -14.8], f.k12[0] + 4, f.k13a[1] - 6);
  jalanKe(keluarga.arga, [0.4, -4.4], [0.4, -15.8], f.k12[0], f.k13a[1] - 12);
  jalanKe(keluarga.nayla, [2.2, -3.8], [2.2, -15.2], f.k12[0] + 6, f.k13a[1] - 4);
  keluarga.arga.gerak.toleh(f.k13b[0], f.k13b[0] + 6, { x: -4 });
  for (const k of ['abah', 'bunda', 'nayla']) keluarga[k].gerak.toleh(f.k13b[0] + 4, f.k13b[0] + 12, { x: -6 });
  keluarga.nayla.gerak.lengan_ke(0, f.k13b[0] + 10, f.k13b[0] + 22, { bahu_x: -80, bahu_y: -30, siku: -6 });

  // ---------------------------------------------------------------- kamera per shot
  const K = {
    k1a: [[3.2, -12.5, 1.8], [0, 13, 9.5], 24, [3.6, -9.5, 2.0], [0, 13, 10.5]],
    k1b: [[0.4, 9.2, 11.4], [0, 13, 11.25], 40, [0.1, 9.8, 11.3], [0, 13, 11.25]],
    k2a: [[60.8, -4.2, 1.9], [60.5, 1.2, 1.7], 28, [60.6, -3.6, 1.9], [60.5, 1.2, 1.75]],
    k2b: [[61.6, 0.6, 3.55], [61.9, 2.48, 3.6], 42, [61.7, 0.9, 3.58], [61.9, 2.48, 3.6]],
    k3a: [[-3.6, 5.2, 12.3], [-9, 9, 11.6], 30, [-3.9, 5.6, 12.5], [-9, 9, 11.6]],
    k3b: [[0.6, -11.6, 1.6], [0.2, -5, 2.4], 30, [0.4, -11.0, 1.7], [0.2, -5, 2.5]],
    k4: [[0.6, -5.8, 2.0], [1.6, 2, 2.6], 28, [0.4, -5.4, 2.0], [1.4, 0, 2.4]],
    k5a: [[2.5, -16, 1.6], [0, 30, 17], 22, [2.5, -15, 1.6], [0, 30, 20]],
    k5b: [[3, -12, 2.4], [0, 46, 24], 28, [3, -10, 2.6], [0, 46, 25]],
    k6: [[0, 27, 23], [0, 46, 26], 30, [0, 29, 24], [0, 46, 25.6]],
    k7a: [[118.2, -4.6, 2.0], [119.4, 1.6, 1.7], 28, [118.5, -4.2, 2.0], [119.4, 1.6, 1.7]],
    k7b: [[119.1, -2.0, 0.7], [120.25, -0.3, 0.35], 30, [119.2, -1.9, 0.65], [120.25, -0.3, 0.3]],
    k8: [[120.6, -5.2, 2.2], [120.9, 0.4, 1.9], 26, [120.7, -4.7, 2.2], [120.9, 0.4, 1.9]],
    k9a: [[121.7, -1.4, 2.5], [121.6, 2.6, 0.9], 28, [121.7, -0.9, 2.4], [121.7, 2.7, 0.8]],
    k9b: [[121.6, 1.0, 2.1], [121.85, 2.85, 0.8], 32, [121.65, 1.3, 1.95], [121.85, 2.85, 0.8]],
    k10a: [[124.4, -2.2, 2.0], [125.1, 1.6, 1.7], 32, [124.6, -1.8, 2.0], [125.1, 1.6, 1.7]],
    k10b: [[128.0, -3.4, 2.25], [127.25, 0.2, 2.1], 30, [127.9, -3.0, 2.25], [127.25, 0.2, 2.1]],
    k11: [[125.9, -2.0, 2.25], [126.6, 0.2, 2.25], 36, [126.0, -1.8, 2.25], [126.6, 0.2, 2.25]],
    k12: [[0.2, 1.6, 2.6], [0.0, -12, 2.4], 28, [0.2, -1.0, 2.6], [0.0, -14, 2.6]],
    k13a: [[2.4, -8.2, 1.8], [-0.3, -18, 3.9], 26, [2.2, -9.0, 1.8], [-0.3, -18, 3.9]],
    k13b: [[1.7, -12.6, 2.7], [-0.1, -19.8, 2.7], 32, [1.5, -13.3, 2.65], [-0.1, -19.8, 2.7]],
  };
  const KAM = {}; for (const k in K) { KAM[k] = kamera(K[k][0], K[k][1], K[k][2]); KAM[k].far = 400; KAM[k].updateProjectionMatrix(); }
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k];
    const goy = Math.sin(fr / 30 * 1.3) * 0.015;
    geserKamera(c, v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 2 ? goy : 0)), v[1].map((x, i) => x + (v[4][i] - x) * t));
    return c;
  }

  // ---------------------------------------------------------------- cahaya, set, angin per frame
  const SET = { kota, kamar, bengkel };
  const SET_SHOT = k => (k.startsWith('k2') ? 'kamar' : ['k7a', 'k7b', 'k8', 'k9a', 'k9b', 'k10a', 'k10b', 'k11'].includes(k) ? 'bengkel' : 'kota');
  const TOKOH_SET = { kamar: [argaK], bengkel: Object.values(kelB), kota: [...Object.values(keluarga), prajurit, ...warga] };
  function setiapFrame(fr) {
    const k = shotDi(fr), set = SET_SHOT(k), det = fr / 30;
    for (const n in SET) SET[n].visible = n === set;
    for (const n in TOKOH_SET) for (const r of TOKOH_SET[n]) r.root.visible = n === set;
    // warga hanya di jalan (k3b), prajurit di k4, keluarga di k12-k13
    for (const w of warga) w.root.visible = k === 'k3b';
    prajurit.root.visible = k === 'k4';
    for (const r of Object.values(keluarga)) r.root.visible = ['k12', 'k13a', 'k13b'].includes(k);
    // langit, matahari, kristal
    const cerah = k === 'k1a' || k === 'k1b';
    const redup = k === 'k1b' ? t01(fr, F.k1b[0] + 15, F.k1b[1] - 5) : cerah ? 0 : 1;
    kubahM.map = cerah && redup < 0.6 ? LANGIT.cerah : ['k5a', 'k5b', 'k6'].includes(k) ? LANGIT.asap : LANGIT.gelap;
    kubahM.color = lin(1 - redup * 0.6, 1 - redup * 0.6, 1 - redup * 0.5);
    matahari.visible = cerah; MATAHARI.color = lin(1 - redup * 0.85, 0.85 - redup * 0.75, 0.5 - redup * 0.45);
    bintang.visible = !cerah && !['k5a', 'k5b', 'k6'].includes(k);
    KRISTAL.forEach((c, i) => {
      const padam = k === 'k1b' ? t01(fr, F.k1b[0] + 15 + i * 22, F.k1b[0] + 35 + i * 22) : cerah ? 0 : 1;
      const hilang = !cerah;   // setelah kalimat 1 kristal sudah dicuri
      c.o.visible = !hilang; c.m.color.setRGB(1 - padam * 0.9, 0.45 - padam * 0.4, 0.1 - padam * 0.06); c.m.emissiveIntensity = 3 * (1 - padam) + 0.05 + Math.sin(det * 6 + i) * 0.2 * (1 - padam);
      c.l.intensity = hilang ? 0 : 6 * (1 - padam);
      c.o.rotation.z = det * 0.8 + i;
    });
    // lampu utama per set: siang cerah / bulan biru / searah lampu yang terlihat
    const L = {
      kota: cerah ? { pos: [-14, 40, 26], sas: [0, 6, 4], warna: [1, 0.86, 0.66], kuat: 2.6 * (1 - redup * 0.85), langit: 0.9 - redup * 0.6, luas: 22 }
        : { pos: [10, 30, 22], sas: [0, -6, 0], warna: [0.6, 0.65, 1], kuat: 0.8, langit: 0.5, luas: 24 },
      kamar: { pos: [LAMPU_KAMAR[0] + 0.6, LAMPU_KAMAR[1] - 0.8, LAMPU_KAMAR[2] + 1.2], sas: [60.0, 1.6, 0.8], warna: [1, 0.7, 0.42], kuat: 1.8, langit: 0.45, luas: 6 },
      bengkel: { pos: [117.2, 1.4, 3.6], sas: [121, 0.8, 0.8], warna: [1, 0.6, 0.3], kuat: 2.0, langit: 0.45, luas: 10 },
    }[set];
    if (['k5a', 'k5b', 'k6'].includes(k)) Object.assign(L, { pos: [0, -10, 30], sas: [0, 40, 20], warna: [0.6, 0.35, 1], kuat: 0.9, langit: 0.2, luas: 30 });
    kunci.position.set(...L.pos); kunci.target.position.set(...L.sas); kunci.color = lin(...L.warna); kunci.intensity = L.kuat;
    Object.assign(kunci.shadow.camera, { left: -L.luas, right: L.luas, top: L.luas, bottom: -L.luas, near: 0.5, far: 120 }); kunci.shadow.camera.updateProjectionMatrix();
    hemi.intensity = L.langit; hemi.color = cerah ? lin(1, 0.92, 0.82) : lin(0.4, 0.45, 0.8);
    // Raja Kegelapan muncul dari asap (k5a-k6), mulut bergerak saat bicara (k6)
    const muncul = k === 'k5a' ? 0.25 + 0.4 * t01(fr, F.k5a[0], F.k5a[1]) : ['k5b', 'k6'].includes(k) ? 1 : 0;
    raja.visible = muncul > 0; raja.scale.setScalar(0.6 + 0.4 * hl(Math.min(1, muncul)));
    const bicara = k === 'k6' && fr > F.k6[0] + 10 && fr < F.k6[1] - 15;
    mulutR.scale.z = bicara ? 1 + Math.abs(Math.sin(fr * 0.55)) * 2.6 : (k === 'k5b' ? 1.4 : 1);
    MATA_R.emissiveIntensity = 2.2 + Math.sin(det * 5) * 0.6;
    rajaL.intensity = muncul * (bicara && fr % 23 < 3 ? 260 : 60);
    for (const s of ASAP) { const a = s.a + fr * s.laju; s.o.position.x = Math.cos(a) * s.rr; s.o.position.z = s.z + Math.sin(det + s.fase) * 0.4; s.o.rotation.y = det * 0.3 + s.fase; }
    for (const p of PETIR) p.p.visible = ['k5b', 'k6'].includes(k) && (fr + p.fase) % 41 < 3;
    // lonceng berayun tiga kali (k3a), mata merah menyala di gerbang (k13b)
    lonceng.rotation.x = k === 'k3a' ? Math.sin((fr - F.k3a[0]) / 25 * Math.PI * 2) * R(28) * Math.min(1, (F.k3a[1] - fr) / 15) : 0;
    const nyalaMata = k === 'k13b' ? hl(t01(fr, F.k13b[0] + 25, F.k13b[0] + 45)) : 0;
    MATA_M.emissiveIntensity = nyalaMata * 6; mataL.intensity = nyalaMata * 8;
    mataG.scale.z = nyalaMata > 0.5 && (fr - F.k13b[0]) % 70 > 66 ? 0.15 : 1;   // berkedip
    // palu jatuh (k7b) dan palu di tangan
    const tj = k === 'k7b' ? t01(fr, F.k7b[0] + 4, F.k7b[0] + 18) : k < 'k7b' ? 0 : 1;
    const jatuh = Math.min(1, tj * tj);
    paluTangan.visible = !(['k7b', 'k8', 'k9a', 'k9b', 'k10a', 'k10b', 'k11'].includes(k));
    paluJatuh.visible = !paluTangan.visible;
    paluJatuh.position.set(-0.1 + jatuh * 0.4, -0.3, 1.5 * (1 - jatuh) + 0.06); paluJatuh.rotation.set(R(jatuh * 90), 0, R(20));
    if (tj >= 1) paluJatuh.position.z = 0.06 + Math.abs(Math.sin(t01(fr, F.k7b[0] + 18, F.k7b[0] + 28) * Math.PI)) * 0.12 * (1 - t01(fr, F.k7b[0] + 18, F.k7b[0] + 28));
    // peti dibuka (k9a) dan sinar emas dari dalam
    const buka = k === 'k9a' ? hl(t01(fr, F.k9a[0] + 32, F.k9a[0] + 55)) : k > 'k9a' && set === 'bengkel' && k !== 'k10a' && k !== 'k10b' && k !== 'k11' ? 1 : (['k10a', 'k10b', 'k11'].includes(k) ? 1 : 0);
    tutupP.rotation.x = R(-105 * buka); sinarPeti.emissiveIntensity = (k === 'k9b' ? 0.7 : 1.6) * buka; petiL.intensity = (k === 'k9b' ? 2 : 5) * buka;
    // tali busur Nayla: dari ujung bilah ke tangan yang menarik (k10b), anak panah di antara
    const tarik = k === 'k10b';
    for (const o of taliGaris) o.visible = tarik; anak.visible = tarik;
    if (tarik) {
      kelB.nayla.root.updateMatrixWorld(true);
      const bz = BUSUR[0], h = tanganTarik.getWorldPosition(_b);
      taliGaris.forEach((o, i) => garis(o, bz.ujung[i].getWorldPosition(_a), h));
      const pegang = bz.ujung[0].parent.getWorldPosition(_a);
      anak.position.copy(pegang).add(h).multiplyScalar(0.5); anak.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), _c.copy(pegang).sub(h).normalize());
    }
    // api berkedip, angin pada bendera, spanduk, daun, tirai
    for (const a of API) { const s = 1 + Math.sin(det * 17 + a.fase) * 0.12 + Math.sin(det * 29 + a.fase * 2) * 0.08; a.lapis.forEach((o, i) => { o.scale.set(1 + Math.sin(det * 23 + i + a.fase) * 0.08, 1, s * (1 + i * 0.03)); o.rotation.y = Math.sin(det * 11 + a.fase + i) * 0.12; }); }
    tungkuL.intensity = 14 + Math.sin(det * 13) * 2 + Math.sin(det * 31) * 1.2;
    const angin = ['k5a', 'k5b', 'k6', 'k12', 'k13a', 'k13b'].includes(k) ? 1.7 : 1;
    for (const b of BENDERA) {
      const p = b.m.geometry.attributes.position, asal = b.m.userData.asal;
      for (let i = 0; i < p.count; i++) { const x = asal[i * 3]; p.setY(i, asal[i * 3 + 1] + Math.sin(x * 3 - det * 7 * angin + b.fase) * 0.09 * x * angin); }
      p.needsUpdate = true; b.m.geometry.computeVertexNormals();
    }
    for (const s of SPANDUK) s.g.rotation.x = Math.sin(det * 2.4 * angin + s.fase) * R(6) * angin;
    for (const p of POHON) { p.daun.rotation.x = Math.sin(det * 1.6 + p.fase) * R(2) * angin; p.daun.rotation.y = Math.sin(det * 1.3 + p.fase * 2) * R(2) * angin; }
    tirai.forEach((t, i) => { t.rotation.x = Math.sin(det * 1.5 + i) * R(2); });
    ramuan.forEach((m, i) => { m.emissiveIntensity = 0.7 + Math.sin(det * 3 + i) * 0.25; });
  }

  // ---------------------------------------------------------------- sampul: Arga dengan perisai di depan gerbang, mata merah di belakang
  const SAMPUL = kamera([1.25, -13.2, 1.95], [0.15, -17.5, 2.95], 28);
  return {
    render: { ao: true, pendar: 0.22, vignet: 0.35 },
    kamera: kameraDi,
    setiapFrame,
    sampul: () => ({
      frame: F.k13b[1] - 5, kamera: SAMPUL,
      siapkan: () => { const fr = F.k13b[1] - 5; setiapFrame(fr); for (const k of ['abah', 'bunda', 'nayla']) keluarga[k].root.visible = false; keluarga.arga.gerak.terapkan(fr); keluarga.arga.root.rotation.z = R(172); keluarga.arga.root.position.x -= 0.55; keluarga.arga.kepala.rotation.set(R(-4), 0, R(-10), 'ZXY'); MATA_M.emissiveIntensity = 6; mataL.intensity = 8; mataG.scale.z = 1; },
      judul: { bagian: 'BAGIAN 1/3', baris1: 'RAJA KEGELAPAN', baris2: 'MATIKAN MATAHARI', kecil: 'Argatoon' },
    }),
  };
}
