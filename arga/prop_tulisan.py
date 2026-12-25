"""Prop bertulisan yang terbaca jelas di kamera HP (gaya Kacaurus: uang 2000, catatan tangan, papan warung).

Tulisan digambar dengan PIL jadi tekstur, lalu ditempel di benda tipis. Pakai:

    from arga import prop_tulisan as PT
    PT.kertas("catatan", "Utang Arga\\nRp2.000", folder, kol, lokasi=(0, -0.1, 0), induk=tangan)
    PT.uang("uang", 2000, folder, kol, induk=tangan)
    PT.papan("papan_warung", "WARUNG BU INAH", folder, kol, lebar=1.6)

Tulisan pendek saja (maksimal 3 baris, 2-4 kata per baris) supaya terbaca di layar kecil.
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from . import bentuk as B
from . import bahan as M

AKAR = Path(__file__).resolve().parents[1]
FONT_TANGAN = AKAR / "font" / "PatrickHand-Regular.ttf"
FONT_CAT = AKAR / "font" / "Oswald-Bold.woff"


def _pas(d, baris, font_path, lebar, tinggi, maks):
    uk = maks
    while uk > 10:
        f = ImageFont.truetype(str(font_path), uk)
        lb = max(d.textlength(b, font=f) for b in baris)
        if lb <= lebar and uk * 1.15 * len(baris) <= tinggi:
            return f, uk
        uk -= 4
    return ImageFont.truetype(str(font_path), uk), uk


def _tulis_tengah(im, teks, font_path, warna, isi=0.82, maks=400, miring=0.0, garis=None):
    d = ImageDraw.Draw(im)
    w, h = im.size
    baris = teks.split("\n")
    f, uk = _pas(d, baris, font_path, w * isi, h * isi, maks)
    lapis = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lapis)
    y = (h - uk * 1.15 * len(baris)) / 2
    for b in baris:
        lb = dl.textlength(b, font=f)
        kw = dict(stroke_width=garis[0], stroke_fill=garis[1]) if garis else {}
        dl.text(((w - lb) / 2, y), b, font=f, fill=warna, **kw)
        y += uk * 1.15
    if miring:
        lapis = lapis.rotate(miring, resample=Image.BICUBIC)
    im.alpha_composite(lapis)
    return im


def _benda(nama, img_path, lebar, tinggi, tebal, kol, lokasi, rotasi, induk, warna_sisi):
    """Kotak tipis: sisi depan bergambar, sisanya warna polos."""
    sisi = M.polos(f"{nama}_sisi", warna_sisi, kasar=0.8)
    ob = B.kotak(nama, (lebar, tebal, tinggi), lokasi, min(0.01, tebal * 0.4), 3, bahan=sisi, induk=induk, koleksi=kol)
    ob.rotation_euler = rotasi
    muka = B.bidang(f"{nama}_muka", lebar * 0.985, tinggi * 0.985, (0, -tebal / 2 - 0.002, 0), (0, 0, 0),
                    M.gambar(f"{nama}_muka", img_path, kasar=0.75), ob, kol)
    muka.visible_shadow = False
    return ob


def kertas(nama, teks, folder, kol, lokasi=(0, 0, 0), rotasi=(0, 0, 0), induk=None, lebar=0.36, tinggi=0.26,
           warna_kertas="#f4efe2", tinta="#1f2a5a", garis_buku=True):
    """Kertas catatan tulisan tangan (sobekan buku tulis)."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    W = 1024; H = int(W * tinggi / lebar)
    im = Image.new("RGBA", (W, H), _hex(warna_kertas))
    d = ImageDraw.Draw(im)
    if garis_buku:
        for y in range(int(H * 0.16), H, int(H * 0.14)):
            d.line([(0, y), (W, y)], fill=(150, 180, 214, 255), width=3)
        d.line([(int(W * 0.09), 0), (int(W * 0.09), H)], fill=(222, 120, 120, 255), width=3)
    _tulis_tengah(im, teks, FONT_TANGAN, _hex(tinta), isi=0.8, miring=random.Random(nama).uniform(-3, 3))
    p = folder / f"{nama}.png"; im.convert("RGB").save(p)
    return _benda(nama, p, lebar, tinggi, 0.004, kol, lokasi, rotasi, induk, warna_kertas)


def uang(nama, nilai, folder, kol, lokasi=(0, 0, 0), rotasi=(0, 0, 0), induk=None, lebar=0.34, tinggi=0.16):
    """Uang kertas mainan (bukan tiruan uang asli): angka besar, warna sesuai nilai."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    warna = {1000: "#9cc79a", 2000: "#a9a6c9", 5000: "#c9a77a", 10000: "#c79ac0", 20000: "#9ec79a",
             50000: "#8fb3d6", 100000: "#d68f8f"}.get(nilai, "#b9c9a9")
    W, H = 1024, int(1024 * tinggi / lebar)
    im = Image.new("RGBA", (W, H), _hex(warna))
    d = ImageDraw.Draw(im)
    gelap = tuple(int(c * 0.55) for c in _hex(warna)[:3]) + (255,)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=24, outline=gelap, width=10)
    for i in range(0, W, 26):
        d.line([(i, H - 70), (i + 40, H - 30)], fill=gelap[:3] + (90,), width=3)
    _tulis_tengah(im, f"{nilai:,}".replace(",", "."), FONT_CAT, (250, 250, 250, 255), isi=0.62, garis=(10, gelap))
    p = folder / f"{nama}.png"; im.convert("RGB").save(p)
    return _benda(nama, p, lebar, tinggi, 0.003, kol, lokasi, rotasi, induk, warna)


def papan(nama, teks, folder, kol, lokasi=(0, 0, 0), rotasi=(0, 0, 0), induk=None, lebar=1.6, tinggi=0.42,
          warna_papan="#f2d16b", cat="#b2271f", kayu=True):
    """Papan nama warung/rumah dicat tangan."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    W = 2048; H = int(W * tinggi / lebar)
    im = Image.new("RGBA", (W, H), _hex(warna_papan))
    if kayu:
        d = ImageDraw.Draw(im)
        rnd = random.Random(nama)
        for y in range(0, H, 6):
            g = rnd.randint(-14, 14)
            c = tuple(max(0, min(255, v + g)) for v in _hex(warna_papan)[:3]) + (255,)
            d.line([(0, y), (W, y + rnd.randint(-2, 2))], fill=c, width=6)
        im = im.filter(ImageFilter.GaussianBlur(1.2))
        ImageDraw.Draw(im).rectangle([0, 0, W - 1, H - 1], outline=(90, 58, 34, 255), width=22)
    _tulis_tengah(im, teks, FONT_CAT, _hex(cat), isi=0.8)
    p = folder / f"{nama}.png"; im.convert("RGB").save(p)
    return _benda(nama, p, lebar, tinggi, 0.04, kol, lokasi, rotasi, induk, "#7a5232")


def _hex(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
