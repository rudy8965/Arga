"""Isi layar HP di "Mukaku Jadi Stiker WA" Bagian 2, digambar sendiri dengan Pillow per frame.

Aplikasi chat, aplikasi pembuat stiker dan papan peringkat lomba adalah buatan sendiri (tanpa logo aplikasi asli).
Gambar stiker diambil dari aset/ (hasil stiker.py bagian 2). Angka dan tulisan sesuai narasi: stiker ke-48
"Kaget, Bos.", lomba stiker terlaris grup Warga RT 04 (hadiah satu karung beras dan gelar Raja Stiker Kampung),
Raja Stiker 1975 memimpin 3.000 kali, Ratu Dapur 1978 di peringkat dua (dibuat kemarin, 2.900 kali), notifikasi
"Selamat! Paket Ratu Dapur 1978 kini peringkat satu."

Layar per HP:
  abah   foto jadi stiker ke-48, poster lomba di grup RT, papan peringkat, info paket Ratu Dapur, daftar stiker,
         pratinjau stiker Abah (2a-14)
  arga   tiga stiker berjajar dengan garis arah kamera, perbesar pojok foto sampai ujung centong (17a-18b)
  bunda  layar kunci lalu notifikasi peringkat satu (23a-24)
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
HIJAU = (20, 104, 86)
KREM = (238, 231, 218)
MASUK = (255, 255, 255)
KELUAR = (214, 245, 196)
EMAS = (250, 196, 30)
WARNA_NAMA = [(200, 70, 60), (40, 110, 190), (150, 80, 170), (30, 140, 90), (210, 120, 20), (90, 90, 90)]

SHOT_HP = {
    "abah": ["2a", "2b", "5", "6a", "6b", "7", "9a", "9b", "10a", "10b", "11", "12a", "12b", "13", "14"],
    "arga": ["17a", "18a", "18b"],
    "bunda": ["23a", "23b", "24"],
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


def _bungkus(d, teks, f, lebar):
    kata, baris, kini = teks.split(), [], ""
    for k in kata:
        uji = (kini + " " + k).strip()
        if d.textlength(uji, font=f) > lebar and kini:
            baris.append(kini)
            kini = k
        else:
            kini = uji
    baris.append(kini)
    return baris


# ------------------------------------------------------------------ aset
@lru_cache(maxsize=None)
def _aset(nama):
    p = ASET / f"{nama}.png"
    if p.exists():
        return Image.open(p).convert("RGBA")
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((40, 40, 560, 560), 50, fill=(240, 200, 150, 255), outline=(255, 255, 255, 255), width=24)
    return im


@lru_cache(maxsize=None)
def stiker(nama, ukuran=300, frame=0):
    """Stiker dari aset: 'melongo' (potongan), atau stiker foto Abah 'abah_teras'/'abah_joget'/'abah_nangis' per frame."""
    if nama == "melongo":
        im = _aset("melongo")
    else:
        n = {"abah_teras": 4, "abah_joget": 6, "abah_nangis": 3}[nama]
        im = _aset(f"{nama}_{frame % n}")
    return im.resize((ukuran, ukuran), Image.LANCZOS)


def tulis_caption(im, teks, bagian=1.0, tinggi=0.15):
    im = im.copy()
    d = ImageDraw.Draw(im)
    w, h = im.size
    n = int(round(len(teks) * max(0.0, min(1.0, bagian))))
    if n <= 0:
        return im
    f = _f(h * tinggi)
    lebar = d.textlength(teks, font=f)
    d.text((w / 2 - lebar / 2, h * 0.9), teks[:n], font=f, fill=(255, 255, 255), anchor="lm", stroke_width=max(2, int(h * 0.016)),
           stroke_fill=(20, 20, 20))
    return im


# ------------------------------------------------------------------ kerangka aplikasi
def _status(d, jam="17.31", gelap=False):
    w = UK[0]
    c = (255, 255, 255) if not gelap else (230, 230, 230)
    d.text((28, 26), jam, font=_f(30, False), fill=c, anchor="lm")
    for i in range(4):
        d.rectangle((w - 150 + i * 14, 34 - i * 5, w - 142 + i * 14, 40), fill=c)
    d.rounded_rectangle((w - 84, 16, w - 34, 38), 5, outline=c, width=3)
    d.rectangle((w - 80, 20, w - 58, 34), fill=c)


def _bilah(d, judul, sub=None, warna=HIJAU, jam="17.31"):
    w = UK[0]
    d.rectangle((0, 0, w, 170), fill=warna)
    _status(d, jam)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    if sub:
        d.text((80, 92), judul, font=_f(40), fill=(255, 255, 255), anchor="lm")
        d.text((80, 134), sub, font=_f(26, False), fill=(214, 236, 228), anchor="lm")
    else:
        d.text((80, 110), judul, font=_f(40), fill=(255, 255, 255), anchor="lm")


def _mahkota(d, cx, cy, r, warna=EMAS):
    d.polygon([(cx - r, cy + r * 0.6), (cx - r, cy - r * 0.4), (cx - r * 0.5, cy + r * 0.05), (cx, cy - r * 0.7),
               (cx + r * 0.5, cy + r * 0.05), (cx + r, cy - r * 0.4), (cx + r, cy + r * 0.6)], fill=warna, outline=(170, 120, 10))
    for dx in (-r, 0, r):
        yy = cy - r * (0.4 if dx else 0.7)
        d.ellipse((cx + dx - r * 0.14, yy - r * 0.14, cx + dx + r * 0.14, yy + r * 0.14), fill=(220, 50, 50))


def _celemek(d, cx, cy, r, warna=(230, 90, 110), nyala=1.0):
    """Ikon celemek: badan trapesium, tali leher, saku, pita pinggang."""
    c = tuple(int(255 - (255 - v) * nyala) for v in warna)
    d.arc((cx - r * 0.4, cy - r * 1.25, cx + r * 0.4, cy - r * 0.45), 180, 360, fill=c, width=max(2, int(r * 0.1)))
    d.polygon([(cx - r * 0.45, cy - r * 0.85), (cx + r * 0.45, cy - r * 0.85), (cx + r * 0.75, cy + r), (cx - r * 0.75, cy + r)], fill=c)
    d.line((cx - r * 0.9, cy - r * 0.15, cx + r * 0.9, cy - r * 0.15), fill=c, width=max(2, int(r * 0.12)))
    d.rounded_rectangle((cx - r * 0.3, cy + r * 0.15, cx + r * 0.3, cy + r * 0.6), int(r * 0.08), fill=(255, 240, 240))


def _karung(d, cx, cy, s, kilau=0.0):
    """Karung beras 25 kg berpita merah."""
    d.polygon([(cx - s * 0.62, cy - s * 0.6), (cx + s * 0.62, cy - s * 0.6), (cx + s * 0.75, cy + s * 0.8), (cx - s * 0.75, cy + s * 0.8)],
              fill=(244, 238, 222), outline=(190, 180, 160))
    d.polygon([(cx - s * 0.62, cy - s * 0.6), (cx - s * 0.45, cy - s * 0.85), (cx + s * 0.45, cy - s * 0.85), (cx + s * 0.62, cy - s * 0.6)],
              fill=(232, 224, 204))
    for k in range(5):
        d.line((cx - s * 0.6, cy - s * 0.4 + k * s * 0.25, cx + s * 0.6, cy - s * 0.4 + k * s * 0.25), fill=(226, 218, 198), width=2)
    d.rounded_rectangle((cx - s * 0.45, cy - s * 0.15, cx + s * 0.45, cy + s * 0.35), int(s * 0.06), fill=(46, 120, 70))
    d.text((cx, cy - s * 0.02), "BERAS", font=_f(s * 0.2), fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + s * 0.2), "25 KG", font=_f(s * 0.15), fill=(255, 230, 120), anchor="mm")
    pita = (214, 40, 40)
    d.rectangle((cx - s * 0.5, cy - s * 0.72, cx + s * 0.5, cy - s * 0.6), fill=pita)
    d.polygon([(cx, cy - s * 0.66), (cx - s * 0.3, cy - s * 0.88), (cx - s * 0.3, cy - s * 0.48)], fill=pita)
    d.polygon([(cx, cy - s * 0.66), (cx + s * 0.3, cy - s * 0.88), (cx + s * 0.3, cy - s * 0.48)], fill=pita)
    if kilau > 0:
        a = 0.5 + 0.5 * math.sin(kilau * 6)
        r = s * 0.08 * (0.6 + a)
        x, y = cx + s * 0.28, cy - s * 0.78
        d.polygon([(x, y - r * 2), (x + r * 0.5, y), (x, y + r * 2), (x - r * 0.5, y)], fill=(255, 250, 200))
        d.polygon([(x - r * 2, y), (x, y + r * 0.5), (x + r * 2, y), (x, y - r * 0.5)], fill=(255, 250, 200))


def _muka_pak_rt(d, cx, cy, r):
    """Foto kecil Pak RT di poster: muka bulat sawo, peci hitam, kumis."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(150, 200, 230))
    d.rounded_rectangle((cx - r * 0.55, cy - r * 0.45, cx + r * 0.55, cy + r * 0.6), int(r * 0.25), fill=(200, 130, 80))
    d.rounded_rectangle((cx - r * 0.5, cy - r * 0.72, cx + r * 0.5, cy - r * 0.38), int(r * 0.08), fill=(24, 22, 20))
    d.ellipse((cx - r * 0.28, cy - r * 0.1, cx - r * 0.12, cy + r * 0.06), fill=(30, 30, 30))
    d.ellipse((cx + r * 0.12, cy - r * 0.1, cx + r * 0.28, cy + r * 0.06), fill=(30, 30, 30))
    d.rounded_rectangle((cx - r * 0.25, cy + r * 0.18, cx + r * 0.25, cy + r * 0.28), 4, fill=(40, 34, 30))
    d.rectangle((cx - r * 0.7, cy + r * 0.62, cx + r * 0.7, cy + r), fill=(240, 228, 196))


