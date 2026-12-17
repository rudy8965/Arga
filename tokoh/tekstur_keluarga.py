"""Tekstur pakaian keluarga Arga (dibuat sendiri dengan Pillow)."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


def _simpan(im, folder, nama, blur=0.8):
    p = Path(folder) / f"{nama}.png"
    im.filter(ImageFilter.GaussianBlur(blur)).save(p)
    return p


def kaos_arga(folder):
    """Kaos kuning mustard, satu garis biru tua lebar di dada, kerah biru tua."""
    im = Image.new("RGB", (512, 512), (232, 178, 52))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 285, 512, 320), fill=(36, 58, 104))
    d.rectangle((0, 330, 512, 340), fill=(36, 58, 104))
    d.rectangle((180, 0, 332, 22), fill=(36, 58, 104))
    return _simpan(im, folder, "kaos_arga")


def celana_arga(folder):
    im = Image.new("RGB", (256, 256), (40, 60, 100))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 5):
        d.line((x, 0, x, 256), fill=(36, 54, 92), width=1)
    return _simpan(im, folder, "celana_arga", 0.5)


def gamis_bunda(folder):
    """Baju panjang krem dengan titik-titik kecil cokelat muda."""
    rnd = random.Random(2)
    im = Image.new("RGB", (512, 512), (238, 222, 196))
    d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = rnd.randint(0, 512), rnd.randint(0, 512)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(206, 170, 130))
    return _simpan(im, folder, "gamis_bunda")


def celemek_bunda(folder):
    """Celemek hijau zaitun dengan bunga kuning kecil dan saku."""
    rnd = random.Random(4)
    im = Image.new("RGB", (512, 512), (104, 128, 70))
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = rnd.randint(0, 512), rnd.randint(0, 512)
        for a in range(4):
            dx, dy = math.cos(a * math.pi / 2) * 6, math.sin(a * math.pi / 2) * 6
            d.ellipse((x + dx - 5, y + dy - 5, x + dx + 5, y + dy + 5), fill=(240, 206, 90))
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(200, 110, 50))
    d.rounded_rectangle((176, 330, 336, 430), 10, outline=(80, 100, 52), width=8)
    return _simpan(im, folder, "celemek_bunda")


def rok_bunda(folder):
    im = Image.new("RGB", (256, 256), (110, 70, 52))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 16):
        d.line((x, 0, x, 256), fill=(98, 62, 46), width=3)
    return _simpan(im, folder, "rok_bunda")


def batik_abah(folder):
    """Kemeja batik biru tua: motif empat kelopak berulang dengan garis emas (motif buatan sendiri)."""
    im = Image.new("RGB", (512, 512), (34, 52, 92))
    d = ImageDraw.Draw(im)
    s = 64
    for i in range(0, 9):
        for j in range(0, 9):
            cx, cy = i * s, j * s
            for a in range(4):
                ang = a * math.pi / 2 + math.pi / 4
                px, py = cx + math.cos(ang) * 16, cy + math.sin(ang) * 16
                d.ellipse((px - 11, py - 11, px + 11, py + 11), outline=(226, 190, 110), width=4)
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(226, 190, 110))
            d.ellipse((cx + s / 2 - 3, cy + s / 2 - 3, cx + s / 2 + 3, cy + s / 2 + 3), fill=(120, 150, 190))
    d.rectangle((248, 0, 264, 512), fill=(28, 44, 80))
    for y in (120, 210, 300, 390):
        d.ellipse((249, y, 263, y + 14), fill=(240, 236, 226))
    return _simpan(im, folder, "batik_abah", 0.6)


def celana_abah(folder):
    im = Image.new("RGB", (256, 256), (156, 136, 104))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 6):
        d.line((x, 0, x, 256), fill=(146, 126, 96), width=1)
    return _simpan(im, folder, "celana_abah", 0.5)


def hoodie_kakak(folder):
    """Hoodie merah marun dengan tali putih dan saku kanguru."""
    im = Image.new("RGB", (512, 512), (150, 42, 60))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((150, 330, 362, 440), 18, outline=(124, 32, 48), width=8)
    for x in (226, 286):
        d.line((x, 0, x, 170), fill=(246, 240, 234), width=9)
        d.ellipse((x - 9, 165, x + 9, 183), fill=(246, 240, 234))
    return _simpan(im, folder, "hoodie_kakak")


def jins_kakak(folder):
    rnd = random.Random(7)
    im = Image.new("RGB", (256, 256), (70, 104, 150))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rnd.randint(0, 256), rnd.randint(0, 256)
        g = rnd.randint(-14, 14)
        d.point((x, y), fill=(70 + g, 104 + g, 150 + g))
    return _simpan(im, folder, "jins_kakak", 0.6)


def kacamata_abah(folder, jarak=0.16, y=0.48):
    """Kacamata kotak hitam tebal."""
    S = 3072
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = int(0.017 * S)
    rx, ry = int(0.1 * S), int(0.075 * S)
    for sisi in (-1, 1):
        cx, cy = int((0.5 + sisi * jarak) * S), int(y * S)
        d.rounded_rectangle((cx - rx, cy - ry, cx + rx, cy + ry), int(0.03 * S), outline=(28, 24, 22, 255), width=w)
        d.rounded_rectangle((cx - rx + w, cy - ry + w, cx + rx - w, cy + ry - w), int(0.02 * S), fill=(255, 255, 255, 26))
    d.line((int((0.5 - jarak) * S) + rx, int(y * S) - 40, int((0.5 + jarak) * S) - rx, int(y * S) - 40), fill=(28, 24, 22, 255), width=w)
    im = im.resize((1024, 1024), Image.LANCZOS)
    p = Path(folder) / "kacamata_abah.png"
    im.save(p)
    return p


def kumis_tipis_abah(folder):
    """Bayang janggut tipis (titik-titik) di dagu, bukan kumis tebal."""
    rnd = random.Random(12)
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(140):
        a = rnd.uniform(0.15, math.pi - 0.15)
        r = rnd.uniform(0.75, 1.0)
        x = S * (0.5 + math.cos(a) * 0.2 * r)
        yy = S * (0.72 + math.sin(a) * 0.12 * r)
        d.ellipse((x - 3, yy - 3, x + 3, yy + 3), fill=(80, 50, 36, 150))
    p = Path(folder) / "janggut_abah.png"
    im.save(p)
    return p


def semua(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    return {f.__name__: f(folder) for f in (kaos_arga, celana_arga, gamis_bunda, celemek_bunda, rok_bunda, batik_abah,
                                            celana_abah, hoodie_kakak, jins_kakak, kacamata_abah, kumis_tipis_abah)}
