"""Isi layar HP di "Mukaku Jadi Stiker WA" Bagian 3, digambar sendiri dengan Pillow per frame.

Aplikasi chat, papan peringkat lomba, panggilan dan kamera adalah buatan sendiri (gelembung hijau-putih umum, tanpa
logo aplikasi asli). Gambar stiker diambil dari aset/ (hasil stiker.py bagian 3). Angka dan tulisan sesuai narasi:
skor sama 3.500, lomba ditutup pukul 21.00, kedua paket naik seribu kali dalam satu menit, nomor tak dikenal berfoto
ayam jago, grup "Keluarga Besar Mbah Uti", stiker Abah joget, Bunda ketiduran memegang centong, Arga mangap
"Otw, Bos.", panggilan "Halo, ini Nenek.", info paket pemakai terbanyak, pengumuman dua juara, stiker berlima
"Pulang, Bos.".

Layar per HP:
  abah   papan peringkat dan skor 3.500 (2a-2b), penghitung naik (4a), lomba ditutup (21a), pengumuman juara (21b),
         foto berlima jadi stiker di paket baru (26b)
  nayla  aktivitas stiker beruntun (5), daftar anggota grup RT dicoret (7a), profil nomor tak dikenal (7b), grup keluarga
         besar (8-11b), panggilan tersambung (13a)
  arga   info paket: pemakai terbanyak (20a)
  nenek  obrolan grup berhuruf kecil (15a), papan ketik dan jari gemetar (15b), memakai stiker baru (27), stiker
         "Pulang, Bos." terkirim dan dibalas hati (28)
  bunda  galeri foto Nenek tersenyum memegang HP (layar diam, 19)
"""
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import waktu as W

AKAR = Path(__file__).resolve().parents[2]
ASET = Path(__file__).resolve().parent / "aset"
F_TEBAL = AKAR / "font" / "Oswald-Bold.woff"
F_SEDANG = AKAR / "font" / "Oswald-SemiBold.woff"
UK = (720, 1520)
HIJAU = (18, 98, 84)
KREM = (236, 229, 216)
MASUK = (255, 255, 255)
KELUAR = (212, 244, 194)
EMAS = (250, 196, 30)
MERAH = (200, 42, 50)
WARNA_NAMA = [(200, 70, 60), (40, 110, 190), (150, 80, 170), (30, 140, 90), (210, 120, 20), (90, 90, 90)]
GRUP = "Keluarga Besar Mbah Uti"
NOMOR = "+62 8xx-xxxx-xx75"

SHOT_HP = {
    "abah": ["2a", "2b", "4a", "21a", "21b", "26b"],
    "nayla": ["5", "7a", "7b", "8", "9a", "9b", "10", "11a", "11b", "13a"],
    "arga": ["20a"],
    "nenek": ["15a", "15b", "27", "28"],
}


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), int(uk))


def _mulus(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _pop(t, mulai, durasi=0.25):
    x = (t - mulai) / durasi
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1.15 * math.sin(x * math.pi * 0.62) / math.sin(math.pi * 0.62) if x < 0.7 else 1.15 - 0.15 * (x - 0.7) / 0.3


def _tempel(im, lap, x, y, s=1.0):
    if s <= 0:
        return
    if abs(s - 1) > 0.01:
        lw, lh = lap.size
        lap = lap.resize((max(1, int(lw * s)), max(1, int(lh * s))), Image.LANCZOS)
        x += (lw - lap.size[0]) / 2
        y += (lh - lap.size[1]) / 2
    if lap.mode != "RGBA":
        lap = lap.convert("RGBA")
    im.paste(lap, (int(x), int(y)), lap)


def _dur(kode):
    f0, f1 = W.S[kode]
    return (f1 - f0 + 1) / W.FPS


def _angka(n):
    return f"{int(n):,}".replace(",", ".")


# ------------------------------------------------------------------ aset
@lru_cache(maxsize=None)
def _aset(nama):
    p = ASET / f"{nama}.png"
    if p.exists():
        return Image.open(p).convert("RGBA")
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((40, 40, 560, 560), 50, fill=(240, 200, 150, 255), outline=(255, 255, 255, 255), width=24)
    return im


GIF = {"abah_joget": 6, "bunda_tidur": 3}


@lru_cache(maxsize=None)
def stiker(nama, ukuran=300, frame=0):
    if nama in GIF:
        im = _aset(f"{nama}_{frame % GIF[nama]}")
    else:
        im = _aset(nama)
    return im.resize((ukuran, ukuran), Image.LANCZOS)


@lru_cache(maxsize=None)
def foto_bulat(nama, d):
    p = ASET / f"{nama}_foto.png"
    im = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (600, 600), (140, 190, 110))
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    im.putalpha(m)
    return im


def tulis_caption(im, teks, bagian=1.0, tinggi=0.15):
    im = im.copy()
    d = ImageDraw.Draw(im)
    w, h = im.size
    n = int(round(len(teks) * max(0.0, min(1.0, bagian))))
    if n <= 0:
        return im
    f = _f(h * tinggi)
    lebar = d.textlength(teks, font=f)
    d.text((w / 2 - lebar / 2, h * 0.88), teks[:n], font=f, fill=(255, 255, 255), anchor="lm", stroke_width=max(2, int(h * 0.016)),
           stroke_fill=(20, 20, 20))
    return im


# ------------------------------------------------------------------ kerangka aplikasi
def _status(d, jam="20.57", gelap=False):
    w = UK[0]
    c = (255, 255, 255) if not gelap else (230, 230, 230)
    d.text((28, 26), jam, font=_f(30, False), fill=c, anchor="lm")
    for i in range(4):
        d.rectangle((w - 150 + i * 14, 34 - i * 5, w - 142 + i * 14, 40), fill=c)
    d.rounded_rectangle((w - 84, 16, w - 34, 38), 5, outline=c, width=3)
    d.rectangle((w - 80, 20, w - 62, 34), fill=c)