# ------------------------------------------------------------------ obrolan grup RT
def _poster(lebar, t=9.0):
    """Poster digital lomba: judul, hadiah karung beras dan mahkota, foto Pak RT, tanggal."""
    h = int(lebar * 1.25)
    im = Image.new("RGB", (lebar, h), (255, 222, 120))
    d = ImageDraw.Draw(im)
    for k in range(14):
        a = k * math.pi / 7 + t * 0.15
        d.polygon([(lebar / 2, h * 0.55), (lebar / 2 + math.cos(a) * lebar, h * 0.55 + math.sin(a) * lebar),
                   (lebar / 2 + math.cos(a + 0.2) * lebar, h * 0.55 + math.sin(a + 0.2) * lebar)], fill=(255, 210, 96))
    d.rectangle((0, 0, lebar, h * 0.2), fill=(200, 40, 50))
    d.text((lebar / 2, h * 0.07), "LOMBA STIKER", font=_f(lebar * 0.12), fill=(255, 255, 255), anchor="mm")
    d.text((lebar / 2, h * 0.155), "TERLARIS RT 04", font=_f(lebar * 0.09), fill=(255, 230, 120), anchor="mm")
    d.text((lebar / 2, h * 0.26), "HADIAH:", font=_f(lebar * 0.06), fill=(120, 40, 20), anchor="mm")
    _karung(d, lebar * 0.3, h * 0.52, lebar * 0.22, kilau=t)
    # mahkota kertas berputar pelan (dilebarkan dan disempitkan)
    sx = abs(math.cos(t * 1.4)) * 0.75 + 0.25
    mk = Image.new("RGBA", (int(lebar * 0.4), int(lebar * 0.4)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mk)
    _mahkota(md, lebar * 0.2, lebar * 0.2, lebar * 0.15)
    mk = mk.resize((max(1, int(mk.size[0] * sx)), mk.size[1]), Image.LANCZOS)
    im.paste(mk, (int(lebar * 0.72 - mk.size[0] / 2), int(h * 0.36)), mk)
    d.text((lebar * 0.72, h * 0.64), "RAJA STIKER", font=_f(lebar * 0.055), fill=(120, 40, 20), anchor="mm")
    d.text((lebar * 0.72, h * 0.69), "KAMPUNG", font=_f(lebar * 0.055), fill=(120, 40, 20), anchor="mm")
    d.text((lebar * 0.5, h * 0.78), "+", font=_f(lebar * 0.08), fill=(120, 40, 20), anchor="mm")
    d.rectangle((0, h * 0.84, lebar, h), fill=(46, 120, 70))
    _muka_pak_rt(d, lebar * 0.14, h * 0.92, lebar * 0.07)
    d.text((lebar * 0.26, h * 0.895), "Penyelenggara: Pak RT", font=_f(lebar * 0.05), fill=(255, 255, 255), anchor="lm")
    d.text((lebar * 0.26, h * 0.95), "Stiker paling sering dipakai menang!", font=_f(lebar * 0.04, False), fill=(220, 240, 220), anchor="lm")
    return im


def grup_rt(t):
    """Grup Warga RT 04: pesan warga, lalu Pak RT mengirim poster lomba, warga membalas."""
    w, h = UK
    im = Image.new("RGB", UK, KREM)
    d = ImageDraw.Draw(im)
    rnd = random.Random(12)
    for _ in range(240):
        x, y = rnd.randrange(w), rnd.randrange(170, h)
        r = rnd.choice((3, 5))
        d.rectangle((x - r, y - r, x + r, y + r), outline=(224, 214, 198), width=2)
    pesan = [(-3, "teks", "Besok kerja bakti jam 7 ya", "Pak RT"), (-2, "teks", "Siap Pak", "Bu Siti"),
             (0.2, "poster", None, "Pak RT"), (1.5, "teks", "Wah hadiahnya beras!", "Bu Siti"),
             (2.3, "teks", "Ikut!!", "Mas Joko")]
    y = h - 140
    tumpuk = []
    for tm, jenis, isi, siapa in reversed(pesan):
        s = _pop(t, tm)
        if s <= 0:
            continue
        if jenis == "teks":
            f = _f(34, False)
            lebar = max(d.textlength(isi, font=f), d.textlength(siapa, font=_f(28))) + 60
            tinggi = 46 + 44 + 30
            y -= tinggi + 18
            kotak = Image.new("RGBA", (int(lebar), tinggi), (0, 0, 0, 0))
            kd = ImageDraw.Draw(kotak)
            kd.rounded_rectangle((0, 0, lebar - 1, tinggi - 1), 22, fill=MASUK + (255,))
            kd.text((26, 32), siapa, font=_f(28), fill=WARNA_NAMA[sum(map(ord, siapa)) % 6], anchor="lm")
            kd.text((26, 80), isi, font=f, fill=(30, 30, 30), anchor="lm")
            tumpuk.append((kotak, 30, y, s))
        else:
            ps = _poster(460, t)
            lebar, tinggi = 500, ps.size[1] + 80
            y -= tinggi + 18
            kotak = Image.new("RGBA", (lebar, tinggi), (0, 0, 0, 0))
            kd = ImageDraw.Draw(kotak)
            kd.rounded_rectangle((0, 0, lebar - 1, tinggi - 1), 22, fill=MASUK + (255,))
            kd.text((26, 32), siapa, font=_f(28), fill=WARNA_NAMA[sum(map(ord, siapa)) % 6], anchor="lm")
            kotak.paste(ps, (20, 60))
            tumpuk.append((kotak, 30, y, s))
    for kotak, x, yy, s in tumpuk:
        _tempel(im, kotak, x, yy, s)
    d = ImageDraw.Draw(im)
    _bilah(d, "Warga RT 04", "Pak RT, Bu Siti, 86 anggota", jam="17.31")
    d.rounded_rectangle((20, h - 110, w - 120, h - 30), 40, fill=(255, 255, 255))
    d.text((60, h - 70), "Ketik pesan", font=_f(30, False), fill=(160, 160, 160), anchor="lm")
    d.ellipse((w - 100, h - 110, w - 20, h - 30), fill=HIJAU)
    return im


POSTER_DI_LAYAR = (30 + 20, None)    # x poster di layar grup_rt (y dihitung dari tinggi)


# ------------------------------------------------------------------ papan peringkat
PERINGKAT = [("Raja Stiker 1975", 3000, "mahkota"), ("Ratu Dapur 1978", 2900, "celemek"), ("Kucing Bu Siti", 1204, None),
             ("Gaya Pak RT", 870, None), ("Mas Joko Ngegas", 412, None), ("Bocil Kompleks", 305, None)]


def _angka(n):
    return f"{n:,}".replace(",", ".")


def peringkat(t, geser=0.0, sorot=None, kedip=0.0, angka_kedua=None):
    """Papan peringkat lomba. geser = gulir piksel. sorot = baris (1-based) diberi tepi merah."""
    w, h = UK
    im = Image.new("RGB", UK, (250, 248, 242))
    d = ImageDraw.Draw(im)
    y0 = 300 - geser
    d.text((w / 2, y0 - 70), "STIKER TERLARIS RT 04", font=_f(48), fill=(200, 40, 50), anchor="mm")
    for i, (nama, n, ikon) in enumerate(PERINGKAT):
        y = y0 + i * 190
        if sorot == i + 1:
            d.rounded_rectangle((24, y - 6, w - 24, y + 166), 26, outline=(214, 50, 40), width=8)
        d.rounded_rectangle((40, y + 10, w - 40, y + 150), 22, fill=(255, 250, 230) if i == 0 else (255, 255, 255))
        d.text((90, y + 80), str(i + 1), font=_f(60), fill=EMAS if i == 0 else (120, 120, 120), anchor="mm")
        cx = 190
        d.ellipse((cx - 50, y + 30, cx + 50, y + 130), fill=(255, 236, 180) if ikon == "mahkota" else (255, 226, 230) if ikon else (226, 232, 238))
        if ikon == "mahkota":
            _mahkota(d, cx, y + 85, 34)
        elif ikon == "celemek":
            _celemek(d, cx, y + 82, 32, nyala=1.0 if kedip <= 0 else 0.35 + 0.65 * (0.5 + 0.5 * math.sin(kedip * 10)))
        d.text((262, y + 58), nama, font=_f(40), fill=(30, 30, 30), anchor="lm")
        nilai = angka_kedua if (i == 1 and angka_kedua is not None) else n
        d.text((262, y + 112), f"Dipakai {_angka(nilai)} kali", font=_f(30, False), fill=(110, 110, 110), anchor="lm")
    d.rectangle((0, 0, w, 170), fill=(196, 40, 50))
    _status(d)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.text((80, 110), "Peringkat Lomba", font=_f(40), fill=(255, 255, 255), anchor="lm")
    return im


# ------------------------------------------------------------------ info paket Ratu Dapur
def _daftar_abah():
    isi = []
    for i in range(30):
        isi.append((("abah_teras", "abah_joget", "abah_nangis")[i % 3], i))
    return isi


def paket_ratu(t, geser=0.0, dibuat=1.0, hitung=None):
    """Halaman info paket 'Ratu Dapur 1978': ikon celemek, 'Dibuat: kemarin', penghitung pemakaian, kisi stiker."""
    w, h = UK
    tinggi_isi = 3000
    kv = Image.new("RGB", (w, tinggi_isi), (250, 250, 248))
    d = ImageDraw.Draw(kv)
    d.rounded_rectangle((40, 40, 220, 220), 36, fill=(255, 226, 230))
    _celemek(d, 130, 128, 62)
    d.text((250, 90), "Ratu Dapur 1978", font=_f(54), fill=(30, 30, 30), anchor="lm")
    d.text((250, 150), "30 stiker", font=_f(36, False), fill=(110, 110, 110), anchor="lm")
    if dibuat > 0:
        a = int(255 * min(1.0, dibuat))
        lap = Image.new("RGBA", (w, 90), (0, 0, 0, 0))
        ImageDraw.Draw(lap).text((250, 45), "Dibuat: kemarin", font=_f(40), fill=(214, 60, 40, a), anchor="lm")
        kv.paste(lap, (0, 175), lap)
    n = 2900 if hitung is None else hitung
    d.rounded_rectangle((40, 280, w - 40, 470), 30, fill=(255, 244, 214))
    d.text((w / 2, 330), "DIPAKAI", font=_f(34, False), fill=(140, 110, 60), anchor="mm")
    d.text((w / 2, 410), f"{_angka(n)} kali", font=_f(84), fill=(200, 40, 50), anchor="mm")
    sel = (w - 80) // 3
    for k, (nama, i) in enumerate(_daftar_abah()):
        r, c = divmod(k, 3)
        x, y = 40 + c * sel, 510 + r * sel
        _tempel(kv, stiker(nama, sel - 20, i), x + 10, y + 10)
    im = Image.new("RGB", UK, (250, 250, 248))
    g = int(max(0, min(tinggi_isi - (h - 170), geser)))
    im.paste(kv.crop((0, g, w, g + h - 170)), (0, 170))
    d = ImageDraw.Draw(im)
    _bilah(d, "Info paket stiker")
    return im


def pratinjau(nama, t, nomor=None, fps_gif=7):
    """Stiker besar di layar gelap, bergerak seperti GIF (frame aset berganti)."""
    w, h = UK
    im = Image.new("RGB", UK, (24, 26, 30))
    d = ImageDraw.Draw(im)
    _status(d, gelap=True)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.text((80, 110), "Ratu Dapur 1978", font=_f(38), fill=(255, 255, 255), anchor="lm")
    if nomor:
        d.text((w - 40, 110), f"{nomor} / 30", font=_f(34, False), fill=(200, 200, 200), anchor="rm")
    fr = int(t * fps_gif)
    _tempel(im, stiker(nama, 640, fr), (w - 640) / 2, h * 0.24, _pop(t, 0.0, 0.3))
    d.rounded_rectangle((60, h - 190, w - 60, h - 100), 45, fill=(200, 40, 50))
    d.text((w / 2, h - 145), "Kirim stiker", font=_f(36), fill=(255, 255, 255), anchor="mm")
    return im


# ------------------------------------------------------------------ layar per shot
def _dur(kode):
    f0, f1 = W.S[kode]
    return (f1 - f0 + 1) / W.FPS


def isi_abah(kode, t):
    w, h = UK
    if kode == "2a":
        # foto beku dari kamera, lalu berubah jadi stiker (latar hilang, tepi putih muncul), lencana 48
        p = ASET / "melongo_foto.png"
        foto = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (720, 960), (220, 200, 170))
        foto = foto.resize((w, int(w * foto.size[1] / foto.size[0])), Image.LANCZOS)
        im = Image.new("RGB", UK, (24, 26, 30))
        d = ImageDraw.Draw(im)
        x = _mulus((t - 0.35) / 0.7)
        y0 = int((h - foto.size[1]) / 2)
        im.paste(foto, (0, y0))
        if x > 0:
            st = stiker("melongo", w)
            gelap = Image.new("RGB", UK, (24, 26, 30))
            gelap.paste(st, (0, int((h - w) / 2)), st)
            im = Image.blend(im, gelap, x)
        d = ImageDraw.Draw(im)
        _status(d, gelap=True)
        d.text((w / 2, 110), "Bikin Stiker", font=_f(38), fill=(255, 255, 255), anchor="mm")
        if t > 1.0:
            s = _pop(t, 1.0, 0.3)
            lap = Image.new("RGBA", (300, 120), (0, 0, 0, 0))
            ImageDraw.Draw(lap).rounded_rectangle((0, 0, 299, 119), 60, fill=(200, 40, 50))
            ImageDraw.Draw(lap).text((150, 60), "Stiker ke-48", font=_f(40), fill=(255, 255, 255), anchor="mm")
            _tempel(im, lap, w - 330, h - 300, s)
        return im
    if kode == "2b":
        im = Image.new("RGB", UK, (24, 26, 30))
        d = ImageDraw.Draw(im)
        _status(d, gelap=True)
        d.text((w / 2, 110), "Bikin Stiker", font=_f(38), fill=(255, 255, 255), anchor="mm")
        st = tulis_caption(stiker("melongo", w - 40), "Kaget, Bos.", (t - 0.5) / max(0.4, _dur("2b") - 1.2), 0.15)
        _tempel(im, st, 20, (h - w) / 2)
        d.rounded_rectangle((200, h - 270, w - 200, h - 200), 35, fill=(255, 210, 60))
        d.text((w / 2, h - 235), "48", font=_f(46), fill=(30, 30, 30), anchor="mm")
        return im
    if kode in ("5", "6a", "6b"):
        return grup_rt(t if kode == "5" else _dur("5") + t + 2)
    if kode == "7":
        return peringkat(t)
    if kode == "9a":
        return peringkat(t, geser=150 * _mulus(t / max(0.1, _dur("9a") - 0.2)), sorot=2 if t > 0.6 else None)
    if kode == "9b":
        return peringkat(t, geser=150, sorot=2, kedip=t)
    if kode == "10a":
        return paket_ratu(t, dibuat=(t - 0.4) / 0.4)
    if kode == "10b":
        x = _mulus(t / max(0.2, _dur("10b") * 0.8))
        n = int(round(2900 * x / 10) * 10)
        return paket_ratu(t, hitung=n)
    if kode == "11":
        return paket_ratu(t, geser=200 + 1100 * _mulus(t / max(0.2, _dur("11"))))
    if kode in ("12a", "12b"):
        return pratinjau("abah_teras", t + (0 if kode == "12a" else 3), nomor=1)
    if kode == "13":
        return pratinjau("abah_joget", t, nomor=2, fps_gif=8)
    if kode == "14":
        return pratinjau("abah_nangis", t, nomor=3, fps_gif=4)
    raise KeyError(kode)


