"""Tekstur buatan baru untuk video 'Kerupuk Terakhir' (Pillow)."""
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


def muka_jam(folder):
    S = 1024
    im = Image.new("RGB", (S, S), (250, 248, 240))
    d = ImageDraw.Draw(im)
    c = S // 2
    for i in range(60):
        a = math.radians(i * 6)
        r0 = 430 if i % 5 == 0 else 455
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + 480 * math.sin(a), c - 480 * math.cos(a)),
               fill=(40, 40, 40), width=14 if i % 5 == 0 else 5)
    # jarum: hampir jam delapan malam
    for sudut, panjang, tebal in ((242, 230, 26), (300, 340, 16)):
        a = math.radians(sudut)
        d.line((c, c, c + panjang * math.sin(a), c - panjang * math.cos(a)), fill=(30, 30, 30), width=tebal)
    d.ellipse((c - 22, c - 22, c + 22, c + 22), fill=(190, 40, 40))
    topeng = Image.new("L", (S, S), 0)
    ImageDraw.Draw(topeng).ellipse((4, 4, S - 4, S - 4), fill=255)
    im = im.convert("RGBA")
    im.putalpha(topeng)
    return _simpan(im, folder, "muka_jam")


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


def semua(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    return {f.__name__: f(folder) for f in (ubin_lantai, keramik_dinding, taplak, tirai, muka_jam, langit_malam, kerupuk)}