def _bilah(im, judul, sub=None, warna=HIJAU, jam="20.57", foto=None, besar=1.0):
    d = ImageDraw.Draw(im)
    w = UK[0]
    d.rectangle((0, 0, w, int(170 * besar)), fill=warna)
    _status(d, jam)
    yb = int(110 * besar)
    d.line((30, yb, 50, yb - 18, 50, yb + 18, 30, yb), fill=(255, 255, 255), width=5)
    x = 80
    if foto is not None:
        im.paste(foto, (72, yb - foto.size[1] // 2), foto)
        x = 84 + foto.size[0]
    if sub:
        d.text((x, yb - 18), judul, font=_f(38 * besar), fill=(255, 255, 255), anchor="lm")
        d.text((x, yb + 24), sub, font=_f(25 * besar, False), fill=(214, 236, 228), anchor="lm")
    else:
        d.text((x, yb), judul, font=_f(40 * besar), fill=(255, 255, 255), anchor="lm")


def _latar_chat(seed=12):
    im = Image.new("RGB", UK, KREM)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    w, h = UK
    for _ in range(220):
        x, y = rnd.randrange(w), rnd.randrange(170, h)
        r = rnd.choice((3, 5))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(222, 212, 196), width=2)
    return im


def _kolom_ketik(im, teks="Ketik pesan"):
    d = ImageDraw.Draw(im)
    w, h = UK
    d.rounded_rectangle((20, h - 110, w - 120, h - 30), 40, fill=(255, 255, 255))
    d.text((60, h - 70), teks, font=_f(30, False), fill=(160, 160, 160), anchor="lm")
    d.ellipse((w - 100, h - 110, w - 20, h - 30), fill=HIJAU)


def _mahkota(d, cx, cy, r, warna=EMAS):
    d.polygon([(cx - r, cy + r * 0.6), (cx - r, cy - r * 0.4), (cx - r * 0.5, cy + r * 0.05), (cx, cy - r * 0.7),
               (cx + r * 0.5, cy + r * 0.05), (cx + r, cy - r * 0.4), (cx + r, cy + r * 0.6)], fill=warna, outline=(170, 120, 10))
    for dx in (-r, 0, r):
        yy = cy - r * (0.4 if dx else 0.7)
        d.ellipse((cx + dx - r * 0.14, yy - r * 0.14, cx + dx + r * 0.14, yy + r * 0.14), fill=(220, 50, 50))


def _celemek(d, cx, cy, r, warna=(230, 90, 110)):
    d.arc((cx - r * 0.4, cy - r * 1.25, cx + r * 0.4, cy - r * 0.45), 180, 360, fill=warna, width=max(2, int(r * 0.1)))
    d.polygon([(cx - r * 0.45, cy - r * 0.85), (cx + r * 0.45, cy - r * 0.85), (cx + r * 0.75, cy + r), (cx - r * 0.75, cy + r)], fill=warna)
    d.line((cx - r * 0.9, cy - r * 0.15, cx + r * 0.9, cy - r * 0.15), fill=warna, width=max(2, int(r * 0.12)))
    d.rounded_rectangle((cx - r * 0.3, cy + r * 0.15, cx + r * 0.3, cy + r * 0.6), int(r * 0.08), fill=(255, 240, 240))


def _hati(d, cx, cy, r, warna=(230, 50, 70)):
    d.ellipse((cx - r, cy - r * 0.7, cx, cy + r * 0.3), fill=warna)
    d.ellipse((cx, cy - r * 0.7, cx + r, cy + r * 0.3), fill=warna)
    d.polygon([(cx - r * 0.95, cy - r * 0.05), (cx + r * 0.95, cy - r * 0.05), (cx, cy + r * 1.05)], fill=warna)


def _muka_pak_rt(d, cx, cy, r):
    """Foto kecil Pak RT: muka bulat sawo, peci hitam, kumis tebal, baju koko putih."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(170, 210, 236))
    d.rounded_rectangle((cx - r * 0.55, cy - r * 0.42, cx + r * 0.55, cy + r * 0.62), int(r * 0.25), fill=(196, 128, 78))
    d.rounded_rectangle((cx - r * 0.52, cy - r * 0.74, cx + r * 0.52, cy - r * 0.36), int(r * 0.08), fill=(22, 20, 18))
    d.ellipse((cx - r * 0.3, cy - r * 0.08, cx - r * 0.12, cy + r * 0.08), fill=(30, 30, 30))
    d.ellipse((cx + r * 0.12, cy - r * 0.08, cx + r * 0.3, cy + r * 0.08), fill=(30, 30, 30))
    d.rounded_rectangle((cx - r * 0.28, cy + r * 0.2, cx + r * 0.28, cy + r * 0.32), 4, fill=(40, 34, 30))
    d.rectangle((cx - r * 0.72, cy + r * 0.62, cx + r * 0.72, cy + r), fill=(244, 240, 230))


def _karung(d, cx, cy, s):
    d.polygon([(cx - s * 0.6, cy - s * 0.6), (cx + s * 0.6, cy - s * 0.6), (cx + s * 0.72, cy + s * 0.8), (cx - s * 0.72, cy + s * 0.8)],
              fill=(244, 238, 222), outline=(190, 180, 160))
    d.rounded_rectangle((cx - s * 0.44, cy - s * 0.15, cx + s * 0.44, cy + s * 0.35), int(s * 0.06), fill=(46, 120, 70))
    d.text((cx, cy - s * 0.02), "BERAS", font=_f(s * 0.2), fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + s * 0.2), "25 KG", font=_f(s * 0.15), fill=(255, 230, 120), anchor="mm")
    d.rectangle((cx - s * 0.5, cy - s * 0.72, cx + s * 0.5, cy - s * 0.6), fill=(214, 40, 40))


# ------------------------------------------------------------------ papan peringkat (Abah)
def peringkat(t, skor=(3500, 3500), urut=None, kedip=0.0, sisa="03:00"):
    """Papan peringkat: dua paket teratas besar sejajar. urut: 0 = Raja di atas, 1 = Ratu di atas (berganti di 2a)."""
    w, h = UK
    im = Image.new("RGB", UK, (250, 248, 242))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 210, w - 40, 330), 26, fill=(255, 236, 200))
    d.text((w / 2, 245), "LOMBA DITUTUP PUKUL 21.00", font=_f(32), fill=MERAH, anchor="mm")
    d.text((w / 2, 295), f"Sisa waktu {sisa}", font=_f(40), fill=(40, 40, 40), anchor="mm")
    baris = [("Raja Stiker 1975", skor[0], "mahkota"), ("Ratu Dapur 1978", skor[1], "celemek")]
    posisi = [380, 600]
    if urut is not None:
        a = urut % 2
        x = urut - math.floor(urut)
        y0 = posisi[0] + (posisi[1] - posisi[0]) * (_mulus(x) if a == 0 else 1 - _mulus(x))
        y1 = posisi[1] - (posisi[1] - posisi[0]) * (_mulus(x) if a == 0 else 1 - _mulus(x))
        posisi = [y0, y1]
    for i, ((nama, n, ikon), y) in enumerate(zip(baris, posisi)):
        d.rounded_rectangle((40, y, w - 40, y + 190), 28, fill=(255, 255, 255), outline=(230, 220, 200), width=3)
        cx = 140
        d.ellipse((cx - 62, y + 33, cx + 62, y + 157), fill=(255, 236, 180) if ikon == "mahkota" else (255, 226, 230))
        if ikon == "mahkota":
            _mahkota(d, cx, y + 98, 40)
        else:
            _celemek(d, cx, y + 96, 38)
        d.text((230, y + 62), nama, font=_f(42), fill=(30, 30, 30), anchor="lm")
        nyala = kedip > 0 and int(kedip * 6) % 2 == 0
        d.text((230, y + 132), _angka(n), font=_f(64), fill=MERAH if nyala else (60, 60, 60), anchor="lm")
        d.text((w - 70, y + 132), "kali", font=_f(30, False), fill=(130, 130, 130), anchor="rm")
    if abs(skor[0] - skor[1]) < 1 and urut is None:
        d.rounded_rectangle((w / 2 - 110, 830, w / 2 + 110, 890), 30, fill=MERAH)
        d.text((w / 2, 860), "SERI!", font=_f(36), fill=(255, 255, 255), anchor="mm")
    for i, (nama, n) in enumerate((("Kucing Bu Siti", 1310), ("Gaya Pak RT", 902), ("Mas Joko Ngegas", 455))):
        y = 930 + i * 140
        d.rounded_rectangle((40, y, w - 40, y + 120), 22, fill=(255, 255, 255))
        d.text((90, y + 60), str(i + 3), font=_f(48), fill=(150, 150, 150), anchor="mm")
        d.text((150, y + 40), nama, font=_f(34), fill=(70, 70, 70), anchor="lm")
        d.text((150, y + 85), f"{_angka(n)} kali", font=_f(28, False), fill=(130, 130, 130), anchor="lm")
    d.rectangle((0, 0, w, 170), fill=MERAH)
    _status(d)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.text((80, 110), "Peringkat Lomba", font=_f(40), fill=(255, 255, 255), anchor="lm")
    return im


def penghitung(t, mulai=3500, sampai=4500, lama=1.8):
    """Dua angka penghitung berdampingan yang naik bersamaan dengan cepat."""
    w, h = UK
    im = Image.new("RGB", UK, (24, 26, 32))
    d = ImageDraw.Draw(im)
    _status(d, gelap=True)
    d.text((w / 2, 150), "Pemakaian per menit", font=_f(40), fill=(255, 255, 255), anchor="mm")
    x = min(1.0, t / lama)
    n = mulai + (sampai - mulai) * (x ** 1.2)
    for i, (nama, ikon) in enumerate((("Raja Stiker 1975", "mahkota"), ("Ratu Dapur 1978", "celemek"))):
        cx = w / 4 + i * w / 2
        d.rounded_rectangle((cx - 165, 300, cx + 165, 1150), 36, fill=(40, 44, 54))
        if ikon == "mahkota":
            _mahkota(d, cx, 420, 60)
        else:
            _celemek(d, cx, 420, 58)
        d.text((cx, 560), nama.split(" ")[0] + " " + nama.split(" ")[1], font=_f(34), fill=(220, 220, 220), anchor="mm")
        d.text((cx, 605), nama.split(" ")[2], font=_f(30, False), fill=(170, 170, 170), anchor="mm")
        # angka berputar: digit terakhir bergulir
        v = int(n) + (i * 3 if x < 1 else 0)
        d.text((cx, 780), _angka(v), font=_f(96), fill=EMAS, anchor="mm")
        for k in range(6):
            yy = 960 - k * 40 * x - (t * 300 % 40)
            d.polygon([(cx - 20, yy), (cx + 20, yy), (cx, yy - 26)], fill=(90, 200, 120))
        d.text((cx, 1080), "+1.000 / menit", font=_f(30), fill=(120, 220, 140), anchor="mm")
    return im


def lomba_ditutup(t):
    w, h = UK
    im = Image.new("RGB", UK, (250, 248, 242))
    d = ImageDraw.Draw(im)
    s = _pop(t, 0.1, 0.3)
    lap = Image.new("RGBA", (w - 80, 420), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lap)
    ld.rounded_rectangle((0, 0, w - 81, 419), 40, fill=MERAH)
    ld.text(((w - 80) / 2, 130), "LOMBA", font=_f(110), fill=(255, 255, 255), anchor="mm")
    ld.text(((w - 80) / 2, 270), "DITUTUP", font=_f(110), fill=(255, 230, 120), anchor="mm")
    ld.text(((w - 80) / 2, 375), "21.00", font=_f(50), fill=(255, 255, 255), anchor="mm")
    _tempel(im, lap, 40, 450, s)
    d.rectangle((0, 0, w, 170), fill=MERAH)
    _status(d, jam="21.00")
    d.text((80, 110), "Peringkat Lomba", font=_f(40), fill=(255, 255, 255), anchor="lm")
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    return im


def poster_juara(t):
    """Poster pengumuman di grup RT: dua mahkota, dua nama juara, foto kecil Pak RT, hadiah beras, konfeti."""
    w, h = UK
    im = _latar_chat(31)
    lebar = 600
    ph = 900
    ps = Image.new("RGB", (lebar, ph), (255, 224, 126))
    pd = ImageDraw.Draw(ps)
    for k in range(16):
        a = k * math.pi / 8 + t * 0.2
        pd.polygon([(lebar / 2, ph * 0.5), (lebar / 2 + math.cos(a) * lebar, ph * 0.5 + math.sin(a) * lebar),
                    (lebar / 2 + math.cos(a + 0.18) * lebar, ph * 0.5 + math.sin(a + 0.18) * lebar)], fill=(255, 210, 96))
    pd.rectangle((0, 0, lebar, 150), fill=MERAH)
    pd.text((lebar / 2, 55), "PENGUMUMAN", font=_f(60), fill=(255, 255, 255), anchor="mm")
    pd.text((lebar / 2, 118), "JUARA LOMBA STIKER RT 04", font=_f(38), fill=(255, 230, 120), anchor="mm")
    for i, (nama, ikon) in enumerate((("Raja Stiker 1975", "mahkota"), ("Ratu Dapur 1978", "celemek"))):
        cx = lebar * (0.27 + 0.46 * i)
        _mahkota(pd, cx, 240, 60)
        pd.ellipse((cx - 85, 300, cx + 85, 470), fill=(255, 255, 255))
        if ikon == "mahkota":
            _mahkota(pd, cx, 390, 50, warna=(236, 180, 30))
        else:
            _celemek(pd, cx, 385, 52)
        pd.text((cx, 510), nama, font=_f(34), fill=(110, 40, 20), anchor="mm")
    pd.text((lebar / 2, 590), "JUARA BERSAMA", font=_f(56), fill=MERAH, anchor="mm")
    _karung(pd, lebar * 0.3, 700, 90)
    _karung(pd, lebar * 0.7, 700, 90)
    pd.rectangle((0, ph - 110, lebar, ph), fill=(46, 120, 70))
    _muka_pak_rt(pd, 70, ph - 55, 42)
    pd.text((130, ph - 75), "Pak RT", font=_f(36), fill=(255, 255, 255), anchor="lm")
    pd.text((130, ph - 32), "Selamat untuk keduanya!", font=_f(28, False), fill=(220, 240, 220), anchor="lm")
    kotak = Image.new("RGBA", (lebar + 40, ph + 80), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kotak)
    kd.rounded_rectangle((0, 0, lebar + 39, ph + 79), 24, fill=MASUK + (255,))
    kd.text((24, 32), "Pak RT", font=_f(28), fill=WARNA_NAMA[0], anchor="lm")
    kotak.paste(ps, (20, 60))
    _tempel(im, kotak, 40, 230, _pop(t, 0.0, 0.3))
    d = ImageDraw.Draw(im)
    if t > 0.3:
        rnd = random.Random(44)
        for k in range(90):
            x = rnd.uniform(0, w)
            y = (rnd.uniform(-h, 0) + (t - 0.3) * rnd.uniform(500, 900)) % (h + 100) - 50
            c = rnd.choice(((240, 80, 80), (255, 210, 60), (90, 170, 240), (120, 200, 110), (240, 140, 200)))
            a = rnd.uniform(0, 6) + t * 4
            d.polygon([(x + math.cos(a) * 12, y + math.sin(a) * 6), (x - math.cos(a) * 12, y - math.sin(a) * 6),
                       (x - math.cos(a) * 12, y - math.sin(a) * 6 + 8), (x + math.cos(a) * 12, y + math.sin(a) * 6 + 8)], fill=c)
    _bilah(im, "Warga RT 04", "Pak RT, Bu Siti, 86 anggota", jam="21.00")
    _kolom_ketik(im)
    return im


def jadi_stiker(t, lama=1.8):
    """Foto berlima di aplikasi kamera berubah jadi stiker: tepi putih muncul, paket 'Keluarga Mbah Uti'."""
    w, h = UK
    p = ASET / "berlima_foto.png"
    foto = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (900, 900), (220, 200, 170))
    foto = foto.resize((w - 40, w - 40), Image.LANCZOS)
    im = Image.new("RGB", UK, (24, 26, 30))
    d = ImageDraw.Draw(im)
    x = _mulus((t - 0.5) / 0.8)
    if x <= 0:
        im.paste(foto, (20, 330))
    else:
        st = stiker("berlima", w - 40)
        gelap = Image.new("RGB", UK, (24, 26, 30))
        gelap.paste(foto, (20, 330))
        im2 = Image.new("RGB", UK, (24, 26, 30))
        im2.paste(st, (20, 330), st)
        im = Image.blend(gelap, im2, x)
    d = ImageDraw.Draw(im)
    _status(d, jam="08.14", gelap=True)
    d.text((w / 2, 110), "Bikin Stiker", font=_f(38), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((60, 1150, w - 60, 1260), 30, fill=(46, 50, 58))
    d.text((90, 1185), "Paket baru", font=_f(26, False), fill=(180, 180, 180), anchor="lm")
    d.text((90, 1228), "Keluarga Mbah Uti", font=_f(38), fill=(255, 255, 255), anchor="lm")
    d.text((w - 90, 1205), "Stiker ke-1", font=_f(30), fill=EMAS, anchor="rm")
    # tombol simpan ditekan jempol
    tekan = 0.92 if 0.25 < t < 0.5 else 1.0
    r = 70 * tekan
    d.ellipse((w / 2 - r, 1390 - r, w / 2 + r, 1390 + r), fill=(250, 196, 30))
    d.text((w / 2, 1390), "Simpan", font=_f(30), fill=(30, 30, 30), anchor="mm")
    if 0.1 < t < 0.7:
        d2 = ImageDraw.Draw(im, "RGBA")
        d2.ellipse((w / 2 - 55, 1390 - 70, w / 2 + 55, 1390 + 50), fill=(220, 150, 110, 210))
    return im


# ------------------------------------------------------------------ HP Nayla: aktivitas, daftar RT, profil, grup keluarga
def aktivitas(t):
    """Riwayat pemakaian: stiker Abah dan Bunda terkirim beruntun, menumpuk cepat."""
    w, h = UK
    im = Image.new("RGB", UK, (246, 246, 244))
    d = ImageDraw.Draw(im)
    jenis = ["abah_joget", "bunda_tidur", "arga_mangap"]
    n = int(t * 7)
    sel = (w - 60) // 4
    for k in range(min(n, 32)):
        r, c = divmod(k, 4)
        s = _pop(t, k / 7, 0.2)
        nama = jenis[(k * 5 + r) % 3]
        _tempel(im, stiker(nama, sel - 16, k), 30 + c * sel + 8, 330 + r * sel + 8, s)
    d.rectangle((0, 170, w, 300), fill=(255, 244, 214))
    d.text((40, 210), "Baru saja dipakai", font=_f(34), fill=(120, 90, 30), anchor="lm")
    d.text((40, 260), f"{_angka(3500 + n * 31)} kali", font=_f(40), fill=MERAH, anchor="lm")
    _bilah(im, "Aktivitas paket", "Raja Stiker 1975, Ratu Dapur 1978")
    return im


RT_ANGGOTA = ["Pak RT", "Bu Siti", "Mas Joko", "Bu Wati", "Pak Darmo", "Mbak Rini", "Pak Haji Ali", "Bocil Kompleks", "Bu Sri", "Om Tono"]


def daftar_rt(t, coret=1.0):
    w, h = UK
    im = Image.new("RGB", UK, (250, 250, 248))
    d = ImageDraw.Draw(im)
    geser = 260 * _mulus(t / 1.3)
    for i, nama in enumerate(RT_ANGGOTA):
        y = 210 + i * 130 - geser
        if y < 150 or y > h:
            continue
        d.ellipse((40, y, 130, y + 90), fill=(200, 210, 222))
        d.ellipse((70, y + 18, 100, y + 48), fill=(240, 240, 240))
        d.rounded_rectangle((60, y + 52, 110, y + 82), 12, fill=(240, 240, 240))
        d.text((160, y + 30), nama, font=_f(36), fill=(40, 40, 40), anchor="lm")
        d.text((160, y + 70), "Memakai: 0 kali", font=_f(28, False), fill=(130, 130, 130), anchor="lm")
        a = _mulus((t - 0.2 - i * 0.07) / 0.2) * coret
        if a > 0:
            d.line((150, y + 48, 150 + (w - 210) * a, y + 48), fill=MERAH, width=6)
            if a >= 1:
                d.text((w - 50, y + 45), "BUKAN", font=_f(30), fill=MERAH, anchor="rm")
    d.rectangle((0, 170, w, 200), fill=(250, 250, 248))
    _bilah(im, "Warga RT 04", "86 anggota")
    return im


def profil_ayam(t):
    w, h = UK
    im = Image.new("RGB", UK, (250, 250, 248))
    d = ImageDraw.Draw(im)
    dd = 440
    ft = foto_bulat("ayam_foto", dd)
    if t > 1.0:            # ayam jago di foto seolah menoleh ke kamera: dicerminkan pelan
        x = _mulus((t - 1.0) / 0.3)
        sx = abs(1 - 2 * x)
        ft2 = ft.transpose(Image.FLIP_LEFT_RIGHT) if x > 0.5 else ft
        ft = ft2.resize((max(1, int(dd * max(0.15, sx))), dd), Image.LANCZOS)
    s = 1.0 + 0.04 * t
    _tempel(im, ft, (w - ft.size[0]) / 2, 260, s)
    d.text((w / 2, 780), NOMOR, font=_f(48), fill=(30, 30, 30), anchor="mm")
    d.text((w / 2, 840), "Tidak ada di kontak", font=_f(32, False), fill=(130, 130, 130), anchor="mm")
    d.rounded_rectangle((60, 920, w - 60, 1080), 30, fill=(255, 238, 214))
    d.text((w / 2, 965), "Memakai paket kalian", font=_f(32, False), fill=(130, 90, 40), anchor="mm")
    d.text((w / 2, 1030), "1.000 kali / menit", font=_f(52), fill=MERAH, anchor="mm")
    d.text((w / 2, 1150), "Anggota: " + GRUP, font=_f(30, False), fill=(90, 90, 90), anchor="mm")
    _bilah(im, "Info kontak")
    return im


ANGGOTA_KEL = [("Om Darto", 1), ("Tante Rina", 2), ("Bude Sri", 3), ("Pakde Narto", 4), ("Mas Bayu", 5)]


def _gelembung(teks, siapa, warna_nama, lebar_maks=520):
    f = _f(36, False)
    lebar = max(_f(28).getlength(siapa), f.getlength(teks)) + 60
    lebar = min(lebar, lebar_maks)
    tinggi = 120
    kotak = Image.new("RGBA", (int(lebar), tinggi), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kotak)
    kd.rounded_rectangle((0, 0, lebar - 1, tinggi - 1), 24, fill=MASUK + (255,))
    kd.text((26, 32), siapa, font=_f(28), fill=warna_nama, anchor="lm")
    kd.text((26, 82), teks, font=f, fill=(30, 30, 30), anchor="lm")
    return kotak


def _balasan_stiker(nama, frame, ukuran=260, label=True):
    kotak = Image.new("RGBA", (ukuran + 20, ukuran + (56 if label else 10)), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kotak)
    if label:
        fb = foto_bulat("ayam_foto", 40)
        kotak.paste(fb, (0, 4), fb)
        kd.text((50, 24), NOMOR, font=_f(24), fill=(200, 110, 30), anchor="lm")
    st = stiker(nama, ukuran, frame)
    kotak.paste(st, (10, 50 if label else 5), st)
    return kotak


PESAN_8 = [("Assalamualaikum semua", "Om Darto", None), (None, None, "abah_joget"), ("Besok kumpul jam berapa?", "Tante Rina", None),
           (None, None, "bunda_tidur"), ("Foto anaknya dong", "Bude Sri", None), (None, None, "arga_mangap"),
           ("Mbah Uti sehat?", "Pakde Narto", None), (None, None, "abah_joget")]


def grup_keluarga(t, pesan=None, geser=0.0, mulai=0.0, jeda=0.38, jam="20.58", besar=1.0, isi_tetap=False, huruf_kecil=False):
    """Obrolan grup keluarga besar dari bawah ke atas. pesan: daftar (teks, siapa, stiker)."""
    w, h = UK
    im = _latar_chat(18)
    pesan = pesan or PESAN_8
    y = h - 140 + geser
    tumpuk = []
    for k in range(len(pesan) - 1, -1, -1):
        teks, siapa, st = pesan[k]
        s = 1.0 if isi_tetap else _pop(t, mulai + k * jeda, 0.22)
        if s <= 0:
            continue
        if st:
            kotak = _balasan_stiker(st, int(t * 7))
        else:
            kotak = _gelembung(teks, siapa, WARNA_NAMA[sum(map(ord, siapa)) % 6])
            if huruf_kecil:
                kotak = kotak.resize((int(kotak.size[0] * 0.55), int(kotak.size[1] * 0.55)), Image.LANCZOS)
        y -= kotak.size[1] + 18
        tumpuk.append((kotak, 30, y, s))
    for kotak, x, yy, s in tumpuk:
        if yy + kotak.size[1] > 170:
            _tempel(im, kotak, x, yy, s)
    _bilah(im, GRUP, "Om Darto, Tante Rina, Bude Sri, 42 anggota", jam=jam)
    _kolom_ketik(im)
    if huruf_kecil:
        im = im.filter(ImageFilter.GaussianBlur(1.6))
    return im


def tanya_jawab(t, tanya, siapa, st=None, pakai_stiker_dari=None, besar=True, caption=None, caption_mulai=0.6, caption_lama=1.0):
    """Close-up satu pertanyaan dan balasan stikernya (9-11): gelembung besar lalu stiker besar."""
    w, h = UK
    im = _latar_chat(22)
    g = _gelembung(tanya, siapa, WARNA_NAMA[sum(map(ord, siapa)) % 6])
    g = g.resize((int(g.size[0] * 1.3), int(g.size[1] * 1.3)), Image.LANCZOS)
    y_g = 360 if st else 640
    _tempel(im, g, 30, y_g, _pop(t, 0.05, 0.25) if pakai_stiker_dari is None else 1.0)
    if st:
        t2 = t if pakai_stiker_dari is None else t - pakai_stiker_dari
        if t2 > 0:
            kotak = _balasan_stiker(st, int(t2 * (5 if st == "bunda_tidur" else 7)), ukuran=520)
            if caption:
                isi = kotak.crop((10, 50, 530, 570))
                isi = tulis_caption(isi, caption, (t2 - caption_mulai) / caption_lama, 0.15)
                kotak.paste(isi, (10, 50))
            _tempel(im, kotak, 40, y_g + g.size[1] + 30, _pop(t2, 0.0, 0.25))
    _bilah(im, GRUP, "42 anggota", jam="20.58")
    _kolom_ketik(im)
    return im


def panggilan(t, sambung=0.9):
    w, h = UK
    im = Image.new("RGB", UK, (20, 70, 62))
    d = ImageDraw.Draw(im)
    for k in range(8):
        r = 200 + k * 60 + (t * 80) % 60
        d.ellipse((w / 2 - r, 520 - r, w / 2 + r, 520 + r), outline=(30, 96, 84), width=3)
    ft = foto_bulat("ayam_foto", 300)
    im.paste(ft, (int(w / 2 - 150), 370), ft)
    d.text((w / 2, 760), NOMOR, font=_f(46), fill=(255, 255, 255), anchor="mm")
    if t < sambung:
        d.text((w / 2, 820), "Memanggil" + "." * (1 + int(t * 4) % 3), font=_f(34, False), fill=(200, 230, 220), anchor="mm")
    else:
        dt = int(t - sambung)
        d.text((w / 2, 820), f"Tersambung 00:0{min(9, dt)}", font=_f(34, False), fill=(160, 240, 190), anchor="mm")
        for k in range(24):
            x = 120 + k * 20
            a = abs(math.sin(t * 9 + k * 0.7)) * (0.3 + 0.7 * abs(math.sin(t * 3 + k * 0.3)))
            hh = 10 + 90 * a
            d.rounded_rectangle((x, 960 - hh, x + 10, 960 + hh), 5, fill=(160, 240, 190))
    for i, (nama, c) in enumerate((("Bisu", (60, 110, 100)), ("Speaker", (60, 110, 100)), ("Akhiri", (210, 60, 50)))):
        cx = w / 2 + (i - 1) * 200
        d.ellipse((cx - 60, 1250 - 60, cx + 60, 1250 + 60), fill=c)
        d.text((cx, 1345), nama, font=_f(28, False), fill=(220, 230, 225), anchor="mm")
    _status(d, jam="20.59")
    return im


# ------------------------------------------------------------------ HP Arga: info paket pemakai terbanyak
def pemakai_terbanyak(t):
    w, h = UK
    im = Image.new("RGB", UK, (250, 250, 248))
    d = ImageDraw.Draw(im)
    st = stiker("arga_mangap", 160)
    im.paste(st, (40, 200), st)
    d.text((220, 250), "Paket Raja Stiker 1975", font=_f(38), fill=(30, 30, 30), anchor="lm")
    d.text((220, 305), "Stiker mukaku", font=_f(30, False), fill=(110, 110, 110), anchor="lm")
    d.text((40, 420), "PEMAKAI TERBANYAK", font=_f(34), fill=MERAH, anchor="lm")
    baris = [("ayam", NOMOR, 2874), (None, "Om Darto", 41), (None, "Tante Rina", 27), (None, "Pak RT", 12), (None, "Bu Siti", 9)]
    for i, (ikon, nama, n) in enumerate(baris):
        y = 470 + i * 150
        nyala = i == 0 and t > 0.3
        if nyala:
            a = 0.5 + 0.5 * math.sin(t * 7)
            d.rounded_rectangle((24, y - 8, w - 24, y + 138), 26, fill=(255, int(236 - 30 * a), int(180 - 60 * a)), outline=MERAH, width=6)
        else:
            d.rounded_rectangle((40, y, w - 40, y + 130), 22, fill=(255, 255, 255))
        if ikon:
            ft = foto_bulat("ayam_foto", 100)
            im.paste(ft, (60, y + 15), ft)
        else:
            d.ellipse((60, y + 15, 160, y + 115), fill=(200, 210, 222))
        d.text((190, y + 45), nama, font=_f(36), fill=(30, 30, 30), anchor="lm")
        d.text((190, y + 95), f"{_angka(n)} kali", font=_f(30, False), fill=MERAH if i == 0 else (120, 120, 120), anchor="lm")
        d.text((w - 70, y + 65), f"#{i + 1}", font=_f(40), fill=EMAS if i == 0 else (170, 170, 170), anchor="rm")
    _bilah(im, "Info paket stiker", jam="20.59")
    return im


# ------------------------------------------------------------------ HP Nenek
def ketik_nenek(t):
    """Papan ketik besar, jari keriput gemetar, huruf salah ketik lalu terhapus."""
    w, h = UK
    im = _latar_chat(52)
    d = ImageDraw.Draw(im)
    urut = ["S", "Sd", "Sdh", "Sdh ", "Sdh m", "Sdh mk", "Sdh mkb", "Sdh mk", "Sdh m", "Sdh mj", "Sdh m", "Sdh "]
    i = min(len(urut) - 1, int(t * 6))
    teks = urut[i]
    d.rounded_rectangle((20, 700, w - 20, 820), 40, fill=(255, 255, 255))
    d.text((60, 760), teks + ("|" if int(t * 3) % 2 == 0 else ""), font=_f(54), fill=(30, 30, 30), anchor="lm")
    ky = 860
    d.rectangle((0, ky, w, h), fill=(210, 214, 220))
    baris = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    tombol = {}
    for r, b in enumerate(baris):
        lebar = 66
        x0 = (w - len(b) * (lebar + 4)) / 2
        for c, huruf in enumerate(b):
            x = x0 + c * (lebar + 4)
            y = ky + 30 + r * 140
            tekan = (huruf.lower() == teks[-1:].lower())
            d.rounded_rectangle((x, y, x + lebar, y + 120), 12, fill=(255, 255, 255) if not tekan else (180, 190, 200))
            d.text((x + lebar / 2, y + 60), huruf, font=_f(48), fill=(30, 30, 30), anchor="mm")
            tombol[huruf] = (x + lebar / 2, y + 60)
    d.rounded_rectangle((w - 150, ky + 310, w - 30, ky + 430), 12, fill=(170, 176, 186))
    d.text((w - 90, ky + 370), "<", font=_f(54), fill=(30, 30, 30), anchor="mm")
    # jari gemetar di atas tombol M dan K bergantian
    cx, cy = tombol["M" if int(t * 2) % 2 == 0 else "K"]
    cx += 14 * math.sin(t * 37) + 8 * math.sin(t * 23)
    cy += 10 * math.sin(t * 29)
    lap = Image.new("RGBA", UK, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lap)
    ld.rounded_rectangle((cx - 55, cy - 40, cx + 55, cy + 400), 50, fill=(214, 150, 104, 240))
    ld.ellipse((cx - 50, cy - 45, cx + 50, cy + 60), fill=(224, 162, 116, 250))
    ld.rounded_rectangle((cx - 28, cy - 30, cx + 28, cy + 10), 12, fill=(240, 220, 200, 230))
    for k in range(3):
        ld.arc((cx - 40, cy + 90 + k * 30, cx + 40, cy + 130 + k * 30), 200, 340, fill=(160, 100, 64, 200), width=4)
    im.paste(lap, (0, 0), lap)
    _bilah(im, GRUP, "42 anggota", jam="20.40")
    return im


def tray_stiker(t, tekan=0.9):
    """Grup keluarga dengan laci stiker terbuka: paket baru 'Keluarga Mbah Uti', stiker berlima pertama, jari menekan."""
    w, h = UK
    im = grup_keluarga(2.0, pesan=[("Mbah Uti sudah sampai rumahnya?", "Bude Sri", None), ("Sudah, Bude", "Mas Bayu", None)],
                       isi_tetap=True, jam="08.31")
    d = ImageDraw.Draw(im)
    if t < tekan + 0.2:
        y0 = 820
        d.rectangle((0, y0, w, h), fill=(244, 242, 238))
        d.text((40, y0 + 50), "Keluarga Mbah Uti", font=_f(36), fill=(30, 30, 30), anchor="lm")
        d.rounded_rectangle((40, y0 + 90, 120, y0 + 100), 5, fill=HIJAU)
        sel = (w - 60) // 3
        isi = ["berlima", "abah_joget", "bunda_tidur", "arga_mangap"]
        for k, nama in enumerate(isi):
            r, c = divmod(k, 3)
            s = 1.0 if not (k == 0 and abs(t - tekan) < 0.12) else 0.9
            _tempel(im, stiker(nama, sel - 20, 0), 30 + c * sel + 10, y0 + 130 + r * sel, s)
            if k == 0:
                d.rounded_rectangle((30 + c * sel + 4, y0 + 124 + r * sel, 30 + (c + 1) * sel - 4, y0 + 124 + (r + 1) * sel - 6), 20,
                                    outline=EMAS, width=6)
        if t < tekan + 0.1:
            cx, cy = 30 + sel / 2 + 10, y0 + 130 + sel / 2 + (0 if t > tekan - 0.3 else 60 * (tekan - 0.3 - t))
            lap = Image.new("RGBA", UK, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lap)
            ld.rounded_rectangle((cx - 55, cy - 30, cx + 55, cy + 420), 50, fill=(214, 150, 104, 235))
            ld.ellipse((cx - 50, cy - 40, cx + 50, cy + 60), fill=(224, 162, 116, 245))
            ld.rounded_rectangle((cx - 26, cy - 26, cx + 26, cy + 10), 12, fill=(240, 220, 200, 230))
            im.paste(lap, (0, 0), lap)
    else:
        s = _pop(t, tekan + 0.2, 0.3)
        kotak = Image.new("RGBA", (440, 460), (0, 0, 0, 0))
        st = stiker("berlima", 420)
        kotak.paste(st, (10, 20), st)
        _tempel(im, kotak, w - 470, h - 620, s)
    return im


def pulang_bos(t):
    """Makro stiker berlima 'Pulang, Bos.' terkirim di grup, tulisan muncul huruf demi huruf, hati bermunculan."""
    w, h = UK
    im = _latar_chat(61)
    d = ImageDraw.Draw(im)
    st = stiker("berlima", 600).copy()
    isi = st.crop((0, 0, 600, 600))
    isi = tulis_caption(isi, "Pulang, Bos.", (t - 0.9) / 0.9, 0.14)
    _tempel(im, isi, (w - 600) / 2, 330)
    d.text((w - 70, 960), "08.32  \u2713\u2713", font=_f(28, False), fill=(90, 150, 220), anchor="rm")
    rnd = random.Random(70)
    for k in range(9):
        mulai = 1.5 + k * 0.22
        s = _pop(t, mulai, 0.25)
        if s <= 0:
            continue
        x, y = rnd.uniform(80, w - 80), rnd.uniform(1050, 1350)
        lap = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        _hati(ImageDraw.Draw(lap), 60, 55, 40, rnd.choice(((230, 50, 70), (240, 90, 120), (220, 40, 60))))
        _tempel(im, lap, x - 60, y - 60 - (t - mulai) * 40, s)
    _bilah(im, GRUP, "42 anggota", jam="08.32")
    return im


# ------------------------------------------------------------------ layar per shot
def isi_abah(kode, t):
    if kode == "2a":
        return peringkat(t, urut=min(2.0, t / max(0.3, _dur("2a") * 0.45)) if t < _dur("2a") * 0.9 else None, sisa="02:58")
    if kode == "2b":
        return peringkat(t, kedip=t + 0.01, sisa="02:57")
    if kode == "4a":
        return penghitung(t, lama=_dur("4a") + _dur("4b") * 0.6)
    if kode == "21a":
        return lomba_ditutup(t)
    if kode == "21b":
        return poster_juara(t)
    if kode == "26b":
        return jadi_stiker(t)
    raise KeyError(kode)


def isi_nayla(kode, t):
    if kode == "5":
        return aktivitas(t)
    if kode == "7a":
        return daftar_rt(t)
    if kode == "7b":
        return profil_ayam(t)
    if kode == "8":
        return grup_keluarga(t, mulai=0.1)
    if kode == "9a":
        return tanya_jawab(t, "Gimana kabarnya?", "Om Darto")
    if kode == "9b":
        return tanya_jawab(t + 2, "Gimana kabarnya?", "Om Darto", st="abah_joget", pakai_stiker_dari=2.0)
    if kode == "10":
        belah = 1.35
        return tanya_jawab(t, "Sudah makan?", "Tante Rina", st="bunda_tidur" if t > belah else None, pakai_stiker_dari=belah if t > belah else None)
    if kode == "11a":
        return tanya_jawab(t, "Arisan kapan?", "Bude Sri")
    if kode == "11b":
        return tanya_jawab(t + 2, "Arisan kapan?", "Bude Sri", st="arga_mangap", pakai_stiker_dari=2.0, caption="Otw, Bos.",
                           caption_mulai=W.kata(11, 7)[0] - (W.S["11b"][0] - 1) / W.FPS - 0.05, caption_lama=0.8)
    if kode == "13a":
        return panggilan(t, sambung=0.7)
    raise KeyError(kode)


def isi_arga(kode, t):
    if kode == "20a":
        return pemakai_terbanyak(t)
    raise KeyError(kode)


def isi_nenek(kode, t):
    if kode == "15a":
        return grup_keluarga(9.0, isi_tetap=True, huruf_kecil=True, jam="20.40")
    if kode == "15b":
        return ketik_nenek(t)
    if kode == "27":
        return tray_stiker(t, tekan=_dur("27") * 0.55)
    if kode == "28":
        return pulang_bos(t)
    raise KeyError(kode)


ISI = {"abah": isi_abah, "nayla": isi_nayla, "arga": isi_arga, "nenek": isi_nenek}


def galeri_nenek():
    """HP Bunda: galeri foto berisi foto Nenek tersenyum memegang HP."""
    w, h = UK
    im = Image.new("RGB", UK, (16, 16, 18))
    p = ASET / "nenek_foto_foto.png"
    foto = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (720, 900), (200, 180, 150))
    foto = foto.resize((w, int(w * foto.size[1] / foto.size[0])), Image.LANCZOS)
    im.paste(foto, (0, (h - foto.size[1]) // 2))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 170), fill=(16, 16, 18))
    _status(d, gelap=True, jam="20.59")
    d.text((80, 110), "Mbah Uti", font=_f(40), fill=(255, 255, 255), anchor="lm")
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    _hati(d, w - 70, 105, 22)
    return im


def layar_diam(hp):
    """Gambar layar di luar shot layar hidup."""
    if hp == "abah":
        return peringkat(9.0, sisa="02:59")
    if hp == "nayla":
        return grup_keluarga(9.0, isi_tetap=True)
    if hp == "arga":
        return daftar_rt(5.0)
    if hp == "bunda":
        return galeri_nenek()
    if hp == "nenek":
        return grup_keluarga(9.0, isi_tetap=True, jam="20.40")
    raise KeyError(hp)


def gambar_frame(hp, f):
    for kode in SHOT_HP.get(hp, []):
        f0, f1 = W.S[kode]
        if f0 <= f <= f1:
            return ISI[hp](kode, (f - f0) / W.FPS)
    return None


def buat_semua(folder, hp=None, dari=1, sampai=None, langkah=1):
    folder = Path(folder)
    sampai = sampai or W.AKHIR
    for nama in ([hp] if hp else SHOT_HP):
        d = folder / f"layar_{nama}"
        d.mkdir(parents=True, exist_ok=True)
        for kode in SHOT_HP[nama]:
            f0, f1 = W.S[kode]
            for f in range(max(f0, dari), min(f1, sampai) + 1):
                p = d / f"{f:04d}.png"
                if not p.exists():
                    gambar_frame(nama, f - (f - f0) % langkah).save(p)


if __name__ == "__main__":
    import sys
    keluar = Path(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa_3/uji_layar")
    keluar.mkdir(parents=True, exist_ok=True)
    for hp, daftar in SHOT_HP.items():
        for kode in daftar:
            f0, f1 = W.S[kode]
            gambar_frame(hp, (f0 + f1) // 2).save(keluar / f"{hp}_{kode}.png")
            gambar_frame(hp, f1).save(keluar / f"{hp}_{kode}_akhir.png")
    for hp in ("abah", "nayla", "arga", "bunda", "nenek"):
        layar_diam(hp).save(keluar / f"diam_{hp}.png")
