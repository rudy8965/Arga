"""Isi layar HP di "Mukaku Jadi Stiker WA" Bagian 1, digambar sendiri dengan Pillow per frame.

Aplikasi chat di layar adalah buatan sendiri (bukan WhatsApp asli, tanpa logonya): bilah atas hijau tua dengan nama
grup, latar krem berbintik, gelembung putih (masuk) dan hijau muda (keluar), stiker bertepi putih. Gambar stiker
diambil dari aset/ (hasil stiker.py). Semua angka dan tulisan sesuai narasi: 3.000 kali, 47 stiker, stiker kedua,
ketiga dan keempat puluh, "Raja Stiker 1975".

Layar per HP:
  arga   chat grup kelas, pratinjau stiker, info paket stiker (shot 1a-6b, 16-23b)
  satpam grup "Satpam Siaga" di meja pos (7b)
  bunda  stiker di chat keluarga, Bunda salah pencet (14b)
  abah   galeri ikan cupang (15c), aplikasi pembuat stiker (26b), kamera lalu jepret (28b)

Pakai di adegan: frame_layar(hp, frame) -> path PNG, atau buat_semua(folder) untuk semua frame shot yang butuh.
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
UK = (720, 1520)          # piksel layar (rasio layar HP di benda.hp)
HIJAU = (24, 112, 92)
KREM = (236, 229, 216)
MASUK = (255, 255, 255)
KELUAR = (214, 245, 196)
WARNA_NAMA = [(200, 70, 60), (40, 110, 190), (150, 80, 170), (30, 140, 90), (210, 120, 20), (90, 90, 90)]

# shot yang layarnya hidup (gambar per frame) untuk tiap HP
SHOT_HP = {
    "arga": ["1a", "2a", "2b", "3", "5a", "5b", "6a", "6b", "16", "17", "18", "20a", "21", "23a", "23b"],
    "satpam": ["7b"],
    "bunda": ["14b"],
    "abah": ["15c", "26b", "28b"],
}


def _f(uk, tebal=True):
    return ImageFont.truetype(str(F_TEBAL if tebal else F_SEDANG), int(uk))


@lru_cache(maxsize=None)
def stiker(nama, ukuran=300, caption=None):
    p = ASET / f"{nama}.png"
    if p.exists():
        im = Image.open(p).convert("RGBA")
    else:   # pengganti sementara kalau aset belum dirender
        im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((30, 30, 570, 570), 60, fill=(250, 220, 160, 255), outline=(255, 255, 255, 255), width=24)
    im = im.resize((ukuran, ukuran), Image.LANCZOS)
    if caption:
        im = tulis_caption(im, caption)
    return im


def tulis_caption(im, teks, bagian=1.0):
    """Tulisan stiker putih bertepi hitam di bawah. bagian < 1: hanya sebagian huruf (muncul huruf demi huruf)."""
    im = im.copy()
    d = ImageDraw.Draw(im)
    w, h = im.size
    n = int(round(len(teks) * max(0.0, min(1.0, bagian))))
    if n <= 0:
        return im
    f = _f(h * 0.16)
    lebar = d.textlength(teks, font=f)
    x0 = w / 2 - lebar / 2
    d.text((x0, h * 0.86), teks[:n], font=f, fill=(255, 255, 255), anchor="lm", stroke_width=max(2, int(h * 0.016)), stroke_fill=(20, 20, 20))
    return im


def _pop(t, mulai, durasi=0.25):
    """Skala muncul dengan sedikit memantul: 0 -> 1,15 -> 1."""
    x = (t - mulai) / durasi
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1.15 * math.sin(x * math.pi * 0.62) / math.sin(math.pi * 0.62) if x < 0.7 else 1.15 - 0.15 * (x - 0.7) / 0.3


# ------------------------------------------------------------------ kerangka aplikasi chat
def _status(d, jam="07.12", gelap=False):
    w = UK[0]
    c = (255, 255, 255) if not gelap else (230, 230, 230)
    d.text((28, 26), jam, font=_f(30, False), fill=c, anchor="lm")
    for i in range(4):
        d.rectangle((w - 150 + i * 14, 34 - i * 5, w - 142 + i * 14, 40), fill=c)
    d.rounded_rectangle((w - 84, 16, w - 34, 38), 5, outline=c, width=3)
    d.rectangle((w - 80, 20, w - 50, 34), fill=c)


def _kerangka(judul, sub, warna=HIJAU, jam="07.12", seed=1):
    w, h = UK
    im = Image.new("RGB", UK, KREM)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(170, h)
        r = rnd.choice((3, 4, 6))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(222, 212, 196), width=2)
    d.rectangle((0, 0, w, 170), fill=warna)
    _status(d, jam)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.ellipse((76, 74, 146, 144), fill=(250, 214, 120))
    d.text((111, 109), judul[:1], font=_f(40), fill=warna, anchor="mm")
    d.text((166, 92), judul, font=_f(40), fill=(255, 255, 255), anchor="lm")
    d.text((166, 134), sub, font=_f(26, False), fill=(214, 236, 228), anchor="lm")
    # bilah ketik di bawah
    d.rounded_rectangle((20, h - 110, w - 120, h - 30), 40, fill=(255, 255, 255))
    d.text((60, h - 70), "Ketik pesan", font=_f(30, False), fill=(160, 160, 160), anchor="lm")
    d.ellipse((w - 100, h - 110, w - 20, h - 30), fill=warna)
    return im


class Obrolan:
    """Daftar pesan yang digambar dari bawah ke atas (pesan terbaru di bawah, seperti aplikasi chat)."""

    def __init__(self, judul, sub, warna=HIJAU, jam="07.12", seed=1):
        self.judul, self.sub, self.warna, self.jam, self.seed = judul, sub, warna, jam, seed
        self.pesan = []    # (waktu muncul, jenis, isi, pengirim, keluar)

    def teks(self, t, isi, siapa=None, keluar=False):
        self.pesan.append((t, "teks", isi, siapa, keluar))
        return self

    def stiker(self, t, nama, siapa=None, keluar=False, caption=None, ukuran=300):
        self.pesan.append((t, "stiker", (nama, caption, ukuran), siapa, keluar))
        return self

    def gambar(self, t, geser=0.0):
        im = _kerangka(self.judul, self.sub, self.warna, self.jam, self.seed)
        d = ImageDraw.Draw(im)
        w, h = UK
        y = h - 140 + geser
        for i, (tm, jenis, isi, siapa, keluar) in enumerate(reversed(self.pesan)):
            s = _pop(t, tm)
            if s <= 0:
                continue
            if jenis == "teks":
                f = _f(34, False)
                baris = _bungkus(d, isi, f, w * 0.62)
                tinggi = 46 * len(baris) + (44 if siapa else 0) + 30
                lebar = max(d.textlength(b, font=f) for b in baris) + 60
                if siapa:
                    lebar = max(lebar, d.textlength(siapa, font=_f(28)) + 60)
                y -= tinggi + 18
                x0 = w - 30 - lebar if keluar else 30
                kotak = Image.new("RGBA", (int(lebar), int(tinggi)), (0, 0, 0, 0))
                kd = ImageDraw.Draw(kotak)
                kd.rounded_rectangle((0, 0, lebar - 1, tinggi - 1), 22, fill=(KELUAR if keluar else MASUK) + (255,))
                yy = 16
                if siapa:
                    kd.text((26, yy + 16), siapa, font=_f(28), fill=WARNA_NAMA[hash(siapa) % len(WARNA_NAMA)], anchor="lm")
                    yy += 44
                for b in baris:
                    kd.text((26, yy + 20), b, font=f, fill=(30, 30, 30), anchor="lm")
                    yy += 46
                kd.text((lebar - 20, tinggi - 16), "07.1" + str(i % 10), font=_f(20, False), fill=(140, 140, 140), anchor="rm")
                _tempel(im, kotak, x0, y, s)
            else:
                nama, caption, ukuran = isi
                st = stiker(nama, ukuran, caption)
                tinggi = ukuran + (40 if siapa else 0)
                y -= tinggi + 22
                x0 = w - 40 - ukuran if keluar else 40
                if siapa:
                    d.rounded_rectangle((x0, y - 6, x0 + d.textlength(siapa, font=_f(26)) + 30, y + 34), 14, fill=(255, 255, 255))
                    d.text((x0 + 15, y + 14), siapa, font=_f(26), fill=WARNA_NAMA[hash(siapa) % len(WARNA_NAMA)], anchor="lm")
                _tempel(im, st, x0, y + (40 if siapa else 0), s)
            if y < 170:
                break
        # bilah atas digambar ulang supaya pesan yang naik tertutup
        atas = _kerangka(self.judul, self.sub, self.warna, self.jam, self.seed).crop((0, 0, w, 170))
        im.paste(atas, (0, 0))
        return im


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


def _tempel(im, lap, x, y, s):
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


# ------------------------------------------------------------------ pratinjau stiker dan paket stiker
NAMA_PAKET = "Warga Kocak"
CAPTION = {"arga_tidur": "Otw, Bos.", "nayla_nangis": "Gpp kok", "bunda_tidur": "Bentar ya", "rt_kepeleset": "Siap meluncur"}


def pratinjau(nama, t=1.0, caption_bagian=1.0, nomor=None):
    """Stiker besar di layar gelap (ketuk stiker -> pratinjau), dengan nomor urut di paket."""
    w, h = UK
    im = Image.new("RGB", UK, (24, 26, 30))
    d = ImageDraw.Draw(im)
    _status(d, "16.48", gelap=True)
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.text((80, 110), NAMA_PAKET, font=_f(38), fill=(255, 255, 255), anchor="lm")
    if nomor:
        d.text((w - 40, 110), f"{nomor} / 47", font=_f(34, False), fill=(200, 200, 200), anchor="rm")
    st = stiker(nama, 620)
    st = tulis_caption(st, CAPTION[nama], caption_bagian)
    _tempel(im, st, (w - 620) / 2, h * 0.27, _pop(t, 0.0, 0.3))
    d.rounded_rectangle((60, h - 190, w - 60, h - 100), 45, fill=HIJAU)
    d.text((w / 2, h - 145), "Tambah ke Favorit", font=_f(36), fill=(255, 255, 255), anchor="mm")
    return im


def _daftar_paket():
    """47 stiker: empat yang dirender ditambah variasi warna latar dan tulisan (gambar kecil di daftar)."""
    dasar = ["arga_tidur", "nayla_nangis", "bunda_tidur"] + ["rt_kepeleset"]
    isi = []
    for i in range(47):
        if i == 0:
            isi.append("arga_tidur")
        elif i == 1:
            isi.append("nayla_nangis")
        elif i == 2:
            isi.append("bunda_tidur")
        elif i == 39:
            isi.append("rt_kepeleset")
        else:
            isi.append(dasar[(i * 7) % 4])
    return isi


def paket(t, geser=0.0, sorot=None, pembuat_kilau=0.0):
    """Halaman info paket stiker: judul, '47 stiker', kisi stiker 4 kolom, nama pembuat di paling bawah.
    geser = piksel gulir ke bawah (0 = paling atas)."""
    w, h = UK
    tinggi_isi = 2500
    kanvas = Image.new("RGB", (w, tinggi_isi), (250, 250, 248))
    d = ImageDraw.Draw(kanvas)
    d.rounded_rectangle((40, 40, 220, 220), 30, fill=(250, 214, 120))
    _tempel(kanvas, stiker("arga_tidur", 170), 45, 45, 1.0)
    d.text((250, 95), NAMA_PAKET, font=_f(52), fill=(30, 30, 30), anchor="lm")
    d.text((250, 160), "47 stiker", font=_f(40), fill=(214, 60, 40), anchor="lm")
    d.line((40, 260, w - 40, 260), fill=(220, 220, 220), width=3)
    sel = (w - 80) // 4
    for i, nama in enumerate(_daftar_paket()):
        r, c = divmod(i, 4)
        x, y = 40 + c * sel, 290 + r * sel
        if sorot == i + 1:
            d.rounded_rectangle((x + 4, y + 4, x + sel - 4, y + sel - 4), 20, outline=(214, 60, 40), width=8)
        _tempel(kanvas, stiker(nama, sel - 24), x + 12, y + 12, 1.0)
        d.text((x + sel - 14, y + sel - 14), str(i + 1), font=_f(24), fill=(120, 120, 120), anchor="rb")
    yb = 290 + 12 * sel + 40
    d.line((40, yb, w - 40, yb), fill=(220, 220, 220), width=3)
    d.text((40, yb + 60), "Pembuat paket:", font=_f(36, False), fill=(110, 110, 110), anchor="lm")
    _mahkota(d, 60, yb + 140, 46)
    d.text((130, yb + 140), "Raja Stiker 1975", font=_f(56), fill=(30, 30, 30), anchor="lm")
    if pembuat_kilau > 0:
        for k in range(6):
            a = k * math.pi / 3 + pembuat_kilau * 2
            cx, cy = 300 + math.cos(a) * 260, yb + 140 + math.sin(a) * 60
            r = 10 + 8 * math.sin(pembuat_kilau * 6 + k)
            d.polygon([(cx, cy - r * 2), (cx + r * 0.5, cy), (cx, cy + r * 2), (cx - r * 0.5, cy)], fill=(255, 210, 60))
            d.polygon([(cx - r * 2, cy), (cx, cy + r * 0.5), (cx + r * 2, cy), (cx, cy - r * 0.5)], fill=(255, 210, 60))
    d.text((40, yb + 240), "Dibuat dengan aplikasi Bikin Stiker", font=_f(28, False), fill=(150, 150, 150), anchor="lm")
    im = Image.new("RGB", UK, (250, 250, 248))
    gmax = tinggi_isi - (h - 170)
    g = int(max(0, min(gmax, geser)))
    im.paste(kanvas.crop((0, g, w, g + h - 170)), (0, 170))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 170), fill=HIJAU)
    _status(d, "16.48")
    d.line((30, 110, 50, 92, 50, 128, 30, 110), fill=(255, 255, 255), width=5)
    d.text((80, 110), "Info paket stiker", font=_f(40), fill=(255, 255, 255), anchor="lm")
    return im, gmax


def _mahkota(d, cx, cy, r):
    d.polygon([(cx - r, cy + r * 0.6), (cx - r, cy - r * 0.4), (cx - r * 0.5, cy + r * 0.05), (cx, cy - r * 0.7),
               (cx + r * 0.5, cy + r * 0.05), (cx + r, cy - r * 0.4), (cx + r, cy + r * 0.6)], fill=(250, 196, 30), outline=(170, 120, 10))
    for dx in (-r, 0, r):
        d.ellipse((cx + dx - 6, cy - r * (0.4 if dx else 0.7) - 6, cx + dx + 6, cy - r * (0.4 if dx else 0.7) + 6), fill=(220, 50, 50))


# ------------------------------------------------------------------ layar per shot
def _dur(kode):
    f0, f1 = W.S[kode]
    return (f1 - f0 + 1) / W.FPS


def _grup_kelas(sampai_detik=99):
    o = Obrolan("XII IPA 2", "36 anggota", seed=2)
    o.teks(-5, "Besok upacara pake topi ya", "Ketua Kelas")
    o.teks(-4, "Siap", "Dimas")
    return o


def isi_arga(kode, t):
    if kode == "1a":
        o = _grup_kelas()
        o.teks(-3, "Gaes liat deh", "Dimas")
        o.stiker(0.3, "arga_tidur", "Raka", caption="Otw, Bos.")
        o.stiker(1.3, "arga_tidur", "Sinta", caption="Otw, Bos.", ukuran=220)
        o.stiker(2.2, "arga_tidur", "Bima", caption="Otw, Bos.", ukuran=220)
        im = o.gambar(t)
        d = ImageDraw.Draw(im)
        if t > 2.8:
            a = min(1.0, (t - 2.8) / 0.3)
            d.rounded_rectangle((110, 200, UK[0] - 110, 290), 45, fill=(40, 40, 40))
            d.text((UK[0] / 2, 245), "Dipakai 3.000 kali", font=_f(38), fill=(255, 210, 60) if a > 0.5 else (200, 200, 200), anchor="mm")
        return im
    if kode in ("2a", "2b"):
        return pratinjau("arga_tidur", t + 1.0, 1.0)
    if kode == "3":
        return pratinjau("arga_tidur", 1.0, (t - 0.9) / 1.2)
    if kode in ("5a", "5b"):
        o = _grup_kelas()
        o.teks(-3, "Sapa yg piket?", "Dimas")
        o.teks(0.2 if kode == "5a" else -1, "PR fisika udah?", "Ketua Kelas")
        if kode == "5b":
            o.stiker(0.15, "arga_tidur", "Raka", caption="Otw, Bos.", ukuran=260)
        return o.gambar(t)
    if kode in ("6a", "6b"):
        o = Obrolan("Kas XII IPA 2", "Bendahara: Sinta", warna=(40, 96, 140), seed=3)
        o.teks(-3, "Kas minggu ini 5 ribu ya", "Sinta")
        o.teks(0.15 if kode == "6a" else -1, "Uang kas belum bayar 5 orang", "Sinta")
        if kode == "6b":
            for i, siapa in enumerate(("Dimas", "Bima", "Raka")):
                o.stiker(0.1 + i * 0.35, "arga_tidur", siapa, caption="Otw, Bos.", ukuran=240)
        return o.gambar(t)
    if kode == "16":
        o = _grup_kelas()
        o.stiker(-2, "arga_tidur", "Raka", caption="Otw, Bos.")
        im = o.gambar(9)
        d = ImageDraw.Draw(im, "RGBA")
        if t > 0.5:   # tekan lama pada stiker: riak, lalu lembar bawah muncul
            r = min(80, (t - 0.5) * 220)
            d.ellipse((190 - r, UK[1] - 380 - r, 190 + r, UK[1] - 380 + r), fill=(255, 255, 255, 90))
        if t > 1.0:
            x = min(1.0, (t - 1.0) / 0.3)
            y0 = UK[1] - int(420 * x)
            d.rectangle((0, 0, UK[0], UK[1]), fill=(0, 0, 0, int(90 * x)))
            d.rounded_rectangle((0, y0, UK[0], UK[1] + 40), 40, fill=(255, 255, 255, 255))
            d.text((50, y0 + 70), "Stiker dari paket:", font=_f(30, False), fill=(120, 120, 120), anchor="lm")
            d.text((50, y0 + 130), NAMA_PAKET, font=_f(46), fill=(30, 30, 30), anchor="lm")
            d.rounded_rectangle((50, y0 + 200, UK[0] - 50, y0 + 290), 45, fill=HIJAU)
            d.text((UK[0] / 2, y0 + 245), "Lihat info paket", font=_f(36), fill=(255, 255, 255), anchor="mm")
            if t > 1.6:
                r = min(70, (t - 1.6) * 260)
                d.ellipse((UK[0] / 2 - r, y0 + 245 - r, UK[0] / 2 + r, y0 + 245 + r), fill=(255, 255, 255, 110))
        return im
    if kode == "17":
        im, gmax = paket(t)
        g = 260 * _mulus(min(1.0, t / max(0.1, _dur("17") - 0.3)))
        im, _ = paket(t, geser=g)
        d = ImageDraw.Draw(im)
        if t > 1.4:
            d.rounded_rectangle((UK[0] - 300, 190, UK[0] - 30, 270), 40, fill=(214, 60, 40))
            d.text((UK[0] - 165, 230), "47 stiker!", font=_f(40), fill=(255, 255, 255), anchor="mm")
        return im
    if kode == "18":
        return pratinjau("nayla_nangis", t, 1.0, nomor=2)
    if kode == "20a":
        return pratinjau("bunda_tidur", t, 1.0, nomor=3)
    if kode == "21":
        return pratinjau("rt_kepeleset", t, 1.0, nomor=40)
    if kode == "23a":
        _, gmax = paket(0)
        x = _mulus(min(1.0, t / max(0.1, _dur("23a") - 0.2)))
        im, _ = paket(t, geser=300 + (gmax - 300) * (1 - (1 - x) ** 3))
        return im
    if kode == "23b":
        _, gmax = paket(0)
        im, _ = paket(t, geser=gmax, pembuat_kilau=t)
        return im
    raise KeyError(kode)


def _mulus(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def isi_satpam(kode, t):
    o = Obrolan("Satpam Siaga", "7 anggota", warna=(52, 70, 110), jam="06.45", seed=4)
    o.teks(-5, "Gerbang aman, Ndan", "Pak Joko")
    o.teks(-3, "Siap. Jangan lupa absen", "Komandan")
    o.stiker(0.4, "arga_tidur", "Pak Udin", caption="Otw, Bos.", ukuran=300)
    return o.gambar(t)


def isi_bunda(kode, t):
    o = Obrolan("Keluarga Besar", "Pakde, Bude, 54 anggota", warna=(120, 70, 130), jam="16.30", seed=5)
    o.teks(-4, "Selamat sore semua", "Bude Ratna")
    o.stiker(-3, "arga_tidur", "Tante Wulan", caption="Otw, Bos.", ukuran=300)
    im = o.gambar(9)
    d = ImageDraw.Draw(im, "RGBA")
    # menu muncul, Bunda menekan tombol yang salah berkali-kali (riak di "Hapus" dan "Teruskan")
    if t > 0.3:
        y0 = UK[1] - 520
        d.rectangle((0, 0, UK[0], UK[1]), fill=(0, 0, 0, 80))
        d.rounded_rectangle((60, y0, UK[0] - 60, y0 + 380), 30, fill=(255, 255, 255, 255))
        for i, s in enumerate(("Teruskan", "Hapus", "Laporkan", "Simpan stiker")):
            d.text((110, y0 + 60 + i * 88), s, font=_f(40, False), fill=(40, 40, 40), anchor="lm")
        for j, (tt, i) in enumerate(((0.8, 1), (1.3, 0), (1.8, 1), (2.2, 2))):
            if t > tt:
                r = min(70, (t - tt) * 300)
                d.ellipse((260 - r, y0 + 60 + i * 88 - r, 260 + r, y0 + 60 + i * 88 + r), fill=(120, 70, 130, 70))
    return im


def _galeri(t, geser):
    w, h = UK
    im = Image.new("RGB", UK, (16, 16, 18))
    d = ImageDraw.Draw(im)
    sel = w // 3
    rnd = random.Random(9)
    warna = [(214, 52, 44), (240, 160, 32), (107, 63, 208), (32, 160, 160), (47, 102, 232), (230, 90, 140)]
    for i in range(60):
        r, c = divmod(i, 3)
        x, y = c * sel, 170 + r * sel - geser
        if y > h or y + sel < 170:
            continue
        lat = (rnd.randint(170, 220), rnd.randint(200, 240), rnd.randint(220, 250))
        d.rectangle((x + 3, y + 3, x + sel - 3, y + sel - 3), fill=lat)
        _ikan(d, x + sel / 2, y + sel / 2, sel * 0.32, warna[i % len(warna)], i)
    d.rectangle((0, 0, w, 170), fill=(16, 16, 18))
    _status(d, "16.40", gelap=True)
    d.text((40, 115), "Galeri", font=_f(46), fill=(255, 255, 255), anchor="lm")
    d.text((w - 40, 115), "4.812 foto", font=_f(30, False), fill=(180, 180, 180), anchor="rm")
    if t > 0.2:
        d.rounded_rectangle((90, h - 150, w - 90, h - 70), 40, fill=(200, 40, 40))
        d.text((w / 2, h - 110), "Memori penuh!", font=_f(38), fill=(255, 255, 255), anchor="mm")
    return im


def _ikan(d, cx, cy, s, warna, acak):
    """Ikan cupang kartun: badan lonjong, sirip ekor lebar berkibar, sirip punggung dan perut."""
    arah = 1 if acak % 2 else -1
    ekor = [(cx - arah * s * 0.4, cy), (cx - arah * s * 1.25, cy - s * 0.75), (cx - arah * s * 1.4, cy), (cx - arah * s * 1.25, cy + s * 0.8)]
    gelap = tuple(int(v * 0.75) for v in warna)
    d.polygon(ekor, fill=gelap)
    d.polygon([(cx - arah * s * 0.4, cy - s * 0.2), (cx + arah * s * 0.1, cy - s * 0.75), (cx + arah * s * 0.3, cy - s * 0.25)], fill=gelap)
    d.polygon([(cx - arah * s * 0.4, cy + s * 0.2), (cx + arah * s * 0.05, cy + s * 0.8), (cx + arah * s * 0.3, cy + s * 0.25)], fill=gelap)
    d.ellipse((cx - s * 0.6, cy - s * 0.3, cx + s * 0.6, cy + s * 0.3), fill=warna)
    d.ellipse((cx + arah * s * 0.35 - 6, cy - 9, cx + arah * s * 0.35 + 6, cy + 3), fill=(15, 15, 15))


def isi_abah(kode, t):
    if kode == "15c":
        return _galeri(t, geser=t * 900)
    if kode == "26b":
        w, h = UK
        im = Image.new("RGB", UK, (250, 250, 248))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 170), fill=(196, 120, 30))
        _status(d, "17.05")
        d.text((40, 110), "Bikin Stiker", font=_f(42), fill=(255, 255, 255), anchor="lm")
        d.text((40, 230), "Paket: " + NAMA_PAKET + " (47)", font=_f(34), fill=(60, 60, 60), anchor="lm")
        for i, n in enumerate(("arga_tidur", "nayla_nangis", "bunda_tidur", "rt_kepeleset")):
            _tempel(im, stiker(n, 150), 40 + i * 165, 280, 1.0)
        d.rounded_rectangle((40, 470, w - 40, 560), 20, fill=(240, 236, 226))
        ketik = "Paket baru: Keluarga Kocak"
        n = int(min(len(ketik), max(0, t * 16)))
        d.text((60, 515), ketik[:n] + ("|" if int(t * 3) % 2 else ""), font=_f(36, False), fill=(30, 30, 30), anchor="lm")
        # papan ketik
        d.rectangle((0, h - 560, w, h), fill=(214, 218, 222))
        rnd = random.Random(int(t * 15))
        for r, baris in enumerate(("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")):
            for c, ch in enumerate(baris):
                x = 18 + c * 70 + r * 35
                y = h - 520 + r * 120
                tekan = rnd.random() < 0.06
                d.rounded_rectangle((x, y, x + 60, y + 100), 10, fill=(170, 176, 184) if tekan else (255, 255, 255))
                d.text((x + 30, y + 50), ch, font=_f(36, False), fill=(30, 30, 30), anchor="mm")
        return im
    if kode == "28b":
        return kamera_abah(t)
    raise KeyError(kode)


def kamera_abah(t):
    """Kamera HP Abah: foto Arga dan Kak Nayla melongo, tombol jepret, kilat putih, lalu foto membeku dan
    berubah jadi stiker baru (tepi putih) dengan tulisan 'Stiker ke-48 ditambahkan'."""
    w, h = UK
    im = Image.new("RGB", UK, (10, 10, 12))
    d = ImageDraw.Draw(im)
    p = ASET / "foto_melongo.png"
    foto = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (720, 1280), (200, 170, 120))
    foto = foto.resize((w, int(w * foto.size[1] / foto.size[0])), Image.LANCZOS)
    tj = (W.JEPRET - W.S["28b"][0]) / W.FPS
    if t < tj + 0.6:
        im.paste(foto, (0, 150))
        d.rectangle((0, 0, w, 150), fill=(10, 10, 12))
        _status(d, "17.06", gelap=True)
        d.text((w / 2, 110), "FOTO", font=_f(34), fill=(255, 210, 60), anchor="mm")
        for gx in (w / 3, 2 * w / 3):
            d.line((gx, 150, gx, 150 + foto.size[1]), fill=(255, 255, 255), width=1)
        d.ellipse((w / 2 - 70, h - 170, w / 2 + 70, h - 30), outline=(255, 255, 255), width=10)
        tekan = tj - 0.15 < t < tj + 0.1
        d.ellipse((w / 2 - 54, h - 154, w / 2 + 54, h - 46), fill=(200, 200, 200) if tekan else (255, 255, 255))
        if t >= tj:
            a = max(0.0, 1.0 - (t - tj) / 0.5)
            im = Image.blend(im, Image.new("RGB", UK, (255, 255, 255)), a)
        return im
    # foto jadi stiker baru
    x = _mulus((t - tj - 0.6) / 0.5)
    im = Image.new("RGB", UK, (24, 26, 30))
    d = ImageDraw.Draw(im)
    _status(d, "17.06", gelap=True)
    kecil = foto.crop((0, int(foto.size[1] * 0.2), w, int(foto.size[1] * 0.72)))
    lebar = int(w * (1.0 - 0.18 * x))
    kecil = kecil.resize((lebar, int(lebar * kecil.size[1] / kecil.size[0])), Image.LANCZOS)
    tepi = int(18 * x)
    bingkai = Image.new("RGB", (kecil.size[0] + tepi * 2, kecil.size[1] + tepi * 2), (255, 255, 255))
    bingkai.paste(kecil, (tepi, tepi))
    bingkai = bingkai.rotate(-6 * x, expand=True, fillcolor=(24, 26, 30))
    im.paste(bingkai, (int((w - bingkai.size[0]) / 2), int(h * 0.26)))
    if x > 0.6:
        d.rounded_rectangle((60, h - 260, w - 60, h - 160), 50, fill=HIJAU)
        d.text((w / 2, h - 210), "Stiker ke-48 ditambahkan", font=_f(36), fill=(255, 255, 255), anchor="mm")
    return im


def layar_kunci():
    """Layar terkunci HP Abah: gelap, jam besar, foto ikan cupang samar (dipakai di luar shot layar hidup)."""
    w, h = UK
    im = Image.new("RGB", UK, (14, 16, 24))
    d = ImageDraw.Draw(im)
    _ikan(d, w / 2, h * 0.62, w * 0.3, (60, 70, 140), 1)
    im = Image.blend(im, Image.new("RGB", UK, (14, 16, 24)), 0.55)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h * 0.22), "17.05", font=_f(150), fill=(200, 205, 215), anchor="mm")
    return im


ISI = {"arga": isi_arga, "satpam": isi_satpam, "bunda": isi_bunda, "abah": isi_abah}


def gambar_frame(hp, f):
    """Gambar layar HP hp di frame video f (hanya untuk frame di dalam shot SHOT_HP[hp])."""
    for kode in SHOT_HP[hp]:
        f0, f1 = W.S[kode]
        if f0 <= f <= f1:
            return ISI[hp](kode, (f - f0) / W.FPS)
    return None


def buat_semua(folder, hp=None, dari=1, sampai=None, langkah=1):
    """Tulis PNG layar per frame ke folder/layar_<hp>/<frame>.png untuk frame shot yang butuh.
    Frame di antara langkah memakai gambar terdekat (supaya cepat saat pratinjau)."""
    folder = Path(folder)
    sampai = sampai or W.AKHIR
    hasil = {}
    for nama in ([hp] if hp else SHOT_HP):
        d = folder / f"layar_{nama}"
        d.mkdir(parents=True, exist_ok=True)
        for kode in SHOT_HP[nama]:
            f0, f1 = W.S[kode]
            for f in range(max(f0, dari), min(f1, sampai) + 1):
                p = d / f"{f:04d}.png"
                if not p.exists():
                    gambar_frame(nama, f - (f - f0) % langkah).save(p)
        hasil[nama] = d
    return hasil


if __name__ == "__main__":
    import sys
    keluar = Path(sys.argv[1] if len(sys.argv) > 1 else "build/stiker_wa/uji_layar")
    keluar.mkdir(parents=True, exist_ok=True)
    for hp, daftar in SHOT_HP.items():
        for kode in daftar:
            f0, f1 = W.S[kode]
            gambar_frame(hp, (f0 + f1) // 2).save(keluar / f"{hp}_{kode}.png")
            gambar_frame(hp, f1).save(keluar / f"{hp}_{kode}_akhir.png")
