"""Wajah versi cerah untuk keluarga Arga (versi tokoh baru, contoh untuk disetujui Xb).

Gaya yang diambil (bukan disalin) dari acuan 3D balok: mata oval hitam mengilap dengan titik
cahaya putih, alis tipis melengkung, pipi merah muda lonjong, mulut garis lengkung kecil,
dan ekspresi tambahan: senang (mata ^^) dan khawatir (alis naik di tengah, setetes keringat).

Modul ini baru dan berdiri sendiri. arga/wajah.py dan tokoh/keluarga.py tidak diubah.
Tata letak gambar sama: PNG transparan 1024 persegi yang ditempel di depan kepala.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

UK = 1024
SS = 3

MATA = ["buka", "tutup", "kaget", "curiga", "senang", "sedih", "lirik_kiri", "lirik_kanan", "khawatir"]
MULUT = ["diam", "senyum", "buka", "a", "o", "lebar", "cemberut", "miring", "gelombang"]

HITAM = (14, 10, 10, 255)
COKLAT_MATA = (40, 26, 22, 255)
PUTIH = (255, 255, 255, 255)


def _kanvas():
    s = UK * SS
    return Image.new("RGBA", (s, s), (0, 0, 0, 0))


def _kecil(im):
    return im.resize((UK, UK), Image.LANCZOS)


def _p(x, y):
    return (x * UK * SS, y * UK * SS)


def _elips(d, cx, cy, rx, ry, isi):
    x0, y0 = _p(cx - rx, cy - ry)
    x1, y1 = _p(cx + rx, cy + ry)
    d.ellipse((x0, y0, x1, y1), fill=isi)


def _garis(d, titik, lebar, warna):
    pts = [_p(x, y) for x, y in titik]
    w = int(lebar * UK * SS)
    d.line(pts, fill=warna, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=warna)


def _busur(cx, cy, rx, ry, a0, a1, n=28):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]


def _mata_kilap(d, cx, cy, rx, ry, kecil=1.0):
    """Mata oval gelap mengilap: cokelat tua di bagian bawah, dua titik cahaya putih."""
    _elips(d, cx, cy, rx, ry, HITAM)
    _elips(d, cx, cy + ry * 0.5, rx * 0.5, ry * 0.3, COKLAT_MATA)
    _elips(d, cx, cy + ry * 0.3, rx * 0.8, ry * 0.5, HITAM[:3] + (170,))
    _elips(d, cx + rx * 0.3, cy - ry * 0.36, rx * 0.36 * kecil, ry * 0.27 * kecil, PUTIH)
    _elips(d, cx - rx * 0.32, cy + ry * 0.42, rx * 0.14 * kecil, ry * 0.1 * kecil, (255, 255, 255, 210))


def _tetes_keringat(d, cx, cy, besar=0.05):
    """Setetes keringat biru muda dengan kilap, ujung lancip di atas."""
    biru, tepi = (150, 206, 240, 255), (70, 130, 190, 255)
    r = besar * 0.55
    ujung = (cx, cy - besar * 1.25)
    kiri, kanan = (cx - r * 0.92, cy - r * 0.25), (cx + r * 0.92, cy - r * 0.25)
    for warna, k in ((tepi, 1.12), (biru, 1.0)):
        rr = r * k
        _elips(d, cx, cy, rx=rr, ry=rr, isi=warna)
        d.polygon([_p(cx, cy - besar * 1.25 * k + 0.004 * (k - 1)), _p(cx - rr * 0.93, cy - rr * 0.3),
                   _p(cx + rr * 0.93, cy - rr * 0.3)], fill=warna)
    _elips(d, cx - r * 0.35, cy - r * 0.1, r * 0.22, r * 0.34, (255, 255, 255, 230))


def mata(keadaan, gaya):
    im = _kanvas()
    d = ImageDraw.Draw(im)
    alis = gaya.get("alis", (40, 28, 22, 255))
    j, y = gaya.get("jarak", 0.155), gaya.get("y", 0.5)
    rx, ry = gaya.get("rx", 0.04), gaya.get("ry", 0.06)
    ta = gaya.get("tebal_alis", 0.011)
    for sisi in (-1, 1):
        cx = 0.5 + sisi * j
        # ---- mata
        if keadaan == "tutup":
            _garis(d, _busur(cx, y - 0.004, rx * 1.1, ry * 0.32, 15, 165), 0.012, HITAM)
        elif keadaan == "senang":
            _garis(d, _busur(cx, y + 0.022, rx * 1.15, ry * 0.62, 195, 345), 0.013, HITAM)
        elif keadaan == "kaget":
            _elips(d, cx, y, rx * 1.22 + 0.007, ry * 1.1 + 0.007, HITAM)
            _elips(d, cx, y, rx * 1.22, ry * 1.1, PUTIH)
            _elips(d, cx, y + ry * 0.05, rx * 0.46, ry * 0.4, HITAM)
            _elips(d, cx + rx * 0.14, y - ry * 0.1, rx * 0.15, ry * 0.11, PUTIH)
        else:
            ox = {"lirik_kiri": -rx * 0.45, "lirik_kanan": rx * 0.45}.get(keadaan, 0.0)
            k = 0.92 if keadaan == "khawatir" else 1.0
            _mata_kilap(d, cx + ox, y, rx * k, ry * k)
            if keadaan == "curiga":
                # kelopak atas datar menutup setengah mata
                x0, y0 = _p(cx - rx * 1.6, y - ry * 1.7)
                x1, y1 = _p(cx + rx * 1.6, y - ry * 0.05)
                d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 0))
                _garis(d, [(cx - rx * 1.2, y - ry * 0.05), (cx + rx * 1.2, y - ry * 0.05)], 0.011, HITAM)
            if keadaan == "sedih":
                d.polygon([_p(cx + rx * 1.6 * sisi, y - ry * 1.6), _p(cx - rx * 1.6 * sisi, y - ry * 1.6),
                           _p(cx + rx * 1.6 * sisi, y - ry * 0.15)], fill=(0, 0, 0, 0))
        # ---- alis: busur tipis, tinggi di atas mata
        ay = y - ry - 0.058
        lebar_alis = rx + 0.028
        if keadaan == "kaget":
            _garis(d, _busur(cx, ay - 0.03, lebar_alis, 0.024, 200, 340), ta, alis)
        elif keadaan == "curiga":
            _garis(d, [(cx - lebar_alis, ay + 0.012 + sisi * 0.008), (cx + lebar_alis, ay + 0.012 - sisi * 0.008)], ta, alis)
        elif keadaan in ("sedih", "khawatir"):
            # ujung dalam naik, ujung luar turun
            dalam = cx - sisi * lebar_alis
            luar = cx + sisi * lebar_alis
            _garis(d, [(luar, ay + 0.016), (cx, ay - 0.002), (dalam, ay - 0.026)], ta, alis)
        elif keadaan == "senang":
            _garis(d, _busur(cx, ay + 0.004, lebar_alis, 0.02, 205, 335), ta, alis)
        else:
            _garis(d, _busur(cx, ay + 0.01, lebar_alis, 0.018, 205, 335), ta, alis)
        # ---- bulu mata (Bunda, Kak Nayla)
        if gaya.get("bulu_mata") and keadaan not in ("tutup", "senang", "kaget", "curiga"):
            lx, ly = cx + sisi * rx * 0.9, y - ry * 0.62
            _garis(d, [(lx, ly), (lx + sisi * 0.024, ly - 0.02)], 0.009, HITAM)
            _garis(d, [(lx - sisi * 0.016, ly - 0.022), (lx - sisi * 0.004, ly - 0.044)], 0.008, HITAM)
        if gaya.get("bulu_mata") and keadaan in ("tutup", "senang"):
            lx = cx + sisi * rx * 1.12
            ly = y + (0.0 if keadaan == "tutup" else 0.012)
            _garis(d, [(lx, ly), (lx + sisi * 0.022, ly - 0.012)], 0.008, HITAM)
        if gaya.get("keriput") and keadaan not in ("kaget",):
            kx = cx + sisi * (rx + 0.035)
            _garis(d, [(kx, y + 0.004), (kx + sisi * 0.022, y - 0.006)], 0.005, gaya.get("warna_keriput", (160, 92, 56, 170)))
            _garis(d, [(kx, y + 0.024), (kx + sisi * 0.022, y + 0.03)], 0.005, gaya.get("warna_keriput", (160, 92, 56, 170)))
    if keadaan == "khawatir":
        _tetes_keringat(d, 0.5 + j + rx + 0.11, y - ry - 0.03, 0.05)
    return _kecil(im)


def mulut(keadaan, gaya):
    im = _kanvas()
    d = ImageDraw.Draw(im)
    garis = gaya.get("warna_mulut", (58, 24, 18, 255))
    dalam = (130, 42, 44, 255)
    lidah = (232, 116, 118, 255)
    cx, cy = 0.5, gaya.get("y_mulut", 0.675)
    w = gaya.get("lebar_mulut", 0.04)
    t = 0.01
    if keadaan == "diam":
        _garis(d, _busur(cx, cy - 0.01, w * 0.7, 0.012, 30, 150), t, garis)
    elif keadaan == "senyum":
        _garis(d, _busur(cx, cy - 0.016, w, 0.026, 15, 165), t, garis)
    elif keadaan == "cemberut":
        _garis(d, _busur(cx, cy + 0.016, w * 0.75, 0.017, 205, 335), t, garis)
    elif keadaan == "miring":
        _garis(d, [(cx - w * 0.7, cy + 0.004), (cx, cy - 0.002), (cx + w * 0.75, cy - 0.016)], t, garis)
    elif keadaan == "gelombang":
        n = 24
        pts = [(cx - w + 2 * w * i / n, cy + 0.008 * math.sin(i / n * 3 * math.pi)) for i in range(n + 1)]
        _garis(d, pts, t, garis)
    elif keadaan in ("buka", "a", "o"):
        rx, ry = {"buka": (w * 0.5, 0.026), "a": (w * 0.62, 0.038), "o": (w * 0.36, 0.034)}[keadaan]
        _elips(d, cx, cy, rx + 0.006, ry + 0.006, garis)
        _elips(d, cx, cy, rx, ry, dalam)
        _elips(d, cx, cy + ry * 0.5, rx * 0.62, ry * 0.42, lidah)
    elif keadaan == "lebar":
        ww = w * 1.3
        luar = [_p(x, y) for x, y in _busur(cx, cy - 0.014, ww + 0.006, 0.052, 0, 180)]
        d.polygon(luar, fill=garis)
        isi = [_p(x, y) for x, y in _busur(cx, cy - 0.012, ww, 0.046, 0, 180)]
        d.polygon(isi, fill=dalam)
        _elips(d, cx, cy + 0.02, ww * 0.5, 0.016, lidah)
        x0, y0 = _p(cx - ww * 0.86, cy - 0.012)
        x1, y1 = _p(cx + ww * 0.86, cy + 0.0)
        d.rectangle((x0, y0, x1, y1), fill=PUTIH)
    return _kecil(im)


def pipi(gaya):
    """Pipi lonjong merah muda. Warna penuh di seluruh kanvas, hanya alpha yang diburamkan,
    supaya tepinya tidak menggelap."""
    c = gaya.get("pipi", (247, 122, 104, 170))
    topeng = Image.new("L", (UK * SS, UK * SS), 0)
    d = ImageDraw.Draw(topeng)
    j = gaya.get("jarak", 0.155) + gaya.get("geser_pipi", 0.045)
    y = gaya.get("y", 0.5) + gaya.get("ry", 0.06) + 0.05
    for sisi in (-1, 1):
        _elips(d, 0.5 + sisi * j, y, 0.07, 0.036, c[3])
    topeng = topeng.filter(ImageFilter.GaussianBlur(UK * SS * 0.006))
    im = Image.new("RGBA", topeng.size, c[:3] + (0,))
    im.putalpha(topeng)
    return _kecil(im)


def buat_semua(folder, nama, gaya):
    """Simpan semua gambar wajah cerah ke folder/nama_*.png dan kembalikan daftar path."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    hasil = {"mata": {}, "mulut": {}}
    for k in MATA:
        p = folder / f"{nama}_mata_{k}.png"
        mata(k, gaya).save(p)
        hasil["mata"][k] = p
    for k in MULUT:
        p = folder / f"{nama}_mulut_{k}.png"
        mulut(k, gaya).save(p)
        hasil["mulut"][k] = p
    p = folder / f"{nama}_pipi.png"
    pipi(gaya).save(p)
    hasil["pipi"] = p
    return hasil
