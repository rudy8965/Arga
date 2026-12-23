"""Tekstur buatan sendiri (Pillow) untuk "Mukaku Jadi Stiker WA" Bagian 2. Semua gambar baru untuk video ini:
ubin keramik krem ruang tengah, kain sofa hijau tua bergaris (korduroi), bantal kotak-kotak hijau-kuning-merah,
karpet anyaman pandan, tirai bunga kecil, langit menjelang magrib (jingga-ungu), keramik dapur kuning-putih,
lantai dapur teraso abu, kayu, sarung HP Bunda motif bunga, layar TV sinetron, kain jemuran, rotan.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), int(uk))


def _simpan(im, folder, nama, blur=0.0):
    p = Path(folder) / f"{nama}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        return p
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(p)
    return p


def _bintik(im, n, kuat, seed):
    rnd = random.Random(seed)
    px = im.load()
    w, h = im.size
    for _ in range(n):
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = px[x, y]
        k = rnd.randint(-kuat, kuat)
        px[x, y] = tuple(max(0, min(255, v + k)) for v in c[:3]) + tuple(c[3:])


def _gradasi(w, h, atas, bawah, pangkat=1.5):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        x_ = (y / h) ** pangkat
        d.line((0, y, w, y), fill=tuple(int(atas[i] + (bawah[i] - atas[i]) * x_) for i in range(3)))
    return im


# ---------------------------------------------------------------- ruang tengah
def ubin_krem(folder):
    """Ubin keramik krem 40 cm dengan nat cokelat muda dan sedikit kilap belang."""
    n = 1024
    im = Image.new("RGB", (n, n), (232, 220, 196))
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(21)
    k = n // 2
    for i in range(2):
        for j in range(2):
            c = rnd.randint(-8, 8)
            d.rectangle((i * k, j * k, i * k + k, j * k + k), fill=(232 + c, 220 + c, 196 + c))
            for _ in range(5):
                x, y = i * k + rnd.randrange(k), j * k + rnd.randrange(k)
                d.ellipse((x - 90, y - 30, x + 90, y + 30), fill=(250, 244, 230, 40))
    for i in range(0, n + 1, k):
        d.line((i, 0, i, n), fill=(178, 152, 120), width=6)
        d.line((0, i, n, i), fill=(178, 152, 120), width=6)
    _bintik(im, 14000, 6, 22)
    return _simpan(im, folder, "ubin_krem", 0.7)


def kain_sofa(folder):
    """Kain sofa hijau tua korduroi: garis tegak tebal-tipis bergantian."""
    n = 512
    im = Image.new("RGB", (n, n), (40, 84, 58))
    d = ImageDraw.Draw(im)
    for i in range(0, n, 10):
        d.rectangle((i, 0, i + 5, n), fill=(50, 98, 68))
        d.line((i + 7, 0, i + 7, n), fill=(32, 70, 48), width=1)
    _bintik(im, 26000, 9, 23)
    return _simpan(im, folder, "kain_sofa2", 0.6)


def bantal_kotak(folder):
    """Bantal kotak-kotak hijau daun, kuning jagung dan merah cabai."""
    n = 512
    im = Image.new("RGB", (n, n), (246, 230, 170))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, n, 96):
        d.rectangle((i, 0, i + 40, n), fill=(70, 140, 70, 150))
        d.rectangle((0, i, n, i + 40), fill=(70, 140, 70, 150))
        d.rectangle((i + 58, 0, i + 66, n), fill=(206, 50, 40, 210))
        d.rectangle((0, i + 58, n, i + 66), fill=(206, 50, 40, 210))
    _bintik(im, 12000, 8, 24)
    return _simpan(im, folder, "bantal_kotak2", 0.8)


def karpet_anyaman(folder):
    """Karpet anyaman pandan: kepang silang krem dan cokelat muda, tepi merah dan hijau."""
    n = 1024
    im = Image.new("RGB", (n, n), (214, 184, 132))
    d = ImageDraw.Draw(im)
    k = 32
    for i in range(0, n, k):
        for j in range(0, n, k):
            if ((i // k) + (j // k)) % 2:
                d.rectangle((i, j, i + k - 2, j + k - 2), fill=(196, 160, 108))
                d.line((i + 4, j + k / 2, i + k - 6, j + k / 2), fill=(176, 140, 92), width=3)
            else:
                d.line((i + k / 2, j + 4, i + k / 2, j + k - 6), fill=(230, 204, 156), width=3)
    for t, c in ((0, (170, 52, 40)), (40, (60, 120, 70)), (64, (170, 52, 40))):
        d.rectangle((t, t, n - t, n - t), outline=c, width=18)
    _bintik(im, 40000, 12, 25)
    return _simpan(im, folder, "karpet_anyaman", 0.8)


def tirai_bunga(folder):
    """Tirai tipis putih tulang bermotif bunga kecil biru dan merah muda."""
    n = 512
    im = Image.new("RGB", (n, n), (246, 240, 226))
    d = ImageDraw.Draw(im)
    rnd = random.Random(26)
    for _ in range(120):
        x, y = rnd.randrange(n), rnd.randrange(n)
        c = rnd.choice(((120, 150, 210), (230, 140, 160), (240, 200, 90)))
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse((x + math.cos(a) * 7 - 5, y + math.sin(a) * 7 - 5, x + math.cos(a) * 7 + 5, y + math.sin(a) * 7 + 5), fill=c)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(250, 220, 120))
    for i in range(0, n, 24):
        d.line((i, 0, i, n), fill=(232, 226, 210), width=2)
    return _simpan(im, folder, "tirai_bunga", 0.6)


def langit_magrib(folder):
    """Langit menjelang magrib: ungu kebiruan di atas, merah muda, jingga di cakrawala, awan tipis."""
    w, h = 1024, 512
    im = _gradasi(w, h, (86, 74, 150), (255, 150, 84), 1.4)
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(27)
    for _ in range(16):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.7))
        d.ellipse((x - 140, y - 12, x + 140, y + 12), fill=(255, 190, 200, 60))
    return _simpan(im, folder, "langit_magrib", 5)


def kayu(folder, nama="kayu2", dasar=(132, 86, 52), seed=28):
    w, h = 512, 512
    im = Image.new("RGB", (w, h), dasar)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(80):
        y = rnd.randrange(h)
        c = tuple(max(0, v - rnd.randint(8, 24)) for v in dasar)
        pts = [(x, y + 5 * math.sin(x / rnd.uniform(30, 80) + rnd.random() * 6)) for x in range(0, w + 16, 16)]
        d.line(pts, fill=c, width=rnd.randint(1, 3))
    for _ in range(3):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.ellipse((x - 14, y - 8, x + 14, y + 8), outline=tuple(max(0, v - 40) for v in dasar), width=3)
    return _simpan(im, folder, nama, 0.6)


def rotan(folder):
    """Anyaman rotan kursi teras: kisi segi delapan cokelat madu."""
    n = 512
    im = Image.new("RGB", (n, n), (120, 76, 36))
    d = ImageDraw.Draw(im)
    k = 32
    for i in range(-k, n + k, k):
        for j in range(-k, n + k, k):
            d.ellipse((i + 4, j + 4, i + k - 4, j + k - 4), outline=(214, 166, 98), width=5)
    _bintik(im, 9000, 10, 29)
    return _simpan(im, folder, "rotan", 0.5)


# ---------------------------------------------------------------- dapur
def keramik_dapur(folder):
    """Keramik dinding dapur kuning mentega dan putih, baris tengah bermotif daun hijau."""
    n = 1024
    im = Image.new("RGB", (n, n), (250, 236, 180))
    d = ImageDraw.Draw(im)
    k = n // 8
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 0:
                d.rectangle((i * k, j * k, i * k + k, j * k + k), fill=(250, 248, 240))
    for i in range(8):
        y = 4 * k
        d.rectangle((i * k, y, i * k + k, y + k), fill=(250, 248, 240))
        cx, cy = i * k + k / 2, y + k / 2
        for a in (0.6, 2.2, 3.8, 5.4):
            d.ellipse((cx + math.cos(a) * 22 - 18, cy + math.sin(a) * 22 - 9, cx + math.cos(a) * 22 + 18, cy + math.sin(a) * 22 + 9),
                      fill=(96, 160, 90))
    for i in range(0, n + 1, k):
        d.line((i, 0, i, n), fill=(206, 200, 184), width=5)
        d.line((0, i, n, i), fill=(206, 200, 184), width=5)
    _bintik(im, 8000, 5, 30)
    return _simpan(im, folder, "keramik_dapur2", 0.6)


def teraso_abu(folder):
    """Lantai dapur teraso abu kebiruan berbintik putih dan hitam, ubin 30 cm."""
    n = 1024
    im = Image.new("RGB", (n, n), (170, 176, 178))
    d = ImageDraw.Draw(im)
    rnd = random.Random(31)
    for _ in range(9000):
        x, y = rnd.randrange(n), rnd.randrange(n)
        r = rnd.choice((1, 2, 2, 3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice(((236, 238, 236), (90, 94, 98), (140, 146, 150), (196, 186, 170))))
    for i in range(0, n + 1, n // 3):
        d.line((i, 0, i, n), fill=(150, 156, 158), width=4)
        d.line((0, i, n, i), fill=(150, 156, 158), width=4)
    return _simpan(im, folder, "teraso_abu", 0.6)


def sarung_bunga(folder):
    """Sarung HP Bunda: merah muda pucat dengan bunga melati putih dan daun hijau."""
    n = 512
    im = Image.new("RGB", (n, n), (236, 160, 176))
    d = ImageDraw.Draw(im)
    rnd = random.Random(32)
    for _ in range(40):
        x, y = rnd.randrange(n), rnd.randrange(n)
        d.ellipse((x - 12, y + 6, x + 4, y + 14), fill=(90, 150, 90))
        for k in range(5):
            a = k * 2 * math.pi / 5 + x
            d.ellipse((x + math.cos(a) * 10 - 7, y + math.sin(a) * 10 - 7, x + math.cos(a) * 10 + 7, y + math.sin(a) * 10 + 7), fill=(252, 250, 244))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(246, 210, 90))
    return _simpan(im, folder, "sarung_bunga", 0.5)


def layar_sinetron(folder):
    """Layar TV: adegan sinetron buatan sendiri (dua sosok di bawah hujan, tulisan BERSAMBUNG kecil)."""
    w, h = 800, 600
    im = _gradasi(w, h, (60, 90, 150), (140, 170, 220), 1.0)
    d = ImageDraw.Draw(im, "RGBA")
    for x, c in ((260, (230, 120, 140)), (520, (90, 110, 160))):
        d.ellipse((x - 60, 170, x + 60, 290), fill=(236, 196, 160))
        d.rounded_rectangle((x - 80, 290, x + 80, 600), 40, fill=c)
    rnd = random.Random(33)
    for _ in range(140):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.line((x, y, x - 6, y + 30), fill=(220, 236, 255, 150), width=2)
    d.rectangle((0, h - 70, w, h), fill=(0, 0, 0, 120))
    d.text((w / 2, h - 35), "CINTA DI UJUNG GANG", font=_f(40), fill=(255, 230, 140), anchor="mm")
    return _simpan(im, folder, "layar_sinetron", 1.0)


def jemuran(folder):
    """Kain jemuran bergaris: biru muda, kuning, putih (untuk kaos dan sarung di tali jemuran)."""
    n = 256
    im = Image.new("RGB", (n, n), (120, 180, 230))
    d = ImageDraw.Draw(im)
    for i in range(0, n, 48):
        d.rectangle((0, i, n, i + 16), fill=(250, 246, 232))
    return _simpan(im, folder, "jemuran", 0.5)


def kalender_tahun(folder):
    """Kalender dinding dapur: gambar gunung dan sawah, tulisan DESEMBER 2026, tanggal kecil-kecil."""
    w, h = 500, 720
    im = Image.new("RGB", (w, h), (252, 250, 244))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h * 0.42), fill=(150, 200, 236))
    d.polygon([(0, h * 0.42), (w * 0.3, h * 0.12), (w * 0.62, h * 0.42)], fill=(90, 120, 150))
    d.polygon([(w * 0.4, h * 0.42), (w * 0.75, h * 0.18), (w, h * 0.42)], fill=(110, 140, 160))
    d.rectangle((0, h * 0.34, w, h * 0.42), fill=(96, 170, 86))
    d.text((w / 2, h * 0.48), "DESEMBER 2026", font=_f(44), fill=(30, 110, 70), anchor="mm")
    cw, ch = w / 7, (h * 0.44) / 6
    for t in range(1, 32):
        k = 1 + t
        x, y = cw * (k % 7) + cw / 2, h * 0.55 + ch * (k // 7)
        d.text((x, y), str(t), font=_f(28), fill=(200, 40, 40) if k % 7 == 0 else (50, 50, 50), anchor="mm")
    return _simpan(im, folder, "kalender_dapur")


def semua(folder):
    folder = Path(folder)
    return {
        "ubin_krem": ubin_krem(folder), "kain_sofa": kain_sofa(folder), "bantal_kotak": bantal_kotak(folder),
        "karpet": karpet_anyaman(folder), "tirai": tirai_bunga(folder), "langit": langit_magrib(folder),
        "kayu": kayu(folder), "kayu_muda": kayu(folder, "kayu_muda2", (190, 142, 92), 34), "rotan": rotan(folder),
        "keramik_dapur": keramik_dapur(folder), "lantai_dapur": teraso_abu(folder), "sarung_bunga": sarung_bunga(folder),
        "layar_sinetron": layar_sinetron(folder), "jemuran": jemuran(folder), "kalender": kalender_tahun(folder),
    }


if __name__ == "__main__":
    import sys
    print(semua(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa_2/tekstur"))
