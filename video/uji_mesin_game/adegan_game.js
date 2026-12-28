// Klip uji mesin game (28 Des 2026): ruang keluarga, Arga masuk lalu bicara, Kak Nayla duduk, Bunda menjawab, Abah di sofa.
// Contoh cara membuat adegan untuk mesin game; video baru tetap membuat latar dan adegannya sendiri.
import { R, polos, kain, tekstur, menyala, kotak, silinder, kerucut, helai, lantaiPetak, dinding, cahaya, lampuTitik, sorot, kamera } from '/mesin_game/mesin.js';
import { buatTokoh } from '/mesin_game/tokoh.js';

export function bangun(M) {
  // ---------------- ruang keluarga
  lantaiPetak();
  dinding([40, 14], [0, 3.1, 7], [0.85, 0.62, 0.4]);
  kotak([40, 0.1, 0.2], [0, 3.06, 0.1], polos([0.45, 0.27, 0.16], 0.5), 0.01);
  const SOFA = kain([0.62, 0.22, 0.16]);
  kotak([2.6, 1.0, 0.5], [-2.6, 2.35, 0.25], SOFA, 0.08);
  kotak([2.6, 0.35, 0.9], [-2.6, 2.85, 0.9], SOFA, 0.08);
  for (const sx of [-1, 1]) kotak([0.3, 1.05, 0.75], [-2.6 + sx * 1.4, 2.4, 0.5], SOFA, 0.08);
  [[0.95, 0.75, 0.3], [0.3, 0.55, 0.6]].forEach((c, i) => kotak([0.5, 0.18, 0.45], [-3.3 + i * 1.4, 2.6, 0.75], polos(c, 0.9), 0.08, null, [R(-12), 0, R(8 - i * 16)]));
  const BK = polos([0.35, 0.2, 0.1], 0.4);
  [[-2.6, 2.8, 0.8, 0.6, [0.55, 0.75, 0.85]], [-1.5, 3.0, 0.55, 0.75, [0.92, 0.75, 0.5]], [0.3, 2.9, 1.0, 0.7, [0.6, 0.78, 0.55]]].forEach(([fx, fz, w, h, c]) => {
    kotak([w, 0.06, h], [fx, 3.05, fz], BK, 0.015); kotak([w - 0.12, 0.07, h - 0.12], [fx, 3.045, fz], polos(c, 0.5), 0.005);
  });
  kotak([0.45, 0.08, 0.45], [1.6, 3.05, 3.3], polos([0.97, 0.95, 0.9], 0.4), 0.07);
  const HIT = polos([0.02, 0.02, 0.02]);
  kotak([0.025, 0.09, 0.16], [1.6, 3.0, 3.36], HIT, 0.002); kotak([0.12, 0.09, 0.025], [1.66, 3.0, 3.3], HIT, 0.002);
  kotak([1.4, 0.08, 1.7], [3.0, 3.06, 2.4], menyala([1, 0.93, 0.78], 0.9), 0.01);
  kotak([1.5, 0.1, 0.08], [3.0, 3.03, 2.4], BK, 0.01); kotak([0.08, 0.1, 1.8], [3.0, 3.03, 2.4], BK, 0.01);
  kotak([0.45, 0.14, 2.3], [2.1, 2.98, 2.3], kain([0.93, 0.82, 0.55]), 0.06);
  // lampu berdiri: sumber cahaya terlihat
  silinder([0.06, 0.06, 1.9], [-3.9, 2.6, 0.95], polos([0.2, 0.18, 0.15], 0.3, 0.8), null, 0.005);
  kerucut(0.38, 0.24, 0.45, [-3.9, 2.6, 2.05], menyala([1, 0.78, 0.45], 1.6), null, true).castShadow = false;
  lampuTitik([-3.9, 2.6, 1.95], [1, 0.72, 0.42], 10, 10);
  kotak([1.1, 0.7, 0.08], [-2.6, 0.75, 0.5], BK, 0.02);
  for (const dx of [-0.45, 0.45]) for (const dy of [-0.25, 0.25]) kotak([0.06, 0.06, 0.46], [-2.6 + dx, 0.75 + dy, 0.23], BK, 0.01);
  kotak([0.2, 0.2, 0.26], [-2.8, 0.75, 0.67], polos([0.9, 0.7, 0.3], 0.15), 0.04);
  kotak([0.4, 0.3, 0.03], [-2.4, 0.8, 0.555], polos([0.9, 0.88, 0.82], 0.8), 0.005, null, [0, 0, R(12)]);
  const POT = polos([0.72, 0.38, 0.24], 0.6), DAUN = polos([0.18, 0.48, 0.2], 0.6);
  const tanaman = (x, y, sk) => {
    kotak([0.5 * sk, 0.5 * sk, 0.55 * sk], [x, y, 0.275 * sk], POT, 0.05);
    for (let i = 0; i < 9; i++) { const a = i * 0.7; helai(null, [x + Math.cos(a) * 0.08, y + Math.sin(a) * 0.08, 0.5 * sk], [Math.cos(a) * 0.6, Math.sin(a) * 0.6, 1], 0.7 * sk, 0.12 * sk, DAUN, 0.25, 0.8); }
  };
  tanaman(3.9, 2.5, 1.4); tanaman(-2.3, -3.6, 1.3); tanaman(2.9, -3.9, 1.0);
  const karpet = tekstur('/tokoh/kotak/tex/kawung.png', 1); karpet.map.repeat.set(3.4, 2);
  kotak([4.5, 2.6, 0.02], [0, -0.1, 0.01], karpet, 0.01);
  kotak([0.9, 0.6, 0.5], [3.0, 1.5, 0.25], kain([0.3, 0.45, 0.6]), 0.06);

  // ---------------- cahaya: lampu utama hangat + cahaya dinding dari atas
  cahaya({ kuatLangit: 0.85, kuatKunci: 2.2 });
  sorot([0, 0.5, 6.5], [0, 3.1, 4.2], [1, 0.78, 0.5], 40, 55, 14);

  // ---------------- tokoh dan gerak (sama dengan klip uji Blender)
  const P = M.data.puncak;
  const abah = buatTokoh('abah', { posisi: [-2.75, 2.32], putar: 10 });
  const bunda = buatTokoh('bunda', { posisi: [-1.1, 0.55], putar: 24 });
  const nayla = buatTokoh('nayla', { posisi: [2.2, 0.8], putar: -16 });
  const arga = buatTokoh('arga', { posisi: [3.9, 0.3], putar: -90 });
  abah.gerak.duduk_di(0, 0, 0.5).toleh(0, 0, { z: 8, x: -14 }).toleh(46, 60, { z: -30 }).toleh(250, 262, { z: -18 });
  abah.gerak.lengan_ke(0, 0, 0, { bahu_x: -10, bahu_y: 4, siku: -30 }).lengan_ke(1, 0, 0, { bahu_x: -10, bahu_y: -4, siku: -30 });
  abah.gerak.angguk(220, 12, 8);
  arga.gerak.jalan(1, 52, [3.9, 0.3], [1.05, 0.4]).putar_ke(54, 66, -32).toleh(48, 58, { z: -12, x: 3 });
  arga.gerak.toleh(100, 110, { z: -8, x: -4 }).lengan_ke(1, 106, 116, { bahu_x: -22, bahu_y: 6, siku: -65 }, 168).gestur(1, P.arga, 16);
  for (const p of P.arga) arga.gerak.angguk(p, 6, 9);
  arga.gerak.lengan_ke(0, 166, 176, { bahu_x: -6, siku: -20 }).toleh(166, 176, { z: -26, x: -10 }).toleh(226, 238, { z: -14, x: 4 }).angguk(250, 8, 12);
  nayla.gerak.toleh(22, 34, { z: -35 }).putar_ke(58, 64, 60).toleh(58, 64, { z: 0 });
  nayla.gerak.jalan(62, 82, null, [3.0, 1.3], { langkah: 20, ayun: 26 }).putar_ke(82, 92, -12).toleh(82, 92, { z: -25 }).duduk_di(90, 108, 0.5);
  bunda.gerak.toleh(30, 46, { z: 16 }).lengan_ke(0, 172, 184, { bahu_x: -30, bahu_y: 12, siku: -55 }, 240, 14).gestur(0, P.bunda, 14);
  for (const p of P.bunda) bunda.gerak.angguk(p, 5, 10);

  // ---------------- kamera
  const A = kamera([-0.3, -8.6, 1.75], [-0.3, 1.0, 1.45], 30), C = kamera([2.5, -3.2, 1.8], [3.0, 1.3, 1.3], 30), B = kamera([0.0, -5.6, 2.2], [0.0, 0.5, 1.7], 28);
  const S = kamera([0.75, -2.0, 1.95], [1.05, 0.4, 2.3], 32);
  return {
    render: { ao: true, pendar: 0.12, vignet: 0.3 },
    kamera: f => (f < 59 ? A : f < 101 ? C : B),
    sampul: () => ({ frame: 250, kamera: S, judul: { bagian: 'UJI MESIN GAME', baris1: 'KELUARGA KOTAK', baris2: 'TANPA BLENDER', kecil: 'Klip uji' } }),
  };
}
