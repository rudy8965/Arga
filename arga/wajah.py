"""Gambar wajah gaya mainan dengan Pillow: mata, alis, mulut dan pipi dibuat terpisah
supaya bisa diganti per frame (berkedip, bicara, kaget, curiga).

Setiap tokoh memberi `gaya` sendiri (jarak mata, ukuran, warna alis, keriput),
jadi wajah tiap tokoh tetap buatan baru.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

UK = 1024          # ukuran akhir tekstur
SS = 3             # supersampling untuk tepi halus

MATA = ["buka", "tutup", "kaget", "curiga", "senang", "sedih", "lirik_kiri", "lirik_kanan"]
MULUT = ["diam", "senyum", "buka", "a", "o", "lebar", "cemberut", "miring"]


def _kanvas():
    s = UK * SS
    return Image.new("RGBA", (s, s), (0, 0, 0, 0))


def _kecil(im):
    return im.resize((UK, UK), Image.LANCZOS)


def _p(x, y):
    """koordinat 0..1 -> piksel kanvas besar."""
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


def _busur(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]


def mata(keadaan, gaya):
    """Mata + alis. gaya: jarak, y, rx, ry, alis (hex), tebal_alis, keriput (bool)."""
    im = _kanvas()
    d = ImageDraw.Draw(im)
    hitam = gaya.get("warna_mata", (24, 18, 16, 255))
    alis = gaya.get("alis", (40, 28, 22, 255))
    j, y = gaya.get("jarak", 0.17), gaya.get("y", 0.47)
    rx, ry = gaya.get("rx", 0.052), gaya.get("ry", 0.07)
    ta = gaya.get("tebal_alis", 0.016)
    for sisi in (-1, 1):
        cx = 0.5 + sisi * j
        # alis
        naik, miring = 0.0, gaya.get("miring_alis", 0.0)
        if keadaan == "kaget":
            naik = 0.055
        elif keadaan == "curiga":
            naik, miring = -0.02, 0.025
        elif keadaan == "sedih":
            naik, miring = 0.01, -0.03
        ay = y - ry - 0.065 - naik
        # mata
        if keadaan in ("tutup",):
            _garis(d, _busur(cx, y + 0.005, rx * 1.05, ry * 0.35, 10, 170), 0.014, hitam)
        elif keadaan == "senang":
            _garis(d, _busur(cx, y + 0.02, rx * 1.05, ry * 0.6, 190, 350), 0.016, hitam)
        else:
            k = 1.25 if keadaan == "kaget" else 1.0
            ox = {"lirik_kiri": -0.025, "lirik_kanan": 0.025}.get(keadaan, 0.0)
            if keadaan == "kaget":
                # mata bulat putih dengan bola mata kecil
                _elips(d, cx, y, rx * 1.25 + 0.008, ry * 1.12 + 0.008, hitam)
                _elips(d, cx, y, rx * 1.25, ry * 1.12, (255, 255, 255, 255))
                _elips(d, cx, y + ry * 0.1, rx * 0.5, ry * 0.42, hitam)
                _elips(d, cx + rx * 0.15, y - ry * 0.08, rx * 0.16, ry * 0.12, (255, 255, 255, 255))
            else:
                _elips(d, cx + ox, y, rx, ry, hitam)
            if keadaan != "kaget":
                # kilau
                _elips(d, cx + ox + rx * 0.28, y - ry * 0.38, rx * 0.32, ry * 0.26, (255, 255, 255, 255))
                _elips(d, cx + ox - rx * 0.3, y + ry * 0.4, rx * 0.12, ry * 0.09, (255, 255, 255, 200))
            if keadaan == "curiga":
                # kelopak atas datar menutup setengah mata
                kulit = gaya["kulit_rgb"]
                x0, y0 = _p(cx - rx * 1.4, y - ry * 1.6)
                x1, y1 = _p(cx + rx * 1.4, y - ry * 0.1)
                d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 0))
                _garis(d, [(cx - rx * 1.15, y - ry * 0.1), (cx + rx * 1.15, y - ry * 0.1)], 0.013, hitam)
            if keadaan == "sedih":
                kulit = gaya["kulit_rgb"]
                d.polygon([_p(cx - rx * 1.5 * sisi, y - ry * 1.5), _p(cx + rx * 1.5 * sisi, y - ry * 1.5),
                           _p(cx - rx * 1.5 * sisi, y - ry * 0.2)], fill=(0, 0, 0, 0))
        dalam_x, luar_x = cx - sisi * 0.055, cx + sisi * 0.055
        _garis(d, [(luar_x, ay - miring * 0.3), (cx, ay - 0.012), (dalam_x, ay + miring)], ta, alis)
        if gaya.get("bulu_mata") and keadaan not in ("tutup", "senang"):
            lx, ly = cx + sisi * rx * 0.95, y - ry * 0.75
            _garis(d, [(lx, ly), (lx + sisi * 0.03, ly - 0.025)], 0.011, hitam)
            _garis(d, [(lx - sisi * 0.012, ly - 0.012), (lx + sisi * 0.012, ly - 0.045)], 0.009, hitam)
        if gaya.get("keriput"):
            kx = cx + sisi * (rx + 0.03)
            for i in range(2):
                _garis(d, [(kx, y - 0.01 + i * 0.025), (kx + sisi * 0.028, y - 0.02 + i * 0.03)], 0.006,
                       gaya.get("warna_keriput", (150, 90, 60, 200)))
    return _kecil(im)


def mulut(keadaan, gaya):
    im = _kanvas()
    d = ImageDraw.Draw(im)
    hitam = gaya.get("warna_mulut", (60, 25, 20, 255))
    dalam = (120, 40, 40, 255)
    lidah = (225, 110, 110, 255)
    cx, cy = 0.5, gaya.get("y_mulut", 0.66)
    w = gaya.get("lebar_mulut", 0.05)
    if keadaan == "diam":
        _garis(d, [(cx - w * 0.6, cy), (cx + w * 0.6, cy)], 0.012, hitam)
    elif keadaan == "senyum":
        _garis(d, _busur(cx, cy - 0.012, w, 0.025, 20, 160), 0.012, hitam)
    elif keadaan == "cemberut":
        _garis(d, _busur(cx, cy + 0.02, w * 0.8, 0.02, 200, 340), 0.012, hitam)
    elif keadaan == "miring":
        _garis(d, [(cx - w * 0.7, cy + 0.006), (cx, cy), (cx + w * 0.8, cy - 0.014)], 0.012, hitam)
    elif keadaan in ("buka", "a", "o"):
        rx, ry = {"buka": (w * 0.45, 0.03), "a": (w * 0.6, 0.042), "o": (w * 0.35, 0.04)}[keadaan]
        _elips(d, cx, cy, rx, ry, dalam)
        _elips(d, cx, cy + ry * 0.45, rx * 0.65, ry * 0.45, lidah)
    elif keadaan == "lebar":
        w = w * 1.35
        poly = [_p(x, y) for x, y in _busur(cx, cy - 0.018, w, 0.055, 0, 180)]
        d.polygon(poly, fill=dalam)
        _elips(d, cx, cy + 0.02, w * 0.5, 0.018, lidah)
        x0, y0 = _p(cx - w * 0.85, cy - 0.02)
        x1, y1 = _p(cx + w * 0.85, cy - 0.005)
        d.rectangle((x0, y0, x1, y1), fill=(255, 255, 255, 255))
    return _kecil(im)


def pipi(gaya):
    im = _kanvas()
    d = ImageDraw.Draw(im)
    j, y = gaya.get("jarak", 0.17) + 0.04, gaya.get("y", 0.47) + 0.1
    c = gaya.get("pipi", (240, 120, 120, 150))
    for sisi in (-1, 1):
        _elips(d, 0.5 + sisi * j, y, 0.06, 0.035, c)
    im = im.filter(ImageFilter.GaussianBlur(UK * SS * 0.012))
    return _kecil(im)


def buat_semua(folder, nama, gaya):
    """Simpan semua gambar wajah tokoh ke folder/nama_*.png dan kembalikan daftar path."""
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
