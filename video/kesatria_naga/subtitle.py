"""Subtitle Hewan Penjagaku Cuma Sebutir Batu (file baru 29 Des 2026, permintaan Xb): huruf lebih kecil, paling banyak 3 kata,
tepat di tengah, selalu di dalam batas aman layar 9:16 (lebar teks paling banyak 76% layar, di atas 25% bawah
yang tertutup tombol aplikasi)."""
import sys
from pathlib import Path
from PIL import ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
from hamparan import FONT   # noqa: E402  (font subtitle yang sama, hanya ukuran dan posisi yang baru)

LEBAR_AMAN = 0.76   # bagian lebar layar yang boleh dipakai teks
Y_TENGAH = 0.70     # pusat subtitle (dari atas); 25% bawah dibiarkan kosong


def tulis(im, teks):
    w, h = im.size
    teks = " ".join(teks.upper().split()[:3])
    d = ImageDraw.Draw(im)
    uk = int(w * 0.064)
    while True:
        f = ImageFont.truetype(str(FONT), uk); garis = max(3, uk // 9)
        if d.textlength(teks, font=f) + 2 * garis <= w * LEBAR_AMAN or uk <= 20: break
        uk -= 2
    d.text((w / 2, h * Y_TENGAH), teks, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=garis, stroke_fill=(30, 18, 12))
    return im
