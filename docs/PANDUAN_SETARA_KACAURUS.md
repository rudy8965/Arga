# Panduan video Arga setara video acuan 3D balok (mulai 24 Des 2026)

Dipakai untuk setiap video Arga baru, bersama CLAUDE.md.

## Gambar
- Cahaya: panggil `arga/cahaya_terang.terapkan(sc)` di akhir `bangun()`. Gambar terang, lampu putih hangat,
  wajah selalu terbaca, juga di adegan malam (lampu tetap terlihat di gambar).
- Framing: kepala dan bahu utuh. Kepala tidak boleh terpotong di atas kecuali shot kaget sangat dekat
  paling banyak satu per bagian. Latar tetap terbaca (fstop minimal 5,6 lewat cahaya_terang).
- Wajah: pakai `tokoh/wajah_ekspresif.pasang(t, folder)` menggantikan `wajah_hidup.pasang`. Setiap kalimat
  penting punya reaksi wajah yang jelas (nyengir, kaget, kesal).

## Shot
- Layar HP penuh paling banyak 1 dari 6 shot. Sisanya HP terlihat dari balik bahu, dengan wajah yang bereaksi.
- Selang-seling: wajah pembicara, wajah yang bereaksi, lebar dua tokoh. Satu shot rata-rata 2 sampai 3 detik.
- Tiap seri punya minimal satu latar di luar rumah (sekolah, gang, warung, pos RT, parkiran), dibuat baru.

## Cerita dan durasi
- Satu bagian 1:30 sampai 2:00. Judul sudut pandang "aku" + angka atau detail aneh + emoji + (Bagian x/3).

## Sampul
- Gaya tebal (baru): satu wajah tokoh close-up dengan ekspresi kuat, gradasi gelap di bawah, label kuning kecil
  BAGIAN x/3, judul dua baris huruf tebal (Oswald Bold) putih lalu kuning, nama seri kecil
  (`scripts/sampul_tebal.py`). Gaya Special Elite yang lama tetap boleh dipakai; Xb yang memilih per video.
  Tokoh selalu diberi garis tepi putih tipis bercahaya.

## Produksi
- VO dibuat Claude lewat konektor ElevenLabs dari naskah, tidak perlu rekaman dari Xb.
- Cahaya hemat: `CT.terapkan(sc)` sudah memakai pantulan cahaya hemat (max 4, diffuse 2), 12-14% lebih cepat per frame.
- Render: workflow video memanggil `.github/workflows/render-cepat.yml` (workflow_call). Adegan dibangun sekali
  (`scripts/siapkan_blend.py`), lalu tiap runner hanya membuka .blend dan merender (`scripts/render_blend.py`).
- Pratinjau: job rakit membuat video 360x640 dan lembar gambar (`scripts/pratinjau.py`) di cabang `pratinjau`,
  folder `<video>/`. Claude memeriksanya lewat git fetch sebelum Xb mengunduh video besar.
- Sampul: gambar dari `video/<nama>/sampul.py`, judul gaya tebal lewat `scripts/sampul_tebal.py`.

## Ciri tambahan dari TikTok Kacaurus (25 Des 2026)

Dilihat dari video Kacaurus "Utang Rp2.000 di Malam Natal" bagian 3.

1. **Shot ditahan 4-7 detik.** Biarkan tokoh berakting dalam satu shot (menoleh, berkedip, mulut bergerak) dan jangan ganti kamera tiap 2 detik. Ganti shot hanya saat kejadian atau pembicara berganti.
2. **Lebih banyak dialog tokoh.** Sebagian besar kalimat diucapkan tokoh, narator hanya sesekali untuk penghubung. Subtitle 1-3 kata pakai `scripts/hamparan.py`: `H.subtitle_tokoh(im, "Gantian", "abah")`; label nama dan warna teks khas tiap tokoh, narator `tokoh=None` putih tanpa label.
3. **Dunia ramai.** Setiap latar luar rumah punya 2-5 figuran dari `tokoh/figuran.py` (`FG.buat`, lalu `FG.taruh_hidup` supaya kepala menoleh, badan bernapas dan mata berkedip). Figuran tetap dalam fokus, jangan diburamkan habis.
4. **Prop bertulisan jelas.** Pakai `arga/prop_tulisan.py`: `PT.kertas` (tulisan tangan, font Patrick Hand), `PT.uang` (uang mainan, bukan tiruan uang asli), `PT.papan` (papan warung/RT). Maksimal 3 baris pendek supaya terbaca di layar HP.
5. **Tanpa watermark.** Video Arga tidak memakai watermark akun (permintaan Xb 25 Des 2026).
