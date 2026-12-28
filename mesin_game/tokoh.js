// Tokoh kotak untuk mesin game: salinan bentuk tokoh/kotak/tokoh_kotak.py (keluarga + tokoh pendukung) dan gerak gerak_kotak.py.
// buatTokoh(nama, {posisi, putar, pakaian}) -> Rangka. pakaian menimpa bahan resep, mis.
//   {baju: kain([0.2,0.3,0.6]), celana: kain([...]), detail: null}  -> baju baru tanpa detail bawaan (hoodie, saku, dll.)
import { THREE, R, M, polos, kain, tekstur, kotak, silinder, bola, helai, grup, acak, pasang, tabungBulat } from './mesin.js';

const W = 0.9, H = 0.9, D = 0.46, AW = 0.44, LH = 0.86, SH = 0.14, HW = 0.56, HD = 0.52, HH = 0.5;
export const UKURAN = { W, H, D, AW, LH, SH, HW, HD, HH, PINGGUL: SH + LH };
const FD = -HD / 2 - 0.004;
const TEX = '/tokoh/kotak/tex/';

// ---------------------------------------------------------------- wajah (gambar datar dari tokoh/kotak/wajah.py)
const TEXW = {};
export function texWajah(k) {
  if (!TEXW[k]) {
    const t = M.loader.load(M.dataUrl + 'wajah/' + k + '.png'); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; TEXW[k] = t;
  }
  return TEXW[k];
}
function kepalaBulat(kp, nama, kulit) {
  const zk = HH / 2;
  silinder([HW, HD, HH], [0, 0, zk], kulit, kp, 0.075);
  const g = tabungBulat(0.15); g.scale(HW * 1.004, HD * 1.004, HH * 1.004);
  const [fw, fh, zc] = M.data.letak[nama];
  const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const depan = n.getY(i) < -0.25;
    uv.setXY(i, depan ? p.getX(i) / fw + 0.5 : -1, depan ? (p.getZ(i) - zc) / fh + 0.5 : -1);
  }
  const m = new THREE.MeshStandardMaterial({ map: texWajah(`${nama}_netral_0_diam`), transparent: true, alphaTest: 0.02, roughness: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const o = pasang(new THREE.Mesh(g, m), [0, 0, zk], kp); o.castShadow = false;
  return m;
}
function kacamata(kp, zk, cx, ez, lebar, tinggi, warna, bulat = false) {
  const B = polos(warna, 0.3), f = FD - 0.022;
  for (const sx of [-1, 1]) {
    const x = sx * cx;
    if (bulat) { pasang(new THREE.Mesh(new THREE.TorusGeometry(lebar / 2, 0.008, 10, 32), B), [x, f, zk + ez], kp, [R(90), 0, 0]); }
    else {
      for (const dz of [tinggi / 2, -tinggi / 2]) kotak([lebar, 0.012, 0.016], [x, f, zk + ez + dz], B, 0.004, kp);
      for (const dx of [-lebar / 2, lebar / 2]) kotak([0.016, 0.012, tinggi + 0.016], [x + dx, f, zk + ez], B, 0.004, kp);
    }
    kotak([0.014, HD * 0.55, 0.016], [sx * (HW / 2 + 0.004), -HD * 0.22, zk + ez + tinggi * 0.3], B, 0.004, kp);
  }
  kotak([cx * 2 - lebar, 0.012, 0.016], [0, f, zk + ez + tinggi * 0.3], B, 0.004, kp);
}

// ---------------------------------------------------------------- rambut
function rambutHelai(kp, zk, m, seed, n = 80) {
  const r = acak(seed);
  kotak([HW + 0.09, HD + 0.09, 0.26], [0, 0.02, zk + HH / 2 + 0.02], m, 0.12, kp);
  kotak([HW + 0.08, 0.1, HH * 0.8], [0, HD / 2 + 0.02, zk + HH * 0.12], m, 0.05, kp);
  for (const sx of [-1, 1]) kotak([0.07, HD * 0.75, HH * 0.48], [sx * (HW / 2 + 0.02), 0.05, zk + HH * 0.2], m, 0.03, kp);
  const top = zk + HH / 2 + 0.12;
  for (let i = 0; i < n; i++) {
    const a = r(0, 6.283), rr = r(0.05, 0.27), x = Math.cos(a) * rr, y = Math.sin(a) * rr * 0.9;
    helai(kp, [x, y, top - 0.06], [x * 3 + r(-0.25, 0.25), y * 3 + r(-0.25, 0.25) - 0.35, r(-0.25, 0.08)], r(0.2, 0.3), r(0.06, 0.085), m, 0.6, 0.45);
  }
  for (let i = 0; i < 14; i++) { const x = r(-0.25, 0.25); helai(kp, [x, -HD / 2 + 0.03, zk + HH / 2 + 0.08], [x * 1.5 + r(-0.6, 0.6), -0.45, -1], r(0.16, 0.25), r(0.06, 0.08), m, 0.6, 0.45); }
  for (const sx of [-1, 1]) for (let k = 0; k < 4; k++) helai(kp, [sx * (HW / 2 + 0.02), -0.15 + k * 0.12, zk + HH * 0.38], [sx * 0.5, r(-0.2, 0.3), -1], r(0.15, 0.22), 0.06, m, 0.6, 0.45);
  for (let k = 0; k < 6; k++) { const x = -0.25 + k * 0.1; helai(kp, [x, HD / 2 + 0.05, zk + HH * 0.3], [x * 0.5, 0.5, -1], r(0.18, 0.25), 0.07, m, 0.6, 0.45); }
}
function poniLembut(kp, zk, m, seed, x0 = -0.25, x1 = 0.25, n = 9, panjang = [0.17, 0.21]) {
  const r = acak(seed);
  for (let i = 0; i < n; i++) { const x = x0 + (x1 - x0) * i / (n - 1); helai(kp, [x, -HD / 2 + 0.04, zk + HH / 2 + 0.08], [x * 0.5 + r(-0.1, 0.1), -0.25, -1], r(...panjang), 0.085, m, 0.45, 0.3); }
}
function kerudungBulat(kp, zk, m, inner = [0.96, 0.9, 0.85]) {
  silinder([HW + 0.11, HD + 0.06, HH + 0.16], [0, 0.065, zk + 0.03], m, kp, 0.09);
  silinder([HW + 0.03, HD + 0.02, 0.05], [0, 0, zk + HH / 2 - 0.025], polos(inner, 0.8), kp, 0.02);
}
function peci(kp, zk, warna = [0.02, 0.02, 0.024]) {
  const g = new THREE.CylinderGeometry(0.46, 0.5, 1, 48); g.rotateX(Math.PI / 2); g.scale(HW * 0.98, (HD - 0.02) * 0.98, 0.18);
  pasang(new THREE.Mesh(g, kain(warna, 0.55, 1)), [0, 0.01, zk + HH / 2 + 0.06], kp);
  kotak([0.012, HD * 0.7, 0.012], [0, 0.01, zk + HH / 2 + 0.15], polos([0.01, 0.01, 0.012], 0.6), 0.004, kp);
  kotak([HW, HD - 0.03, 0.03], [0, 0.01, zk + HH / 2 - 0.02], polos(warna, 0.5), 0.01, kp);
}
function tali(pos, panjang, m, induk) {
  pasang(new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, panjang, 10).rotateX(Math.PI / 2), m), pos, induk);
  kotak([0.026, 0.026, 0.04], [pos[0], pos[1], pos[2] - panjang / 2 - 0.02], m, 0.006, induk);
}

