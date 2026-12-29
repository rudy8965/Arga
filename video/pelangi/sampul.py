"""Sampul Aku Harus Mengumpulkan 7 Warna Pelangi: ilustrasi khusus dari adegan.sampul() (render.mjs --sampul), judul font Luckiest Guy (pilihan Xb),
tokoh diberi garis tepi putih tipis bercahaya (scripts/sampul_tebal.cahaya_tepi).
Pakai: python -m video.pelangi.sampul <folder_sampul> <keluar.jpg>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
from sampul_tebal import cahaya_tepi   # noqa: E402

FONT = str(AKAR / "font" / "LuckiestGuy-Regular.ttf")
UK = (1080, 1920); KUNING = (255, 212, 0); GELAP = (12, 8, 10)


def buat(d, keluar):
    d = Path(d)
    im = Image.open(d / "sampul.png").convert("RGB").resize(UK, Image.LANCZOS)
    im = cahaya_tepi(im, Image.open(d / "sampul_tokoh.png").convert("RGBA").resize(UK, Image.LANCZOS), tebal=5)
    W, H = UK
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(225 * max(0.0, (0.42 - y / H) / 0.42) ** 1.3))
    im = Image.composite(Image.new("RGB", UK, GELAP), im, g.resize(UK))
    dr = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONT, 46)
    teks = "CERITA TAMAT"; lb = dr.textlength(teks, font=fb)
    dr.rounded_rectangle(((W - lb) / 2 - 24, 96, (W + lb) / 2 + 24, 160), radius=10, fill=KUNING)
    dr.text((W / 2, 129), teks, font=fb, fill=GELAP, anchor="mm")
    y = 190
    PELANGI = [(255, 70, 70), (255, 150, 40), (255, 220, 40), (90, 210, 90), (70, 150, 255), (110, 90, 230), (190, 100, 240)]
    for t, warna in (("AKU HARUS MENGUMPULKAN", (255, 255, 255)), ("7 WARNA PELANGI", None)):
        uk = 132
        while uk > 30 and dr.textlength(t, font=ImageFont.truetype(FONT, uk)) > W * 0.9: uk -= 4
        f = ImageFont.truetype(FONT, uk)
        bay = Image.new("L", UK, 0); ImageDraw.Draw(bay).text((W / 2, y), t, font=f, fill=220, anchor="ma", stroke_width=12, stroke_fill=220)
        im.paste(Image.new("RGB", UK, GELAP), (0, 0), bay.filter(ImageFilter.GaussianBlur(9)))
        dr = ImageDraw.Draw(im)
        if warna: dr.text((W / 2, y), t, font=f, fill=warna, anchor="ma", stroke_width=5, stroke_fill=GELAP)
        else:   # tiap huruf satu warna pelangi
            x = W / 2 - dr.textlength(t, font=f) / 2; j = 0
            for ch in t:
                dr.text((x, y), ch, font=f, fill=PELANGI[j % 7] if ch != " " else (0, 0, 0), stroke_width=5, stroke_fill=GELAP)
                if ch != " ": j += 1
                x += dr.textlength(ch, font=f)
        y += int(uk * 1.08)
    fk = ImageFont.truetype(FONT, 54)
    dr.text((W / 2, y + 14), "sebelum hari Minggu!", font=fk, fill=(255, 255, 255), anchor="ma", stroke_width=3, stroke_fill=GELAP)
    im.save(keluar, quality=92)
    print("sampul:", keluar)


if __name__ == "__main__":
    buat(sys.argv[1], sys.argv[2])
