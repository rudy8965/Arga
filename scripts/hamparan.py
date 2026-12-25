"""Hamparan di atas frame saat perakitan (gaya Kacaurus). Tanpa watermark (permintaan Xb 25 Des).

subtitle_tokoh(im, teks, tokoh): subtitle 1-3 kata huruf tebal; kalau ada tokoh yang bicara,
   di atasnya ada label nama berwarna khas tokoh itu. Narator tanpa label.

Pakai di video/<nama>/rakit.py:

    import hamparan as H
    H.subtitle_tokoh(im, "Gantian", "abah")
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[1]
FONT = AKAR / "font" / "Oswald-Bold.woff"
FONT_TIPIS = AKAR / "font" / "Oswald-SemiBold.woff"

# warna label nama (latar) dan teks ucapan tiap tokoh; narator putih tanpa label
WARNA = {
    "arga": ((255, 255, 255), (255, 255, 255)),
    "bunda": ((246, 160, 190), (255, 214, 228)),
    "abah": ((250, 196, 92), (255, 206, 120)),
    "nayla": ((156, 214, 255), (196, 232, 255)),
    "nenek": ((190, 230, 150), (214, 240, 186)),
    "nek": ((250, 196, 92), (255, 160, 80)),
}
NAMA_TAMPIL = {"arga": "ARGA", "bunda": "BUNDA", "abah": "ABAH", "nayla": "KAK NAYLA", "nenek": "NENEK", "nek": "NEK INAH"}

def subtitle_tokoh(im, teks, tokoh=None, y_bagian=0.74):
    """Subtitle pendek huruf tebal. tokoh=None berarti narator (putih, tanpa label)."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    uk = int(w * 0.085)
    f = ImageFont.truetype(str(FONT), uk)
    warna_label, warna_teks = WARNA.get(tokoh, ((255, 255, 255), (255, 255, 255)))
    baris = teks.upper().split("\n")
    tinggi = int(uk * 1.12)
    y = int(h * y_bagian) - tinggi * len(baris) // 2
    if tokoh:
        fl = ImageFont.truetype(str(FONT), int(uk * 0.36))
        label = NAMA_TAMPIL.get(tokoh, tokoh.upper())
        lb = d.textlength(label, font=fl)
        px, py = int(uk * 0.22), int(uk * 0.06)
        x0 = (w - lb) / 2 - px
        y0 = y - int(uk * 0.52)
        d.rounded_rectangle([x0, y0, x0 + lb + 2 * px, y0 + int(uk * 0.36) + 2 * py + 6], radius=8, fill=warna_label)
        d.text((x0 + px, y0 + py - 2), label, font=fl, fill=(30, 18, 12))
    for b in baris:
        lb = d.textlength(b, font=f)
        d.text(((w - lb) / 2, y), b, font=f, fill=warna_teks, stroke_width=max(3, uk // 8), stroke_fill=(30, 18, 12))
        y += tinggi
    return im