// ---------------------------------------------------------------- resep tokoh (zb = tengah badan, sama dengan versi Blender)
const kulitM = rgb => polos(rgb, 0.5);
export const RESEP = {
  arga() {
    const hoodie = kain([0.08, 0.22, 0.17]), rib = kain([0.06, 0.17, 0.13], 0.9), tm = polos([0.92, 0.9, 0.85], 0.6);
    return { kulit: kulitM([0.6, 0.36, 0.23]), baju: hoodie, manset: rib, celana: kain([0.05, 0.05, 0.06]), sepatu: polos([0.94, 0.94, 0.93], 0.55), sol: polos([0.8, 0.8, 0.78], 0.7),
      detail(at, zb) {
        kotak([0.5, 0.14, 0.26], [0, D / 2 - 0.05, zb + H / 2 + 0.08], hoodie, 0.06, at);
        for (const sx of [-1, 1]) kotak([0.1, 0.42, 0.18], [sx * 0.21, 0, zb + H / 2 + 0.05], hoodie, 0.05, at);
        kotak([0.34, 0.06, 0.06], [0, -D / 2 + 0.02, zb + H / 2 + 0.01], hoodie, 0.03, at);
        for (const sx of [-1, 1]) tali([sx * 0.07, -D / 2 - 0.012, zb + H / 2 - 0.17], 0.3, tm, at);
        kotak([0.5, 0.03, 0.24], [0, -D / 2 - 0.01, zb - H * 0.17], hoodie, 0.015, at);
        kotak([0.5, 0.035, 0.025], [0, -D / 2 - 0.013, zb - H * 0.17 + 0.12], rib, 0.008, at);
        kotak([W + 0.01, D + 0.01, 0.07], [0, 0, zb - H / 2 + 0.035], rib, 0.015, at);
        kotak([0.16, 0.01, 0.05], [0.2, -D / 2 - 0.006, zb + H * 0.25], polos([0.9, 0.75, 0.4], 0.6), 0.005, at);
      },
      rambut: (kp, zk) => rambutHelai(kp, zk, polos([0.025, 0.02, 0.018], 0.4), 7) };
  },
  nayla() {
    const sw = kain([0.62, 0.52, 0.78], 0.9), rib = kain([0.55, 0.45, 0.7], 0.9), kem = polos([0.97, 0.96, 0.93], 0.6);
    return { kulit: kulitM([0.66, 0.42, 0.3]), baju: sw, manset: rib, celana: kain([0.42, 0.55, 0.72], 0.8), lipatan: kain([0.36, 0.48, 0.65], 0.8), sepatu: polos([0.95, 0.9, 0.82], 0.5), sol: polos([0.75, 0.6, 0.45], 0.6),
      detail(at, zb) {
        for (const sx of [-1, 1]) kotak([0.2, 0.05, 0.12], [sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05], kem, 0.015, at, [0, sx * R(-28), 0]);
        kotak([W + 0.01, D + 0.01, 0.08], [0, 0, zb - H / 2 + 0.04], rib, 0.015, at);
        kotak([W - 0.06, D - 0.01, 0.05], [0, 0, zb - H / 2 - 0.02], kem, 0.01, at);
        for (let k = 0; k < 6; k++) kotak([0.09, 0.02, 0.11], [0, -D / 2 - 0.006, zb + 0.25 - k * 0.11], rib, 0.02, at, [0, R(k % 2 ? 25 : -25), 0]);
        kotak([0.06, 0.015, 0.06], [-0.24, -D / 2 - 0.008, zb + 0.2], polos([0.95, 0.75, 0.3], 0.3, 0.6), 0.01, at);
      },
      rambut(kp, zk) {
        const m = polos([0.04, 0.028, 0.024], 0.45);
        silinder([HW + 0.08, HD + 0.08, 0.28], [0, 0.02, zk + HH / 2 + 0.02], m, kp, 0.12);
        silinder([HW + 0.12, HD * 0.6, HH * 1.5], [0, HD * 0.27, zk - HH * 0.15], m, kp, 0.05);
        for (const sx of [-1, 1]) kotak([0.09, HD * 0.55, HH * 1.4], [sx * (HW / 2 + 0.03), -0.02, zk - HH * 0.15], m, 0.04, kp);
        poniLembut(kp, zk, m, 5);
        kotak([0.12, 0.03, 0.035], [0.2, -HD / 2 - 0.05, zk + HH * 0.47], polos([0.98, 0.85, 0.4], 0.3), 0.01, kp, [0, R(-12), 0]);
      } };
  },
  bunda() {
    const ker = kain([0.8, 0.48, 0.46], 0.9), tunik = tekstur(TEX + 'parang.png', 1.3);
    return { kulit: kulitM([0.63, 0.39, 0.27]), baju: tunik, rok: kain([0.25, 0.15, 0.13], 0.8), motif_rok: tunik, sepatu: polos([0.45, 0.25, 0.18], 0.5), kerudung: ker,
      detail(at, zb, c) {
        kotak([W + 0.03, D + 0.03, 0.34], [0, 0, zb - H / 2 - 0.15], c.baju, 0.03, at);
        kotak([W * 0.8, D + 0.08, 0.4], [0, 0, zb + H / 2 - 0.14], c.kerudung, 0.16, at);
        kotak([0.07, 0.025, 0.07], [0.16, -D / 2 - 0.04, zb + H / 2 - 0.14], polos([0.95, 0.78, 0.35], 0.25, 0.8), 0.01, at);
      },
      rambut: (kp, zk, c) => kerudungBulat(kp, zk, c.kerudung) };
  },
  abah() {
    const batik = tekstur(TEX + 'kawung.png', 1.1);
    return { kulit: kulitM([0.52, 0.31, 0.19]), baju: batik, lengan: batik, kulit_lengan: 0.42, manset: batik, celana: kain([0.55, 0.45, 0.3], 0.8), sepatu: polos([0.18, 0.09, 0.05], 0.25),
      detail(at, zb, c) {
        for (const sx of [-1, 1]) kotak([0.2, 0.06, 0.12], [sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05], c.baju, 0.015, at, [0, sx * R(-25), 0]);
        for (let k = 0; k < 4; k++) kotak([0.035, 0.02, 0.035], [0, -D / 2 - 0.008, zb + 0.3 - k * 0.2], polos([0.9, 0.85, 0.7], 0.3), 0.008, at);
        kotak([0.17, 0.02, 0.16], [-0.24, -D / 2 - 0.006, zb + 0.17], c.baju, 0.01, at);
        kotak([0.022, 0.03, 0.12], [-0.2, -D / 2 - 0.016, zb + 0.25], polos([0.75, 0.72, 0.7], 0.3, 0.7), 0.005, at);
      },
      wajah(kp, zk) {
        kacamata(kp, zk, 0.111, 0.025, 0.13, 0.085, [0.2, 0.12, 0.06]);
        kotak([0.2, 0.03, 0.045], [0, FD - 0.012, zk - 0.095], polos([0.3, 0.29, 0.28], 0.5), 0.02, kp);
      },
      rambut(kp, zk, c) {
        const uban = polos([0.3, 0.29, 0.28], 0.5);
        for (const sx of [-1, 1]) kotak([0.04, HD * 0.55, HH * 0.35], [sx * (HW / 2 + 0.01), 0.06, zk + HH * 0.18], uban, 0.015, kp);
        if (c.peci !== false) peci(kp, zk);
        else kotak([HW + 0.02, HD + 0.02, 0.06], [0, 0.02, zk + HH / 2], uban, 0.03, kp);
      } };
  },
  nenek() {
    const kebaya = kain([0.9, 0.82, 0.68], 0.75), sogan = tekstur(TEX + 'sogan.png', 1.4), sel = kain([0.55, 0.16, 0.14]);
    return { skala: 0.92, kulit: kulitM([0.55, 0.34, 0.22]), baju: kebaya, rok: sogan, sepatu: polos([0.3, 0.2, 0.14], 0.5),
      detail(at, zb) {
        kotak([0.22, D + 0.05, H + 0.06], [-0.26, 0, zb + 0.02], sel, 0.05, at, [0, R(14), 0]);
        for (let k = 0; k < 3; k++) kotak([0.05, 0.02, 0.05], [0.04, -D / 2 - 0.01, zb + 0.28 - k * 0.16], polos([0.92, 0.78, 0.4], 0.25, 0.8), 0.01, at);
        kotak([0.04, 0.02, H * 0.95], [0, -D / 2 - 0.006, zb], polos([0.97, 0.94, 0.86], 0.7), 0.006, at);
      },
      wajah: (kp, zk) => kacamata(kp, zk, 0.105, 0.03, 0.12, 0, [0.75, 0.6, 0.3], true),
      rambut(kp, zk) {
        const m = polos([0.62, 0.6, 0.58], 0.55);
        silinder([HW + 0.06, HD + 0.06, 0.2], [0, 0.03, zk + HH / 2], m, kp, 0.09);
        kotak([HW + 0.06, 0.08, HH * 0.6], [0, HD / 2 + 0.02, zk + HH * 0.2], m, 0.04, kp);
        bola([0.17, 0.12, 0.15], [0, HD / 2 + 0.12, zk + HH * 0.38], m, kp);
        kotak([0.3, 0.02, 0.02], [0, HD / 2 + 0.16, zk + HH * 0.42], polos([0.8, 0.6, 0.25], 0.3, 0.7), 0.005, kp, [0, R(-20), 0]);
        poniLembut(kp, zk, m, 9, -0.22, 0.22, 7, [0.08, 0.1]);
      } };
  },
  pakrt() {
    const safari = kain([0.55, 0.46, 0.3], 0.75), tua = kain([0.45, 0.37, 0.23], 0.75);
    return { lebar: 1.1, kulit: kulitM([0.5, 0.29, 0.17]), baju: safari, celana: kain([0.1, 0.1, 0.12], 0.8), sepatu: polos([0.08, 0.06, 0.05], 0.4),
      detail(at, zb) {
        for (const sx of [-1, 1]) {
          kotak([0.22, 0.03, 0.2], [sx * 0.22, -D / 2 - 0.01, zb + 0.15], tua, 0.012, at);
          kotak([0.23, 0.035, 0.06], [sx * 0.22, -D / 2 - 0.014, zb + 0.26], tua, 0.01, at);
          kotak([0.22, 0.06, 0.12], [sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05], tua, 0.015, at, [0, sx * R(-25), 0]);
        }
        for (let k = 0; k < 4; k++) kotak([0.035, 0.02, 0.035], [0, -D / 2 - 0.008, zb + 0.3 - k * 0.2], polos([0.25, 0.2, 0.12], 0.3), 0.008, at);
        kotak([0.2, 0.02, 0.05], [0.22, -D / 2 - 0.03, zb + 0.36], polos([0.1, 0.1, 0.12], 0.4), 0.005, at);
        kotak([W + 0.02, D + 0.03, 0.07], [0, 0, zb - H / 2 + 0.04], polos([0.08, 0.05, 0.04], 0.4), 0.01, at);
      },
      wajah: (kp, zk) => kotak([0.24, 0.035, 0.06], [0, FD - 0.014, zk - 0.09], polos([0.03, 0.025, 0.02], 0.5), 0.025, kp),
      rambut(kp, zk) {
        const m = polos([0.04, 0.035, 0.03], 0.5);
        for (const sx of [-1, 1]) kotak([0.05, HD * 0.8, HH * 0.4], [sx * (HW / 2 + 0.01), 0.04, zk + HH * 0.18], m, 0.02, kp);
        kotak([HW * 0.9, 0.05, HH * 0.35], [0, HD / 2 + 0.005, zk + HH * 0.18], m, 0.02, kp);
      } };
  },
  buwati() {
    const blus = tekstur(TEX + 'bunga_wati.png', 1.6), ker = kain([0.85, 0.6, 0.12], 0.9), cel = kain([0.95, 0.95, 0.92], 0.8);
    return { kulit: kulitM([0.62, 0.38, 0.25]), baju: blus, rok: kain([0.08, 0.07, 0.09], 0.8), sepatu: polos([0.6, 0.35, 0.2], 0.5), kerudung: ker,
      detail(at, zb, c) {
        kotak([W * 0.7, 0.03, H * 0.75], [0, -D / 2 - 0.012, zb - 0.06], cel, 0.02, at);
        kotak([W * 0.75, 0.03, 0.5], [0, -D / 2 - 0.03, zb - H / 2 - 0.22], cel, 0.02, at);
        kotak([0.3, 0.035, 0.16], [0, -D / 2 - 0.035, zb - H / 2 - 0.18], polos([0.88, 0.3, 0.25], 0.7), 0.01, at);
        kotak([W * 0.8, D + 0.08, 0.36], [0, 0, zb + H / 2 - 0.12], c.kerudung, 0.15, at);
      },
      rambut: (kp, zk, c) => kerudungBulat(kp, zk, c.kerudung, [0.98, 0.95, 0.85]) };
  },
  dodi() {
    const kaus = tekstur(TEX + 'kaus_dodi.png', 1.2);
    return { kulit: kulitM([0.55, 0.32, 0.2]), baju: kaus, kulit_lengan: 0.5, celana: kain([0.15, 0.17, 0.2], 0.8), celana_pendek: 0.5, sepatu: polos([0.15, 0.15, 0.17], 0.5), sol: polos([0.9, 0.9, 0.9], 0.6),
      detail(at, zb) {
        kotak([0.36, 0.06, 0.05], [0, -D / 2 + 0.01, zb + H / 2 - 0.01], polos([0.9, 0.2, 0.2], 0.6), 0.015, at);
        kotak([0.18, 0.01, 0.22], [0, -D / 2 - 0.006, zb + 0.05], polos([0.95, 0.85, 0.2], 0.6), 0.01, at);
      },
      rambut(kp, zk) {
        const m = polos([0.03, 0.025, 0.02], 0.45), topi = kain([0.8, 0.12, 0.1], 0.6);
        kotak([HW + 0.04, HD + 0.04, 0.12], [0, 0.02, zk + HH / 2 - 0.01], m, 0.05, kp);
        silinder([HW + 0.06, HD + 0.06, 0.16], [0, 0.02, zk + HH / 2 + 0.07], topi, kp, 0.07);
        kotak([HW * 0.8, 0.3, 0.03], [0, -HD / 2 - 0.1, zk + HH / 2 + 0.01], topi, 0.03, kp, [R(-8), 0, 0]);
        for (const sx of [-1, 1]) kotak([0.05, HD * 0.5, HH * 0.35], [sx * (HW / 2 + 0.015), 0.05, zk + HH * 0.2], m, 0.02, kp);
      } };
  },
  lala() {
    const gaun = tekstur(TEX + 'gaun_lala.png', 1.8);
    return { skala: 0.68, kulit: kulitM([0.68, 0.44, 0.31]), baju: gaun, rok: gaun, panjang_rok: 0.55, kulit_lengan: 0.55, sepatu: polos([0.95, 0.5, 0.6], 0.5),
      detail(at, zb) {
        kotak([0.4, 0.05, 0.08], [0, -D / 2 - 0.01, zb + H / 2 - 0.05], polos([1, 1, 1], 0.7), 0.03, at);
        kotak([0.16, 0.04, 0.08], [0, -D / 2 - 0.03, zb + H / 2 - 0.1], polos([0.9, 0.3, 0.4], 0.5), 0.02, at);
      },
      rambut(kp, zk) {
        const m = polos([0.04, 0.028, 0.022], 0.45);
        silinder([HW + 0.07, HD + 0.07, 0.24], [0, 0.02, zk + HH / 2 + 0.02], m, kp, 0.11);
        kotak([HW + 0.06, 0.08, HH * 0.75], [0, HD / 2 + 0.02, zk + HH * 0.12], m, 0.04, kp);
        poniLembut(kp, zk, m, 3, -0.24, 0.24, 8, [0.14, 0.18]);
        for (const sx of [-1, 1]) {
          helai(kp, [sx * (HW / 2 + 0.06), 0.12, zk + HH * 0.32], [sx * 0.35, 0.15, -1], 0.36, 0.1, m, 0.9, 0.4);
          bola([0.06, 0.06, 0.045], [sx * (HW / 2 + 0.06), 0.12, zk + HH * 0.34], polos([0.9, 0.3, 0.4], 0.4), kp);
        }
      } };
  },
  busri() {
    const daster = tekstur(TEX + 'daster_sri.png', 1.4);
    return { kulit: kulitM([0.6, 0.37, 0.24]), baju: daster, rok: daster, panjang_rok: 0.85, kulit_lengan: 0.42, sepatu: polos([0.2, 0.4, 0.7], 0.5),
      rambut(kp, zk) {
        const m = polos([0.03, 0.025, 0.022], 0.45);
        silinder([HW + 0.07, HD + 0.07, 0.24], [0, 0.02, zk + HH / 2 + 0.01], m, kp, 0.11);
        kotak([HW + 0.06, 0.08, HH * 0.6], [0, HD / 2 + 0.02, zk + HH * 0.2], m, 0.04, kp);
        bola([0.16, 0.14, 0.13], [0, 0.06, zk + HH / 2 + 0.17], m, kp);
        poniLembut(kp, zk, m, 11, -0.24, 0.1, 6, [0.12, 0.15]);
        kotak([0.14, 0.03, 0.04], [0.17, -HD / 2 - 0.02, zk + HH * 0.47], polos([0.3, 0.7, 0.6], 0.3), 0.01, kp);
      } };
  },
};

