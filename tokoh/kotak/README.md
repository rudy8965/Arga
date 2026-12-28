# Keluarga Arga gaya kotak balok

Desain baru keluarga Arga dan tokoh pendukungnya, dibuat sendiri dan disetujui Xb pada 28 Des 2026
(bukan avatar atau logo Roblox). File tokoh lama di `tokoh/` tidak dipakai dan tidak diubah.

## Tokoh
`tokoh_kotak.buat(nama, lokasi, putar)` membangun tokoh dengan rangka gerak dan mengembalikan `Rangka`.

- Keluarga: `arga` (hoodie hijau, jins hitam), `nayla` (sweter lavender, jins biru muda), `bunda` (kerudung merah muda, tunik parang), `abah` (batik kawung, peci, kacamata).
- Pendukung: `nenek` (kebaya, kain sogan, konde), `pakrt` (safari khaki, kumis), `buwati` (kerudung kuning, blus bunga, celemek), `dodi` (topi merah, kaus garis), `lala` (anak, gaun kuning), `busri` (daster ungu, cepol).
- Rangka: `root`, `pinggul`, `kaki[0/1]`, `atas` (badan), `bahu[0/1]`, `siku[0/1]` (dengan sendi bulat), `kepala`.
- Wajah gambar datar: `r.wajah(ekspresi, kedip, mulut)`; ekspresi `netral senang kaget sedih marah`, mulut `m a buka a_kecil o u e i` (dari `wajah.py`, disimpan di `tex/wajah/`).

## Gerak
`gerak_kotak.Gerak(rangka, f0, f1)`: `jalan`, `putar_ke`, `duduk_di`, `toleh`, `angguk`, `lengan`, `gestur`, `hidup` (napas, goyang kepala, pindah tumpuan), lalu `tulis()`.
`gerak_kotak.Jadwal`: ekspresi, kedip otomatis, dan `bicara(rekaman, frame_mulai, teks)` untuk mulut ikut suara (selalu beri teks kalimatnya).
`sinkron_kotak.py` memakai cara yang sama dengan `arga/sinkron_bibir.py`, disalin supaya tidak bergantung pada tokoh lama.

## Skrip
- `potret.py -- <nama> keluaran.png`: potret studio satu tokoh.
- `contoh_klip_uji.py -- folder_frame`: klip uji 9 detik (jalan, duduk, bicara, ekspresi). Rekaman uji dari folder `VO`.
- `motif.py`: menggambar motif kain tokoh pendukung (kawung dan parang sudah ada di `tex/`). `wajah.py`: menggambar wajah per keadaan.

Semua butuh `bpy` (Blender 5.x sebagai modul Python) dan ffmpeg. Contoh hasil di `docs/keluarga-kotak/`.
