"""Tekstur baru untuk "Mukaku Jadi Stiker WA" Bagian 3, digambar sendiri dengan Pillow (tidak mengambil tekstur
bagian 1 dan 2).

Ruang tengah malam: ubin teraso krem, kain sofa hijau tua bertenun, bantal kotak-kotak, karpet anyaman pandan,
tirai garis krem, langit malam biru gelap berbintang (jendela).
Kampung: kebaya hijau pucat bermotif bunga kecil (Nenek), kain batik cokelat, papan kayu tua rumah limasan,
dinding anyaman bambu (gedek), genteng tanah liat, langit malam dengan bulan sabit, langit pagi dengan gunung
samar, petak sawah hijau, jalan tanah berbatu, rumput, label karung beras, cat mobil krem.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"


def _f(uk):
    return ImageFont.truetype(str(F_TEBAL), int(uk))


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
def teraso(folder):
    im = Image.new("RGB", (512, 512), (232, 222, 202))
    d = ImageDraw.Draw(im)
    rnd = random.Random(301)
    for _ in range(900):
        x, y, r = rnd.randrange(512), rnd.randrange(512), rnd.choice((2, 3, 4, 6))
        c = rnd.choice(((196, 180, 156), (170, 150, 128), (246, 240, 228), (150, 138, 120), (214, 190, 160)))
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=c)
    for k in (0, 256):
        d.line((k, 0, k, 512), fill=(206, 194, 172), width=3)
        d.line((0, k, 512, k), fill=(206, 194, 172), width=3)
    return _simpan(im, folder, "teraso3", 0.6)


def tenun_sofa(folder):
    im = Image.new("RGB", (256, 256), (46, 86, 62))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 4):
        d.line((0, y, 256, y), fill=(52, 96, 70) if (y // 4) % 2 else (40, 78, 56), width=2)
    for x in range(0, 256, 8):
        d.line((x, 0, x, 256), fill=(36, 70, 50), width=1)
    _bintik(im, 5000, 10, 302)
    return _simpan(im, folder, "tenun_sofa3", 0.5)


def bantal_kotak(folder):
    im = Image.new("RGB", (256, 256), (240, 226, 196))
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(0, 256, 64):
        d.rectangle((k, 0, k + 26, 256), fill=(196, 72, 52, 150))
        d.rectangle((0, k, 256, k + 26), fill=(196, 72, 52, 150))
        d.rectangle((k + 40, 0, k + 44, 256), fill=(46, 70, 110, 160))
        d.rectangle((0, k + 40, 256, k + 44), fill=(46, 70, 110, 160))
    _bintik(im, 3000, 8, 303)
    return _simpan(im, folder, "bantal_kotak3", 0.4)


def karpet_pandan(folder):
    im = Image.new("RGB", (512, 512), (198, 170, 118))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 16):
        for x in range(0, 512, 16):
            gelap = ((x // 16) + (y // 16)) % 2
            c = (176, 146, 96) if gelap else (210, 184, 132)
            if gelap:
                d.rectangle((x, y + 2, x + 15, y + 13), fill=c)
            else:
                d.rectangle((x + 2, y, x + 13, y + 15), fill=c)
    for k in (40, 60, 452, 472):
        d.rectangle((0, k, 512, k + 10), fill=(140, 52, 40))
    d.rectangle((0, 250, 512, 262), fill=(54, 88, 70))
    _bintik(im, 6000, 9, 304)
    return _simpan(im, folder, "karpet_pandan3", 0.5)


def tirai_garis(folder):
    im = Image.new("RGB", (256, 512), (238, 226, 200))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 32):
        d.rectangle((x, 0, x + 6, 512), fill=(214, 168, 108))
        d.rectangle((x + 14, 0, x + 16, 512), fill=(170, 110, 70))
    return _simpan(im, folder, "tirai_garis3", 0.8)


def langit_malam_jendela(folder):
    im = _gradasi(512, 448, (14, 22, 52), (40, 58, 98), 1.2)
    d = ImageDraw.Draw(im)
    rnd = random.Random(305)
    for _ in range(80):
        x, y = rnd.randrange(512), rnd.randrange(300)
        r = rnd.choice((1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 240, 220))
    # siluet atap tetangga dan pohon
    d.polygon([(0, 448), (0, 360), (90, 330), (180, 360), (180, 448)], fill=(18, 22, 34))
    d.polygon([(260, 448), (260, 380), (360, 345), (470, 380), (470, 448)], fill=(20, 24, 36))
    for k in range(6):
        d.ellipse((190 + k * 12, 300 + (k % 2) * 14, 260 + k * 12, 380), fill=(16, 26, 30))
    d.rectangle((300, 395, 318, 415), fill=(250, 210, 120))
    return _simpan(im, folder, "langit_malam_jendela3", 0.8)


def kayu(folder, nama="kayu3", dasar=(140, 92, 56), seed=306):
    im = Image.new("RGB", (512, 128), dasar)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(70):
        y = rnd.randrange(128)
        c = tuple(max(0, min(255, v + rnd.randint(-22, 14))) for v in dasar)
        d.line((0, y, 512, y + rnd.randint(-3, 3)), fill=c, width=rnd.choice((1, 2)))
    _bintik(im, 3000, 8, seed + 1)
    return _simpan(im, folder, nama, 0.7)


# ---------------------------------------------------------------- Nenek dan kampung
def kebaya(folder):
    im = Image.new("RGB", (512, 512), (198, 222, 184))
    d = ImageDraw.Draw(im)
    rnd = random.Random(307)
    for _ in range(150):
        x, y = rnd.randrange(512), rnd.randrange(512)
        c = rnd.choice(((246, 240, 226), (236, 170, 170), (250, 224, 150)))
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse((x + math.cos(a) * 5 - 3, y + math.sin(a) * 5 - 3, x + math.cos(a) * 5 + 3, y + math.sin(a) * 5 + 3), fill=c)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(214, 150, 60))
        d.line((x + 6, y + 6, x + 14, y + 10), fill=(120, 160, 110), width=2)
    _bintik(im, 4000, 6, 308)
    return _simpan(im, folder, "kebaya3", 0.5)


def batik_cokelat(folder):
    im = Image.new("RGB", (512, 512), (112, 70, 38))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 64):
        for x in range(0, 512, 64):
            ox = 32 if (y // 64) % 2 else 0
            cx, cy = x + ox, y + 32
            d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline=(214, 172, 112), width=4)
            d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(60, 34, 18))
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                d.ellipse((cx + math.cos(a) * 30 - 5, cy + math.sin(a) * 30 - 5, cx + math.cos(a) * 30 + 5, cy + math.sin(a) * 30 + 5),
                          fill=(232, 200, 150))
    for y in range(0, 512, 128):
        d.line((0, y, 512, y), fill=(70, 40, 20), width=6)
    _bintik(im, 5000, 8, 309)
    return _simpan(im, folder, "batik_cokelat3", 0.6)


def gedek(folder):
    im = Image.new("RGB", (512, 512), (208, 178, 126))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 32):
        for x in range(0, 512, 32):
            if ((x // 32) + (y // 32)) % 2:
                for k in range(0, 32, 8):
                    d.rectangle((x + k, y, x + k + 6, y + 31), fill=(196, 162, 110) if k % 16 else (222, 194, 140))
            else:
                for k in range(0, 32, 8):
                    d.rectangle((x, y + k, x + 31, y + k + 6), fill=(186, 152, 100) if k % 16 else (214, 186, 132))
    _bintik(im, 6000, 10, 310)
    return _simpan(im, folder, "gedek3", 0.5)


def genteng(folder):
    im = Image.new("RGB", (512, 256), (150, 66, 40))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 32):
        ox = 16 if (y // 32) % 2 else 0
        for x in range(-32, 512, 32):
            d.rounded_rectangle((x + ox + 1, y + 1, x + ox + 31, y + 30), 10, fill=(176, 80, 48))
            d.line((x + ox + 2, y + 28, x + ox + 30, y + 28), fill=(110, 46, 28), width=4)
    _bintik(im, 6000, 14, 311)
    return _simpan(im, folder, "genteng3", 0.6)


def langit_malam_luar(folder):
    w, h = 1600, 800
    im = _gradasi(w, h, (10, 16, 40), (44, 64, 104), 1.1)
    d = ImageDraw.Draw(im)
    rnd = random.Random(312)
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.75))
        r = rnd.choice((1, 1, 2, 2, 3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(236, 236, 214))
    # bulan sabit (topeng lingkaran dikurangi lingkaran geser) dengan cahaya samar di sekitarnya
    bx, by, br = 1120, 180, 70
    halo = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(halo).ellipse((bx - 200, by - 200, bx + 200, by + 200), fill=(34, 40, 62))
    im = ImageChops.add(im, halo.filter(ImageFilter.GaussianBlur(80)))
    topeng = Image.new("L", (w, h), 0)
    td = ImageDraw.Draw(topeng)
    td.ellipse((bx - br, by - br, bx + br, by + br), fill=255)
    td.ellipse((bx - br + 34, by - br - 16, bx + br + 34, by + br - 16), fill=0)
    im.paste(Image.new("RGB", (w, h), (252, 240, 196)), (0, 0), topeng.filter(ImageFilter.GaussianBlur(1.2)))
    d = ImageDraw.Draw(im)
    # deretan pohon kelapa dan bukit gelap
    d.polygon([(0, h), (0, 640), (300, 600), (700, 640), (1100, 590), (1600, 630), (1600, h)], fill=(14, 22, 26))
    return _simpan(im, folder, "langit_malam_luar3", 1.0)


def langit_pagi(folder):
    w, h = 1600, 800
    im = _gradasi(w, h, (120, 180, 232), (236, 232, 214), 1.3)
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(313)
    for _ in range(9):
        x, y = rnd.randrange(w), rnd.randrange(80, 320)
        for k in range(6):
            r = rnd.randint(30, 70)
            d.ellipse((x + k * 40 - r, y - r * 0.6, x + k * 40 + r, y + r * 0.6), fill=(255, 255, 255, 150))
    # gunung samar (biru keabuan, tipis kabut)
    d.polygon([(200, 620), (620, 300), (760, 330), (1120, 620)], fill=(126, 148, 176, 200))
    d.polygon([(900, 620), (1240, 380), (1600, 600), (1600, 620)], fill=(140, 160, 184, 180))
    d.polygon([(560, 360), (620, 300), (690, 318), (660, 360)], fill=(230, 236, 244, 160))
    d.rectangle((0, 600, w, h), fill=(150, 176, 150, 255))
    im = im.filter(ImageFilter.GaussianBlur(2))
    return _simpan(im, folder, "langit_pagi3", 0.0)


def sawah(folder):
    im = Image.new("RGB", (512, 512), (92, 160, 66))
    d = ImageDraw.Draw(im)
    rnd = random.Random(314)
    for y in range(0, 512, 6):
        for x in range(0, 512, 6):
            g = rnd.randint(-18, 18)
            d.line((x, y + 5, x + rnd.randint(-2, 2), y), fill=(92 + g, 168 + g, 64 + g // 2), width=2)
    for k in (0, 256):
        d.rectangle((0, k, 512, k + 10), fill=(120, 96, 60))
        d.rectangle((k, 0, k + 10, 512), fill=(120, 96, 60))
    return _simpan(im, folder, "sawah3", 0.4)


def jalan_tanah(folder):
    im = Image.new("RGB", (512, 512), (176, 146, 104))
    d = ImageDraw.Draw(im)
    rnd = random.Random(315)
    for _ in range(700):
        x, y, r = rnd.randrange(512), rnd.randrange(512), rnd.choice((2, 3, 4, 6, 8))
        c = rnd.choice(((150, 126, 96), (198, 176, 140), (128, 120, 110), (210, 200, 180)))
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=c)
    for x in (150, 360):
        d.rectangle((x, 0, x + 40, 512), fill=(160, 130, 92))
    _bintik(im, 8000, 12, 316)
    return _simpan(im, folder, "jalan_tanah3", 0.7)


def rumput(folder):
    im = Image.new("RGB", (512, 512), (98, 148, 64))
    d = ImageDraw.Draw(im)
    rnd = random.Random(317)
    for _ in range(5000):
        x, y = rnd.randrange(512), rnd.randrange(512)
        g = rnd.randint(-24, 24)
        d.line((x, y, x + rnd.randint(-3, 3), y - rnd.randint(4, 10)), fill=(98 + g, 150 + g, 60 + g // 2), width=1)
    return _simpan(im, folder, "rumput3", 0.3)


def label_beras(folder):
    im = Image.new("RGB", (512, 512), (246, 240, 224))
    d = ImageDraw.Draw(im)
    for k in range(0, 512, 10):
        d.line((0, k, 512, k), fill=(234, 226, 206), width=2)
    d.rounded_rectangle((80, 150, 432, 380), 24, fill=(46, 120, 70))
    d.text((256, 220), "BERAS", font=_f(96), fill=(255, 255, 255), anchor="mm")
    d.text((256, 320), "25 KG", font=_f(64), fill=(255, 226, 110), anchor="mm")
    d.text((256, 430), "JUARA LOMBA STIKER RT 04", font=_f(28), fill=(140, 60, 40), anchor="mm")
    return _simpan(im, folder, "label_beras3", 0.3)


def sarung_hp(folder):
    """Sarung HP Bunda: dasar merah muda tua dengan bunga melati putih."""
    im = Image.new("RGB", (256, 512), (196, 84, 110))
    d = ImageDraw.Draw(im)
    rnd = random.Random(320)
    for _ in range(40):
        x, y = rnd.randrange(256), rnd.randrange(512)
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse((x + math.cos(a) * 9 - 6, y + math.sin(a) * 9 - 6, x + math.cos(a) * 9 + 6, y + math.sin(a) * 9 + 6), fill=(250, 246, 236))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(246, 200, 80))
    return _simpan(im, folder, "sarung_hp3", 0.5)


def semua(folder):
    folder = Path(folder)
    return {
        "teraso": teraso(folder), "tenun_sofa": tenun_sofa(folder), "bantal_kotak": bantal_kotak(folder),
        "karpet": karpet_pandan(folder), "tirai": tirai_garis(folder), "langit_jendela": langit_malam_jendela(folder),
        "kayu": kayu(folder), "kayu_tua": kayu(folder, "kayu_tua3", (96, 62, 38), 318),
        "kayu_muda": kayu(folder, "kayu_muda3", (186, 140, 92), 319),
        "kebaya": kebaya(folder), "batik": batik_cokelat(folder), "gedek": gedek(folder), "genteng": genteng(folder),
        "langit_malam": langit_malam_luar(folder), "langit_pagi": langit_pagi(folder), "sawah": sawah(folder),
        "jalan": jalan_tanah(folder), "rumput": rumput(folder), "label_beras": label_beras(folder), "sarung_hp": sarung_hp(folder),
    }


if __name__ == "__main__":
    import sys
    print(semua(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa_3/tekstur"))