// ---------------------------------------------------------------- rangka
export function buatTokoh(nama, { posisi = [0, 0], putar = 0, pakaian = {}, id = nama } = {}) {
  const c = Object.assign(RESEP[nama](), pakaian);
  const root = new THREE.Group(); M.scene.add(root);
  const r = { nama, id, root, kaki: [], bahu: [], siku: [], skala: c.skala || 1 };
  const pg = r.pinggul = grup([0, 0, SH + LH], root);
  for (const sx of [-1, 1]) {
    const k = grup([sx * W / 4, 0, 0], pg); r.kaki.push(k);
    if (!c.rok) {
      if (c.celana_pendek) {
        const p = c.celana_pendek;
        kotak([W / 2 - 0.004, D, LH * p], [0, 0, -LH * p / 2], c.celana, 0.02, k);
        kotak([W / 2 - 0.05, D - 0.05, LH * (1 - p) + 0.01], [0, 0, -LH * p - LH * (1 - p) / 2], c.kulit, 0.02, k);
      } else kotak([W / 2 - 0.004, D, LH], [0, 0, -LH / 2], c.celana, 0.02, k);
      if (c.lipatan) kotak([W / 2 - 0.01, D + 0.006, 0.06], [0, 0, -LH + 0.03], c.lipatan, 0.01, k);
    } else kotak([W / 2 - 0.08, D - 0.08, LH * 0.5], [0, 0, -LH * 0.75], c.kulit, 0.02, k);
    kotak([W / 2 - 0.01, D + 0.12, SH], [0, -0.05, -LH - SH / 2], c.sepatu, 0.05, k);
    if (c.sol) {
      kotak([W / 2, D + 0.13, 0.045], [0, -0.05, -LH - SH + 0.022], c.sol, 0.015, k);
      for (let j = 0; j < 3; j++) kotak([W / 2 * 0.55, 0.01, 0.012], [0, -(D + 0.12) / 2 - 0.05 - 0.002, -LH - SH * 0.45 + j * 0.025], c.sol, 0.003, k);
    }
  }
  const pr = c.panjang_rok || 1;
  if (c.rok) {
    r.rok = kotak([W + 0.06, D + 0.06, LH * pr + 0.02], [0, 0, -LH * pr / 2 + 0.01], c.rok, 0.04, pg);
    if (c.motif_rok) kotak([W + 0.07, D + 0.07, 0.07], [0, 0, -LH * pr + 0.05], c.motif_rok, 0.02, pg);
  }
  const at = r.atas = grup([0, 0, 0], pg);
  kotak([W, D, H], [0, 0, H / 2], c.baju, 0.035, at);
  if (c.detail) c.detail(at, H / 2, c);
  const kh = c.kulit_lengan ?? 0.13, L1 = H * 0.5, Lb = H - kh, lm = c.lengan || c.baju;
  for (const sx of [-1, 1]) {
    const b = grup([sx * (W / 2 + AW / 2 + 0.005), 0, H], at); r.bahu.push(b);
    kotak([AW, D, L1 + 0.02], [0, 0, -L1 / 2], Lb >= L1 ? lm : c.kulit, 0.035, b);
    silinder([D * 0.98, D * 0.98, AW * 0.97], [0, 0, -L1], Lb > L1 + 0.02 ? lm : c.kulit, b, 0.02, [0, R(90), 0]);
    const s = grup([0, 0, -L1], b); r.siku.push(s);
    if (Lb > L1) {
      kotak([AW, D, Lb - L1], [0, 0, -(Lb - L1) / 2], lm, 0.035, s);
      kotak([AW - 0.01, D - 0.01, kh + 0.02], [0, 0, -(Lb - L1) - kh / 2], c.kulit, 0.03, s);
      if (c.manset) kotak([AW + 0.008, D + 0.008, 0.07], [0, 0, -(Lb - L1) + 0.035], c.manset, 0.015, s);
    } else {
      kotak([AW - 0.01, D - 0.01, H - L1], [0, 0, -(H - L1) / 2], c.kulit, 0.03, s);
      if (c.manset) kotak([AW + 0.008, D + 0.008, 0.06], [0, 0, -(Lb - (H - L1)) / 2 + 0.03], c.manset, 0.015, b);
    }
  }
  kotak([0.24, 0.24, 0.08], [0, 0, H + 0.03], c.kulit, 0.02, at);
  const kp = r.kepala = grup([0, 0, H + 0.06], at);
  r.wajahM = kepalaBulat(kp, nama, c.kulit);
  c.wajah?.(kp, HH / 2, c);
  c.rambut?.(kp, HH / 2, c);
  const sk = c.skala || 1, lb = c.lebar || 1;
  root.scale.set(sk * lb, sk * (1 + (lb - 1) * 0.6), sk);
  r.gerak = new Gerak(r, posisi, putar);
  M.tokoh.push(r);
  return r;
}

