"""Subtitle Aku Cuma Pembawa Tombak (gaya gasular, disetujui Xb 1 Jan 2027): satu kata besar kuning bergradasi, font Luckiest Guy,
garis gelap tebal, tepat di tengah dan di dalam batas aman layar 9:16 (lebar teks paling banyak 72% layar, pusat di 70% tinggi)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = str(Path(__file__).resolve().parents[2] / "font" / "LuckiestGuy-Regular.ttf")
LEBAR_AMAN = 0.72
Y_ATAS = 0.70


def tulis(im, teks):
    W, H = im.size
    w = " ".join(teks.upper().split()[:3])
    f = ImageFont.truetype(FONT, 112)
    while f.getlength(w) > W * LEBAR_AMAN and f.size > 30: f = ImageFont.truetype(FONT, f.size - 6)
    x = (W - f.getlength(w)) / 2; y = int(H * Y_ATAS)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).text((x, y), w, font=f, fill=255); bb = mask.getbbox()
    if not bb: return im
    grad = Image.new("RGB", im.size); gd = ImageDraw.Draw(grad)
    for yy in range(bb[1], bb[3] + 1):
        t = (yy - bb[1]) / max(1, bb[3] - bb[1]); gd.line([(0, yy), (W, yy)], fill=(255, int(228 - 70 * t), int(60 - 40 * t)))
    d = ImageDraw.Draw(im)
    d.text((x, y + 8), w, font=f, fill=(40, 20, 10), stroke_width=14, stroke_fill=(40, 20, 10))
    d.text((x, y), w, font=f, fill=(60, 30, 10), stroke_width=12, stroke_fill=(60, 30, 10))
    im.paste(grad, (0, 0), mask)
    return im
