// Aku Lahir TANPA Sihir di Dunia Penyihir (file baru 29 Des 2026). Cerita tamat satu video, VO narator Xb (2:53).
// Semua dunia, aset, baju dan Raksasa Es dibuat baru di file ini: Kota Argatoon musim panas (x=0), rumah Arga (x=60),
// kelas sekolah sihir (x=120). setiapFrame() menyalakan set per shot, membekukan kota, salju, sihir warna dan raksasa.
// Perbaikan dari video sebelumnya: jalur kamera dijaga bebas tiang/tokoh, tokoh tidak lewat dekat kamera.
import { THREE, R, lin, polos, kain, menyala, kotak, silinder, kerucut, bola, helai, grup, acak, pasang, kanvasTex, kamera, geserKamera } from '/mesin_game/mesin.js';
import { buatTokoh, UKURAN } from '/mesin_game/tokoh.js';

const { W, H, D } = UKURAN;
const SHOT = await (await fetch('/video/tanpa_warna/shot.json')).json();   // [kode, awal, akhir]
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
function tulisan(at, zb, latar = '#3a3d44', warna = '#e9edf3') { papan('ARGATOON', latar, warna, [0.5, 0.01, 0.13], [0, -D / 2 - 0.016, zb + 0.13], at, [0, 0, 0], 170, null); }
const BAJU = {
  arga: () => {   // jubah abu-abu bertudung (tanpa warna)
    const jubah = kain([0.42, 0.43, 0.46]), gelap = kain([0.3, 0.31, 0.34]);
    return { baju: jubah, manset: gelap, celana: kain([0.22, 0.22, 0.25]), sepatu: polos([0.18, 0.14, 0.12], 0.5), sol: polos([0.1, 0.08, 0.07], 0.7),
      detail(at, zb) {
        kotak([0.6, 0.26, 0.32], [0, D / 2 + 0.02, zb + H / 2 - 0.02], jubah, 0.1, at);
        kotak([W + 0.02, D + 0.03, 0.08], [0, 0, zb - H / 2 + 0.16], polos([0.25, 0.18, 0.12], 0.6), 0.015, at);
        kotak([0.06, 0.03, H * 0.75], [0, -D / 2 - 0.012, zb - 0.06], gelap, 0.01, at);
        tulisan(at, zb);
      } };
  },
  abah: () => {
    const kem = kain([0.86, 0.8, 0.68]), rompi = kain([0.62, 0.1, 0.08]);
    return { baju: kem, lengan: kem, manset: kain([0.75, 0.68, 0.56]), kulit_lengan: 0.32, celana: kain([0.24, 0.18, 0.14]), sepatu: polos([0.16, 0.09, 0.05], 0.4),
      detail(at, zb) {
        for (const sx of [-1, 1]) kotak([0.32, D + 0.04, H * 0.95], [sx * 0.28, 0, zb - 0.02], rompi, 0.03, at);
        for (let k = 0; k < 3; k++) kotak([0.04, 0.02, 0.04], [0.13, -D / 2 - 0.03, zb + 0.2 - k * 0.16], polos([0.95, 0.75, 0.3], 0.3, 0.8), 0.01, at);
        tulisan(at, zb, '#5a0f0b', '#ffd45a');
      } };
  },
  bunda: () => {
    const jubah = kain([0.2, 0.48, 0.3]), ker = kain([0.84, 0.9, 0.74], 0.9);
    return { baju: jubah, rok: kain([0.15, 0.36, 0.22]), motif_rok: polos([0.85, 0.72, 0.35], 0.4, 0.5), sepatu: polos([0.32, 0.2, 0.12], 0.5), kerudung: ker,
      detail(at, zb, c) {
        kotak([W + 0.03, D + 0.03, 0.34], [0, 0, zb - H / 2 - 0.15], c.baju, 0.03, at);
        kotak([W * 0.8, D + 0.08, 0.4], [0, 0, zb + H / 2 - 0.14], c.kerudung, 0.16, at);
        kotak([W + 0.03, D + 0.04, 0.07], [0, 0, zb - 0.1], polos([0.85, 0.72, 0.35], 0.4, 0.5), 0.015, at);
      } };
  },
  nayla: () => {
    const tun = kain([0.16, 0.36, 0.72]), kul = polos([0.33, 0.2, 0.1], 0.6);
    return { baju: tun, manset: kain([0.12, 0.28, 0.58]), celana: kain([0.2, 0.22, 0.3]), lipatan: kul, sepatu: polos([0.28, 0.16, 0.08], 0.5), sol: polos([0.15, 0.1, 0.06], 0.7),
      detail(at, zb) {
        kotak([0.12, D + 0.04, H * 1.15], [0, 0, zb], kul, 0.02, at, [0, R(38), 0]);
        silinder([0.2, 0.2, 0.75], [0.12, D / 2 + 0.1, zb + 0.18], polos([0.38, 0.22, 0.1], 0.6), at, 0.03, [0, R(-20), 0]);
        for (let i = 0; i < 4; i++) helai(at, [0.1 + i * 0.04, D / 2 + 0.1, zb + 0.55], [-0.35, 0, 1], 0.2, 0.05, polos([0.5, 0.8, 1], 0.8), 0.3, 0.6);
      } };
  },
  murid: (warna) => ({ baju: kain(warna), manset: kain(warna.map(v => v * 0.8)), celana: kain([0.2, 0.2, 0.24]), rok: null, sepatu: polos([0.2, 0.14, 0.1], 0.5),
    detail(at, zb) { kotak([0.6, 0.26, 0.3], [0, D / 2 + 0.02, zb + H / 2 - 0.02], kain(warna), 0.1, at); kotak([0.16, 0.02, 0.16], [0.22, -D / 2 - 0.012, zb + 0.18], polos([0.95, 0.8, 0.3], 0.3, 0.8), 0.04, at); } }),
  warga: (warna, rok = false) => ({ baju: kain(warna), ...(rok ? { rok: kain(warna.map(v => v * 0.7)) } : { celana: kain(warna.map(v => v * 0.5)) }), detail: null }),
};