// ---------------------------------------------------------------- gerak (keyframe halus per frame)
const halus = t => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
class Jalur {
  constructor(v) { this.k = [[-1e9, v]]; }
  nilai(f) {
    const k = this.k; if (f <= k[0][0]) return k[0][1];
    for (let i = 1; i < k.length; i++) if (f <= k[i][0]) {
      const [f0, a] = k[i - 1], [f1, b] = k[i]; if (f1 === f0) return b;
      const t = halus((f - f0) / (f1 - f0));
      return Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * t) : a + (b - a) * t;
    }
    return k[k.length - 1][1];
  }
  ke(f0, f1, v) {   // tahan nilai sekarang sampai f0, lalu beralih halus ke v di f1
    const awal = this.nilai(f0);
    this.k = this.k.filter(([f]) => f < f0); this.k.push([f0, awal], [f1, v]);
  }
}
export class Gerak {
  constructor(r, posisi, putar) {
    this.r = r; this.pos = new Jalur([...posisi]); this.putar = new Jalur(putar); this.duduk = new Jalur(0); this.alas = new Jalur(0.5);
    this.yaw = new Jalur(0); this.pitch = new Jalur(0); this.lengan = [new Jalur([0, 0, -6]), new Jalur([0, 0, -6])];
    this.langkah = []; this.angguks = []; this.gesturs = []; this.fase = Math.random() * 6; this.hidupKuat = 1;
  }
  jalan(f0, f1, dari, ke, { langkah = 16, ayun = 28, lari = false } = {}) {
    this.pos.ke(f0, f0, dari ? [...dari] : this.pos.nilai(f0));
    this.pos.k.push([f1, [...ke]]); this.pos.k.sort((a, b) => a[0] - b[0]);
    this.langkah.push({ f0, f1, langkah: lari ? langkah * 0.6 : langkah, ayun: lari ? ayun * 1.5 : ayun, lari }); return this;
  }
  pindah(f0, f1, ke) { this.pos.ke(f0, f1, [...ke]); return this; }
  putar_ke(f0, f1, deg) { this.putar.ke(f0, f1, deg); return this; }
  duduk_di(f0, f1, tinggi = 0.5) { this.alas.ke(f0, f0, tinggi); this.duduk.ke(f0, f1, 1); return this; }
  berdiri(f0, f1) { this.duduk.ke(f0, f1, 0); return this; }
  toleh(f0, f1, { z = 0, x = 0 } = {}) { this.yaw.ke(f0, f1, z); this.pitch.ke(f0, f1, x); return this; }
  lengan_ke(k, f0, f1, { bahu_x = 0, bahu_y = 0, siku = -6 } = {}, tahan = null, kembali = 12) {
    this.lengan[k].ke(f0, f1, [bahu_x, bahu_y, siku]);
    if (tahan) this.lengan[k].ke(tahan, tahan + kembali, [0, 0, -6]);
    return this;
  }
  angguk(f, dur = 8, deg = 10) { this.angguks.push([f, dur, deg]); return this; }
  gestur(k, puncak, deg = 14) { for (const p of puncak) this.gesturs.push([k, p, deg]); return this; }
  terapkan(f) {
    const r = this.r, [x, y] = this.pos.nilai(f), s = this.duduk.nilai(f), alas = this.alas.nilai(f);
    let bob = 0, ayunKaki = 0, condong = 0;
    for (const L of this.langkah) if (f >= L.f0 && f <= L.f1) {
      const t = (f - L.f0) / Math.max(1, L.f1 - L.f0), kuat = Math.min(1, t * 6, (1 - t) * 6);
      const ph = (f - L.f0) / L.langkah * 2 * Math.PI;
      ayunKaki = Math.sin(ph) * L.ayun * kuat; bob = Math.abs(Math.cos(ph)) * (L.lari ? 0.09 : 0.05) * kuat; condong = (L.lari ? 12 : 5) * kuat;
    }
    const det = f / 30, napas = Math.sin(det * 2 * Math.PI / 3.4 + this.fase) * this.hidupKuat;
    r.root.position.set(x, y, bob + s * (alas - (SH + LH) * r.skala + 0.23 * r.skala));
    r.root.rotation.z = R(this.putar.nilai(f));
    r.kaki[0].rotation.x = R(ayunKaki) - s * Math.PI / 2; r.kaki[1].rotation.x = R(-ayunKaki) - s * Math.PI / 2;
    if (r.rok) r.rok.scale.z = 1 - s * 0.55, r.rok.position.z = -UKURAN.LH * 0.5 * (1 - s * 0.55) + 0.01;
    r.atas.rotation.x = R(-condong + napas * 0.6 - s * 4);
    r.atas.rotation.y = R(Math.sin(det * 2 * Math.PI / 5.1 + this.fase) * 1.2 * this.hidupKuat);
    let ang = 0;
    for (const [fa, dur, deg] of this.angguks) if (f >= fa && f <= fa + dur) ang += Math.sin((f - fa) / dur * Math.PI) * deg;
    r.kepala.rotation.set(R(-this.pitch.nilai(f) - ang + Math.sin(det * 2 * Math.PI / 4.3 + this.fase * 2) * 1.5 * this.hidupKuat), 0,
      R(this.yaw.nilai(f) + Math.sin(det * 2 * Math.PI / 6.7 + this.fase) * 2.5 * this.hidupKuat), 'ZXY');
    const ayunLengan = -ayunKaki * 0.9;
    for (let k = 0; k < 2; k++) {
      const [bx, by, sk] = this.lengan[k].nilai(f);
      let ges = 0; for (const [kk, p, deg] of this.gesturs) if (kk === k && f >= p - 4 && f <= p + 8) ges += Math.sin((f - p + 4) / 12 * Math.PI) * deg;
      const duduk = s * 30;
      r.bahu[k].rotation.set(R(bx - duduk + (k ? ayunLengan : -ayunLengan)), R((k ? -1 : 1) * (by + 4)), 0);
      r.siku[k].rotation.x = R(sk - ges - Math.abs(ayunLengan) * 0.6 - s * 20);
    }
  }
}
