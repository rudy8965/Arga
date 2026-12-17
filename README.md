# Arga

Studio video pendek bergaya 3D mainan balok: tokoh berkepala kotak besar, wajah sederhana, lampu hangat yang terlihat, latar buram dan garis tepi tipis. Video vertikal 9:16 untuk Shorts dan TikTok.

Semua dibuat dengan Python: Blender (`bpy`, Cycles) untuk render, Pillow untuk tekstur, wajah, subtitle dan sampul, numpy untuk suara latar, ffmpeg untuk merakit MP4.

## Pemeran tetap

Keluarga Arga (`tokoh/keluarga.py`):

- **Arga:** remaja laki-laki, rambut jabrik, kaos kuning bergaris biru.
- **Bunda:** kerudung terakota, gamis krem, celemek hijau bermotif bunga.
- **Abah:** rambut belah samping beruban, kacamata kotak, kemeja batik, celana khaki.
- **Kak Nayla:** kakak perempuan, rambut sebahu, jepit kuning, hoodie marun, jins.

Lembar tokoh: `python scripts/barisan.py --mutu pratinjau` menghasilkan `build/barisan_keluarga.png`.

## Struktur

- `arga/`: mesin bersama (bentuk, bahan, wajah, tokoh, gerak, render).
- `tokoh/`: pemeran tetap dan teksturnya.
- `video/<nama>/`: satu folder per video, berisi latar, tekstur, adegan dan storyboard video itu.
- `scripts/`: render frame, rakit MP4, sampul, suara latar, lembar tokoh.
- `font/`: Oswald (lisensi OFL, lihat `font/OFL-Oswald.txt`).

## Cara membuat video

```
pip install -r requirements.txt
python scripts/render.py kerupuk_terakhir --mutu video
python scripts/rakit.py kerupuk_terakhir --mutu video
python scripts/sampul.py kerupuk_terakhir
```

Mutu render: `cepat` (432x768, untuk cek), `video` (576x1024), `pratinjau` (720x1280), `akhir` (1080x1920).
Hasil ada di `build/<nama>/`: `<nama>.mp4` dan `sampul.png`.