// ================================================================ BANGUN DUNIA
export function bangun(M) {
  const S = M.scene; M.renderer.toneMappingExposure = 1.15;
  const hemi = new THREE.HemisphereLight(lin(0.8, 0.85, 1), lin(0.35, 0.28, 0.2), 0.8); S.add(hemi);
  const kunci = new THREE.DirectionalLight(lin(1, 0.9, 0.75), 2.6); S.add(kunci, kunci.target);
  kunci.castShadow = true; kunci.shadow.mapSize.set(4096, 4096); kunci.shadow.radius = 4; kunci.shadow.bias = -0.0004; kunci.shadow.normalBias = 0.02;
  M.kunci = kunci;
  const langitTex = (a, b, c) => kanvasTex(4, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, a); gr.addColorStop(0.45, b); gr.addColorStop(0.55, c); gr.addColorStop(1, c); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const LANGIT = { siang: langitTex('#3f8fe0', '#a9d6f5', '#cfe8f7'), salju: langitTex('#7d8a99', '#b9c3cc', '#c9d0d6'), raksasa: langitTex('#2c3a52', '#6e8299', '#8496a8'),
    malam: langitTex('#060a1a', '#1a2448', '#222b4a'), pagi: langitTex('#5a9ce0', '#ffd39a', '#ffe2b8') };
  const kubahM = new THREE.MeshBasicMaterial({ map: LANGIT.siang, side: THREE.BackSide, depthWrite: false });
  const kubah = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 16), kubahM); kubah.rotation.x = Math.PI / 2; M.latarG.add(kubah);
  const bintang = grup([0, 0, 0]); const rb = acak(9); const BM = new THREE.MeshBasicMaterial({ color: lin(0.9, 0.9, 1) });
  for (let i = 0; i < 150; i++) { const a = rb(0, 6.28), e = rb(0.3, 1.2); const o = new THREE.Mesh(new THREE.SphereGeometry(rb(0.15, 0.35), 6, 4), BM); o.position.set(Math.cos(a) * Math.cos(e) * 175, Math.sin(a) * Math.cos(e) * 175, Math.sin(e) * 175); bintang.add(o); }
  const MATAHARI = new THREE.MeshBasicMaterial({ color: lin(1, 0.9, 0.6) });
  const matahari = new THREE.Mesh(new THREE.SphereGeometry(7, 32, 16), MATAHARI); matahari.position.set(-40, 120, 45); M.latarG.add(matahari);

  // ============ KOTA ARGATOON musim panas (x = 0)
  const kota = grup([0, 0, 0]);
  pasang(new THREE.Mesh(new THREE.BoxGeometry(160, 160, 0.1), bahan(kanvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5f9a45'; g.fillRect(0, 0, w, h); const r = acak(4); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r(40, 110)},${r(120, 170)},${r(40, 80)},0.6)`; g.fillRect(r(0, w), r(0, h), 2, 5); } }, [40, 40]), 0.95)), [0, 0, -0.06], kota);
  const plaza = bahan(ubinTex([170, 150, 120], [9, 12], 11), 0.85);
  kotak([22, 32, 0.04], [0, 0, 0.0], plaza, 0.01, kota);
  // gunung bersalju di utara
  const GUN = polos([0.42, 0.45, 0.5], 0.9), SALJU = polos([0.95, 0.97, 1], 0.6);
  for (const [x, y, rr, t] of [[0, 120, 40, 55], [-55, 130, 35, 42], [55, 125, 34, 46], [-25, 150, 30, 60], [30, 150, 30, 50]]) { kerucut(rr, 2, t, [x, y, t / 2], GUN, kota); kerucut(rr * 0.36, 1, t * 0.36, [x, y, t * 0.82], SALJU, kota); }
  // rumah Arga (pintu menghadap utara, ke arah gunung) + teras + lentera
  const rumahArga = rumah(kota, 0, -6.2, 6, 4, 4.6, [0.93, 0.86, 0.72], [0.25, 0.42, 0.62], 180, { seed: 1, pintuX: 0 });
  kotak([2.2, 0.5, 0.3], [0, -4.0, 0.15], polos([0.5, 0.45, 0.4], 0.8), 0.04, kota);
  papan('RUMAH ARGA', '#24355e', '#ffd45a', [1.6, 0.05, 0.35], [0, -4.12, 2.55], kota, [0, 0, Math.PI], 120);
  silinder([0.05, 0.05, 0.4], [1.9, -4.0, 2.3], polos([0.1, 0.08, 0.07], 0.4, 0.7), kota, 0.01);
  kotak([0.3, 0.3, 0.4], [1.9, -3.85, 2.0], new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.5), emissive: lin(1, 0.62, 0.3), emissiveIntensity: 0.9, transparent: true, opacity: 0.55 }), 0.02, kota).castShadow = false;
  const apiTeras = api(kota, [1.9, -3.85, 1.85], 0.55); const lampuTeras = lampu(kota, [1.9, -3.6, 2.1], [1, 0.68, 0.36], 5, 8);
  // rumah-rumah lain dan sekolah sihir
  const DIND = [[0.95, 0.82, 0.7], [0.82, 0.88, 0.95], [0.95, 0.9, 0.7], [0.88, 0.8, 0.92], [0.8, 0.92, 0.82]], ATP = [[0.75, 0.3, 0.25], [0.3, 0.5, 0.4], [0.55, 0.35, 0.6], [0.85, 0.55, 0.2], [0.25, 0.42, 0.62]];
  let sd = 2;
  for (const [x, y, w, h, rot, pp] of [[-9, -11, 5, 4.6, -90, null], [-9, -3, 5, 5.4, -90, 'ROTI ARGATOON'], [-9, 5, 5, 4.8, -90, null], [9, -11, 5, 5, 90, null], [9, -3, 5, 4.6, 90, 'ARGATOON'],
    [-7, 20, 6, 5.6, 0, null], [7, 20, 6, 5, 0, null], [-16, 14, 5, 5, -60, null], [16, -18, 5, 5, 120, null], [-15, -20, 5, 4.6, 60, null]]) {
    rumah(kota, x, y, w, 4, h, DIND[sd % 5], ATP[sd % 5], rot, { seed: sd, papan: pp }); sd++;
  }
  rumah(kota, 10, 7, 8, 5, 6.5, [0.96, 0.92, 0.8], [0.45, 0.2, 0.55], 90, { seed: 33, papan: 'SEKOLAH SIHIR ARGATOON', pintuX: 0 });
  // menara lonceng bundar (desain baru)
  const BATU = bahan(ubinTex([160, 150, 135], [3, 6], 15, 'kotak'), 0.85);
  silinder([3.2, 3.2, 8], [-8, 12, 4], BATU, kota, 0.1);
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; kotak([0.4, 0.4, 2.2], [-8 + Math.cos(a) * 1.35, 12 + Math.sin(a) * 1.35, 9.1], BATU, 0.05, kota); }
  silinder([3.4, 3.4, 0.4], [-8, 12, 10.4], polos([0.5, 0.45, 0.4], 0.8), kota, 0.05);
  kerucut(2.0, 0.05, 2.6, [-8, 12, 11.9], polos([0.2, 0.5, 0.55], 0.6), kota);
  const lg = new THREE.LatheGeometry([[0, -1.0], [0.6, -1.0], [0.52, -0.8], [0.42, -0.4], [0.32, -0.1], [0.15, 0], [0, 0]].map(([x, y]) => new THREE.Vector2(x, y)), 28); lg.rotateX(Math.PI / 2);
  pasang(new THREE.Mesh(lg, polos([0.85, 0.62, 0.22], 0.25, 0.85)), [-8, 12, 9.9], kota);
  bendera(kota, [-8, 12, 13.0], 'ARGATOON', 2.4);
  // pohon, bunga, lentera, sumur air mancur
  for (const [x, y, s, n] of [[-5, 9, 1, 1], [5, 13, 0.9, 2], [-4.5, -12, 1, 3], [4.5, -13, 0.9, 4], [-13, 2, 1.1, 5], [13, 1, 1, 6], [-3, 16, 0.8, 7], [-5.8, -5.8, 0.75, 8]]) pohon(kota, x, y, s, n);
  const rbg = acak(21), BUNGA = [[0.95, 0.3, 0.35], [0.98, 0.8, 0.25], [0.8, 0.45, 0.9], [1, 1, 1], [0.95, 0.55, 0.2]].map(c => polos(c, 0.6));
  for (let i = 0; i < 260; i++) { const x = rbg(-11, 11), y = rbg(-16, 16); if (Math.abs(x) < 7.5 && Math.abs(y) < 14) continue; bola([0.12, 0.12, 0.1], [x, y, 0.12], BUNGA[i % 5], kota).castShadow = false; }
  const LENTERA = [];
  for (const [x, y] of [[-5.5, 3], [5.5, 3], [-5.5, -9], [5.5, -9.5]]) {
    silinder([0.12, 0.12, 3], [x, y, 1.5], polos([0.1, 0.1, 0.12], 0.4, 0.7), kota, 0.01);
    kotak([0.42, 0.42, 0.5], [x, y, 3.25], new THREE.MeshStandardMaterial({ color: lin(1, 0.85, 0.6), emissive: lin(1, 0.65, 0.3), emissiveIntensity: 0.8, transparent: true, opacity: 0.55 }), 0.02, kota).castShadow = false;
    kerucut(0.34, 0.04, 0.28, [x, y, 3.64], polos([0.1, 0.1, 0.12], 0.4, 0.7), kota);
    api(kota, [x, y, 3.06], 0.7); LENTERA.push(lampu(kota, [x, y, 3.3], [1, 0.68, 0.36], 5, 9));
  }
  silinder([2.4, 2.4, 0.7], [0, 4, 0.35], bahan(ubinTex([150, 140, 125], [4, 1], 17, 'kotak')), kota, 0.08);
  const airM = new THREE.MeshStandardMaterial({ color: lin(0.25, 0.55, 0.8), roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.85 });
  const air = silinder([2.0, 2.0, 0.08], [0, 4, 0.66], airM, kota, 0.01);
  silinder([0.3, 0.3, 1.6], [0, 4, 0.8], polos([0.6, 0.58, 0.55], 0.7), kota, 0.05);
  // halaman panahan Nayla (barat daya): pagar dan papan sasaran
  for (let i = 0; i < 8; i++) kotak([0.12, 0.12, 1.1], [-1.4, -14 - i * 1.3, 0.55], polos([0.45, 0.3, 0.16], 0.7), 0.02, kota);
  kotak([0.1, 9.5, 0.12], [-1.4, -18.6, 0.9], polos([0.45, 0.3, 0.16], 0.7), 0.02, kota);
  const sasaran = grup([1, -24, 1.6], kota);
  [[0.95, 0.95, 0.9], [0.85, 0.15, 0.15], [0.95, 0.95, 0.9], [0.85, 0.15, 0.15], [0.98, 0.8, 0.2]].forEach((c, i) => silinder([1.6 - i * 0.3, 0.12 + i * 0.01, 1.6 - i * 0.3], [0, i * 0.012, 0], polos(c, 0.7), sasaran, 0.02, [R(0), 0, 0]));
  kotak([0.1, 0.4, 1.6], [1, -24.25, 0.8], polos([0.45, 0.3, 0.16], 0.7), 0.02, kota);

  // ============ RAKSASA ES (dibangun baru dari balok es)
  const ES = new THREE.MeshStandardMaterial({ color: lin(0.62, 0.82, 0.98), roughness: 0.12, metalness: 0.05, transparent: true, opacity: 0.93, emissive: lin(0.1, 0.25, 0.45), emissiveIntensity: 0.5 });
  const ES_T = new THREE.MeshStandardMaterial({ color: lin(0.35, 0.55, 0.85), roughness: 0.25, metalness: 0.1, emissive: lin(0.05, 0.12, 0.3), emissiveIntensity: 0.4 });
  const raksasa = grup([0, 70, 0]), rks = {};
  rks.pinggul = grup([0, 0, 4.2], raksasa);
  rks.kaki = [-1, 1].map(sx => { const k = grup([sx * 1.3, 0, 0], rks.pinggul); kotak([1.8, 1.8, 4.2], [0, 0, -2.1], ES, 0.2, k); kotak([2.2, 2.6, 0.8], [0, -0.3, -3.9], ES_T, 0.2, k); return k; });
  rks.badan = grup([0, 0, 0], rks.pinggul);
  kotak([5.2, 3.0, 4.4], [0, 0, 2.2], ES, 0.35, rks.badan); kotak([3.4, 0.4, 2.6], [0, -1.55, 2.4], ES_T, 0.2, rks.badan);
  for (let i = 0; i < 7; i++) { const a = i - 3; const o = kerucut(0.45, 0.02, 1.6 + Math.abs(3 - Math.abs(a)) * 0.35, [a * 0.75, 0.6, 4.6], ES, rks.badan); o.rotation.x = R(-10); }
  rks.lengan = [-1, 1].map(sx => { const b = grup([sx * 3.2, 0, 4.0], rks.badan); kotak([1.6, 1.6, 4.4], [0, 0, -2.0], ES, 0.25, b); kotak([2.0, 2.0, 1.4], [0, -0.1, -4.4], ES_T, 0.3, b); for (let j = 0; j < 3; j++) kerucut(0.3, 0.02, 1.0, [sx * 0.8, 0, -0.5 - j * 1.1], ES, b).rotation.y = sx * R(80); return b; });
  rks.kepala = grup([0, 0, 4.6], rks.badan);
  kotak([3.2, 2.8, 2.8], [0, 0, 1.4], ES, 0.3, rks.kepala);
  for (const sx of [-1, 1]) { kotak([1.4, 0.5, 0.45], [sx * 0.75, -1.45, 2.05], ES_T, 0.1, rks.kepala, [0, sx * R(-18), 0]); kotak([0.9, 0.5, 0.9], [sx * 1.25, -1.35, 0.7], ES_T, 0.15, rks.kepala); }
  const MATA_ES = new THREE.MeshStandardMaterial({ color: lin(0.5, 0.95, 1), emissive: lin(0.4, 0.9, 1), emissiveIntensity: 4 });
  const mataEs = [-1, 1].map(sx => { const o = kotak([0.7, 0.2, 0.32], [sx * 0.72, -1.42, 1.62], MATA_ES, 0.06, rks.kepala, [0, sx * R(-12), 0]); o.castShadow = false; return o; });
  const mulutEs = kotak([1.4, 0.3, 0.3], [0, -1.42, 0.65], polos([0.05, 0.12, 0.25], 0.4), 0.08, rks.kepala);
  for (let i = 0; i < 5; i++) kerucut(0.32, 0.02, 1.3 + (i === 2 ? 0.8 : 0), [-1.2 + i * 0.6, 0, 3.1], ES, rks.kepala);
  const retakM = new THREE.MeshBasicMaterial({ color: lin(1, 1, 1) }); const retak = grup([0, -1.56, 2.2], rks.badan); const rr2 = acak(41);
  for (let i = 0; i < 14; i++) { const o = kotak([0.06, 0.02, rr2(0.5, 1.4)], [rr2(-1.8, 1.8), 0, rr2(-1.6, 1.6)], retakM, 0, retak, [0, rr2(-1.2, 1.2), 0]); o.castShadow = false; }
  const rksL = lampu(raksasa, [0, -4, 9], [0.4, 0.8, 1], 30, 25);
  // napas beku: kabut putih-biru yang menyembur dari mulut
  const NAPAS = []; const kabutM = new THREE.MeshStandardMaterial({ color: lin(0.85, 0.93, 1), emissive: lin(0.4, 0.55, 0.7), emissiveIntensity: 0.4, transparent: true, opacity: 0.35, depthWrite: false });
  for (let i = 0; i < 40; i++) { const o = bola([1, 1, 1], [0, 0, 0], kabutM, M.scene); o.castShadow = false; NAPAS.push({ o, fase: i / 40, sisi: (rr2() - 0.5) * 2, naik: rr2(-0.5, 0.5) }); }
  // pecahan es saat raksasa hancur
  const PECAH = []; const pecahM = new THREE.MeshStandardMaterial({ color: lin(0.8, 0.92, 1), emissive: lin(0.6, 0.85, 1), emissiveIntensity: 1.2, roughness: 0.1, transparent: true, opacity: 0.95 });
  for (let i = 0; i < 260; i++) { const s = rr2(0.15, 0.6); const o = kotak([s, s, s], [0, 0, 0], pecahM, 0.02, M.scene); o.castShadow = false; PECAH.push({ o, x0: rr2(-2.6, 2.6), y0: rr2(-1.5, 1.5), z0: rr2(1, 12), vx: rr2(-4, 4), vy: rr2(-6, 2), vz: rr2(1, 7), spin: rr2(1, 6) }); }

  // salju turun (partikel)
  const NS = 2600, sp = new Float32Array(NS * 3), sasal = []; const rs = acak(55);
  for (let i = 0; i < NS; i++) sasal.push([rs(-26, 26), rs(-30, 30), rs(0, 22), rs(0.8, 1.6), rs(0, 6)]);
  const saljuG = new THREE.BufferGeometry(); saljuG.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  const salju = new THREE.Points(saljuG, new THREE.PointsMaterial({ color: 0xffffff, size: 0.09, transparent: true, opacity: 0.9, depthWrite: false })); M.scene.add(salju);

  // ============ RUMAH ARGA dalam (x = 60)
  const rmh = grup([60, 0, 0]);
  const KAYU_D = bahan(kayuTex([150, 105, 70], [1, 3]), 0.85);
  kotak([12, 10, 0.1], [0, 0, -0.05], bahan(kayuTex([120, 80, 50], [4, 4], 8), 0.6), 0.01, rmh);
  kotak([12, 0.2, 5.5], [0, 2.8, 2.75], KAYU_D, 0.02, rmh); kotak([0.2, 9, 5.5], [-4.5, -1.5, 2.75], KAYU_D, 0.02, rmh); kotak([0.2, 9, 5.5], [5.5, -1.5, 2.75], KAYU_D, 0.02, rmh);
  for (const x of [-3, 0, 3]) kotak([0.25, 0.25, 5.5], [x, 2.65, 2.75], polos([0.35, 0.22, 0.12], 0.7), 0.02, rmh);
  kotak([2.0, 0.1, 1.6], [-1.6, 2.68, 2.8], menyala([0.95, 0.97, 1], 0.9), 0.01, rmh);
  for (const dx of [-1.02, 0, 1.02]) kotak([0.1, 0.16, 1.7], [-1.6 + dx, 2.66, 2.8], polos([0.35, 0.22, 0.12], 0.6), 0.01, rmh);
  const jendelaL = lampu(rmh, [-1.6, 2.0, 2.8], [0.95, 0.97, 1], 5, 9);
  // perapian batu dengan api (sumber cahaya hangat yang terlihat)
  kotak([2.2, 0.9, 1.4], [3.2, 2.4, 0.7], bahan(ubinTex([140, 120, 100], [2, 1], 31, 'kotak')), 0.05, rmh);
  kotak([1.2, 0.3, 0.7], [3.2, 1.95, 0.6], polos([0.05, 0.03, 0.03], 0.9), 0.02, rmh);
  for (const dx of [-0.25, 0.05, 0.3]) api(rmh, [3.2 + dx, 2.05, 0.35], 0.8);
  kotak([2.4, 1.0, 0.15], [3.2, 2.4, 1.48], polos([0.4, 0.25, 0.14], 0.6), 0.03, rmh);
  const perapianL = lampu(rmh, [3.2, 1.6, 0.8], [1, 0.55, 0.22], 8, 9);
  // ayunan bayi
  const ayun = grup([-0.6, 0.6, 0], rmh);
  kotak([1.3, 0.8, 0.12], [0, 0, 0.12], polos([0.5, 0.32, 0.18], 0.6), 0.04, ayun);
  const box = grup([0, 0, 0.75], ayun);
  kotak([1.2, 0.75, 0.45], [0, 0, 0], polos([0.75, 0.55, 0.35], 0.6), 0.1, box);
  kotak([1.05, 0.62, 0.12], [0, 0, 0.2], kain([0.95, 0.92, 0.85]), 0.06, box);
  for (const sx of [-1, 1]) kotak([0.08, 0.08, 0.85], [sx * 0.6, 0, -0.35], polos([0.5, 0.32, 0.18], 0.6), 0.02, ayun);
  // bayi (aset baru): selimut, kepala kecil dengan wajah gambar sendiri, tangan kecil
  const bayiG = grup([0.1, 0, 0.32], box);
  const wajahBayi = (nangis) => kanvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#c98f6a'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2a1812'; g.lineWidth = 8; g.lineCap = 'round';
    for (const sx of [-1, 1]) { g.beginPath(); g.arc(128 + sx * 50, 110, 20, nangis ? Math.PI * 1.15 : 0.15, nangis ? Math.PI * 1.85 : Math.PI - 0.15); g.stroke(); }
    if (nangis) { g.fillStyle = '#6b1d1d'; g.beginPath(); g.ellipse(128, 175, 28, 22, 0, 0, 6.3); g.fill(); g.fillStyle = '#9fd3ff'; for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(128 + sx * 62, 140, 6, 12, 0, 0, 6.3); g.fill(); } }
    else { g.beginPath(); g.arc(128, 160, 16, 0.2, Math.PI - 0.2); g.stroke(); }
    g.fillStyle = 'rgba(230,120,110,0.4)'; for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(128 + sx * 72, 150, 20, 12, 0, 0, 6.3); g.fill(); }
  });
  const WB = [wajahBayi(true), wajahBayi(false)];
  const kepalaBayi = new THREE.MeshStandardMaterial({ color: lin(1, 1, 1), map: WB[0], roughness: 0.6 });
  const kb = kotak([0.32, 0.3, 0.3], [-0.32, 0, 0.12], [polos([0.66, 0.42, 0.3]), polos([0.66, 0.42, 0.3]), polos([0.66, 0.42, 0.3]), polos([0.66, 0.42, 0.3]), kepalaBayi, polos([0.66, 0.42, 0.3])], 0.08, bayiG);
  kb.rotation.set(0, R(-90), R(-90));
  kotak([0.55, 0.42, 0.22], [0.1, 0, 0.08], kain([0.85, 0.9, 1]), 0.1, bayiG);
  const tanganBayi = grup([-0.05, -0.05, 0.25], bayiG);
  kotak([0.1, 0.1, 0.16], [0, 0, 0.06], polos([0.66, 0.42, 0.3]), 0.04, tanganBayi);
  const sihirBayiM = new THREE.MeshStandardMaterial({ color: lin(0.8, 0.5, 1), emissive: lin(0.8, 0.5, 1), emissiveIntensity: 3, transparent: true, opacity: 0.9 });
  const sihirBayi = bola([0.07, 0.07, 0.07], [0, 0, 0.2], sihirBayiM, tanganBayi); sihirBayi.castShadow = false;
  const sihirBayiL = lampu(tanganBayi, [0, -0.1, 0.25], [0.8, 0.5, 1], 0, 3);
  // meja, kursi, rak dan papan nama
  kotak([1.6, 0.9, 0.08], [1.4, -1.0, 0.85], polos([0.45, 0.28, 0.15], 0.6), 0.02, rmh);
  for (const [dx, dy] of [[-0.7, -0.35], [0.7, -0.35], [-0.7, 0.35], [0.7, 0.35]]) kotak([0.08, 0.08, 0.85], [1.4 + dx, -1.0 + dy, 0.42], polos([0.35, 0.22, 0.12], 0.6), 0.01, rmh);
  kotak([1.3, 0.5, 0.45], [-2.6, -0.6, 0.23], polos([0.45, 0.28, 0.15], 0.6), 0.03, rmh);
  kotak([2.4, 0.35, 0.08], [-2.9, 2.55, 3.6], polos([0.4, 0.25, 0.14], 0.6), 0.02, rmh);
  [[0.85, 0.2, 0.2], [0.2, 0.6, 0.3], [0.2, 0.4, 0.85], [0.6, 0.6, 0.6]].forEach((c, i) => silinder([0.18, 0.18, 0.32], [-3.8 + i * 0.6, 2.55, 3.82], new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 0.5, transparent: true, opacity: 0.85 }), rmh, 0.05));
  papan('ARGATOON', '#24355e', '#ffd45a', [1.6, 0.04, 0.5], [0.0, 2.68, 4.3], rmh, [0, 0, 0], 160);
  silinder([0.03, 0.03, 1.0], [0.4, 0.2, 5.0], polos([0.1, 0.08, 0.07], 0.4, 0.7), rmh, 0.005);
  kotak([0.36, 0.36, 0.44], [0.4, 0.2, 4.3], new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.5), emissive: lin(1, 0.62, 0.3), emissiveIntensity: 0.9, transparent: true, opacity: 0.55 }), 0.02, rmh).castShadow = false;
  api(rmh, [0.4, 0.2, 4.15], 0.6); lampu(rmh, [0.4, 0.2, 4.3], [1, 0.68, 0.36], 5, 9);

  // ============ KELAS SEKOLAH SIHIR (x = 120)
  const kls = grup([120, 0, 0]);
  kotak([14, 14, 0.1], [0, 0, -0.05], bahan(ubinTex([120, 100, 80], [6, 6], 41, 'kotak'), 0.7), 0.01, kls);
  const DK = polos([0.82, 0.76, 0.9], 0.9);
  kotak([14, 0.2, 6], [0, 4.5, 3], DK, 0.02, kls); kotak([0.2, 14, 6], [-5.5, 0, 3], DK, 0.02, kls); kotak([0.2, 14, 6], [6.5, 0, 3], DK, 0.02, kls);
  const papanTulis = kanvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = '#1f3d2e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7a5530'; g.lineWidth = 26; g.strokeRect(0, 0, w, h);
    g.fillStyle = '#f2f2e8'; g.font = "bold 64px Georgia, serif"; g.textAlign = 'center'; g.fillText('UJIAN SIHIR', w / 2, 90);
    g.font = "44px Georgia, serif"; g.textAlign = 'left';
    [['DODI', '90', '#ff8c42'], ['LALA', '85', '#c77dff'], ['RAKA', '95', '#4cc9f0'], ['SITI', '88', '#90e0a0'], ['ARGA', '0', '#cccccc']].forEach(([n, s, c], i) => {
      g.fillStyle = c; g.beginPath(); g.arc(150, 160 + i * 66, 18, 0, 6.3); g.fill(); g.fillStyle = '#f2f2e8'; g.fillText(n, 200, 175 + i * 66); g.fillText(s, 520, 175 + i * 66);
    });
    g.strokeStyle = '#ff6060'; g.lineWidth = 6; g.beginPath(); g.ellipse(545, 158 + 4 * 66, 50, 34, 0, 0, 6.3); g.stroke();
  }, [1, 1]);
  const pt = new THREE.PlaneGeometry(4.4, 2.2); pt.rotateX(Math.PI / 2);
  pasang(new THREE.Mesh(pt, new THREE.MeshStandardMaterial({ map: papanTulis, roughness: 0.8 })), [0, 4.38, 2.9], kls);
  papan('SEKOLAH SIHIR ARGATOON', '#3d2260', '#ffd45a', [3.6, 0.05, 0.5], [0, 4.38, 4.6], kls, [0, 0, 0], 120);
  for (const x of [-4, 5]) { kotak([1.6, 0.1, 2.0], [x, 4.38, 3.0], menyala([0.9, 0.95, 1], 0.8), 0.01, kls); lampu(kls, [x, 3.6, 3.0], [0.95, 0.97, 1], 5, 10); }
  const MEJA = polos([0.5, 0.32, 0.18], 0.6);
  const MEJA_POS = [];
  for (let r_ = 0; r_ < 3; r_++) for (let c = 0; c < 3; c++) {
    const x = -2.6 + c * 2.6, y = 1.8 - r_ * 2.4; MEJA_POS.push([x, y]);
    kotak([1.4, 0.7, 0.08], [x, y, 0.9], MEJA, 0.02, kls);
    for (const [dx, dy] of [[-0.6, -0.28], [0.6, -0.28], [-0.6, 0.28], [0.6, 0.28]]) kotak([0.07, 0.07, 0.9], [x + dx, y + dy, 0.45], MEJA, 0.01, kls);
    kotak([0.7, 0.6, 0.06], [x, y - 0.75, 0.55], MEJA, 0.02, kls);
  }
  silinder([0.03, 0.03, 1.0], [0, 0, 5.6], polos([0.1, 0.08, 0.07], 0.4, 0.7), kls, 0.005);
  kotak([0.4, 0.4, 0.5], [0, 0, 4.85], new THREE.MeshStandardMaterial({ color: lin(1, 0.8, 0.5), emissive: lin(1, 0.62, 0.3), emissiveIntensity: 0.9, transparent: true, opacity: 0.55 }), 0.02, kls).castShadow = false;
  api(kls, [0, 0, 4.68], 0.7); lampu(kls, [0, 0, 4.8], [1, 0.7, 0.4], 6, 12);

  // ---------------------------------------------------------------- tokoh
  const P = (nama, id, posisi, putar, pakaian) => buatTokoh(nama, { id, posisi, putar, pakaian });
  // kota
  const arga = P('arga', 'arga', [1.8, -2.4], 180, BAJU.arga());
  const abah = P('abah', 'abah', [-1.5, -1.0], 0, BAJU.abah());
  const bunda = P('bunda', 'bunda', [3.5, 6.5], 0, BAJU.bunda());
  const nayla = P('nayla', 'nayla', [1.0, -13.2], 0, BAJU.nayla());
  const WARGA_W = [[0.7, 0.2, 0.2], [0.2, 0.55, 0.3], [0.25, 0.35, 0.75], [0.85, 0.6, 0.15], [0.55, 0.25, 0.65]];
  const warga = [['pakrt', 'w_pakrt', [-3, 7.5], 0, BAJU.warga(WARGA_W[0])], ['busri', 'w_busri', [-1.2, 9], 10, BAJU.warga(WARGA_W[1], true)], ['buwati', 'w_buwati', [1.5, 8.4], -10, BAJU.warga(WARGA_W[2], true)],
    ['nenek', 'w_nenek', [3.6, 9.6], -20, BAJU.warga(WARGA_W[3], true)], ['dodi', 'w_dodi', [-4.6, 9.8], 20, BAJU.warga(WARGA_W[4])]].map(a => P(...a));
  const WARNA_W = [[1, 0.25, 0.15], [0.3, 1, 0.4], [0.3, 0.6, 1], [1, 0.8, 0.2], [0.8, 0.35, 1]];
  const sihirW = warga.map((w, i) => sihirTangan(w, 1, WARNA_W[i]));
  const beku = P('busri', 'w_beku', [3.2, 2.6], -150, BAJU.warga([0.7, 0.4, 0.5], true));   // warga yang membeku (s25)
  const esOrang = kotak([1.9, 1.2, 2.9], [3.2, 2.6, 1.45], new THREE.MeshStandardMaterial({ color: lin(0.7, 0.88, 1), roughness: 0.1, transparent: true, opacity: 0.55, emissive: lin(0.2, 0.35, 0.5), emissiveIntensity: 0.4 }), 0.15, M.scene);
  const esBunda = kotak([1.4, 1.0, 0.1], [0, 0, 0], new THREE.MeshStandardMaterial({ color: lin(0.75, 0.9, 1), roughness: 0.1, transparent: true, opacity: 0.7 }), 0.1, M.scene);
  // rumah
  const abahR = P('abah', 'abah_r', [61.6, 0.4], -30, BAJU.abah()), bundaR = P('bunda', 'bunda_r', [57.7, -0.6], 40, BAJU.bunda());
  const naylaR = P('nayla', 'nayla_r', [58.4, 1.0], 20, BAJU.nayla()), anakR = P('lala', 'lala_r', [57.0, -1.6], 0, BAJU.murid([0.9, 0.6, 0.2]));
  // kelas
  const WARNA_M = [[0.9, 0.45, 0.15], [0.6, 0.35, 0.85], [0.2, 0.6, 0.85], [0.35, 0.7, 0.4], [0.85, 0.3, 0.4]];
  const muridNama = ['dodi', 'lala', 'dodi', 'lala', 'dodi'];
  const murid = MEJA_POS.slice(0, 5).map(([x, y], i) => P(muridNama[i], 'm' + i, [120 + x, y - 0.75], 180, BAJU.murid(WARNA_M[i])));
  const sihirM = murid.map((m, i) => sihirTangan(m, i % 2, WARNA_M[i].map(v => Math.min(1, v * 1.3))));
  const argaK = P('arga', 'arga_k', [120 + 2.6, -3.0 - 0.75], 180, BAJU.arga());

  // sihir keluarga
  const sihirAbah = sihirTangan(abah, 0, [1, 0.25, 0.1]), sihirBunda = sihirTangan(bunda, 1, [0.3, 1, 0.45]), sihirNayla = sihirTangan(nayla, 0, [0.3, 0.6, 1]);
  const sihirArga = sihirTangan(arga, 1, [1, 1, 1]);
  const sihirAbahR = sihirTangan(abahR, 0, [1, 0.25, 0.1]), sihirBundaR = sihirTangan(bundaR, 1, [0.3, 1, 0.45]);
  const apiAbahR = api(rmh, [0, 0, 0], 1.0), apiAbah = api(kota, [0, 0, 0], 1.0);
  const tanganAbahR = grup([0, -0.05, -0.6], abahR.siku[0]), tanganAbah = grup([0, -0.05, -0.6], abah.siku[0]);
  // aura pelangi di sekeliling Arga
  const auraM = new THREE.MeshBasicMaterial({ color: lin(1, 1, 1), transparent: true, opacity: 0, depthWrite: false, side: THREE.BackSide });
  const aura = bola([1.3, 1.0, 1.9], [0, 0, 1.6], auraM, arga.root); aura.castShadow = false;
  const auraL = lampu(arga.root, [0, -1.2, 2.0], [1, 1, 1], 0, 10);
  // busur dan panah angin Nayla
  const busurN = grup([0, 0, -0.47], nayla.siku[0]);
  for (const sy of [1, -1]) { const o = kotak([0.05, 0.75, 0.05], [0, -0.35 * sy, 0.1], polos([0.4, 0.22, 0.1], 0.5), 0.015, busurN); o.rotation.x = sy * R(20); }
  const panahG = grup([0, 0, 0], M.scene); const PANAH_M = new THREE.MeshStandardMaterial({ color: lin(0.5, 0.8, 1), emissive: lin(0.4, 0.75, 1), emissiveIntensity: 3 });
  silinder([0.05, 0.05, 1.0], [0, 0, 0], PANAH_M, panahG, 0.01); kerucut(0.09, 0, 0.2, [0, 0, 0.6], PANAH_M, panahG);
  const jejak = []; for (let i = 0; i < 14; i++) { const o = bola([0.12, 0.12, 0.12], [0, 0, 0], new THREE.MeshBasicMaterial({ color: lin(0.5, 0.8, 1), transparent: true, opacity: 0.6 - i * 0.04, depthWrite: false }), M.scene); o.castShadow = false; jejak.push(o); }
  const panahL = lampu(panahG, [0, 0, 0], [0.4, 0.7, 1], 5, 6);
  // bola sihir warga yang terbang ke raksasa (s22)
  const ORB = WARNA_W.map(c => { const m = new THREE.MeshStandardMaterial({ color: lin(...c), emissive: lin(...c), emissiveIntensity: 3 }); const o = bola([0.3, 0.3, 0.3], [0, 0, 0], m, M.scene); o.castShadow = false; return { o, m, c }; });
  // aliran warna ke tubuh Arga (s39)
  const ALIR = [[1, 0.25, 0.1], [0.3, 1, 0.45], [0.3, 0.6, 1]].map(c => [0, 1, 2, 3, 4, 5].map(() => { const o = bola([0.09, 0.09, 0.09], [0, 0, 0], new THREE.MeshBasicMaterial({ color: lin(...c) }), M.scene); o.castShadow = false; return o; }));

  // ---------------------------------------------------------------- gerak per shot
  const f = F;
  // s01: warga di alun-alun menyalakan sihir warna di telapak tangan
  warga.forEach((w, i) => { w.gerak.lengan_ke(1, f.s01[0] + 5 + i * 6, f.s01[0] + 20 + i * 6, { bahu_x: -80, bahu_y: 6, siku: -55 }).toleh(f.s01[0], f.s01[0] + 20, { x: -10 }); });
  // s03: Abah menyalakan api di tangan (rumah); s04: Bunda menyembuhkan lutut anak; s06: keluarga melihat bayi
  abahR.gerak.lengan_ke(0, f.s03[0] + 10, f.s03[0] + 30, { bahu_x: -75, bahu_y: 8, siku: -70 }).toleh(f.s03[0] + 10, f.s03[0] + 30, { z: 10, x: -14 });
  anakR.gerak.duduk_di(0, 0, 0.45);
  bundaR.gerak.lengan_ke(1, f.s04[0] + 8, f.s04[0] + 28, { bahu_x: -55, bahu_y: -10, siku: -20 }).toleh(f.s04[0], f.s04[0] + 15, { x: -22, z: -10 });
  // s06: keluarga mengelilingi ayunan bayi Arga
  abahR.gerak.pindah(f.s06[0], f.s06[0], [60.5, 1.4]).putar_ke(f.s06[0], f.s06[0], 20).lengan_ke(0, f.s06[0], f.s06[0], { bahu_x: -6, siku: -10 }).toleh(f.s06[0], f.s06[0] + 1, { x: -28, z: 0 });
  bundaR.gerak.pindah(f.s06[0], f.s06[0], [58.3, 1.4]).putar_ke(f.s06[0], f.s06[0], -20).lengan_ke(1, f.s06[0], f.s06[0], { bahu_x: -6, siku: -10 }).toleh(f.s06[0], f.s06[0] + 1, { x: -30, z: 0 });
  naylaR.gerak.pindah(f.s06[0], f.s06[0], [59.4, 1.85]).putar_ke(f.s06[0], f.s06[0], 0).toleh(f.s06[0], f.s06[0] + 1, { x: -25 });
  // s05: Nayla memanah di halaman
  nayla.gerak.lengan_ke(0, f.s05[0] + 2, f.s05[0] + 14, { bahu_x: -90, bahu_y: 0, siku: 0 }).lengan_ke(1, f.s05[0] + 8, f.s05[0] + 24, { bahu_x: 80, bahu_y: 0, siku: -150 }).lengan_ke(1, f.s05[0] + 50, f.s05[0] + 56, { bahu_x: -6, siku: -10 });
  // s07-s09: Arga mencoba sihir di depan rumah, tidak ada apa-apa
  arga.gerak.lengan_ke(1, f.s07[0], f.s07[0] + 10, { bahu_x: -80, bahu_y: 6, siku: -60 }).toleh(f.s07[0], f.s07[0] + 8, { x: -20, z: 12 });
  arga.gerak.lengan_ke(1, f.s08[0], f.s08[0] + 6, { bahu_x: -120, bahu_y: 20, siku: -20 }).lengan_ke(1, f.s08[0] + 10, f.s08[0] + 16, { bahu_x: -60, bahu_y: -10, siku: -30 });
  arga.gerak.lengan_ke(1, f.s09[0], f.s09[0] + 12, { bahu_x: -6, siku: -10 }).toleh(f.s09[0], f.s09[0] + 14, { x: -18, z: 0 });
  // kelas: murid menoleh dan menertawakan Arga (s11), Arga menunduk; s12 ujian; s46 murid bersorak
  argaK.gerak.duduk_di(0, 0, 0.55).toleh(0, 0, { x: -8 });
  murid.forEach((m, i) => {
    m.gerak.duduk_di(0, 0, 0.55);
    const [mx, my] = MEJA_POS[i]; let sd = Math.atan2(2.6 - mx, -(-3.75 - (my - 0.75))) * 180 / Math.PI; if (sd < 0) sd += 360;
    m.gerak.putar_ke(f.s11[0] + i * 3, f.s11[0] + 12 + i * 3, sd);
    for (let a = 0; a < 3; a++) m.gerak.angguk(f.s11[0] + 20 + a * 12 + i * 2, 8, 10);
    m.gerak.putar_ke(f.s12[0], f.s12[0] + 1, 180).toleh(f.s12[0], f.s12[0] + 1, { z: 0 }).lengan_ke(i % 2, f.s12[0] + 5, f.s12[0] + 20, { bahu_x: -80, bahu_y: 6, siku: -55 });
    // s46: semua berdiri bersorak mengelilingi Arga
    m.gerak.berdiri(f.s46[0], f.s46[0] + 1).pindah(f.s46[0], f.s46[0], [120 + [-1.3, 1.3, -2.5, 2.5, 0.0][i], [3.1, 3.1, 2.7, 2.7, 3.75][i]]).putar_ke(f.s46[0], f.s46[0], [15, -15, 25, -25, 0][i]);
    m.gerak.lengan_ke(0, f.s46[0] + 4, f.s46[0] + 14, { bahu_x: -165, bahu_y: 8, siku: -10 }).lengan_ke(1, f.s46[0] + 8, f.s46[0] + 18, { bahu_x: -165, bahu_y: -8, siku: -10 });
    for (let a = 0; a < 5; a++) m.gerak.angguk(f.s46[0] + 10 + a * 16 + i * 3, 10, 12);
  });
  argaK.gerak.toleh(f.s11[0] + 25, f.s11[0] + 40, { x: -25, z: 0 });
  argaK.gerak.berdiri(f.s46[0], f.s46[0] + 1).pindah(f.s46[0], f.s46[0], [120, 2.9]).putar_ke(f.s46[0], f.s46[0], 0).toleh(f.s46[0], f.s46[0] + 1, { x: -4 }).lengan_ke(1, f.s46[0] + 20, f.s46[0] + 34, { bahu_x: -80, bahu_y: 6, siku: -60 });
  // s13-s15: malam, Arga dan Abah duduk di teras
  arga.gerak.pindah(f.s13[0], f.s13[0], [0.55, -3.8]).putar_ke(f.s13[0], f.s13[0], 180).duduk_di(f.s13[0], f.s13[0] + 1, 0.3).toleh(f.s13[0], f.s13[0] + 1, { z: 35, x: 5 });
  abah.gerak.pindah(f.s13[0], f.s13[0], [-0.55, -3.8]).putar_ke(f.s13[0], f.s13[0], 180).duduk_di(f.s13[0], f.s13[0] + 1, 0.3).toleh(f.s13[0], f.s13[0] + 1, { z: -10, x: -6 });
  abah.gerak.toleh(f.s14[0], f.s14[0] + 10, { z: -35, x: 0 }).gestur(1, [f.s14[0] + 30, f.s14[0] + 70], 14);
  arga.gerak.toleh(f.s15[0], f.s15[0] + 12, { z: -20, x: -22 });
  // s16: warga menengadah melihat salju; s21-22: warga maju dan menembakkan sihir
  warga.forEach((w, i) => {
    w.gerak.lengan_ke(1, f.s16[0], f.s16[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s16[0], f.s16[0] + 12 + i * 3, { x: 30, z: -15 + i * 8 });
    w.gerak.pindah(f.s21[0], f.s21[0], [-4 + i * 2, -1.5 + (i % 2) * 0.8]).putar_ke(f.s21[0], f.s21[0], 180).toleh(f.s21[0], f.s21[0] + 1, { x: 10, z: 0 });
    w.gerak.jalan(f.s21[0], f.s21[1], null, [-4 + i * 2, 1.5 + (i % 2) * 0.8]);
    w.gerak.lengan_ke(1, f.s22[0], f.s22[0] + 8, { bahu_x: -95, bahu_y: 6, siku: -15 });
  });
  // giant s29+: warga tidak terlihat. Keluarga di depan rumah untuk s23-s47
  abah.gerak.berdiri(f.s16[0], f.s16[0] + 1).pindah(f.s23[0], f.s23[0], [-2.4, -1.2]).putar_ke(f.s23[0], f.s23[0], 180).toleh(f.s23[0], f.s23[0] + 1, { x: 18, z: 0 });
  abah.gerak.lengan_ke(0, f.s23[0] + 4, f.s23[0] + 16, { bahu_x: -150, bahu_y: 10, siku: -15 });
  abah.gerak.lengan_ke(0, f.s24[0] + 30, f.s24[0] + 45, { bahu_x: -60, bahu_y: 10, siku: -30 }).toleh(f.s24[0] + 30, f.s24[0] + 45, { x: -10 });
  bunda.gerak.pindah(f.s25[0], f.s25[0], [3.2, 1.2]).putar_ke(f.s25[0], f.s25[0], 180).lengan_ke(1, f.s25[0] + 4, f.s25[0] + 16, { bahu_x: -80, bahu_y: -6, siku: -15 }).toleh(f.s25[0], f.s25[0] + 1, { x: 5 });
  bunda.gerak.toleh(f.s26[0] + 20, f.s26[0] + 35, { x: -25, z: 15 });
  nayla.gerak.pindah(f.s27[0], f.s27[0], [1.8, -0.6]).putar_ke(f.s27[0], f.s27[0], 180).lengan_ke(0, f.s27[0], f.s27[0] + 6, { bahu_x: -125, bahu_y: 0, siku: 0 }).lengan_ke(1, f.s27[0] + 4, f.s27[0] + 14, { bahu_x: 60, bahu_y: 0, siku: -150 }).toleh(f.s27[0], f.s27[0] + 1, { x: 28 });
  nayla.gerak.lengan_ke(1, f.s27[0] + 40, f.s27[0] + 46, { bahu_x: -40, siku: -20 });
  // s31: keluarga terjatuh di depan pintu
  const jatuh = (r, pos, putar, d) => r.gerak.pindah(f.s31[0], f.s31[0], pos).putar_ke(f.s31[0], f.s31[0], putar).lengan_ke(0, f.s31[0], f.s31[0] + 1, { bahu_x: -30, siku: -40 }).lengan_ke(1, f.s31[0], f.s31[0] + 1, { bahu_x: -30, siku: -40 }).duduk_di(f.s31[0] + 4 + d, f.s31[0] + 20 + d, 0.18).toleh(f.s31[0] + 4 + d, f.s31[0] + 22 + d, { x: -18, z: 0 });
  jatuh(abah, [-1.9, -2.3], 170, 0); jatuh(bunda, [-0.7, -2.5], 180, 6); jatuh(nayla, [1.3, -2.3], 190, 12);
  for (const r of [abah, bunda, nayla]) r.gerak.toleh(f.s32[0], f.s32[0] + 10, { x: 28, z: 0 });
  // s34: Arga melangkah ke depan keluarga
  arga.gerak.berdiri(f.s16[0], f.s16[0] + 1).pindah(f.s31[0], f.s31[0], [0.3, -3.4]).putar_ke(f.s31[0], f.s31[0], 180).lengan_ke(1, f.s31[0], f.s31[0] + 1, { bahu_x: -6, siku: -10 });
  arga.gerak.jalan(f.s34[0], f.s34[0] + 40, [0.3, -3.4], [0.2, -1.3]).toleh(f.s34[0], f.s34[0] + 1, { x: 25, z: 0 });
  arga.gerak.lengan_ke(0, f.s34[0] + 40, f.s34[0] + 52, { bahu_x: -10, bahu_y: 35, siku: -10 }).lengan_ke(1, f.s34[0] + 40, f.s34[0] + 52, { bahu_x: -10, bahu_y: -35, siku: -10 });
  // s36-s38: keluarga berdiri di belakang Arga, menaruh tangan di pundak dan punggung
  abah.gerak.berdiri(f.s36[0], f.s36[0] + 1).pindah(f.s36[0], f.s36[0], [0.95, -2.35]).putar_ke(f.s36[0], f.s36[0], 180).toleh(f.s36[0], f.s36[0] + 1, { x: 10, z: 0 }).lengan_ke(1, f.s36[0] + 2, f.s36[0] + 16, { bahu_x: -70, bahu_y: 30, siku: -20 });
  bunda.gerak.berdiri(f.s37[0], f.s37[0] + 1).pindah(f.s37[0], f.s37[0], [-0.55, -2.35]).putar_ke(f.s37[0], f.s37[0], 180).toleh(f.s37[0], f.s37[0] + 1, { x: 10, z: 0 }).lengan_ke(0, f.s37[0] + 2, f.s37[0] + 16, { bahu_x: -70, bahu_y: -30, siku: -20 });
  nayla.gerak.berdiri(f.s38[0], f.s38[0] + 1).pindah(f.s38[0], f.s38[0], [0.2, -2.6]).putar_ke(f.s38[0], f.s38[0], 180).toleh(f.s38[0], f.s38[0] + 1, { x: 10, z: 0 }).lengan_ke(0, f.s38[0] + 2, f.s38[0] + 16, { bahu_x: -60, bahu_y: 0, siku: -20 });
  for (const r of [bunda, nayla]) r.gerak.berdiri(f.s36[0], f.s36[0] + 1).pindah(f.s36[0], f.s36[0], r === bunda ? [-0.55, -2.35] : [0.2, -2.6]).putar_ke(f.s36[0], f.s36[0], 180);
  // s40-s42: Arga mengangkat telapak tangan bercahaya; s43: melompat dan memukul
  arga.gerak.lengan_ke(1, f.s41[0], f.s41[0] + 12, { bahu_x: -90, bahu_y: 6, siku: -75 }).toleh(f.s41[0], f.s41[0] + 12, { x: 5, z: 0 });
  arga.gerak.lengan_ke(1, f.s43[0] + 10, f.s43[0] + 22, { bahu_x: -150, bahu_y: 6, siku: -10 }).lengan_ke(0, f.s43[0] + 10, f.s43[0] + 22, { bahu_x: 40, bahu_y: 30, siku: -20 });
  arga.gerak.lengan_ke(1, f.s45[0], f.s45[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(0, f.s45[0], f.s45[0] + 1, { bahu_x: -6, siku: -10 });
  // s45: pagi, keluarga memeluk Arga (berdiri berdekatan, angguk)
  for (const [r, pos, put] of [[abah, [1.1, -1.9], 220], [bunda, [-0.9, -1.9], 140], [nayla, [0.1, -0.2], 0]]) r.gerak.pindah(f.s45[0], f.s45[0], pos).putar_ke(f.s45[0], f.s45[0], put).lengan_ke(0, f.s45[0], f.s45[0] + 10, { bahu_x: -60, bahu_y: 20, siku: -40 }).lengan_ke(1, f.s45[0], f.s45[0] + 10, { bahu_x: -60, bahu_y: -20, siku: -40 }).toleh(f.s45[0], f.s45[0] + 1, { x: -5 });
  arga.gerak.pindah(f.s45[0], f.s45[0], [0.1, -1.3]).putar_ke(f.s45[0], f.s45[0], 180).toleh(f.s45[0] + 20, f.s45[0] + 40, { x: 10, z: 30 });
  // s47: keluarga berdiri bersama di alun-alun, Arga di tengah
  for (const [r, pos, put] of [[arga, [0, 8.6], 180], [abah, [-1.3, 8.0], 170], [bunda, [1.3, 8.0], 190], [nayla, [2.6, 7.6], 195]]) r.gerak.pindah(f.s47[0], f.s47[0], pos).putar_ke(f.s47[0], f.s47[0], put).lengan_ke(0, f.s47[0], f.s47[0] + 1, { bahu_x: -6, siku: -10 }).lengan_ke(1, f.s47[0], f.s47[0] + 1, { bahu_x: -6, siku: -10 }).toleh(f.s47[0], f.s47[0] + 1, { x: 0, z: 0 });
  arga.gerak.lengan_ke(1, f.s47[0] + 20, f.s47[0] + 36, { bahu_x: -165, bahu_y: 6, siku: -10 });
  abah.gerak.lengan_ke(0, f.s47[0] + 26, f.s47[0] + 40, { bahu_x: -60, bahu_y: 30, siku: -20 });

  // ---------------------------------------------------------------- jalur raksasa (posisi, putar, lengan, kepala)
  function rksDi(fr) {
    const k = shotDi(fr); let pos = [0, 70, 0], putar = 0, langkah = 0, lengan = 0, kepalaZ = 0, tampak = false;
    const jalanAntara = (a, b, p0, p1) => { const t = t01(fr, a, b); pos = [lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t), lerp(p0[2], p1[2], t)]; langkah = Math.sin((fr - a) / 22 * Math.PI) * 18 * (t < 1 ? 1 : 0); };
    if (fr >= f.s17[0] && fr < f.s44[1]) tampak = true;
    if (fr < f.s18[0]) jalanAntara(f.s17[0], f.s17[1], [4, 76, 0], [3, 66, 0]);
    else if (fr <= f.s19[1]) jalanAntara(f.s18[0], f.s19[1], [3, 34, 0], [2, 17, 0]);
    else { pos = [2, 15.5, 0]; jalanAntara(f.s20[0], f.s29[1], [2, 17, 0], [0.5, 12.5, 0]); }
    if (fr >= f.s30[0]) { pos = [0.5, 11.5, 0]; langkah = 0; kepalaZ = -18 * hl(t01(fr, f.s30[0] + 5, f.s30[0] + 40)); }
    if (fr >= f.s32[0]) lengan = hl(t01(fr, f.s32[0] + 4, f.s32[0] + 40));
    if (fr >= f.s44[0]) lengan = 1;
    return { pos, putar, langkah, lengan, kepalaZ, tampak };
  }

  // ---------------------------------------------------------------- kamera per shot: [awal pos, sasaran, lensa, akhir pos, akhir sasaran]
  const K = {
    s01: [[1.5, -0.5, 3.0], [-0.5, 8.6, 1.9], 26, [1.2, 1.5, 2.8], [-0.5, 8.6, 1.9]],
    s02: [[59.0, -0.9, 1.9], [59.5, 0.65, 1.15], 36, [59.15, -0.5, 1.75], [59.5, 0.65, 1.1]],
    s03: [[60.3, -2.2, 2.1], [61.4, 0.4, 2.2], 30, [60.5, -1.8, 2.15], [61.4, 0.4, 2.2]],
    s04: [[57.2, -4.2, 1.6], [57.4, -1.0, 1.2], 30, [57.4, -3.8, 1.55], [57.4, -1.0, 1.2]],
    s05: [[2.0, -10.8, 2.2], [0.6, -24, 1.6], 30, [1.9, -11.1, 2.2], [0.6, -24, 1.6]],
    s06: [[59.4, -1.7, 2.7], [59.4, 0.8, 1.2], 30, [59.4, -1.4, 2.6], [59.4, 0.8, 1.2]],
    s07: [[1.4, -0.2, 2.0], [1.8, -2.4, 1.9], 30, [1.45, -0.4, 2.0], [1.8, -2.4, 1.9]],
    s08: [[3.8, -1.3, 1.9], [1.8, -2.4, 2.0], 32, [3.7, -1.5, 1.9], [1.8, -2.4, 2.0]],
    s09: [[1.85, -0.9, 2.3], [1.8, -2.4, 2.25], 45, [1.85, -1.0, 2.3], [1.8, -2.4, 2.25]],
    s10: [[121, 3.2, 3.0], [122.4, -3.4, 1.4], 30, [121.2, 3.0, 2.9], [122.5, -3.5, 1.4]],
    s11: [[123.6, -5.4, 2.9], [120.5, 0.0, 1.2], 26, [123.5, -5.2, 2.9], [120.5, 0.0, 1.2]],
    s12: [[122.6, -3.3, 2.2], [120.2, 4.38, 2.6], 32, [122.5, -3.0, 2.2], [120.2, 4.38, 2.6]],
    s13: [[0.4, 1.4, 1.6], [0.1, -3.8, 1.6], 30, [0.4, 0.8, 1.6], [0.1, -3.8, 1.6]],
    s14: [[-0.1, -1.6, 1.9], [-0.55, -3.8, 1.9], 38, [-0.15, -1.8, 1.9], [-0.55, -3.8, 1.9]],
    s15: [[1.1, -1.6, 1.85], [0.55, -3.8, 1.85], 40, [1.05, -1.8, 1.85], [0.55, -3.8, 1.85]],
    s16: [[0, -2, 1.2], [0, 9, 4.5], 24, [0, -1, 1.4], [0, 9, 5.5]],
    s17: [[0.5, 9, 1.8], [3, 66, 6], 40, [0.5, 9.3, 1.8], [3, 66, 6.5]],
    s18: [[2.2, -2.8, 0.7], [2, 22, 7.5], 22, [2.2, -2.4, 0.7], [2, 18, 8]],
    s19: [[-2.5, -1.0, 1.0], [-2.5, 14, 7], 22, [-2.5, -0.6, 1.0], [-2.5, 14, 7.5]],
    s20: [[6, -3, 2.6], [0.5, 12, 6], 24, [5.6, -3, 2.9], [0.5, 12, 6]],
    s21: [[0.5, -3.0, 1.8], [0, 10, 3.5], 26, [0.5, -2.4, 1.8], [0, 10, 4]],
    s22: [[5.8, -2.5, 2.0], [0, 10, 5], 24, [5.6, -2.0, 2.2], [0, 11, 6]],
    s23: [[-3.4, -3.4, 1.6], [-2.2, -0.5, 3.2], 28, [-3.4, -3.2, 1.6], [-2.2, -0.5, 3.4]],
    s24: [[-4.6, -4.2, 2.2], [-1, 6, 4.5], 24, [-4.6, -4.0, 2.4], [-1, 6, 4.5]],
    s25: [[4.2, -2.4, 2.0], [3.2, 1.6, 1.8], 28, [4.1, -2.0, 2.0], [3.2, 1.6, 1.8]],
    s26: [[6.0, -0.4, 1.1], [3.2, 1.2, 0.9], 24, [5.9, -0.3, 1.1], [3.2, 1.2, 0.9]],
    s27: [[3.0, -2.6, 2.0], [1.2, 8, 5], 26, [2.9, -2.4, 2.0], [1.2, 8, 5.4]],
    s28: [[1.5, 6.0, 9.6], [0.6, 11.5, 10.5], 36, [1.4, 6.4, 9.8], [0.6, 11.5, 10.5]],
    s29: [[-6, -1, 7], [2, 8, 2], 24, [-5.5, -1, 8], [2, 8, 2]],
    s30: [[0, 3.5, 7.5], [0.5, 11.5, 10.5], 32, [0, 4.0, 7.8], [0.5, 11.5, 10.5]],
    s31: [[2.6, 0.4, 1.4], [-0.2, -2.6, 0.8], 26, [2.4, 0.1, 1.4], [-0.2, -2.6, 0.8]],
    s32: [[-3.6, -4.0, 0.5], [0.5, 9, 11], 22, [-3.6, -4.0, 0.5], [0.5, 9, 12]],
    s33: [[0.3, -0.6, 2.3], [0.3, -3.4, 2.3], 40, [0.3, -0.8, 2.3], [0.3, -3.4, 2.3]],
    s34: [[4.6, -2.2, 1.6], [0.3, -2.6, 2.0], 26, [4.4, -2.0, 1.6], [0.2, -2.0, 2.0]],
    s35: [[0.25, 1.2, 2.25], [0.2, -1.3, 2.3], 38, [0.25, 1.0, 2.25], [0.2, -1.3, 2.3]],
    s36: [[1.5, 0.1, 2.3], [0.55, -1.7, 2.4], 34, [1.45, -0.1, 2.3], [0.55, -1.7, 2.4]],
    s37: [[-1.0, 0.1, 2.3], [-0.15, -1.7, 2.4], 34, [-0.95, -0.1, 2.3], [-0.15, -1.7, 2.4]],
    s38: [[2.4, -3.8, 3.8], [0.4, 1, 1.8], 26, [2.3, -3.7, 3.8], [0.4, 1, 1.9]],
    s39: [[0.2, 2.4, 2.3], [0.2, -1.8, 2.1], 30, [0.2, 2.0, 2.3], [0.2, -1.8, 2.1]],
    s40: [[0.22, 0.9, 2.3], [0.2, -1.3, 2.3], 42, [0.22, 0.6, 2.3], [0.2, -1.3, 2.3]],
    s41: [[0.2, 0.6, 2.2], [0.0, -1.0, 2.1], 34, [0.2, 0.4, 2.2], [0.0, -1.0, 2.1]],
    s42: [[-0.3, 0.5, 2.3], [-0.1, -1.0, 2.3], 34, [-0.3, 0.4, 2.3], [-0.1, -1.0, 2.3]],
    s43: [[5.6, -6.0, 1.2], [0.5, 6, 5.5], 22, [5.2, -5.6, 1.6], [0.5, 8, 6.5]],
    s44: [[2.6, -3.2, 1.8], [0.5, 11.5, 6.5], 24, [2.6, -3.8, 2.0], [0.5, 11.5, 5.5]],
    s45: [[2.4, 2.2, 2.2], [0.2, -1.5, 2.0], 28, [2.0, 1.8, 2.2], [0.2, -1.5, 2.0]],
    s46: [[120, -0.3, 2.1], [120, 3.1, 1.9], 28, [120, 0.1, 2.1], [120, 3.1, 1.9]],
    s47: [[0, 13.5, 2.0], [0, 8.3, 1.9], 26, [0, 16, 5.5], [0, 8.3, 2.2]],
  };
  const KAM = {}; for (const k in K) { KAM[k] = kamera(K[k][0], K[k][1], K[k][2]); KAM[k].far = 420; KAM[k].updateProjectionMatrix(); }
  const GETAR = { s17: 0.04, s18: 0.06, s19: 0.05, s32: 0.03, s43: 0.05 };
  function kameraDi(fr) {
    const k = shotDi(fr), [a, b] = F[k], t = hl(t01(fr, a, b)), c = KAM[k], v = K[k], g = GETAR[k] || 0;
    const goy = Math.sin(fr / 30 * 1.3) * 0.012, gx = g ? Math.sin(fr * 2.7) * g : 0, gz = g ? Math.cos(fr * 3.3) * g : 0;
    geserKamera(c, v[0].map((x, i) => x + (v[3][i] - x) * t + (i === 0 ? gx : i === 2 ? goy + gz : 0)), v[1].map((x, i) => x + (v[4][i] - x) * t));
    return c;
  }

  // ---------------------------------------------------------------- bahan kota untuk efek beku dan pudar
  const BAHAN_KOTA = [];
  kota.traverse(o => { if (o.isMesh && o.material && o.material.isMeshStandardMaterial && !BAHAN_KOTA.find(b => b.m === o.material)) BAHAN_KOTA.push({ m: o.material, c: o.material.color.clone(), e: o.material.emissiveIntensity }); });
  const ESW = lin(0.78, 0.9, 1.0), _c = new THREE.Color(), _v = new THREE.Vector3(), _v2 = new THREE.Vector3();

  const SET = { kota, rmh, kls };
  const SET_SHOT = k => (['s02', 's03', 's04', 's06'].includes(k) ? 'rmh' : ['s10', 's11', 's12', 's46'].includes(k) ? 'kls' : 'kota');
  const TOKOH_SET = { kota: [arga, abah, bunda, nayla, ...warga, beku], rmh: [abahR, bundaR, naylaR, anakR], kls: [...murid, argaK] };
  const tampakDi = (k) => ({
    arga: ['s07', 's08', 's09', 's13', 's14', 's15', 's33', 's34', 's35', 's36', 's37', 's38', 's39', 's40', 's41', 's42', 's43', 's45', 's47', 's31', 's32'],
    abah: ['s13', 's14', 's15', 's23', 's24', 's31', 's32', 's34', 's36', 's37', 's38', 's39', 's40', 's45', 's47'],
    bunda: ['s25', 's26', 's31', 's32', 's34', 's36', 's37', 's38', 's39', 's40', 's45', 's47'],
    nayla: ['s05', 's27', 's31', 's32', 's34', 's36', 's37', 's38', 's39', 's40', 's45', 's47'],
    warga: ['s01', 's16', 's21', 's22'], beku: ['s25', 's26'],
    anakR: ['s04'], abahR: ['s03', 's06'], bundaR: ['s04', 's06'], naylaR: ['s06'],
  });
  // fase cuaca per shot
  const FASE = k => { const n = +k.slice(1); return n <= 12 || n === 46 ? 'siang' : n <= 15 ? 'malam' : n === 16 ? 'salju' : n <= 44 ? 'raksasa' : 'pagi'; };

  function setiapFrame(fr) {
    const k = shotDi(fr), set = SET_SHOT(k), det = fr / 30, fase = FASE(k), T = tampakDi(k);
    for (const n in SET) SET[n].visible = n === set;
    for (const n in TOKOH_SET) for (const r of TOKOH_SET[n]) r.root.visible = n === set;
    const vis = (r, nm) => { r.root.visible = r.root.visible && T[nm].includes(k); };
    vis(arga, 'arga'); vis(abah, 'abah'); vis(bunda, 'bunda'); vis(nayla, 'nayla'); warga.forEach(w => vis(w, 'warga')); vis(beku, 'beku');
    vis(anakR, 'anakR'); vis(abahR, 'abahR'); vis(bundaR, 'bundaR'); vis(naylaR, 'naylaR');
    // langit, cahaya
    kubahM.map = LANGIT[fase === 'raksasa' ? 'raksasa' : fase];
    matahari.visible = fase === 'siang' || fase === 'pagi'; bintang.visible = fase === 'malam';
    const L = {
      siang: { pos: [-20, 30, 40], warna: [1, 0.92, 0.78], kuat: 2.7, langit: 0.85, hc: [0.8, 0.88, 1] },
      malam: { pos: [1.9, -3.2, 2.6], warna: [1, 0.68, 0.38], kuat: 1.2, langit: 0.3, hc: [0.35, 0.42, 0.75] },
      salju: { pos: [-15, 30, 35], warna: [0.85, 0.9, 1], kuat: 1.6, langit: 0.8, hc: [0.75, 0.82, 0.95] },
      raksasa: { pos: [-12, 25, 30], warna: [0.7, 0.82, 1], kuat: 1.5, langit: 0.7, hc: [0.6, 0.72, 0.95] },
      pagi: { pos: [-30, 20, 18], warna: [1, 0.82, 0.6], kuat: 2.8, langit: 0.85, hc: [1, 0.9, 0.8] },
    }[fase];
    const pusat = set === 'rmh' ? [60, 0, 0] : set === 'kls' ? [120, 0, 0] : [0, 0, 0];
    if (set === 'rmh') Object.assign(L, { pos: [58.4, 2.0, 3.6], warna: [0.95, 0.95, 1], kuat: 1.4, langit: 0.55 });
    if (set === 'kls') Object.assign(L, { pos: [115.5, 3.0, 4.5], warna: [1, 0.95, 0.85], kuat: 1.7, langit: 0.65 });
    if (fase === 'malam') kunci.target.position.set(0, 0, 0.8); else kunci.target.position.set(...pusat);
    kunci.position.set(...L.pos); kunci.color = lin(...L.warna); kunci.intensity = L.kuat; hemi.intensity = L.langit; hemi.color = lin(...(L.hc || [0.8, 0.85, 1]));
    const luas = set === 'kota' ? (fase === 'malam' ? 8 : 26) : 9;
    Object.assign(kunci.shadow.camera, { left: -luas, right: luas, top: luas, bottom: -luas, near: 0.5, far: 140 }); kunci.shadow.camera.updateProjectionMatrix();
    for (const l of LENTERA) l.intensity = fase === 'malam' || fase === 'raksasa' ? 5 : 0;
    lampuTeras.intensity = fase === 'malam' ? 7 : fase === 'raksasa' ? 3 : 0;
    // beku dan pudar
    let bk = 0, pd = 0;
    const s20 = F.s20, s29 = F.s29, s45 = F.s45;
    if (fr >= s20[0]) bk = 0.35 + 0.35 * t01(fr, s20[0], s20[1]);
    if (fr >= F.s22[0]) bk = Math.max(bk, 0.7);
    if (fr >= s29[0]) { bk = 0.7 + 0.25 * t01(fr, s29[0], s29[1]); pd = 0.75 * t01(fr, s29[0], s29[1]); }
    if (fr >= F.s44[0]) { pd = 0.75 * (1 - t01(fr, F.s44[0] + 40, F.s44[1])); bk = 0.95; }
    if (fr >= s45[0]) { const m = t01(fr, s45[0], s45[1]); bk = 0.95 * (1 - m); pd = 0; }
    if (set === 'kota') for (const b of BAHAN_KOTA) {
      _c.copy(b.c).lerp(ESW, bk * 0.7);
      const l = _c.r * 0.3 + _c.g * 0.59 + _c.b * 0.11; _c.lerp(new THREE.Color(l, l, l * 1.05), pd);
      b.m.color.copy(_c);
    }
    airM.color = lin(...(bk > 0.5 ? [0.8, 0.9, 1] : [0.25, 0.55, 0.8])); airM.roughness = bk > 0.5 ? 0.4 : 0.1;
    // salju turun
    const adaSalju = fase === 'salju' || fase === 'raksasa' || (fase === 'pagi' && fr < F.s45[0] + 50);
    salju.visible = adaSalju && set === 'kota';
    if (salju.visible) { const p = saljuG.attributes.position.array; const kuat = fase === 'raksasa' ? 1.6 : 1; for (let i = 0; i < NS; i++) { const [x, y, z, v, ph] = sasal[i]; p[i * 3] = x + Math.sin(det * 0.8 + ph) * 0.6 * kuat; p[i * 3 + 1] = y + det * 0.4 * kuat % 1; p[i * 3 + 2] = ((z - det * v * kuat) % 22 + 22) % 22; } saljuG.attributes.position.needsUpdate = true; }
    // raksasa
    const rs_ = rksDi(fr); raksasa.visible = rs_.tampak && set === 'kota' && !(fr >= F.s44[0] + 45);
    raksasa.position.set(...rs_.pos); raksasa.rotation.z = R(rs_.putar);
    rks.kaki[0].rotation.x = R(rs_.langkah); rks.kaki[1].rotation.x = R(-rs_.langkah);
    rks.lengan[0].rotation.x = R(-rs_.langkah * 0.7 - 160 * rs_.lengan); rks.lengan[1].rotation.x = R(rs_.langkah * 0.7);
    rks.kepala.rotation.z = R(rs_.kepalaZ + Math.sin(det * 0.7) * 3); rks.badan.rotation.y = R(Math.sin(det * 0.9) * 2);
    MATA_ES.emissiveIntensity = 3.5 + Math.sin(det * 4) * 0.8;
    const napas = (k === 's20' || k === 's24' || k === 's22') && raksasa.visible;
    rks.kepala.updateWorldMatrix(true, false); mulutEs.getWorldPosition(_v);
    mulutEs.scale.z = napas ? 2.2 : 1;
    NAPAS.forEach((n, i) => {
      n.o.visible = napas; if (!napas) return;
      const t = (det * 0.9 + n.fase) % 1, jauh = t * 10;
      n.o.position.set(_v.x + n.sisi * t * 3, _v.y - jauh, _v.z - t * 5 + n.naik * t * 2); n.o.scale.setScalar(0.3 + t * 1.2);
    });
    retak.visible = fr >= F.s44[0] && fr < F.s44[0] + 45; retak.scale.setScalar(0.3 + 0.7 * t01(fr, F.s44[0], F.s44[0] + 35));
    const pecah = fr >= F.s44[0] + 45 && fr < F.s45[0] + 60;
    PECAH.forEach(p => {
      p.o.visible = pecah && set === 'kota'; if (!p.o.visible) return;
      const t = (fr - F.s44[0] - 45) / 30;
      p.o.position.set(0.5 + p.x0 + p.vx * t, 11.5 + p.y0 + p.vy * t, Math.max(0.2, p.z0 + p.vz * t - 4.9 * t * t * 0.4)); p.o.rotation.set(t * p.spin, t * p.spin * 0.7, 0);
    });
    rksL.intensity = 30;
    // sihir: warga (s01, s16 padam, s21-22), keluarga, Arga
    sihirW.forEach((s, i) => s.set(k === 's01' ? hl(t01(fr, F.s01[0] + 15 + i * 6, F.s01[0] + 30 + i * 6)) : k === 's22' ? hl(t01(fr, F.s22[0], F.s22[0] + 8)) : 0));
    ORB.forEach((o, i) => {
      const t = t01(fr, F.s22[0] + 8 + i * 4, F.s22[0] + 48 + i * 4); o.o.visible = k === 's22' && t > 0 && t < 1;
      if (!o.o.visible) return; warga[i].siku[1].getWorldPosition(_v2);
      const ke = [0.5 + (i - 2) * 0.8, 9.0, 7]; const beku_ = t > 0.55;
      o.o.position.set(lerp(_v2.x, ke[0], t), lerp(_v2.y, ke[1], t), lerp(_v2.z, ke[2], t) - (beku_ ? (t - 0.55) * 8 : 0));
      o.m.color = lin(...(beku_ ? [0.85, 0.95, 1] : o.c)); o.m.emissive = lin(...(beku_ ? [0.4, 0.6, 0.8] : o.c)); o.o.scale.setScalar(beku_ ? 0.7 : 1);
    });
    sihirAbahR.set(0); apiAbahR.visible = k === 's03' && fr > F.s03[0] + 22; apiAbahR.scale.setScalar(1.3);
    if (apiAbahR.visible) { abahR.root.updateMatrixWorld(true); tanganAbahR.getWorldPosition(_v); apiAbahR.position.set(_v.x - 60, _v.y, _v.z + 0.02); }
    sihirBundaR.set(k === 's04' ? hl(t01(fr, F.s04[0] + 25, F.s04[0] + 45)) : 0);
    sihirBayiM.color = sihirBayiM.emissive = lin(...(k === 's02' ? [0.8, 0.5, 1] : [0.45, 0.45, 0.47]));
    const tBayi = k === 's02' ? hl(t01(fr, F.s02[0] + 60, F.s02[0] + 90)) : k === 's06' ? 0.15 : 0;
    sihirBayi.visible = tBayi > 0.05; sihirBayiM.emissiveIntensity = k === 's06' ? 0.05 : 1.6 * tBayi; sihirBayiL.intensity = k === 's06' ? 0 : 0.8 * tBayi;
    kepalaBayi.map = WB[k === 's02' && fr < F.s02[0] + 100 ? 0 : 1]; kepalaBayi.needsUpdate = true;
    tanganBayi.rotation.x = R(Math.sin(det * 3) * 10 - 30);
    // Abah api besar (s23) padam ditiup (s24)
    const apiBesar = k === 's23' ? hl(t01(fr, F.s23[0] + 10, F.s23[0] + 30)) : k === 's24' ? 1 - hl(t01(fr, F.s24[0] + 10, F.s24[0] + 30)) : 0;
    apiAbah.visible = apiBesar > 0.02; apiAbah.scale.set(0.6 + 1.6 * apiBesar, 0.6 + 1.6 * apiBesar, 0.6 + 3.4 * apiBesar); sihirAbah.set(apiBesar, [1, 0.3, 0.08]);
    if (apiAbah.visible) { abah.root.updateMatrixWorld(true); tanganAbah.getWorldPosition(_v); apiAbah.position.set(_v.x, _v.y, _v.z + 0.02); }
    sihirBunda.set(k === 's25' ? hl(t01(fr, F.s25[0] + 10, F.s25[0] + 25)) : k === 's26' ? 1 - 0.7 * t01(fr, F.s26[0], F.s26[1]) : 0);
    esOrang.visible = beku.root.visible; esBunda.visible = k === 's26';
    if (esBunda.visible) { const t = t01(fr, F.s26[0], F.s26[1]); esBunda.position.set(3.2, 1.2, 0.05 + t * 0.6); esBunda.scale.set(1, 1, 1 + t * 12); esBunda.position.z = (0.1 + t * 1.2) / 2; }
    // panah Nayla (s05 ke sasaran, s27 ke mata raksasa, s28 pecah)
    let panah = null;
    if (k === 's05') { const t = t01(fr, F.s05[0] + 26, F.s05[0] + 48); if (t > 0 && t < 1) panah = [[1.1, -13.9, 2.2], [1, -23.9, 1.6], t]; }
    if (k === 's27') { const t = t01(fr, F.s27[0] + 22, F.s27[1]); if (t > 0) panah = [[1.4, 0.0, 3.0], [0.5, 9.0, 8.0], t * 0.7]; }
    if (k === 's28') { const t = t01(fr, F.s28[0], F.s28[0] + 20); if (t < 1) panah = [[0.6, 6.5, 9.4], [0.2, 10.2, 10.6], t]; }
    sihirNayla.set(k === 's27' ? hl(t01(fr, F.s27[0] + 10, F.s27[0] + 20)) : k === 's05' ? hl(t01(fr, F.s05[0] + 14, F.s05[0] + 24)) * (fr < F.s05[0] + 30 ? 1 : 0) : 0);
    panahG.visible = !!panah; jejak.forEach(j => j.visible = !!panah);
    if (panah) {
      const [a, b, t] = panah; _v.set(lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) + Math.sin(t * Math.PI) * 0.6);
      panahG.position.copy(_v); _v2.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(); panahG.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), _v2);
      jejak.forEach((j, i) => { const tt = Math.max(0, t - i * 0.02); j.position.set(lerp(a[0], b[0], tt), lerp(a[1], b[1], tt), lerp(a[2], b[2], tt) + Math.sin(tt * Math.PI) * 0.6 + Math.sin(i + det * 20) * 0.05); });
    }
    // pecahan panah jadi salju di dekat mata (s28)
    const ledak = k === 's28' && fr >= F.s28[0] + 20;
    PECAH.slice(0, 40).forEach((p, i) => { if (!ledak) return; const t = (fr - F.s28[0] - 20) / 30; p.o.visible = true; p.o.scale.setScalar(0.35); p.o.position.set(0.25 + Math.sin(i * 2.4) * t * 1.6, 10.0 - t * 0.5, 10.6 + Math.cos(i * 1.7) * t * 1.6 - t * t * 2); });
    // tangan keluarga di pundak Arga: cahaya merah, hijau, biru (s36-s40), aliran warna (s39)
    const nyalaTangan = (r, s, a) => s.set(fr >= a ? hl(t01(fr, a, a + 15)) * (k === 's41' || k === 's42' || +k.slice(1) > 42 ? 0 : 1) : 0);
    if (+k.slice(1) >= 36 && +k.slice(1) <= 40) {
      sihirAbah.warna = [1, 0.25, 0.1]; sihirAbah.g.parent !== abah.siku[1] && abah.siku[1].add(sihirAbah.g);
      sihirBunda.g.parent !== bunda.siku[0] && bunda.siku[0].add(sihirBunda.g);
      nyalaTangan(abah, sihirAbah, F.s36[0] + 12); nyalaTangan(bunda, sihirBunda, F.s37[0] + 12);
      sihirNayla.g.parent !== nayla.siku[0] && nayla.siku[0].add(sihirNayla.g); nyalaTangan(nayla, sihirNayla, F.s38[0] + 12);
    } else if (+k.slice(1) < 36) {
      sihirAbah.g.parent !== abah.siku[0] && abah.siku[0].add(sihirAbah.g); sihirBunda.g.parent !== bunda.siku[1] && bunda.siku[1].add(sihirBunda.g);
    }
    if (+k.slice(1) > 40) { sihirAbah.set(0); sihirBunda.set(0); sihirNayla.set(0); }
    const alir = k === 's39';
    arga.root.updateMatrixWorld(true);
    ALIR.forEach((grp, gi) => {
      const sumber = [sihirAbah.g, sihirBunda.g, sihirNayla.g][gi]; sumber.getWorldPosition(_v2); arga.atas.getWorldPosition(_v); _v.z += 0.5;
      grp.forEach((o, i) => { o.visible = alir; if (!alir) return; const t = ((det * 1.3 + i / 6) % 1); o.position.set(lerp(_v2.x, _v.x, t), lerp(_v2.y, _v.y, t), lerp(_v2.z, _v.z, t) + Math.sin(t * 3.14) * 0.3); });
    });
    // Arga: telapak abu-abu (s07), lalu pelangi; aura dan lompatan
    let warnaArga = [0.5, 0.5, 0.52], kuatArga = 0, auraK = 0;
    if (k === 's07') kuatArga = 0.0;
    if (+k.slice(1) >= 39 && +k.slice(1) <= 40) auraK = 0.25 + 0.35 * t01(fr, F.s39[0], F.s40[1]);
    const tMerah = VO(140.71), tHijau = VO(142.61), tBiru = VO(143.65), tPelangi = VO(144.69);
    if (k === 's41') { kuatArga = 0.3 + 0.4 * t01(fr, F.s41[0], F.s41[1]); warnaArga = [1, 1, 1]; auraK = 0.6; }
    if (k === 's42') { kuatArga = 1; warnaArga = fr < tHijau ? [1, 0.2, 0.1] : fr < tBiru ? [0.3, 1, 0.4] : fr < tPelangi ? [0.3, 0.6, 1] : pelangi(det * 0.8); auraK = 0.7; }
    if (k === 's43' || k === 's44') { kuatArga = 1.2; warnaArga = pelangi(det * 0.8); auraK = 1; }
    if (k === 's45' || k === 's47') { auraK = 0.35; }
    sihirArga.set(kuatArga, warnaArga);
    auraM.color = lin(...(auraK > 0.5 ? pelangi(det * 0.8 + 0.3) : [1, 1, 1])); auraM.opacity = 0.18 * auraK; aura.visible = auraK > 0.01; auraL.intensity = 10 * auraK; auraL.color = auraM.color;
    if (k === 's43') {   // lompatan ke dada raksasa
      const t = t01(fr, F.s43[0] + 20, F.s43[0] + 70);
      arga.root.position.y += lerp(0, 9.5, hl(t)); arga.root.position.z += Math.sin(Math.min(1, t) * Math.PI * 0.9) * 5.5 + (t >= 1 ? 3.2 : 0);
      if (t >= 1) arga.root.position.z = 4.6;
    }
    // api berkedip, angin, bendera, daun
    for (const a of API) { const s = 1 + Math.sin(det * 17 + a.fase) * 0.12 + Math.sin(det * 29 + a.fase * 2) * 0.08; a.lapis.forEach((o, i) => { o.scale.set(1 + Math.sin(det * 23 + i + a.fase) * 0.08, 1, s * (1 + i * 0.03)); o.rotation.y = Math.sin(det * 11 + a.fase + i) * 0.12; }); }
    perapianL.intensity = 8 + Math.sin(det * 13) * 1.2;
    const angin = fase === 'raksasa' ? 1.8 : fase === 'salju' ? 1.2 : 0.7;
    for (const b of BENDERA) { const p = b.m.geometry.attributes.position, asal = b.m.userData.asal; for (let i = 0; i < p.count; i++) { const x = asal[i * 3]; p.setY(i, asal[i * 3 + 1] + Math.sin(x * 3 - det * 6 * angin + b.fase) * 0.08 * x * angin); } p.needsUpdate = true; b.m.geometry.computeVertexNormals(); }
    for (const p of POHON) { p.daun.rotation.x = Math.sin(det * 1.4 + p.fase) * R(1.5) * angin; p.daun.rotation.y = Math.sin(det * 1.1 + p.fase * 2) * R(1.5) * angin; }
    air.position.z = 0.66 + Math.sin(det * 2) * 0.01;
  }

  // ---------------------------------------------------------------- sampul: Arga bercahaya pelangi di depan raksasa es
  const SAMPUL = kamera([0.9, -4.1, 1.6], [0.5, 4, 4.2], 22); SAMPUL.far = 420; SAMPUL.updateProjectionMatrix();
  return {
    render: { ao: true, pendar: 0.25, vignet: 0.3 },
    kamera: kameraDi, setiapFrame,
    sampul: () => ({
      frame: F.s42[1] - 10, kamera: SAMPUL,
      siapkan: () => {
        const fr = F.s42[1] - 10; setiapFrame(fr);
        for (const r of [abah, bunda, nayla]) r.root.visible = false;
        raksasa.visible = true; raksasa.position.set(0.5, 11.5, 0); rks.lengan[0].rotation.x = R(-150); rks.kepala.rotation.z = 0;
        arga.root.rotation.z = R(10); sihirArga.set(0.9, pelangi(0.1)); aura.visible = false; auraL.intensity = 0; salju.visible = false; PECAH.forEach(p => { p.o.visible = false; });
      },
      judul: { bagian: 'TAMAT', baris1: 'AKU LAHIR TANPA SIHIR', baris2: 'DI DUNIA PENYIHIR', kecil: 'Argatoon' },
    }),
  };
}
