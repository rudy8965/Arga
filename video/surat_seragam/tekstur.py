"""Tekstur buatan sendiri (Pillow) untuk video 'Surat di Saku Seragam'.

Semua gambar baru untuk video ini: surat tulisan tangan tahun 1998, bordir lambang sekolah, kain seragam putih
(baru, lama menguning, robek), lantai kayu kamar, lantai keramik, dinding, karpet, kain jemuran, keranjang
anyaman, taman pagi di luar, foto siluet gadis berkepang dua, muka jam dan sampul buku kilas balik.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_TANGAN = "/usr/share/fonts/opentype/inter/Inter-MediumItalic.otf"


def _f(uk, path=None):
    try:
        return ImageFont.truetype(str(path or F_TEBAL), uk)
    except OSError:
        return ImageFont.truetype(str(F_TEBAL), uk)


def _simpan(im, folder, nama, blur=0.0):
    p = Path(folder) / f"{nama}.png"
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(p)
    return p


def _tulisan_tangan(d, xy, teks, uk, warna, rnd, lebar_maks):
    """Tulisan miring sedikit goyang per huruf, seperti ditulis pulpen."""
    f = _f(uk, F_TANGAN)
    x0, y = xy
    x = x0
    for kata in teks.split(" "):
        w = d.textlength(kata + " ", font=f)
        if x + w > x0 + lebar_maks:
            x = x0 + rnd.randint(-4, 6)
            y += int(uk * 1.55)
        for h in kata + " ":
            dy = rnd.uniform(-2.2, 2.2)
            d.text((x, y + dy), h, font=f, fill=warna)
            x += d.textlength(h, font=f) * rnd.uniform(0.96, 1.05)
    return y


def surat(folder):
    """Kertas surat kuning tua terlipat empat, tulisan pulpen biru, tahun 1998 kecil di pojok kanan bawah."""
    rnd = random.Random(1998)
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), (240, 226, 186))
    d = ImageDraw.Draw(im)
    for _ in range(2500):  # serat kertas dan noda tua
        x, y = rnd.randint(0, W - 1), rnd.randint(0, H - 1)
        g = rnd.randint(-14, 8)
        d.point((x, y), fill=(240 + g, 224 + g, 180 + g))
    for _ in range(7):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(30, 90)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(232, 212, 162))
    im = im.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(im)
    for y in range(170, H - 120, 62):  # garis buku tulis
        d.line((60, y, W - 60, y), fill=(196, 206, 220), width=2)
    d.line((110, 0, 110, H), fill=(226, 160, 160), width=2)
    biru = (34, 52, 140)
    y = _tulisan_tangan(d, (130, 115), "Untuk gadis berkepang dua di kelas sebelah,", 50, biru, rnd, 700)
    y = _tulisan_tangan(d, (130, y + 120), "Kalau kamu mau, tunggu aku di bawah pohon jambu, sepulang sekolah.",
                        50, biru, rnd, 690)
    _tulisan_tangan(d, (420, y + 150), "Dari aku, kelas sebelah", 42, biru, rnd, 420)
    # pohon jambu kecil dicoret pulpen
    d.ellipse((620, y + 250, 720, y + 340), outline=biru, width=4)
    d.line((670, y + 340, 670, y + 410), fill=biru, width=5)
    # tahun kecil di pojok
    _tulisan_tangan(d, (W - 230, H - 120), "1998", 46, biru, rnd, 200)
    # lipatan (garis terang dan bayang)
    for x in (W // 2,):
        d.line((x, 0, x, H), fill=(214, 198, 152), width=5)
        d.line((x + 4, 0, x + 4, H), fill=(250, 240, 210), width=3)
    d.line((0, H // 2, W, H // 2), fill=(214, 198, 152), width=5)
    d.line((0, H // 2 + 4, W, H // 2 + 4), fill=(250, 240, 210), width=3)
    return _simpan(im, folder, "surat")


def surat_belakang(folder):
    """Sisi luar surat yang terlipat: kertas polos kuning tua dengan sedikit tembusan tinta."""
    rnd = random.Random(7)
    im = Image.new("RGB", (450, 600), (236, 220, 176))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rnd.randint(0, 449), rnd.randint(0, 599)
        g = rnd.randint(-12, 6)
        d.point((x, y), fill=(236 + g, 220 + g, 176 + g))
    for i in range(6):
        y = 120 + i * 70
        d.line((60, y, 60 + rnd.randint(200, 330), y + rnd.randint(-3, 3)), fill=(222, 210, 190), width=6)
    return _simpan(im, folder, "surat_belakang", blur=2.0)


def bordir(folder, nama="bordir", tua=False):
    """Lambang sekolah bordir di saku: perisai biru dengan bintang kuning dan tulisan SMA PELITA."""
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    biru = (40, 80, 160, 255) if not tua else (70, 92, 140, 255)
    kuning = (246, 196, 40, 255) if not tua else (214, 178, 92, 255)
    pts = [(256, 40), (450, 100), (430, 300), (256, 470), (82, 300), (62, 100)]
    d.polygon(pts, fill=biru, outline=kuning)
    d.line(pts + [pts[0]], fill=kuning, width=16)
    # bintang
    cx, cy, R1, R2 = 256, 220, 110, 46
    bintang = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = R1 if i % 2 == 0 else R2
        bintang.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(bintang, fill=kuning)
    f = _f(54)
    d.text((256, 380), "SMA PELITA", font=f, fill=(255, 255, 255, 255) if not tua else (236, 226, 200, 255), anchor="mm")
    # tekstur benang: garis-garis halus
    for y in range(0, 512, 5):
        d.line((0, y, 512, y), fill=(255, 255, 255, 18))
    return _simpan(im, folder, nama)


def kain_seragam(folder, nama, dasar=(246, 246, 240), robek=False, kuning=0):
    """Kain putih seragam. kuning = seberapa menguning (seragam lama). robek = sobek di bagian lengan."""
    rnd = random.Random(len(nama))
    r, g, b = dasar
    g -= kuning // 3
    b -= kuning
    im = Image.new("RGB", (512, 512), (r, g, b))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 3):
        d.line((0, y, 512, y), fill=(r - 6, g - 6, b - 6))
    for _ in range(400):
        x, y = rnd.randint(0, 511), rnd.randint(0, 511)
        d.point((x, y), fill=(r - 14, g - 14, b - 16))
    if robek:
        # sobekan zig-zag dengan bayang gelap di dalam dan benang lepas
        pts = [(330, 120)]
        for i in range(1, 9):
            pts.append((330 + i * 17, 120 + (i % 2) * 26 + rnd.randint(-6, 6)))
        bawah = [(x + 4, y + 50 + rnd.randint(-6, 8)) for x, y in reversed(pts)]
        d.polygon(pts + bawah, fill=(232, 156, 84))   # kulit di balik sobekan tidak ada, pakai kaus jingga di dalam
        d.line(pts, fill=(150, 150, 150), width=4)
        d.line(bawah, fill=(160, 160, 160), width=4)
        for i in range(6):
            x = 335 + i * 22
            d.line((x, 140, x + rnd.randint(-10, 10), 200), fill=(220, 220, 214), width=2)
    return _simpan(im, folder, nama, blur=0.6)


def kancing(folder):
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((14, 14, 114, 114), fill=(250, 250, 250, 255), outline=(200, 200, 196, 255), width=6)
    for dx, dy in ((-14, -14), (14, -14), (-14, 14), (14, 14)):
        d.ellipse((64 + dx - 7, 64 + dy - 7, 64 + dx + 7, 64 + dy + 7), fill=(170, 170, 166, 255))
    return _simpan(im, folder, "kancing")


def lantai_kayu_kamar(folder):
    """Papan kayu kemerahan memanjang untuk kamar Arga."""
    rnd = random.Random(41)
    im = Image.new("RGB", (1024, 1024), (156, 96, 62))
    d = ImageDraw.Draw(im)
    for i in range(8):
        y0 = 0
        while y0 < 1024:
            pj = rnd.randint(280, 560)
            g = rnd.randint(-18, 14)
            d.rectangle((i * 128, y0, i * 128 + 126, y0 + pj), fill=(160 + g, 100 + g, 64 + g // 2))
            for k in range(5):
                x = i * 128 + rnd.randint(8, 118)
                d.line((x, y0 + 4, x + rnd.randint(-6, 6), y0 + pj - 4), fill=(146 + g, 88 + g, 56 + g // 2), width=2)
            d.line((i * 128, y0 + pj, i * 128 + 128, y0 + pj), fill=(96, 58, 38), width=3)
            y0 += pj
        d.line((i * 128 + 127, 0, i * 128 + 127, 1024), fill=(96, 58, 38), width=3)
    return _simpan(im, folder, "lantai_kayu_kamar", blur=0.8)


def keramik(folder, nama="keramik", warna=(232, 226, 214), nat=(186, 178, 166), n=4):
    rnd = random.Random(len(nama) * 3)
    im = Image.new("RGB", (1024, 1024), warna)
    d = ImageDraw.Draw(im)
    s = 1024 // n
    for i in range(n):
        for j in range(n):
            g = rnd.randint(-8, 8)
            d.rectangle((i * s + 3, j * s + 3, i * s + s - 3, j * s + s - 3), fill=tuple(c + g for c in warna))
            for _ in range(3):  # urat marmer tipis
                x0, y0 = i * s + rnd.randint(10, s - 10), j * s + rnd.randint(10, s - 10)
                d.line((x0, y0, x0 + rnd.randint(-80, 80), y0 + rnd.randint(-60, 60)), fill=tuple(c - 16 for c in warna), width=2)
    for i in range(n + 1):
        d.line((i * s, 0, i * s, 1024), fill=nat, width=6)
        d.line((0, i * s, 1024, i * s), fill=nat, width=6)
    return _simpan(im, folder, nama, blur=1.0)


def dinding(folder, nama, warna, motif=None):
    """Dinding cat lembut, motif = warna titik kecil (wallpaper) atau None."""
    rnd = random.Random(len(nama))
    im = Image.new("RGB", (512, 512), warna)
    d = ImageDraw.Draw(im)
    for _ in range(1500):
        x, y = rnd.randint(0, 511), rnd.randint(0, 511)
        g = rnd.randint(-6, 6)
        d.point((x, y), fill=tuple(c + g for c in warna))
    if motif:
        for i in range(0, 512, 64):
            for j in range(0, 512, 64):
                ox = 32 if (j // 64) % 2 else 0
                x, y = i + ox, j
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=motif)
                d.ellipse((x - 3, y - 14, x + 3, y - 8), fill=motif)
    return _simpan(im, folder, nama, blur=0.8)


def karpet(folder):
    """Karpet anyaman krem dengan pinggir hijau zaitun dan pola belah ketupat."""
    im = Image.new("RGB", (1024, 768), (226, 204, 160))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 767), outline=(110, 124, 64), width=48)
    d.rectangle((70, 70, 953, 697), outline=(176, 92, 62), width=14)
    for i in range(6):
        cx = 180 + i * 133
        for cy in (250, 520):
            d.polygon([(cx, cy - 70), (cx + 50, cy), (cx, cy + 70), (cx - 50, cy)], outline=(150, 118, 74), width=8)
            d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(176, 92, 62))
    rnd = random.Random(3)
    for _ in range(4000):
        x, y = rnd.randint(0, 1023), rnd.randint(0, 767)
        px = im.getpixel((x, y))
        d.point((x, y), fill=tuple(max(0, c - 18) for c in px))
    return _simpan(im, folder, "karpet_ruang_tengah", blur=1.2)


def kain_jemuran(folder, nama, dasar, garis=None, bunga=None):
    rnd = random.Random(len(nama) * 11)
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    if garis:
        for y in range(0, 512, 64):
            d.rectangle((0, y, 512, y + 22), fill=garis)
    if bunga:
        for _ in range(26):
            x, y = rnd.randint(0, 511), rnd.randint(0, 511)
            for k in range(5):
                a = k * 2 * math.pi / 5
                d.ellipse((x + 14 * math.cos(a) - 9, y + 14 * math.sin(a) - 9, x + 14 * math.cos(a) + 9, y + 14 * math.sin(a) + 9), fill=bunga)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(250, 214, 80))
    return _simpan(im, folder, nama, blur=0.8)


def anyaman(folder):
    """Keranjang cucian anyaman rotan sintetis biru muda."""
    im = Image.new("RGB", (512, 256), (96, 168, 200))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 32):
        for x in range(0, 512, 32):
            if (x // 32 + y // 32) % 2:
                d.rectangle((x + 3, y + 3, x + 29, y + 29), fill=(70, 140, 176))
            else:
                d.rectangle((x + 8, y + 8, x + 24, y + 24), fill=(50, 104, 134))
    return _simpan(im, folder, "anyaman_keranjang", blur=0.6)


def taman_pagi(folder):
    """Halaman pagi di luar jendela/pintu: langit biru pucat, pohon dan semak hijau buram, sinar pagi."""
    rnd = random.Random(5)
    W, H = 1024, 1024
    im = Image.new("RGB", (W, H), (190, 222, 244))
    d = ImageDraw.Draw(im)
    for y in range(H // 2):
        c = int(200 + 40 * y / (H / 2))
        d.line((0, y, W, y), fill=(min(255, c - 20), min(255, c), 250))
    for _ in range(40):
        x, y, r = rnd.randint(-50, W + 50), rnd.randint(H // 2 - 220, H // 2 + 60), rnd.randint(60, 150)
        g = rnd.randint(-20, 20)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(96 + g, 160 + g, 92 + g))
    d.rectangle((0, H // 2 + 60, W, H), fill=(128, 182, 96))
    for _ in range(18):
        x = rnd.randint(0, W)
        d.rectangle((x - 10, H // 2 - 40, x + 10, H // 2 + 80), fill=(118, 86, 60))
    return _simpan(im, folder, "taman_pagi", blur=10)


def kayu_pagar(folder):
    rnd = random.Random(8)
    im = Image.new("RGB", (512, 512), (176, 132, 90))
    d = ImageDraw.Draw(im)
    for i in range(40):
        x = rnd.randint(0, 511)
        d.line((x, 0, x + rnd.randint(-20, 20), 512), fill=(150, 108, 72), width=rnd.randint(1, 4))
    for _ in range(4):
        x, y = rnd.randint(40, 470), rnd.randint(40, 470)
        d.ellipse((x - 14, y - 9, x + 14, y + 9), outline=(120, 84, 52), width=3)
    return _simpan(im, folder, "kayu_pagar", blur=0.8)


def foto_kepang(folder, nama, warna_latar, geser=0):
    """Foto kecil lama: siluet gelap gadis berkepang dua (tanpa wajah), bingkai putih."""
    W, H = 420, 520
    im = Image.new("RGB", (W, H), (248, 244, 232))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W - 24, H - 90), fill=warna_latar)
    gelap = (52, 40, 36)
    cx = W // 2 + geser
    d.ellipse((cx - 70, 120, cx + 70, 270), fill=gelap)       # kepala
    for s in (-1, 1):                                          # dua kepang
        x = cx + s * 72
        for k in range(5):
            y = 210 + k * 34
            d.ellipse((x - 20 + s * k * 3, y, x + 20 + s * k * 3, y + 40), fill=gelap)
        d.ellipse((x - 12 + s * 15, 380, x + 12 + s * 15, 404), fill=(200, 70, 80))  # pita
    d.rounded_rectangle((cx - 110, 270, cx + 110, H - 90), radius=50, fill=gelap)  # bahu
    d.text((W // 2, H - 48), "1998", font=_f(36), fill=(120, 100, 80), anchor="mm")
    return _simpan(im, folder, nama, blur=0.6)


def muka_jam(folder):
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, 504, 504), fill=(252, 248, 238, 255), outline=(60, 120, 110, 255), width=26)
    f = _f(48)
    for i in range(12):
        a = math.radians(i * 30 - 60)
        n = (i + 2) % 12 + 1 if False else (i + 1)
        a = math.radians((i + 1) * 30 - 90)
        d.text((256 + 180 * math.cos(a), 256 + 180 * math.sin(a)), str(i + 1), font=f, fill=(50, 50, 50, 255), anchor="mm")
    return _simpan(im, folder, "muka_jam")


def sampul_buku(folder):
    im = Image.new("RGB", (512, 700), (64, 108, 84))
    d = ImageDraw.Draw(im)
    d.rectangle((30, 30, 482, 670), outline=(214, 196, 140), width=10)
    d.text((256, 200), "BUKU", font=_f(80), fill=(236, 224, 190), anchor="mm")
    d.text((256, 300), "TULIS", font=_f(80), fill=(236, 224, 190), anchor="mm")
    d.rectangle((90, 430, 422, 560), fill=(236, 224, 190))
    return _simpan(im, folder, "sampul_buku", blur=0.6)


def semua(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    return {
        "surat": surat(folder),
        "surat_belakang": surat_belakang(folder),
        "bordir": bordir(folder),
        "bordir_tua": bordir(folder, "bordir_tua", tua=True),
        "seragam_baru": kain_seragam(folder, "seragam_baru"),
        "seragam_lama": kain_seragam(folder, "seragam_lama", kuning=26),
        "seragam_robek": kain_seragam(folder, "seragam_robek", robek=True),
        "kancing": kancing(folder),
        "lantai_kamar": lantai_kayu_kamar(folder),
        "keramik_cuci": keramik(folder, "keramik_cuci", (214, 226, 230), (160, 176, 182), 5),
        "keramik_tengah": keramik(folder, "keramik_tengah", (236, 226, 208), (190, 176, 156), 4),
        "dinding_kamar": dinding(folder, "dinding_kamar", (178, 210, 226), motif=(160, 194, 214)),
        "dinding_rumah": dinding(folder, "dinding_rumah", (246, 230, 204)),
        "dinding_cuci": dinding(folder, "dinding_cuci", (206, 232, 214)),
        "karpet": karpet(folder),
        "kain_1": kain_jemuran(folder, "kain_jemuran_1", (236, 108, 96), garis=(250, 232, 222)),
        "kain_2": kain_jemuran(folder, "kain_jemuran_2", (106, 170, 214), bunga=(250, 250, 250)),
        "kain_3": kain_jemuran(folder, "kain_jemuran_3", (250, 214, 96), garis=(232, 152, 64)),
        "anyaman": anyaman(folder),
        "taman": taman_pagi(folder),
        "kayu_pagar": kayu_pagar(folder),
        "foto_1": foto_kepang(folder, "foto_kepang_1", (156, 196, 220)),
        "foto_2": foto_kepang(folder, "foto_kepang_2", (220, 180, 150), geser=-14),
        "muka_jam": muka_jam(folder),
        "sampul_buku": sampul_buku(folder),
    }
