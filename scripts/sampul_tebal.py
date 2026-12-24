"""Judul sampul gaya huruf tebal (file baru, 24 Des 2026), mengikuti gaya sampul video acuan 3D balok:
gradasi gelap di bawah, label kuning kecil BAGIAN x/3, judul dua baris Oswald Bold putih lalu kuning,
nama seri kecil. Tokoh tetap diberi garis tepi putih tipis bercahaya (aturan sampul Xb).

Gambar sampul tetap ilustrasi khusus (kamera dan pose sendiri, satu wajah dekat dengan ekspresi kuat),
dirender oleh sampul.py di folder video. Skrip ini hanya menulis judul. Gaya Special Elite yang lama tetap
ada di sampul.py tiap video.

Pakai:
  python scripts/sampul_tebal.py --utama utama.png [--tokoh tokoh.png] --bagian "BAGIAN 1/3" \
      --baris1 "PEMAKAI MUKAKU" --baris2 "TERNYATA NENEK" --kecil "Mukaku Jadi Stiker WA" --keluar sampul.jpg
"""
import argparse
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[1]
FONT = AKAR / "font" / "Oswald-Bold.woff"
UKURAN = (1080, 1920)
KUNING = (255, 212, 0)
GELAP = (16, 12, 10)


def cahaya_tepi(utama, topeng, tebal=7):
    """Garis tepi putih tipis bercahaya di sekeliling tokoh, dari topeng alpha render tokoh saja."""
    a = topeng.split()[-1]
    besar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    tepi = ImageChops.subtract(besar, a)
    pendar = besar.filter(ImageFilter.GaussianBlur(tebal * 1.6))
    putih = Image.new("RGB", utama.size, (255, 255, 255))
    hasil = Image.composite(putih, utama, pendar.point(lambda v: int(v * 0.45)))
    hasil = Image.composite(putih, hasil, tepi.filter(ImageFilter.GaussianBlur(1.2)))
    return Image.composite(utama, hasil, a)


def tulis(im, bagian, baris1, baris2, kecil):
    W, H = im.size
    gr = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y / H - 0.5) / 0.5)
        gr.putpixel((0, y), int(235 * t ** 1.1))
    im = Image.composite(Image.new("RGB", im.size, GELAP), im, gr.resize(im.size))
    d = ImageDraw.Draw(im)

    def pas(teks, maks, uk):
        while uk > 20:
            f = ImageFont.truetype(str(FONT), uk)
            if d.textlength(teks, font=f) <= maks:
                return f
            uk -= 4
        return ImageFont.truetype(str(FONT), uk)

    y = int(H * 0.69)
    fl = ImageFont.truetype(str(FONT), int(W * 0.045))
    lb = d.textlength(bagian, font=fl)
    px, py = int(W * 0.03), int(W * 0.01)
    x = (W - lb) / 2 - px
    d.rounded_rectangle((x, y, x + lb + 2 * px, y + fl.size + 2 * py + 6), radius=int(W * 0.01), fill=KUNING)
    d.text((W / 2, y + py + fl.size * 0.62), bagian, font=fl, fill=GELAP, anchor="mm")
    y += fl.size + 2 * py + int(H * 0.012)
    for teks, warna in ((baris1, (255, 255, 255)), (baris2, KUNING)):
        f = pas(teks, W * 0.86, int(W * 0.14))
        bay = Image.new("L", im.size, 0)
        ImageDraw.Draw(bay).text((W / 2, y + 8), teks, font=f, fill=200, anchor="ma", stroke_width=10, stroke_fill=200)
        im.paste(Image.new("RGB", im.size, GELAP), (0, 0), bay.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
        d.text((W / 2, y), teks, font=f, fill=warna, anchor="ma", stroke_width=6, stroke_fill=GELAP)
        y += int(f.size * 1.12)
    fk = ImageFont.truetype(str(FONT), int(W * 0.04))
    d.text((W / 2, y + 28), kecil, font=fk, fill=(255, 255, 255), anchor="ma", stroke_width=3, stroke_fill=GELAP)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--utama", required=True)
    ap.add_argument("--tokoh")
    ap.add_argument("--bagian", required=True)
    ap.add_argument("--baris1", required=True)
    ap.add_argument("--baris2", required=True)
    ap.add_argument("--kecil", default="")
    ap.add_argument("--keluar", required=True)
    a = ap.parse_args()
    im = Image.open(a.utama).convert("RGB").resize(UKURAN, Image.LANCZOS)
    if a.tokoh:
        im = cahaya_tepi(im, Image.open(a.tokoh).convert("RGBA").resize(UKURAN, Image.LANCZOS))
    tulis(im, a.bagian, a.baris1, a.baris2, a.kecil).save(a.keluar, quality=92)
    print("sampul:", a.keluar)


if __name__ == "__main__":
    main()
