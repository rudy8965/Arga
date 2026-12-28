# Keluarga Arga gaya kotak balok

Desain baru keluarga Arga (Arga, Kak Nayla, Bunda, Abah), dibuat sendiri dan disetujui Xb pada 28 Des 2026.
File tokoh lama di `tokoh/` tidak diubah.

- `tokoh_kotak.py`: membangun satu tokoh dan merender potret studionya.
  `python3 tokoh_kotak.py -- <arga|nayla|bunda|abah> keluaran.png` (butuh `bpy`; SAMPEL bawaan 16, PERSEN bawaan 100).
- `wajah.py`: menggambar wajah datar tiap tokoh ke `tex/wajah_<nama>.png` dan `tex/wajah.json`.
- `motif.py`: menggambar motif batik kawung (Abah) dan parang (Bunda) ke `tex/`.
- Contoh hasil: `docs/keluarga-kotak/`.

Ciri desain: badan lebar, lengan selebar setengah badan dengan ujung warna kulit, kepala silinder membulat,
wajah gambar datar (alis tebal, mata setengah terpejam), baju baru per tokoh:
Arga hoodie hijau dan jins hitam, Kak Nayla sweter lavender berkerah putih dan jins biru muda,
Bunda kerudung merah muda dengan tunik parang dan rok coklat, Abah batik kawung, celana khaki, peci, kacamata, kumis.