def tiga_stiker(t):
    """Tiga stiker Abah berjajar; garis putus-putus dari tiap foto bertemu di satu titik: pintu dapur."""
    w, h = UK
    im = Image.new("RGB", UK, (250, 248, 242))
    d = ImageDraw.Draw(im)
    _bilah(d, "Ratu Dapur 1978", "30 stiker", warna=(200, 40, 50))
    titik = (w / 2, h - 230)
    for i, nama in enumerate(("abah_teras", "abah_joget", "abah_nangis")):
        s = _pop(t, 0.1 + i * 0.25)
        x = 25 + i * 225
        _tempel(im, stiker(nama, 220, 0), x, 330, s)
        if t > 1.0:
            a = _mulus((t - 1.0 - i * 0.15) / 0.6)
            sx, sy = x + 110, 560
            ex, ey = sx + (titik[0] - sx) * a, sy + (titik[1] - sy) * a
            n = 14
            for k in range(n):
                if k % 2:
                    continue
                p0 = (sx + (ex - sx) * k / n, sy + (ey - sy) * k / n)
                p1 = (sx + (ex - sx) * (k + 1) / n, sy + (ey - sy) * (k + 1) / n)
                d.line((p0, p1), fill=(214, 50, 40), width=7)
    if t > 1.7:
        s = _pop(t, 1.7, 0.3)
        lap = Image.new("RGBA", (420, 230), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lap)
        ld.rounded_rectangle((110, 0, 310, 160), 14, fill=(47, 90, 70))
        ld.rectangle((140, 20, 280, 160), fill=(255, 214, 140))
        ld.rounded_rectangle((20, 168, 400, 228), 30, fill=(214, 50, 40))
        ld.text((210, 198), "PINTU DAPUR", font=_f(40), fill=(255, 255, 255), anchor="mm")
        _tempel(im, lap, titik[0] - 210, titik[1] - 110, s)
    return im


