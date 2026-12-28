// Halaman render mesin game: memuat data wajah dan adegan video, lalu Chrome tanpa layar memanggil renderFrame(f) per frame.
import { THREE, M, mulai, siapkanRender, gambar } from './mesin.js';
import { texWajah } from './tokoh.js';

const Q = new URLSearchParams(location.search);
const VIDEO = Q.get('video');
const lebar = +(Q.get('w') || 1080), tinggi = +(Q.get('h') || 1920);
mulai(lebar, tinggi);
M.dataUrl = `/build/${VIDEO}/`;
M.data = await (await fetch(M.dataUrl + 'wajah.json')).json();
const adegan = await (await import(`/video/${VIDEO}/adegan_game.js`)).bangun(M);
siapkanRender(adegan.render || {});
for (const f in M.data.wajah) for (const n in M.data.wajah[f]) texWajah(M.data.wajah[f][n]);

function atur(f) {
  const w = M.data.wajah[String(f)] || {};
  for (const r of M.tokoh) {
    r.gerak.terapkan(f);
    r.wajahM.map = texWajah(w[r.id] || `${r.nama}_netral_0_diam`);
  }
  adegan.setiapFrame?.(f);
}
window.siap = new Promise(res => { THREE.DefaultLoadingManager.onLoad = res; setTimeout(res, 20000); });
window.renderFrame = (f, mutu = 0.93) => {
  atur(f);
  gambar(adegan.kamera(f));
  return M.renderer.domElement.toDataURL('image/jpeg', mutu);
};
// sampul: gambar penuh + gambar tokoh saja (latar transparan) untuk garis tepi putih bercahaya
window.renderSampul = () => {
  const s = adegan.sampul(); atur(s.frame); s.siapkan?.();
  gambar(s.kamera);
  const penuh = M.renderer.domElement.toDataURL('image/png');
  const bg = M.scene.background; M.latarG.visible = false; M.scene.background = null;
  M.renderer.setClearColor(0x000000, 0); M.renderer.clear(); M.renderer.render(M.scene, s.kamera);
  const tokoh = M.renderer.domElement.toDataURL('image/png');
  M.latarG.visible = true; M.scene.background = bg;
  return { penuh, tokoh, judul: s.judul || {} };
};
window.dimuat = true;
