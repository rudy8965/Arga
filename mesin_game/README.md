# Mesin game Arga (tanpa Blender)

Disetujui Xb 28 Des 2026 ("Pakai mesin game"). Video keluarga kotak dirender seperti game: three.js (WebGL) di Chrome
tanpa layar, jalan di CPU tanpa GPU. Sekitar 2 detik per frame 1080x1920 per runner (2 proses), jauh lebih cepat dari
Cycles. Cahaya lebih sederhana dari Blender: bayangan dari satu lampu utama, bayangan sentuh (AO) di sudut dan kaki,
dinding bergradasi, tanpa pantulan cahaya antar benda dan tanpa latar buram.

## Isi
- `mesin.js`: dunia, bahan (`polos`, `kain`, `tekstur`, `menyala`), bentuk (`kotak`, `silinder`, `kerucut`, `bola`, `helai`),
  `lantaiPetak`, `dinding` bergradasi, cahaya (`cahaya`, `lampuTitik`, `sorot`), `kamera`/`geserKamera` (lensa sama dengan Blender).
- `tokoh.js`: `buatTokoh(nama, {posisi, putar, pakaian})` untuk arga, nayla, bunda, abah, nenek, pakrt, buwati, dodi, lala, busri
  (bentuk sama dengan `tokoh/kotak/tokoh_kotak.py`, tidak diubah). `pakaian` mengganti baju per video, mis.
  `{baju: kain([0.2,0.3,0.6]), celana: kain([0.1,0.1,0.2]), detail: null}`.
  Gerak: `r.gerak.jalan(f0, f1, dari, ke, {lari})`, `pindah`, `putar_ke`, `duduk_di`, `berdiri`, `toleh`, `lengan_ke`, `angguk`, `gestur`;
  napas, goyang kepala dan pindah tumpuan otomatis.
- `wajah_game.py`: jadwal wajah per frame (ekspresi, kedip otomatis, mulut ikut suara + teks) memakai `tokoh/kotak/wajah.py`.
- `render.mjs`: render frame (`--video --dari --sampai --keluar --proses 2`) atau sampul (`--sampul folder`).
- `sampul_game.py`: judul sampul lewat `scripts/sampul_tebal.py` (garis tepi putih bercahaya pada tokoh).

## Video baru
Folder `video/<nama>/` berisi `waktu.py` (AKHIR, FPS, subtitle), `wajah_game.py` (`jadwal()`), `adegan_game.js`
(`bangun(M)` mengembalikan `kamera(f)`, `sampul()`, opsional `setiapFrame(f)` dan `render`), `rakit.py`, `vo/`.
Contoh lengkap: `video/uji_mesin_game/`. Render dan rakit di GitHub: workflow `render-mesin-game.yml`
(dipanggil dari workflow video sendiri, lihat `video-uji-mesin-game.yml`).

Di komputer sendiri:
```
cd mesin_game && npm install --legacy-peer-deps && cd ..
python mesin_game/wajah_game.py uji_mesin_game
node mesin_game/render.mjs --video uji_mesin_game --dari 1 --sampai 280 --keluar /tmp/frame --proses 2
```