def perbesar(t, zoom_akhir=4.2, dari=1.0, durasi=1.0, jari=True):
    """Foto stiker abah_nangis diperbesar ke pojok kiri bawah (ujung centong), dengan dua jari mencubit layar."""
    w, h = UK
    foto = _aset("abah_nangis_foto_0") if (ASET / "abah_nangis_foto_0.png").exists() else _aset("abah_nangis_0")
    foto = foto.convert("RGB")
    x = _mulus((t - 0.2) / durasi)
    z = dari + (zoom_akhir - dari) * x
    fw = foto.size[0]
    # titik fokus: pojok kiri bawah tempat ujung centong masuk ke foto
    fx, fy = fw * 0.16, fw * 0.8
    lebar_potong = fw / z
    tinggi_potong = lebar_potong * (h - 170) / w
    cx = fw / 2 + (fx - fw / 2) * x
    cy = fw / 2 + (fy - fw / 2) * x
    x0 = max(0, min(fw - lebar_potong, cx - lebar_potong / 2))
    y0 = max(0, min(fw - tinggi_potong, cy - tinggi_potong / 2)) if tinggi_potong < fw else (fw - tinggi_potong) / 2
    pot = foto.crop((int(x0), int(y0), int(x0 + lebar_potong), int(y0 + tinggi_potong)))
    im = Image.new("RGB", UK, (16, 16, 18))
    im.paste(pot.resize((w, h - 170), Image.LANCZOS), (0, 170))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, w, 170), fill=(16, 16, 18))
    _status(d, gelap=True)
    d.text((80, 110), "Foto", font=_f(40), fill=(255, 255, 255), anchor="lm")
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    if jari and 0.05 < t < durasi + 0.4:
        g = 60 + 200 * x
        for s in (-1, 1):
            px, py = w / 2 + s * g * 0.7, h * 0.55 + s * g * 0.5
            d.ellipse((px - 46, py - 46, px + 46, py + 46), fill=(255, 255, 255, 90), outline=(255, 255, 255, 180), width=4)
    return im


