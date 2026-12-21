"""Tekstur buatan sendiri (Pillow) untuk "Surat di Saku Seragam" Bagian 2. Semua gambar baru untuk video ini:
taplak kotak-kotak, lantai keramik ruang makan, muka jam dinding, anyaman rotan kap lampu, surat 1998 (tertutup
dan terbuka), kertas coretan, buku tulis bergaris, papan nama kelas, tegel koridor, cat dinding sekolah,
pemandangan di balik jendela nako, langit sore, tanah halaman, kain kantong belanja dan lencana saku seragam.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"

TINTA = (34, 52, 120)
KERTAS = (246, 238, 214)


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), uk)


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


def tulisan_tangan(im, xy, teks, tinggi, warna=TINTA, miring=0.22, seed=0):
    """Huruf tegak Oswald dimiringkan dan digoyang sedikit per huruf supaya terlihat seperti tulisan tangan pena."""
    rnd = random.Random(seed)
    f = _f(int(tinggi), tebal=False)
    x, y = xy
    for ch in teks:
        if ch == " ":
            x += tinggi * 0.32
            continue
        lebar = int(f.getlength(ch)) + 8
        lap = Image.new("L", (lebar + int(tinggi), int(tinggi * 1.6)), 0)
        ImageDraw.Draw(lap).text((int(tinggi * 0.3), int(tinggi * 0.2)), ch, font=f, fill=255)
        lap = lap.transform(lap.size, Image.AFFINE, (1, miring, -miring * tinggi * 0.8, 0, 1, 0), Image.BICUBIC)
        lap = lap.rotate(rnd.uniform(-4, 4), resample=Image.BICUBIC)
        dy = rnd.uniform(-tinggi * 0.04, tinggi * 0.04)
        warna_isi = Image.new("RGBA", lap.size, warna + (255,))
        im.paste(warna_isi, (int(x - tinggi * 0.3), int(y - tinggi * 0.2 + dy)), lap)
        x += lebar * 0.86
    return x


# ---------------------------------------------------------------- ruang makan
def taplak(folder):
    """Taplak kotak-kotak merah bata dan krem (gingham), sedikit pudar."""
    n = 1024
    im = Image.new("RGB", (n, n), (247, 236, 214))
    d = ImageDraw.Draw(im, "RGBA")
    k = 64
    for i in range(0, n, k * 2):
        d.rectangle((i, 0, i + k, n), fill=(196, 64, 52, 120))
        d.rectangle((0, i, n, i + k), fill=(196, 64, 52, 120))
    _bintik(im, 20000, 8, 3)
    return _simpan(im, folder, "taplak", 0.7)


def lantai_keramik(folder):
    """Keramik krem besar 40 cm dengan nat abu muda dan gurat halus."""
    n = 1024
    im = Image.new("RGB", (n, n), (230, 214, 188))
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    k = 256
    for i in range(4):
        for j in range(4):
            g = rnd.randint(-8, 8)
            d.rectangle((i * k, j * k, i * k + k, j * k + k), fill=(230 + g, 214 + g, 188 + g))
            for _ in range(6):
                x0, y0 = i * k + rnd.randint(10, k - 10), j * k + rnd.randint(10, k - 10)
                d.line((x0, y0, x0 + rnd.randint(-60, 60), y0 + rnd.randint(-60, 60)), fill=(218 + g, 200 + g, 172 + g), width=3)
    for i in range(5):
        d.line((i * k, 0, i * k, n), fill=(176, 164, 150), width=6)
        d.line((0, i * k, n, i * k), fill=(176, 164, 150), width=6)
    return _simpan(im, folder, "lantai_keramik", 1.0)


def muka_jam(folder):
    """Muka jam dinding bulat: dasar krem, angka tebal, garis menit, merek kecil buatan sendiri."""
    n = 768
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, n - 4, n - 4), fill=(252, 246, 230, 255))
    c = n / 2
    for m in range(60):
        a = math.radians(m * 6)
        r0 = c - (46 if m % 5 == 0 else 30)
        r1 = c - 18
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)),
               fill=(40, 34, 30, 255), width=9 if m % 5 == 0 else 4)
    f = _f(74)
    for h in range(1, 13):
        a = math.radians(h * 30)
        r = c - 108
        d.text((c + r * math.sin(a), c - r * math.cos(a)), str(h), font=f, fill=(40, 34, 30, 255), anchor="mm")
    d.text((c, c + 120), "KUKUK", font=_f(30, False), fill=(170, 60, 50, 255), anchor="mm")
    return _simpan(im, folder, "muka_jam")


def rotan(folder):
    """Anyaman rotan kap lampu: pita madu menyilang, lubang kecil tembus cahaya (alpha)."""
    n = 512
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 32
    for i in range(0, n, k):
        for j in range(0, n, k):
            atas = ((i + j) // k) % 2 == 0
            warna = (214, 160, 92, 255) if atas else (190, 134, 72, 255)
            if atas:
                d.rounded_rectangle((i + 2, j + 8, i + k - 2, j + k - 8), radius=6, fill=warna)
            else:
                d.rounded_rectangle((i + 8, j + 2, i + k - 8, j + k - 2), radius=6, fill=warna)
    return _simpan(im, folder, "rotan", 0.6)


def kain_kantong(folder):
    """Kain kantong belanja: belacu krem bergaris hijau tua dan oranye."""
    im = Image.new("RGB", (512, 512), (232, 220, 190))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 128):
        d.rectangle((0, y + 20, 512, y + 44), fill=(54, 112, 88))
        d.rectangle((0, y + 52, 512, y + 60), fill=(226, 122, 52))
    for x in range(0, 512, 4):
        d.line((x, 0, x, 512), fill=(222, 210, 180) if x % 8 else (236, 226, 198))
    return _simpan(im, folder, "kain_kantong", 0.6)


# ---------------------------------------------------------------- surat 1998
def surat_terlipat(folder, nama="surat_luar", seed=1):
    """Sisi luar surat terlipat empat: kertas buku bergaris, tulisan di depan."""
    im = Image.new("RGBA", (800, 560), KERTAS + (255,))
    d = ImageDraw.Draw(im)
    for y in range(70, 560, 46):
        d.line((0, y, 800, y), fill=(160, 186, 214, 255), width=3)
    d.line((90, 0, 90, 560), fill=(214, 120, 120, 255), width=3)
    tulisan_tangan(im, (120, 150), "Untuk gadis", 70, seed=seed)
    tulisan_tangan(im, (120, 250), "berkepang dua", 70, seed=seed + 3)
    tulisan_tangan(im, (120, 350), "di kelas sebelah", 70, seed=seed + 7)
    tulisan_tangan(im, (560, 470), "1998", 46, seed=seed + 9)
    _bintik(im, 9000, 10, seed)
    return _simpan(im, folder, nama, 0.5)


def surat_ditulis(folder, nama, seed=4):
    """Kertas surat yang sedang ditulis (kata demi kata). Satu baris judul di atas, sisa kertas bergaris kosong."""
    im = Image.new("RGBA", (1000, 1300), KERTAS + (255,))
    d = ImageDraw.Draw(im)
    for y in range(140, 1300, 70):
        d.line((0, y, 1000, y), fill=(160, 186, 214, 255), width=4)
    d.line((110, 0, 110, 1300), fill=(214, 120, 120, 255), width=4)
    tulisan_tangan(im, (140, 150), "Untuk gadis berkepang dua", 64, seed=seed)
    tulisan_tangan(im, (140, 220), "di kelas sebelah,", 64, seed=seed + 2)
    _bintik(im, 12000, 9, seed)
    return _simpan(im, folder, nama, 0.5)


def kertas_coretan(folder):
    """Kertas Darto: kalimat dicoret-coret, lingkaran kusut, sobek di pinggir."""
    rnd = random.Random(12)
    im = Image.new("RGBA", (1000, 1300), KERTAS + (255,))
    d = ImageDraw.Draw(im)
    for y in range(140, 1300, 70):
        d.line((0, y, 1000, y), fill=(160, 186, 214, 255), width=4)
    baris = ["Untuk Ratih", "Kamu cantik seperti", "Aku suka kamu karena", "Ratih, maukah", "Halo Ratih apa kabar"]
    for i, b in enumerate(baris):
        y = 150 + i * 190
        x1 = tulisan_tangan(im, (140, y), b, 62, seed=20 + i)
        for k in range(3):
            d.line((130, y + 40 + k * 8 + rnd.randint(-6, 6), x1, y + 34 + k * 8 + rnd.randint(-6, 6)), fill=TINTA + (255,), width=7)
    for _ in range(5):
        cx, cy = rnd.randint(200, 800), rnd.randint(300, 1150)
        for r in range(30, 90, 9):
            d.arc((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), rnd.randint(0, 90), rnd.randint(200, 360), fill=TINTA + (255,), width=4)
    for y in range(0, 1300, 40):
        d.polygon(((1000, y), (1000 - rnd.randint(8, 30), y + 20), (1000, y + 40)), fill=(0, 0, 0, 0))
    return _simpan(im, folder, "kertas_coretan", 0.5)


def buku_tulis(folder):
    """Sampul buku tulis biru dengan label putih bertulis nama kelas."""
    im = Image.new("RGB", (600, 800), (64, 104, 170))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 240, 520, 440), radius=20, fill=(246, 242, 232))
    d.text((300, 300), "BUKU TULIS", font=_f(52), fill=(64, 104, 170), anchor="mm")
    d.text((300, 380), "KELAS 3-B", font=_f(44, False), fill=(60, 60, 60), anchor="mm")
    return _simpan(im, folder, "buku_tulis", 0.6)


def lencana_saku(folder):
    """Lencana saku seragam SMA buatan sendiri: perisai cokelat dengan obor kuning."""
    im = Image.new("RGBA", (256, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(((20, 20), (236, 20), (236, 170), (128, 280), (20, 170)), fill=(120, 84, 46, 255), outline=(230, 200, 90, 255))
    d.polygon(((108, 120), (148, 120), (138, 220), (118, 220)), fill=(236, 196, 70, 255))
    d.ellipse((96, 60, 160, 130), fill=(242, 120, 50, 255))
    return _simpan(im, folder, "lencana_saku", 0.4)


# ---------------------------------------------------------------- sekolah 1998
def papan_kelas(folder, teks):
    im = Image.new("RGB", (640, 200), (32, 74, 60))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 630, 190), outline=(236, 230, 210), width=8)
    d.text((320, 100), teks, font=_f(110), fill=(244, 238, 220), anchor="mm")
    return _simpan(im, folder, "papan_" + teks.replace(" ", "_").replace("-", ""), 0.6)


def tegel(folder):
    """Tegel koridor sekolah lama: kotak abu dan krem berselang, retak kecil."""
    n = 1024
    im = Image.new("RGB", (n, n), (200, 196, 184))
    d = ImageDraw.Draw(im)
    k = 128
    rnd = random.Random(5)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                d.rectangle((i * k, j * k, i * k + k, j * k + k), fill=(150, 146, 138))
            g = rnd.randint(-10, 10)
            d.rectangle((i * k + 3, j * k + 3, i * k + k - 3, j * k + k - 3), outline=(120 + g, 116 + g, 110 + g), width=3)
    for _ in range(14):
        x, y = rnd.randrange(n), rnd.randrange(n)
        d.line((x, y, x + rnd.randint(-40, 40), y + rnd.randint(-40, 40)), fill=(110, 106, 100), width=2)
    _bintik(im, 30000, 12, 6)
    return _simpan(im, folder, "tegel", 0.8)


def luar_jendela(folder):
    """Pemandangan terang di balik jendela nako: langit pagi pucat, pohon dan atap sekolah lain samar."""
    w, h = 1600, 700
    im = Image.new("RGB", (w, h), (236, 240, 230))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=(int(214 + 34 * t), int(230 + 14 * t), int(238 - 6 * t)))
    rnd = random.Random(9)
    for _ in range(40):
        x = rnd.randint(-50, w)
        r = rnd.randint(60, 140)
        y = rnd.randint(int(h * 0.45), int(h * 0.8))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(rnd.randint(120, 150), rnd.randint(170, 196), rnd.randint(110, 130)))
    d.polygon(((200, 460), (520, 330), (840, 460)), fill=(198, 110, 80))
    d.rectangle((240, 460, 800, 700), fill=(236, 226, 200))
    d.rectangle((0, 600, w, h), fill=(170, 190, 140))
    return _simpan(im, folder, "luar_jendela", 6)


# ---------------------------------------------------------------- halaman sore 1998
def langit_sore(folder):
    """Langit sore: jingga keemasan di bawah, biru keunguan di atas, awan tipis."""
    w, h = 2048, 1024
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    atas, tengah, bawah = (120, 132, 190), (250, 176, 112), (255, 214, 150)
    for y in range(h):
        t = y / h
        if t < 0.6:
            k = t / 0.6
            c = tuple(int(a + (b - a) * k) for a, b in zip(atas, tengah))
        else:
            k = (t - 0.6) / 0.4
            c = tuple(int(a + (b - a) * k) for a, b in zip(tengah, bawah))
        d.line((0, y, w, y), fill=c)
    rnd = random.Random(14)
    for _ in range(16):
        x, y = rnd.randint(0, w), rnd.randint(120, 600)
        for k in range(6):
            r = rnd.randint(40, 120)
            d.ellipse((x + k * 60 - r, y - r * 0.3, x + k * 60 + r, y + r * 0.3), fill=(255, 200, 160))
    return _simpan(im, folder, "langit_sore", 14)


def tanah(folder):
    """Tanah halaman sekolah: cokelat muda berdebu dengan rumput jarang dan kerikil."""
    n = 1024
    im = Image.new("RGB", (n, n), (186, 152, 108))
    d = ImageDraw.Draw(im)
    rnd = random.Random(21)
    for _ in range(900):
        x, y = rnd.randrange(n), rnd.randrange(n)
        r = rnd.randint(6, 22)
        g = rnd.randint(-18, 12)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(186 + g, 152 + g, 108 + g))
    for _ in range(1600):
        x, y = rnd.randrange(n), rnd.randrange(n)
        d.line((x, y, x + rnd.randint(-5, 5), y - rnd.randint(8, 18)), fill=(110, 140, 70), width=2)
    for _ in range(500):
        x, y = rnd.randrange(n), rnd.randrange(n)
        d.ellipse((x - 3, y - 2, x + 3, y + 2), fill=(150, 140, 128))
    return _simpan(im, folder, "tanah", 1.0)


def semua(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    return {
        "taplak": taplak(folder), "lantai": lantai_keramik(folder), "jam": muka_jam(folder), "rotan": rotan(folder),
        "kantong": kain_kantong(folder), "surat_luar": surat_terlipat(folder), "surat_darto": surat_ditulis(folder, "surat_darto", 4),
        "surat_abah": surat_ditulis(folder, "surat_abah", 9), "coretan": kertas_coretan(folder), "buku": buku_tulis(folder),
        "lencana": lencana_saku(folder), "papan_3b": papan_kelas(folder, "KELAS 3-B"), "papan_3c": papan_kelas(folder, "KELAS 3-C"),
        "tegel": tegel(folder), "luar_jendela": luar_jendela(folder), "langit": langit_sore(folder), "tanah": tanah(folder),
    }


if __name__ == "__main__":
    import sys
    print(semua(sys.argv[1] if len(sys.argv) > 1 else "build/surat_seragam_2/tekstur"))
