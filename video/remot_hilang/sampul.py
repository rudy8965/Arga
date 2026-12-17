"""Sampul "Remot yang Hilang": ilustrasi dari kamera sampul sendiri (bukan potongan adegan), tokoh diberi
garis tepi putih tipis yang bercahaya, label BAGIAN dan judul putih-kuning dengan huruf tebal tegak (Oswald Bold), gaya kacaurus.

Pakai (dari akar repo):
  python -m video.remot_hilang.sampul [--mutu pratinjau] [--sampel 64] [--keluar build/remot_hilang/sampul.png]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))
FONT = AKAR / "font" / "Oswald-Bold.woff"  # huruf tebal tegak, permintaan Xb 17 Des (gaya kacaurus)
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def garis_cahaya(im, alpha):
    """Garis putih tipis di sekeliling tokoh (dari alpha tokoh) dengan cahaya lembut."""
    w, h = im.size
    tebal = max(2, w // 300)
    a = alpha.convert("L")
    luar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    garis = np.clip(np.asarray(luar, np.float32) - np.asarray(a, np.float32), 0, 255) / 255.0
    cahaya = Image.fromarray((garis * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(tebal * 3))
    cah = np.asarray(cahaya, np.float32)[..., None] / 255.0 * 1.6
    g = garis[..., None]
    x = np.asarray(im.convert("RGB"), np.float32) / 255.0
    x = x + (1 - x) * np.clip(cah, 0, 1) * 0.85
    x = x * (1 - g) + g
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))


def tulis(im, judul):
    w, h = im.size
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.52) / 0.48)
        gr.putpixel((0, y), int(230 * t ** 1.3))
    im = Image.composite(Image.new("RGB", (w, h), GELAP), im, gr.resize((w, h)))
    d = ImageDraw.Draw(im)
    tepi = int(w * 0.08)
    lebar = w - 2 * tepi
    f1 = _pas(d, judul["baris1"], lebar, int(w * 0.135))
    f2 = _pas(d, judul["baris2"], lebar, int(w * 0.135))
    fl = ImageFont.truetype(str(FONT), int(w * 0.055))
    fk = ImageFont.truetype(str(FONT), int(w * 0.045))
    garis = max(3, int(w * 0.006))
    y = int(h * 0.68)
    lb = d.textlength(judul["bagian"], font=fl)
    px, py = int(w * 0.035), int(w * 0.014)
    tl = fl.size + py * 2
    x0 = (w - lb) / 2 - px
    d.rounded_rectangle((x0, y, x0 + lb + px * 2, y + tl), radius=tl // 2, fill=KUNING)
    d.text(((w - lb) / 2, y + py - fl.size * 0.05), judul["bagian"], font=fl, fill=GELAP)
    y += tl + int(h * 0.018)
    for teks, f, warna in ((judul["baris1"], f1, (255, 255, 255)), (judul["baris2"], f2, KUNING)):
        lt = d.textlength(teks, font=f)
        d.text(((w - lt) / 2, y), teks, font=f, fill=warna, stroke_width=garis, stroke_fill=GELAP)
        y += int(f.size * 1.3)
    y += int(h * 0.008)
    lk = d.textlength(judul["kecil"], font=fk)
    d.text(((w - lk) / 2, y), judul["kecil"], font=fk, fill=(255, 255, 255), stroke_width=2, stroke_fill=GELAP)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="pratinjau")
    ap.add_argument("--sampel", type=int, default=64)
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()

    import bpy
    from video.remot_hilang import adegan
    kerja = AKAR / "build" / "remot_hilang"
    sc = adegan.bangun(kerja, a.mutu)
    sc.cycles.samples = a.sampel
    kam = adegan.kamera_sampul(sc)
    sc.camera = kam.ob if hasattr(kam, "ob") else kam
    keluar = Path(a.keluar) if a.keluar else kerja / "sampul.png"
    keluar.parent.mkdir(parents=True, exist_ok=True)

    # 1) ilustrasi utuh
    sc.render.filepath = str(keluar)
    bpy.ops.render.render(write_still=True)
    # 2) topeng tokoh: benda lain jadi holdout, latar transparan, garis tepi dimatikan
    nama_tokoh = ("arga", "bunda", "abah", "nayla")
    simpan = {}
    for ob in sc.objects:
        if ob.type not in {"MESH", "CURVE"}:
            continue
        tokoh = any(ob.name.lower().startswith(n) for n in nama_tokoh)
        simpan[ob.name] = ob.is_holdout
        ob.is_holdout = not tokoh
    sc.render.film_transparent = True
    sc.render.use_freestyle = False
    sc.cycles.samples = 8
    topeng = keluar.with_name(keluar.stem + "_topeng.png")
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(topeng)
    bpy.ops.render.render(write_still=True)
    for n, v in simpan.items():
        sc.objects[n].is_holdout = v

    im = Image.open(keluar).convert("RGB")
    alpha = Image.open(topeng).split()[-1].point(lambda v: 255 if v > 110 else 0)
    im = garis_cahaya(im, alpha)
    im = tulis(im, adegan.JUDUL)
    im.save(keluar)
    topeng.unlink()
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