def isi_arga(kode, t):
    if kode == "17a":
        return tiga_stiker(t)
    if kode == "18a":
        return perbesar(t, zoom_akhir=2.6, durasi=_dur("18a") - 0.3)
    if kode == "18b":
        return perbesar(t + 9, zoom_akhir=4.2, dari=2.6, durasi=0.8, jari=False)
    raise KeyError(kode)


def layar_kunci_bunda(nyala=1.0, notif=0.0, konfeti=0.0):
    """HP Bunda: layar kunci dengan foto bunga melati, jam, lalu kartu notifikasi lomba."""
    w, h = UK
    im = Image.new("RGB", UK, (60, 90, 70))
    d = ImageDraw.Draw(im)
    rnd = random.Random(40)
    for _ in range(40):
        x, y = rnd.randrange(w), rnd.randrange(h)
        for k in range(5):
            a = k * 2 * math.pi / 5 + x
            r = 26
            d.ellipse((x + math.cos(a) * r - 18, y + math.sin(a) * r - 18, x + math.cos(a) * r + 18, y + math.sin(a) * r + 18), fill=(250, 248, 236))
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(246, 210, 90))
    im = im.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(im, "RGBA")
    d.text((w / 2, h * 0.2), "17.33", font=_f(150), fill=(255, 255, 255), anchor="mm")
    d.text((w / 2, h * 0.29), "Rabu, 23 Desember", font=_f(36, False), fill=(240, 240, 240), anchor="mm")
    if notif > 0:
        s = _pop(notif, 0.0, 0.35)
        lap = Image.new("RGBA", (w - 60, 330), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lap)
        ld.rounded_rectangle((0, 0, w - 61, 329), 34, fill=(255, 255, 255, 245))
        ld.rounded_rectangle((26, 26, 106, 106), 20, fill=(200, 40, 50))
        _mahkota(ld, 66, 72, 26)
        ld.text((126, 66), "Lomba Stiker RT 04", font=_f(30, False), fill=(120, 120, 120), anchor="lm")
        ld.text((30, 150), "Selamat!", font=_f(52), fill=(200, 40, 50), anchor="lm")
        ld.text((30, 215), "Paket Ratu Dapur 1978", font=_f(40), fill=(30, 30, 30), anchor="lm")
        ld.text((30, 270), "kini peringkat satu.", font=_f(40), fill=(30, 30, 30), anchor="lm")
        _celemek(ld, w - 140, 215, 54)
        _mahkota(ld, w - 140, 132, 34)
        _tempel(im, lap, 30, h * 0.4, s)
    if konfeti > 0:
        d = ImageDraw.Draw(im)
        rnd = random.Random(41)
        for k in range(70):
            x = rnd.uniform(0, w)
            y = (rnd.uniform(-h, 0) + konfeti * rnd.uniform(500, 900)) % (h + 100) - 50
            c = rnd.choice(((240, 80, 80), (255, 210, 60), (90, 170, 240), (120, 200, 110), (240, 140, 200)))
            a = rnd.uniform(0, 6) + konfeti * 4
            d.polygon([(x + math.cos(a) * 12, y + math.sin(a) * 6), (x - math.cos(a) * 12, y - math.sin(a) * 6),
                       (x - math.cos(a) * 12, y - math.sin(a) * 6 + 8), (x + math.cos(a) * 12, y + math.sin(a) * 6 + 8)], fill=c)
    if nyala < 1.0:
        im = Image.blend(Image.new("RGB", UK, (4, 4, 6)), im, max(0.0, nyala))
    return im


