"""Tekstur untuk video 'Kerupuk Terakhir' versi 1 menit (salinan baru dari tekstur kerupuk_terakhir, ditambah muka jam tanpa jarum, sampul buku dan halaman buku)."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


def _simpan(im, folder, nama):
    p = Path(folder) / f"{nama}.png"
    im.save(p)
    return p


def ubin_lantai(folder):
    im = Image.new("RGB", (512, 512), (214, 190, 160))
    d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            if (i + j) % 2:
                d.rectangle((i * 256, j * 256, i * 256 + 256, j * 256 + 256), fill=(190, 120, 90))
    for k in (0, 256, 511):
        d.line((k, 0, k, 512), fill=(150, 130, 110), width=5)
        d.line((0, k, 512, k), fill=(150, 130, 110), width=5)
    return _simpan(im.filter(ImageFilter.GaussianBlur(1)), folder, "ubin_lantai")


def keramik_dinding(folder):
    im = Image.new("RGB", (512, 512), (120, 170, 150))
    d = ImageDraw.Draw(im)
    for k in range(0, 513, 128):
        d.line((k, 0, k, 512), fill=(220, 230, 220), width=6)
        d.line((0, k, 512, k), fill=(220, 230, 220), width=6)
    rnd = random.Random(5)
    for i in range(4):
        for j in range(4):
            g = rnd.randint(-10, 10)
            d.rectangle((i * 128 + 4, j * 128 + 4, i * 128 + 124, j * 128 + 124), fill=(120 + g, 170 + g, 150 + g))
    return _simpan(im.filter(ImageFilter.GaussianBlur(0.8)), folder, "keramik_dinding")


def taplak(folder):
    """Taplak kotak-kotak oranye dan putih."""
    im = Image.new("RGB", (512, 512), (250, 244, 232))
    d = ImageDraw.Draw(im)
    for k in range(0, 512, 64):
        d.rectangle((k, 0, k + 32, 512), fill=(236, 150, 100))
        d.rectangle((0, k, 512, k + 32), fill=(236, 150, 100))
    for i in range(0, 512, 64):
        for j in range(0, 512, 64):
            d.rectangle((i, j, i + 32, j + 32), fill=(214, 100, 60))
    return _simpan(im.filter(ImageFilter.GaussianBlur(1.2)), folder, "taplak")


def tirai(folder):
    """Tirai kuning dengan motif lingkaran cokelat."""
    im = Image.new("RGB", (512, 1024), (226, 178, 70))
    d = ImageDraw.Draw(im)
    for i in range(0, 512, 64):
        for j in range(0, 1024, 64):
            ox = 32 if (j // 64) % 2 else 0
            d.ellipse((i + ox - 18, j - 18, i + ox + 18, j + 18), outline=(110, 70, 30), width=6)
    for x in range(0, 512, 40):
        d.line((x, 0, x, 1024), fill=(200, 150, 50), width=8)
    return _simpan(im.filter(ImageFilter.GaussianBlur(1)), folder, "tirai")


def langit_malam(folder):
    im = Image.new("RGB", (256, 512), (20, 30, 60))
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 512
        d.line((0, y, 256, y), fill=(int(20 + 30 * t), int(30 + 40 * t), int(60 + 50 * t)))
    rnd = random.Random(9)
    for _ in range(25):
        x, y = rnd.randint(0, 255), rnd.randint(0, 300)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(230, 230, 200))
    return _simpan(im, folder, "langit_malam")


def kerupuk(folder):
    """Kerupuk krem bergelombang dengan pori kecil."""
    rnd = random.Random(11)
    im = Image.new("RGB", (512, 512), (244, 222, 170))
    d = ImageDraw.Draw(im)
    for _ in range(400):
        x, y, r = rnd.randint(0, 512), rnd.randint(0, 512), rnd.randint(2, 7)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 196, 140))
    return _simpan(im.filter(ImageFilter.GaussianBlur(1.5)), folder, "kerupuk")


def muka_jam_polos(folder):
    """Muka jam tanpa jarum: jarumnya dibuat sebagai benda 3D supaya bisa berdetak."""
    S = 1024
    im = Image.new("RGB", (S, S), (250, 248, 240))
    d = ImageDraw.Draw(im)
    c = S // 2
    for i in range(60):
        a = math.radians(i * 6)
        r0 = 430 if i % 5 == 0 else 455
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + 480 * math.sin(a), c - 480 * math.cos(a)),
               fill=(40, 40, 40), width=14 if i % 5 == 0 else 5)
    from PIL import ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "font" / "Oswald-Bold.woff"), 96)
    for jam in range(1, 13):
        a = math.radians(jam * 30)
        x, y = c + 345 * math.sin(a), c - 345 * math.cos(a)
        t = str(jam)
        w = d.textlength(t, font=f)
        d.text((x - w / 2, y - 66), t, font=f, fill=(40, 40, 40))
    topeng = Image.new("L", (S, S), 0)
    ImageDraw.Draw(topeng).ellipse((4, 4, S - 4, S - 4), fill=255)
    im = im.convert("RGBA")
    im.putalpha(topeng)
    return _simpan(im, folder, "muka_jam_polos")


def sampul_buku(folder):
    """Sampul buku cerita biru dengan gambar roket kecil dan judul."""
    from PIL import ImageFont
    im = Image.new("RGB", (512, 700), (52, 104, 186))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 40, 700), fill=(32, 70, 140))
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "font" / "Oswald-Bold.woff"), 82)
    for i, t in enumerate(("PETUALANG", "ANGKASA")):
        w = d.textlength(t, font=f)
        d.text((276 - w / 2, 60 + i * 100), t, font=f, fill=(255, 214, 10), stroke_width=4, stroke_fill=(30, 40, 90))
    # roket
    d.polygon(((276, 330), (316, 430), (316, 560), (236, 560), (236, 430)), fill=(240, 240, 235))
    d.ellipse((256, 420, 296, 460), fill=(120, 200, 240), outline=(40, 40, 60), width=6)
    d.polygon(((236, 500), (196, 580), (236, 560)), fill=(214, 70, 60))
    d.polygon(((316, 500), (356, 580), (316, 560)), fill=(214, 70, 60))
    d.polygon(((246, 560), (276, 640), (306, 560)), fill=(255, 170, 40))
    rnd = random.Random(3)
    for _ in range(30):
        x, y = rnd.randint(50, 500), rnd.randint(280, 680)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(250, 250, 200))
    return _simpan(im, folder, "sampul_buku")


def halaman_buku(folder):
    """Halaman buku terbuka: baris-baris tulisan abu dan gambar kecil."""
    im = Image.new("RGB", (512, 360), (250, 246, 232))
    d = ImageDraw.Draw(im)
    d.line((256, 0, 256, 360), fill=(200, 190, 170), width=6)
    rnd = random.Random(4)
    for sisi in (0, 1):
        x0 = 24 + sisi * 256
        y = 30
        while y < 330:
            if sisi == 1 and 120 < y < 220:
                d.rectangle((x0 + 20, 120, x0 + 200, 210), fill=(140, 190, 230))
                d.ellipse((x0 + 90, 140, x0 + 140, 190), fill=(250, 220, 90))
                y = 228
                continue
            d.line((x0, y, x0 + rnd.randint(150, 205), y), fill=(120, 115, 110), width=6)
            y += 22
    return _simpan(im.filter(ImageFilter.GaussianBlur(0.6)), folder, "halaman_buku")


def semua(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    return {f.__name__: f(folder) for f in (ubin_lantai, keramik_dinding, taplak, tirai, muka_jam_polos, langit_malam,
                                            kerupuk, sampul_buku, halaman_buku)}
