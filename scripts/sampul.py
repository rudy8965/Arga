"""Sampul (thumbnail) video: ilustrasi khusus dirender dari kamera sendiri, lalu label dan judul.

Gaya: label kuning 'BAGIAN x/3', judul dua baris huruf besar (baris 1 putih, baris 2 kuning),
judul kecil putih, gradasi gelap di bawah. Semua teks di area aman tengah.

Contoh:
  python scripts/sampul.py kerupuk_terakhir
"""
import argparse
import importlib
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))
FONT_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
FONT_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"
KUNING = (255, 214, 10)


def _pas(d, teks, font_path, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(font_path), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 4
    return ImageFont.truetype(str(font_path), uk)


def tulis(path, judul):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    # gradasi gelap di bawah
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.5) / 0.5)
        gr.putpixel((0, y), int(225 * t ** 1.4))
    hitam = Image.new("RGB", (w, h), (12, 8, 6))
    im = Image.composite(hitam, im, gr.resize((w, h)))
    d = ImageDraw.Draw(im)
    tepi = int(w * 0.08)
    lebar = w - 2 * tepi

    f1 = _pas(d, judul["baris1"], FONT_TEBAL, lebar, int(w * 0.13))
    f2 = _pas(d, judul["baris2"], FONT_TEBAL, lebar, int(w * 0.13))
    fk = ImageFont.truetype(str(FONT_SEDANG), int(w * 0.045))
    fl = ImageFont.truetype(str(FONT_TEBAL), int(w * 0.05))
    garis = max(3, int(w * 0.006))

    y = int(h * 0.665)
    # label bagian
    lb = d.textlength(judul["bagian"], font=fl)
    pad_x, pad_y = int(w * 0.03), int(w * 0.012)
    tinggi_l = fl.size + pad_y * 2
    x0 = (w - lb) / 2 - pad_x
    d.rounded_rectangle((x0, y, x0 + lb + pad_x * 2, y + tinggi_l), radius=tinggi_l // 2, fill=KUNING)
    d.text(((w - lb) / 2, y + pad_y - fl.size * 0.12), judul["bagian"], font=fl, fill=(20, 14, 10))
    y += tinggi_l + int(h * 0.02)
    for teks, f, warna in ((judul["baris1"], f1, (255, 255, 255)), (judul["baris2"], f2, KUNING)):
        lt = d.textlength(teks, font=f)
        d.text(((w - lt) / 2, y), teks, font=f, fill=warna, stroke_width=garis, stroke_fill=(20, 12, 8))
        y += int(f.size * 1.2)
    y += int(h * 0.01)
    lk = d.textlength(judul["kecil"], font=fk)
    d.text(((w - lk) / 2, y), judul["kecil"], font=fk, fill=(255, 255, 255), stroke_width=2, stroke_fill=(20, 12, 8))
    im.save(path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--frame", type=int, default=None)
    ap.add_argument("--mutu", default="pratinjau")
    ap.add_argument("--sampel", type=int, default=64)
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()

    import bpy
    mod = importlib.import_module(f"video.{a.video}.adegan")
    kerja = AKAR / "build" / a.video
    sc = mod.bangun(kerja, a.mutu)
    sc.cycles.samples = a.sampel
    # kamera sampul sendiri: rendah di depan toples, kedua tokoh saling incar di belakangnya
    from arga import render as R
    sc.frame_set(a.frame or getattr(mod, "FRAME_SAMPUL", 1))
    kam = mod.kamera_sampul(sc) if hasattr(mod, "kamera_sampul") else None
    if kam is None:
        sys.exit("Video ini belum punya kamera_sampul() di adegan.py")
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    sc.camera = kam.ob if hasattr(kam, "ob") else kam
    keluar = Path(a.keluar) if a.keluar else kerja / "sampul.png"
    sc.render.filepath = str(keluar)
    bpy.ops.render.render(write_still=True)
    tulis(keluar, mod.JUDUL)
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