def isi_bunda(kode, t):
    if kode == "23a":
        return layar_diam("bunda_mati")
    if kode == "23b":
        return layar_kunci_bunda(nyala=_mulus(t / 0.25), notif=max(0.0, t - 0.35))
    if kode == "24":
        return layar_kunci_bunda(notif=t + 2, konfeti=max(0.0, t - 0.4))
    raise KeyError(kode)


ISI = {"abah": isi_abah, "arga": isi_arga, "bunda": isi_bunda}


def layar_diam(hp):
    """Gambar layar di luar shot layar hidup."""
    if hp == "abah":
        return peringkat(9.0, geser=150, sorot=2)
    if hp == "arga":
        return paket_ratu(5.0, geser=500)
    if hp == "nayla":
        return pratinjau("abah_joget", 2.0, nomor=2)
    if hp == "bunda_mati":
        return Image.new("RGB", UK, (6, 6, 8))
    if hp == "bunda":
        return layar_kunci_bunda(notif=3.0)
    raise KeyError(hp)


def gambar_frame(hp, f):
    for kode in SHOT_HP[hp]:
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
    keluar = Path(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa_2/uji_layar")
    keluar.mkdir(parents=True, exist_ok=True)
    for hp, daftar in SHOT_HP.items():
        for kode in daftar:
            f0, f1 = W.S[kode]
            gambar_frame(hp, (f0 + f1) // 2).save(keluar / f"{hp}_{kode}.png")
            gambar_frame(hp, f1).save(keluar / f"{hp}_{kode}_akhir.png")
