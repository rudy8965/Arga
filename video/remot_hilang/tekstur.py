"""Tekstur buatan sendiri (Pillow) untuk video 'Remot yang Hilang'.

Semua gambar baru untuk video ini: lantai kayu, dinding, karpet, kain sofa, layar TV saluran drama,
teks berjalan jadwal bola, muka jam, rumah tetangga, embun beku, tombol remot, kotak remot, tas sekolah,
baju cucian, kerupuk tua, foto keluarga dan kalender.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), uk)


def _simpan(im, folder, nama, blur=0.0):
    p = Path(folder) / f"{nama}.png"
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(p)
    return p


def lantai_kayu(folder):
    """Papan kayu cokelat madu memanjang, tiap papan beda sedikit warnanya."""
    rnd = random.Random(31)
    im = Image.new("RGB", (1024, 1024), (170, 112, 66))
    d = ImageDraw.Draw(im)
    lebar = 128
    for i in range(8):
        y0 = 0
        while y0 < 1024:
            pj = rnd.randint(300, 600)
            g = rnd.randint(-16, 16)
            warna = (176 + g, 116 + g, 68 + g // 2)
            d.rectangle((i * lebar, y0, i * lebar + lebar, y0 + pj), fill=warna)
            for k in range(7):
                x = i * lebar + rnd.randint(8, lebar - 8)
                d.line((x, y0 + 4, x + rnd.randint(-6, 6), y0 + pj - 4), fill=(warna[0] - 18, warna[1] - 14, warna[2] - 8), width=2)
            d.line((i * lebar, y0, i * lebar + lebar, y0), fill=(110, 66, 36), width=5)
            y0 += pj
        d.line((i * lebar, 0, i * lebar, 1024), fill=(110, 66, 36), width=5)
    return _simpan(im, folder, "lantai_kayu", 0.8)


def dinding(folder):
    """Cat dinding hijau mint lembut dengan garis vertikal tipis."""
    im = Image.new("RGB", (512, 512), (196, 216, 186))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 64):
        d.rectangle((x, 0, x + 30, 512), fill=(188, 209, 178))
    for x in range(0, 512, 64):
        d.line((x + 46, 0, x + 46, 512), fill=(176, 198, 168), width=3)
    return _simpan(im, folder, "dinding", 1.0)


def karpet(folder):
    """Karpet merah bata dengan bingkai biru tua dan motif belah ketupat krem."""
    im = Image.new("RGB", (1024, 640), (168, 58, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1024, 640), outline=(36, 52, 96), width=60)
    d.rectangle((70, 70, 954, 570), outline=(236, 210, 160), width=14)
    for i in range(6):
        cx = 160 + i * 140
        for cy in (220, 420):
            d.polygon(((cx, cy - 70), (cx + 55, cy), (cx, cy + 70), (cx - 55, cy)), outline=(236, 210, 160), width=10)
            d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(36, 52, 96))
    rnd = random.Random(2)
    px = im.load()
    for _ in range(9000):
        x, y = rnd.randint(0, 1023), rnd.randint(0, 639)
        r, g, b = px[x, y]
        k = rnd.randint(-14, 14)
        px[x, y] = (max(0, r + k), max(0, g + k), max(0, b + k))
    return _simpan(im, folder, "karpet", 1.2)


def kain_sofa(folder):
    """Kain sofa biru petrol bertekstur anyaman halus."""
    im = Image.new("RGB", (256, 256), (46, 104, 120))
    d = ImageDraw.Draw(im)
    for k in range(0, 256, 4):
        d.line((k, 0, k, 256), fill=(42, 96, 112), width=1)
        d.line((0, k, 256, k), fill=(52, 112, 128), width=1)
    return _simpan(im, folder, "kain_sofa", 0.6)


def kain_bantal(folder):
    """Sarung bantal kuning mustard bermotif bunga putih."""
    rnd = random.Random(5)
    im = Image.new("RGB", (256, 256), (226, 170, 58))
    d = ImageDraw.Draw(im)
    for _ in range(14):
        x, y = rnd.randint(10, 246), rnd.randint(10, 246)
        for a in range(5):
            ang = a * 72
            d.ellipse((x + 12 * math.cos(math.radians(ang)) - 8, y + 12 * math.sin(math.radians(ang)) - 8,
                       x + 12 * math.cos(math.radians(ang)) + 8, y + 12 * math.sin(math.radians(ang)) + 8), fill=(250, 240, 220))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(200, 90, 50))
    return _simpan(im, folder, "kain_bantal", 0.8)


def layar_drama(folder):
    """Layar TV: saluran drama (dua tokoh di bawah payung saat hujan) dengan logo saluran karangan sendiri."""
    W, H = 1280, 720
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(int(120 + 60 * t), int(70 + 30 * t), int(150 - 30 * t)))
    # lampu kota buram
    rnd = random.Random(8)
    for _ in range(40):
        x, y, r = rnd.randint(0, W), rnd.randint(60, 380), rnd.randint(14, 40)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200 + rnd.randint(0, 40), 140))
    im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 520, W, H), fill=(70, 50, 90))
    # dua tokoh (siluet sederhana) di bawah payung merah
    for cx, warna in ((540, (60, 40, 60)), (740, (50, 36, 56))):
        d.rounded_rectangle((cx - 70, 330, cx + 70, 600), 40, fill=warna)
        d.ellipse((cx - 62, 220, cx + 62, 344), fill=(230, 170, 130))
        d.rectangle((cx - 66, 210, cx + 66, 262), fill=(40, 26, 22))
        d.ellipse((cx - 30, 270, cx - 14, 290), fill=(30, 20, 20))
        d.ellipse((cx + 14, 270, cx + 30, 290), fill=(30, 20, 20))
    d.line((640, 160, 640, 470), fill=(40, 30, 30), width=8)
    d.pieslice((440, 90, 840, 330), 180, 360, fill=(210, 40, 60))
    # air mata
    for cx in (522, 558, 758):
        d.ellipse((cx - 6, 298, cx + 6, 322), fill=(150, 210, 255))
    for _ in range(260):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        d.line((x, y, x - 10, y + 34), fill=(210, 220, 255), width=2)
    # logo saluran
    d.rounded_rectangle((40, 34, 250, 104), 14, fill=(250, 250, 250))
    d.text((60, 36), "TVKU", font=_f(54), fill=(200, 30, 60))
    d.text((176, 46), "HD", font=_f(36), fill=(40, 40, 40))
    d.text((W - 300, 40), "DRAMA CINTA", font=_f(44), fill=(255, 255, 255), stroke_width=3, stroke_fill=(80, 20, 60))
    return _simpan(im, folder, "layar_drama")


def teks_berjalan(folder):
    """Pita teks berjalan di bawah layar TV, diulang dua kali supaya bisa digeser terus."""
    W, H = 2048, 96
    im = Image.new("RGB", (W, H), (210, 24, 40))
    d = ImageDraw.Draw(im)
    teks = "SEBENTAR LAGI  \u2022  SEPAK BOLA: GARUDA FC vs RAJAWALI UTD  \u2022  PUKUL 20.00  \u2022  "
    f = _f(58)
    x = 20
    while x < W:
        d.text((x, 10), teks, font=f, fill=(255, 255, 255))
        x += d.textlength(teks, font=f)
    return _simpan(im, folder, "teks_berjalan")


def muka_jam(folder):
    """Muka jam dinding krem dengan angka; jarum dibuat benda 3D."""
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    d.ellipse((4, 4, S - 4, S - 4), fill=(248, 242, 226, 255))
    d.ellipse((60, 60, S - 60, S - 60), outline=(220, 200, 170, 255), width=6)
    for i in range(60):
        a = math.radians(i * 6)
        r0 = 420 if i % 5 == 0 else 450
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + 478 * math.sin(a), c - 478 * math.cos(a)),
               fill=(50, 40, 36, 255), width=14 if i % 5 == 0 else 5)
    f = _f(100)
    for jam in range(1, 13):
        a = math.radians(jam * 30)
        x, y = c + 340 * math.sin(a), c - 340 * math.cos(a)
        t = str(jam)
        w = d.textlength(t, font=f)
        d.text((x - w / 2, y - 70), t, font=f, fill=(50, 40, 36, 255))
    return _simpan(im, folder, "muka_jam")


def rumah_tetangga(folder):
    """Muka rumah tetangga malam hari: dinding krem, jendela menyala, genteng."""
    W, H = 1024, 768
    im = Image.new("RGB", (W, H), (150, 136, 118))
    d = ImageDraw.Draw(im)
    d.polygon(((0, 200), (W // 2, 0), (W, 200)), fill=(120, 54, 40))
    for y in range(20, 200, 22):
        d.line((0, y + 180 - y * 0.0, W, y + 180), fill=(100, 44, 32), width=2)
    d.rectangle((0, 200, W, H), fill=(168, 152, 128))
    d.rectangle((0, 690, W, H), fill=(110, 100, 90))
    # pintu
    d.rectangle((760, 420, 900, 690), fill=(90, 56, 36))
    d.ellipse((870, 550, 886, 566), fill=(220, 190, 90))
    return _simpan(im, folder, "rumah_tetangga", 0.8)


def jendela_tetangga(folder):
    """Kaca jendela tetangga yang menyala hangat dengan cahaya TV kebiruan."""
    W, H = 512, 384
    im = Image.new("RGB", (W, H), (255, 214, 150))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(255, int(214 - 40 * t), int(150 - 30 * t)))
    d.ellipse((280, 120, 480, 320), fill=(170, 200, 255))
    im = im.filter(ImageFilter.GaussianBlur(40))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 24), fill=(220, 120, 60))
    return _simpan(im, folder, "jendela_tetangga")


def langit(folder):
    im = Image.new("RGB", (512, 512))
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 512
        d.line((0, y, 512, y), fill=(int(16 + 36 * t), int(24 + 46 * t), int(58 + 60 * t)))
    rnd = random.Random(12)
    for _ in range(60):
        x, y = rnd.randint(0, 511), rnd.randint(0, 330)
        r = rnd.choice((1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 240, 210))
    return _simpan(im, folder, "langit")


def bunga_es(folder):
    """Embun beku putih kebiruan (alpha) untuk ditempel di remot dan dinding freezer."""
    rnd = random.Random(17)
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y = rnd.randint(0, S - 1), rnd.randint(0, S - 1)
        r = rnd.choice((1, 2, 2, 3, 4))
        a = rnd.randint(120, 240)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(236, 246, 255, a))
    for _ in range(70):
        x, y = rnd.randint(0, S), rnd.randint(0, S)
        for k in range(6):
            a = math.radians(k * 60 + rnd.randint(-8, 8))
            L = rnd.randint(10, 26)
            d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=(250, 254, 255, 220), width=2)
    return _simpan(im, folder, "bunga_es", 0.7)


def tombol_remot(folder):
    """Muka remot TV hitam: tombol merah power, panah, angka (karangan sendiri, tanpa merek)."""
    W, H = 256, 768
    im = Image.new("RGB", (W, H), (34, 34, 40))
    d = ImageDraw.Draw(im)
    d.ellipse((90, 40, 166, 116), fill=(214, 40, 40))
    d.ellipse((112, 62, 144, 94), outline=(255, 230, 230), width=5)
    d.ellipse((60, 160, 196, 296), fill=(70, 70, 80))
    d.ellipse((104, 204, 152, 252), fill=(110, 110, 120))
    for i in range(4):
        for j in range(3):
            d.rounded_rectangle((44 + j * 60, 340 + i * 72, 92 + j * 60, 390 + i * 72), 10, fill=(80, 80, 92))
    for j, w in enumerate(((60, 200, 110), (240, 210, 60), (60, 130, 230), (230, 90, 60))):
        d.rounded_rectangle((34 + j * 50, 650, 72 + j * 50, 690), 8, fill=w)
    return _simpan(im, folder, "tombol_remot", 0.6)


def kotak_remot(folder):
    """Tempat remot kayu dengan tulisan REMOT."""
    im = Image.new("RGB", (512, 256), (140, 92, 52))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 9):
        d.line((0, y, 512, y + 6), fill=(128, 82, 46), width=2)
    f = _f(120)
    w = d.textlength("REMOT", font=f)
    d.text(((512 - w) / 2, 40), "REMOT", font=f, fill=(250, 236, 200))
    return _simpan(im, folder, "kotak_remot", 0.5)


def tas_sekolah(folder):
    """Tas sekolah biru langit dengan saku depan dan gambar roket kecil."""
    im = Image.new("RGB", (512, 512), (64, 140, 210))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 250, 422, 470), 40, fill=(250, 200, 50))
    d.line((90, 300, 422, 300), fill=(200, 150, 30), width=8)
    d.polygon(((256, 330), (286, 390), (286, 440), (226, 440), (226, 390)), fill=(240, 240, 240))
    d.polygon(((226, 420), (204, 456), (226, 446)), fill=(220, 60, 50))
    d.polygon(((286, 420), (308, 456), (286, 446)), fill=(220, 60, 50))
    return _simpan(im, folder, "tas_sekolah", 0.6)


def kaos_cucian(folder, nama="kaos_cucian", dasar=(230, 90, 80), garis=(250, 240, 230)):
    im = Image.new("RGB", (256, 256), dasar)
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 40):
        d.rectangle((0, y, 256, y + 14), fill=garis)
    return _simpan(im, folder, nama, 0.8)


def kerupuk_tua(folder):
    """Kerupuk lama yang sudah kusam dan berbintik."""
    rnd = random.Random(44)
    im = Image.new("RGB", (512, 512), (214, 186, 120))
    d = ImageDraw.Draw(im)
    for _ in range(500):
        x, y, r = rnd.randint(0, 512), rnd.randint(0, 512), rnd.randint(2, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(186, 150, 90))
    for _ in range(80):
        x, y, r = rnd.randint(0, 512), rnd.randint(0, 512), rnd.randint(2, 5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 96, 60))
    return _simpan(im, folder, "kerupuk_tua", 1.2)


def foto_keluarga(folder):
    """Foto keluarga di pigura: empat kepala kotak sederhana tersenyum (gambar baru)."""
    W, H = 640, 480
    im = Image.new("RGB", (W, H), (180, 214, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 330, W, H), fill=(130, 190, 110))
    for i, (x, kulit, atas, h) in enumerate(((120, (214, 132, 63), (43, 36, 32), 200), (250, (220, 146, 85), (180, 83, 47), 190),
                                              (390, (217, 138, 76), (28, 22, 20), 180), (520, (214, 132, 63), (46, 31, 24), 160))):
        top = 330 - h
        d.rounded_rectangle((x - 50, top + 90, x + 50, 400), 16, fill=((70, 90, 150), (238, 222, 196), (120, 30, 40), (232, 178, 52))[i])
        d.rounded_rectangle((x - 52, top, x + 52, top + 96), 20, fill=kulit)
        d.rectangle((x - 54, top - 10, x + 54, top + 18), fill=atas)
        d.ellipse((x - 26, top + 40, x - 14, top + 54), fill=(30, 20, 20))
        d.ellipse((x + 14, top + 40, x + 26, top + 54), fill=(30, 20, 20))
        d.arc((x - 18, top + 56, x + 18, top + 80), 20, 160, fill=(80, 30, 20), width=5)
    return _simpan(im, folder, "foto_keluarga", 0.8)


def kalender(folder):
    im = Image.new("RGB", (400, 560), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 400, 150), fill=(60, 120, 170))
    f = _f(70)
    w = d.textlength("DESEMBER", font=f)
    d.text(((400 - w) / 2, 30), "DESEMBER", font=f, fill=(255, 255, 255))
    for i in range(5):
        for j in range(7):
            x, y = 22 + j * 52, 180 + i * 72
            d.rectangle((x, y, x + 40, y + 52), fill=(214, 70, 60) if j == 0 else (220, 220, 214))
    return _simpan(im, folder, "kalender")


def gambar_dinding(folder):
    """Lukisan pemandangan sawah dan gunung (buatan sendiri)."""
    W, H = 640, 400
    im = Image.new("RGB", (W, H), (250, 200, 140))
    d = ImageDraw.Draw(im)
    d.polygon(((0, 260), (200, 90), (360, 260)), fill=(90, 120, 150))
    d.polygon(((240, 260), (450, 60), (640, 260)), fill=(70, 100, 140))
    d.ellipse((470, 40, 560, 130), fill=(255, 236, 150))
    d.rectangle((0, 250, W, H), fill=(110, 170, 80))
    for y in range(270, 400, 26):
        d.line((0, y, W, y + 20), fill=(90, 150, 60), width=6)
    return _simpan(im, folder, "gambar_dinding", 1.5)


def semua(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    hasil = {}
    for f in (lantai_kayu, dinding, karpet, kain_sofa, kain_bantal, layar_drama, teks_berjalan, muka_jam, rumah_tetangga,
              jendela_tetangga, langit, bunga_es, tombol_remot, kotak_remot, tas_sekolah, kerupuk_tua, foto_keluarga,
              kalender, gambar_dinding):
        hasil[f.__name__] = f(folder)
    hasil["kaos_cucian"] = kaos_cucian(folder)
    hasil["kaos_cucian_2"] = kaos_cucian(folder, "kaos_cucian_2", (90, 150, 200), (240, 240, 250))
    hasil["handuk"] = kaos_cucian(folder, "handuk", (250, 210, 80), (240, 160, 60))
    return hasil
