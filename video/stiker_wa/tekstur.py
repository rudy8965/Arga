"""Tekstur buatan sendiri (Pillow) untuk "Mukaku Jadi Stiker WA" Bagian 1. Semua gambar baru untuk video ini:
lantai teraso ruang tengah, kain sofa hijau tua, bantal kotak-kotak, karpet, tirai, muka jam dinding, layar TV
tabung, keramik dapur, kalender dinding Desember 2026, papan tulis kelas, papan pengumuman lorong, papan nama pos
satpam dan sekolah, paving halaman sekolah, langit sore, kayu meja dan kain sarung.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"
F_KETIK = AKAR / "font" / "SpecialElite-Regular.ttf"


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), int(uk))


def _simpan(im, folder, nama, blur=0.0):
    p = Path(folder) / f"{nama}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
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


def kapur(im, xy, teks, tinggi, warna=(236, 240, 232), seed=0, miring=0.12):
    """Tulisan kapur atau tangan: huruf Oswald dimiringkan dan digoyang sedikit per huruf."""
    rnd = random.Random(seed)
    f = _f(int(tinggi), tebal=False)
    x, y = xy
    for ch in teks:
        if ch == " ":
            x += tinggi * 0.3
            continue
        lebar = int(f.getlength(ch)) + 8
        lap = Image.new("L", (lebar + int(tinggi), int(tinggi * 1.6)), 0)
        ImageDraw.Draw(lap).text((int(tinggi * 0.3), int(tinggi * 0.2)), ch, font=f, fill=225)
        lap = lap.transform(lap.size, Image.AFFINE, (1, miring, -miring * tinggi * 0.8, 0, 1, 0), Image.BICUBIC)
        lap = lap.rotate(rnd.uniform(-5, 5), resample=Image.BICUBIC)
        dy = rnd.uniform(-tinggi * 0.05, tinggi * 0.05)
        im.paste(Image.new("RGBA", lap.size, warna + (255,)), (int(x - tinggi * 0.3), int(y - tinggi * 0.2 + dy)), lap)
        x += lebar * 0.86
    return x


# ---------------------------------------------------------------- ruang tengah
def teraso(folder):
    """Lantai teraso krem berbintik cokelat dan abu, ubin 30 cm dengan nat tipis (rumah lama)."""
    n = 1024
    im = Image.new("RGB", (n, n), (226, 210, 184))
    d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    for _ in range(9000):
        x, y = rnd.randrange(n), rnd.randrange(n)
        r = rnd.choice((1, 1, 2, 2, 3, 4))
        c = rnd.choice(((150, 118, 92), (182, 160, 132), (120, 108, 98), (236, 226, 208), (168, 98, 70)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    for i in range(0, n + 1, n // 3):
        d.line((i, 0, i, n), fill=(196, 180, 156), width=4)
        d.line((0, i, n, i), fill=(196, 180, 156), width=4)
    return _simpan(im, folder, "teraso", 0.6)


def kain_sofa(folder):
    """Kain sofa hijau tua beranyaman halus, dengan sedikit belang pudar."""
    n = 512
    im = Image.new("RGB", (n, n), (52, 92, 64))
    d = ImageDraw.Draw(im)
    for i in range(0, n, 4):
        d.line((i, 0, i, n), fill=(46, 84, 58), width=1)
        d.line((0, i, n, i), fill=(60, 102, 72), width=1)
    _bintik(im, 30000, 10, 5)
    return _simpan(im, folder, "kain_sofa", 0.5)


def bantal_kotak(folder):
    """Bantal kotak-kotak merah, kuning dan krem (motif tartan sederhana)."""
    n = 512
    im = Image.new("RGB", (n, n), (238, 222, 186))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, n, 128):
        d.rectangle((i, 0, i + 52, n), fill=(196, 52, 44, 150))
        d.rectangle((0, i, n, i + 52), fill=(196, 52, 44, 150))
        d.rectangle((i + 80, 0, i + 92, n), fill=(232, 178, 40, 200))
        d.rectangle((0, i + 80, n, i + 92), fill=(232, 178, 40, 200))
        d.rectangle((i + 20, 0, i + 26, n), fill=(40, 40, 60, 120))
        d.rectangle((0, i + 20, n, i + 26), fill=(40, 40, 60, 120))
    _bintik(im, 12000, 8, 6)
    return _simpan(im, folder, "bantal_kotak", 0.8)


def karpet(folder):
    """Karpet bulat-lonjong merah bata bermotif tepi krem."""
    n = 1024
    im = Image.new("RGB", (n, n), (150, 58, 46))
    d = ImageDraw.Draw(im)
    for k, c in ((40, (226, 196, 150)), (70, (150, 58, 46)), (90, (226, 196, 150)), (110, (120, 42, 36))):
        d.rectangle((k, k, n - k, n - k), outline=c, width=12)
    for i in range(12):
        a = i * math.pi / 6
        cx, cy = n / 2 + math.cos(a) * 250, n / 2 + math.sin(a) * 250
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(226, 196, 150))
    d.ellipse((n / 2 - 120, n / 2 - 120, n / 2 + 120, n / 2 + 120), outline=(226, 196, 150), width=14)
    _bintik(im, 40000, 14, 7)
    return _simpan(im, folder, "karpet", 1.0)


def muka_jam(folder):
    """Muka jam dinding krem bertepi merah dengan angka Oswald, tulisan kecil "TIK-TOK" (merek karangan)."""
    n = 1024
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, n - 8, n - 8), fill=(252, 246, 232, 255))
    f = _f(110)
    for i in range(1, 13):
        a = math.radians(i * 30 - 90)
        r = n * 0.38
        d.text((n / 2 + math.cos(a) * r, n / 2 + math.sin(a) * r), str(i), font=f, fill=(40, 34, 30), anchor="mm")
    for i in range(60):
        a = math.radians(i * 6)
        r0 = n * 0.46 if i % 5 else n * 0.44
        d.line((n / 2 + math.cos(a) * r0, n / 2 + math.sin(a) * r0, n / 2 + math.cos(a) * n * 0.48, n / 2 + math.sin(a) * n * 0.48),
               fill=(60, 50, 44), width=6 if i % 5 == 0 else 3)
    d.text((n / 2, n * 0.66), "TIK-TOK", font=_f(46, False), fill=(190, 50, 40), anchor="mm")
    return _simpan(im, folder, "muka_jam")


def layar_tv(folder):
    """Layar TV tabung: acara masak karangan (wajan dan api kompor kartun), sedikit garis pindai."""
    w, h = 640, 480
    im = Image.new("RGB", (w, h), (90, 150, 210))
    d = ImageDraw.Draw(im)
    d.rectangle((0, h * 0.62, w, h), fill=(196, 140, 92))
    d.ellipse((w * 0.25, h * 0.45, w * 0.75, h * 0.7), fill=(50, 50, 56))
    d.ellipse((w * 0.3, h * 0.48, w * 0.7, h * 0.64), fill=(240, 200, 90))
    for i in range(6):
        d.polygon([(w * (0.32 + i * 0.07), h * 0.74), (w * (0.35 + i * 0.07), h * 0.66), (w * (0.38 + i * 0.07), h * 0.74)], fill=(250, 130, 40))
    d.rectangle((0, h * 0.84, w, h), fill=(220, 40, 50))
    d.text((w * 0.05, h * 0.92), "MASAK SEDAP SORE", font=_f(36), fill=(255, 255, 255), anchor="lm")
    for y in range(0, h, 4):
        d.line((0, y, w, y), fill=(0, 0, 0), width=1)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(2)), 0.5)
    return _simpan(im, folder, "layar_tv")


def tirai(folder):
    """Kain tirai tipis krem bermotif bunga kecil."""
    n = 512
    im = Image.new("RGB", (n, n), (250, 238, 214))
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    for _ in range(40):
        x, y = rnd.randrange(n), rnd.randrange(n)
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse((x + math.cos(a) * 9 - 6, y + math.sin(a) * 9 - 6, x + math.cos(a) * 9 + 6, y + math.sin(a) * 9 + 6), fill=(240, 186, 160))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(236, 200, 90))
    return _simpan(im, folder, "tirai", 1.0)


def kayu(folder, nama="kayu", dasar=(140, 92, 56), seed=3):
    w, h = 512, 512
    im = Image.new("RGB", (w, h), dasar)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(90):
        y = rnd.randrange(h)
        c = tuple(max(0, v - rnd.randint(8, 26)) for v in dasar)
        pts = [(x, y + 6 * math.sin(x / rnd.uniform(40, 90) + rnd.random() * 6)) for x in range(0, w + 16, 16)]
        d.line(pts, fill=c, width=rnd.randint(1, 3))
    return _simpan(im, folder, nama, 0.6)


# ---------------------------------------------------------------- dapur
def keramik_dapur(folder):
    """Keramik dinding dapur putih kebiruan 15 cm dengan baris hiasan biru."""
    n = 1024
    im = Image.new("RGB", (n, n), (236, 242, 240))
    d = ImageDraw.Draw(im)
    k = n // 8
    for i in range(0, n + 1, k):
        d.line((i, 0, i, n), fill=(198, 206, 204), width=5)
        d.line((0, i, n, i), fill=(198, 206, 204), width=5)
    for i in range(0, n, k):
        y = 3 * k
        d.rectangle((i + 8, y + 8, i + k - 8, y + k - 8), fill=(84, 132, 186))
        d.ellipse((i + k / 2 - 18, y + k / 2 - 18, i + k / 2 + 18, y + k / 2 + 18), fill=(236, 242, 240))
    _bintik(im, 8000, 5, 9)
    return _simpan(im, folder, "keramik_dapur", 0.6)


def lantai_dapur(folder):
    """Lantai dapur ubin kotak-kotak hijau pupus dan krem 20 cm."""
    n = 1024
    im = Image.new("RGB", (n, n), (234, 226, 204))
    d = ImageDraw.Draw(im)
    k = n // 8
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                d.rectangle((i * k, j * k, i * k + k, j * k + k), fill=(152, 184, 150))
    for i in range(0, n + 1, k):
        d.line((i, 0, i, n), fill=(204, 196, 176), width=4)
        d.line((0, i, n, i), fill=(204, 196, 176), width=4)
    _bintik(im, 20000, 8, 10)
    return _simpan(im, folder, "lantai_dapur", 0.6)


def kalender(folder):
    """Kalender dinding Desember 2026 dengan gambar sawah di atas. Tanggal 28 dilingkari merah:
    "Ultah Abah ke-51" (1975 + 51 = 2026), petunjuk untuk penonton di shot 24b."""
    w, h = 600, 840
    im = Image.new("RGB", (w, h), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h * 0.38), fill=(120, 190, 230))
    d.polygon([(0, h * 0.38), (0, h * 0.25), (w * 0.4, h * 0.18), (w, h * 0.27), (w, h * 0.38)], fill=(80, 150, 80))
    for i in range(7):
        d.line((w * i / 6, h * 0.38, w * 0.5, h * 0.24), fill=(120, 180, 90), width=4)
    d.ellipse((w * 0.7, h * 0.04, w * 0.84, h * 0.13), fill=(255, 224, 120))
    d.text((w / 2, h * 0.44), "DESEMBER 2026", font=_f(52), fill=(190, 40, 40), anchor="mm")
    hari = ["MIN", "SEN", "SEL", "RAB", "KAM", "JUM", "SAB"]
    cw, ch = w / 7, (h * 0.5) / 6
    for i, s in enumerate(hari):
        d.text((cw * i + cw / 2, h * 0.5), s, font=_f(24, False), fill=(190, 40, 40) if i == 0 else (60, 60, 60), anchor="mm")
    mulai = 2   # 1 Desember 2026 hari Selasa
    for t in range(1, 32):
        k = mulai + t - 1
        x, y = cw * (k % 7) + cw / 2, h * 0.56 + ch * (k // 7)
        d.text((x, y), str(t), font=_f(36), fill=(190, 40, 40) if k % 7 == 0 else (40, 40, 40), anchor="mm")
        if t == 28:
            d.ellipse((x - 34, y - 32, x + 34, y + 32), outline=(214, 30, 30), width=6)
    kapur(im, (w * 0.42, h * 0.935), "Ultah Abah ke-51!", 34, warna=(214, 30, 30), seed=4, miring=0.2)
    return _simpan(im, folder, "kalender")


# ---------------------------------------------------------------- sekolah
def papan_tulis(folder):
    """Papan tulis hijau dengan soal fisika berkapur (pesan "PR fisika" di grup kelas)."""
    w, h = 1600, 800
    im = Image.new("RGB", (w, h), (46, 78, 62))
    _bintik(im, 60000, 10, 12)
    kapur(im, (80, 70), "PR FISIKA hal. 47", 90, seed=1)
    kapur(im, (80, 210), "1. v = s / t", 70, seed=2)
    kapur(im, (80, 320), "2. a = (v - v0) / t", 70, seed=3)
    kapur(im, (80, 430), "3. F = m . a", 70, seed=4)
    kapur(im, (900, 600), "dikumpul Senin!", 70, warna=(250, 226, 120), seed=5)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((1200, 120, 1450, 370), outline=(236, 240, 232, 160), width=6)
    d.line((1325, 245, 1440, 245), fill=(236, 240, 232, 160), width=6)
    return _simpan(im, folder, "papan_tulis", 1.0)


def papan_pengumuman(folder):
    """Papan gabus lorong: jadwal piket, poster lomba, poster kebersihan (semua karangan)."""
    w, h = 1200, 700
    im = Image.new("RGB", (w, h), (186, 140, 92))
    _bintik(im, 40000, 18, 13)
    d = ImageDraw.Draw(im)
    kertas = [((60, 60, 380, 420), (250, 250, 240), "JADWAL PIKET"), ((430, 40, 760, 330), (255, 236, 120), "LOMBA 17-AN"),
              ((800, 80, 1140, 460), (180, 220, 250), "JAGA KEBERSIHAN"), ((450, 380, 760, 640), (250, 200, 200), "PENSI 2026")]
    for i, (k, c, t) in enumerate(kertas):
        d.rectangle(k, fill=c)
        d.text(((k[0] + k[2]) / 2, k[1] + 40), t, font=_f(36), fill=(50, 40, 40), anchor="mm")
        for j in range(6):
            y = k[1] + 90 + j * 40
            if y < k[3] - 20:
                d.line((k[0] + 24, y, k[2] - 24 - (j * 23) % 90, y), fill=(120, 110, 110), width=6)
        d.ellipse(((k[0] + k[2]) / 2 - 10, k[1] + 4, (k[0] + k[2]) / 2 + 10, k[1] + 24), fill=(214, 40, 40))
    return _simpan(im, folder, "papan_pengumuman", 0.6)


def papan_nama(folder, nama, teks, latar=(30, 80, 150), huruf=(255, 255, 255), w=1200, h=300, kecil=None):
    im = Image.new("RGB", (w, h), latar)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 10, h - 10), outline=huruf, width=8)
    d.text((w / 2, h * (0.42 if kecil else 0.5)), teks, font=_f(h * 0.42), fill=huruf, anchor="mm")
    if kecil:
        d.text((w / 2, h * 0.8), kecil, font=_f(h * 0.16, False), fill=huruf, anchor="mm")
    return _simpan(im, folder, nama)


def paving(folder):
    """Paving blok abu kemerahan halaman sekolah."""
    n = 1024
    im = Image.new("RGB", (n, n), (168, 150, 140))
    d = ImageDraw.Draw(im)
    k = n // 8
    for j in range(8):
        for i in range(-1, 9):
            x = i * k + (k // 2 if j % 2 else 0)
            c = (176, 156, 146) if (i + j) % 3 else (150, 128, 118)
            d.rectangle((x + 3, j * k + 3, x + k - 3, j * k + k - 3), fill=c)
    _bintik(im, 30000, 12, 14)
    return _simpan(im, folder, "paving", 0.7)


def langit_sore(folder):
    """Langit sore: jingga keemasan di bawah, biru pudar di atas, awan tipis."""
    w, h = 1024, 512
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        x_ = y / h
        a = (118, 150, 200)
        b = (255, 178, 96)
        c = tuple(int(a[i] + (b[i] - a[i]) * x_ ** 1.6) for i in range(3))
        for x in range(w):
            px[x, y] = c
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(15)
    for _ in range(14):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.6))
        d.ellipse((x - 120, y - 14, x + 120, y + 14), fill=(255, 236, 214, 70))
    return _simpan(im, folder, "langit_sore", 6)


def langit_senja(folder):
    """Langit senja di balik kampung: ungu kebiruan di atas, jingga tua di cakrawala."""
    w, h = 1024, 512
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        x_ = y / h
        a = (60, 62, 120)
        b = (240, 128, 70)
        c = tuple(int(a[i] + (b[i] - a[i]) * x_ ** 2.2) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return _simpan(im, folder, "langit_senja", 4)


def sarung(folder):
    """Kain sarung kotak-kotak hijau botol dan biru (dipakai Pak RT di stiker)."""
    n = 512
    im = Image.new("RGB", (n, n), (40, 96, 70))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, n, 96):
        d.rectangle((i, 0, i + 30, n), fill=(30, 50, 120, 170))
        d.rectangle((0, i, n, i + 30), fill=(30, 50, 120, 170))
        d.rectangle((i + 60, 0, i + 64, n), fill=(240, 220, 120, 200))
        d.rectangle((0, i + 60, n, i + 64), fill=(240, 220, 120, 200))
    return _simpan(im, folder, "sarung", 0.8)


def semua(folder):
    folder = Path(folder)
    return {
        "teraso": teraso(folder), "kain_sofa": kain_sofa(folder), "bantal_kotak": bantal_kotak(folder),
        "karpet": karpet(folder), "muka_jam": muka_jam(folder), "layar_tv": layar_tv(folder), "tirai": tirai(folder),
        "kayu": kayu(folder), "kayu_muda": kayu(folder, "kayu_muda", (196, 150, 104), 5),
        "keramik_dapur": keramik_dapur(folder), "lantai_dapur": lantai_dapur(folder), "kalender": kalender(folder),
        "papan_tulis": papan_tulis(folder), "papan_pengumuman": papan_pengumuman(folder),
        "papan_sekolah": papan_nama(folder, "papan_sekolah", "SMA TUNAS BANGSA", kecil="Jl. Kenanga No. 12"),
        "papan_pos": papan_nama(folder, "papan_pos", "POS SATPAM", latar=(250, 250, 245), huruf=(30, 60, 140), w=900, h=260),
        "papan_kelas": papan_nama(folder, "papan_kelas", "XII IPA 2", latar=(250, 250, 245), huruf=(40, 40, 40), w=600, h=200),
        "paving": paving(folder), "langit_sore": langit_sore(folder), "langit_senja": langit_senja(folder),
        "sarung": sarung(folder),
    }


if __name__ == "__main__":
    import sys
    print(semua(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa/tekstur"))
