"""Wajah datar keluarga kotak: digambar per keadaan (ekspresi, kedip, bentuk mulut).

buat(nama, ekspresi="netral", kedip=False, mulut=None) -> path PNG (disimpan sekali, lalu dipakai ulang).
Semua gambar satu tokoh memakai potongan kanvas yang sama (POTONG), jadi posisinya di kepala tetap.
Ekspresi: netral, senang, kaget, sedih, marah.
Mulut: None (mulut ekspresi), m, a, buka, a_kecil, o, u, e, i.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex", "wajah")
K = 4; W, H = 1024, 914
POTONG = (150, 170, 874, 820)          # x0, y0, x1, y1 di kanvas 1024x914
HIT = (18, 14, 12, 255); PUT = (250, 248, 244, 255)
DALAM = (110, 28, 30, 255); LIDAH = (220, 105, 105, 255)

def _lin2s(c):
    return tuple(int(255 * ((x * 12.92) if x <= 0.0031308 else (1.055 * x ** (1 / 2.4) - 0.055))) for x in c) + (255,)

# ciri dasar tiap tokoh (warna kulit linear, alis, mata, mulut)
TOKOH = {
    "arga":   dict(kulit=(0.6, 0.36, 0.23),  ex=182, ey=420, alis=dict(miring=32, tebal=30, panjang=190, lengkung=-6, y=300),
                   mata=dict(lebar=150, tinggi=74, kelopak=0.42, lirik=22), bulu=False, iris=None, my=640, senyum="miring", pipi=False),
    "nayla":  dict(kulit=(0.66, 0.42, 0.3),  ex=182, ey=425, alis=dict(miring=-14, tebal=20, panjang=165, lengkung=-14, y=285),
                   mata=dict(lebar=150, tinggi=92, kelopak=0.0, lirik=-10), bulu=True, iris=(70, 42, 28, 255), my=640, senyum="buka", pipi=True),
    "bunda":  dict(kulit=(0.63, 0.39, 0.27), ex=177, ey=425, alis=dict(miring=-18, tebal=18, panjang=160, lengkung=-16, y=290),
                   mata=dict(lebar=140, tinggi=80, kelopak=0.18, lirik=0), bulu=True, iris=(60, 36, 24, 255), my=638, senyum="lembut", pipi=True),
    "abah":   dict(kulit=(0.52, 0.31, 0.19), ex=182, ey=440, alis=dict(miring=-10, tebal=34, panjang=180, lengkung=-12, y=300),
                   mata=dict(lebar=135, tinggi=66, kelopak=0.3, lirik=0), bulu=False, iris=None, my=700, senyum="lembut", pipi=False, kerut=True),
    "nenek":  dict(kulit=(0.55, 0.34, 0.22), ex=176, ey=440, alis=dict(miring=-16, tebal=16, panjang=150, lengkung=-14, y=315),
                   mata=dict(lebar=125, tinggi=62, kelopak=0.38, lirik=0), bulu=False, iris=(60, 40, 30, 255), my=690, senyum="lembut", pipi=True, kerut=True),
    "pakrt":  dict(kulit=(0.5, 0.29, 0.17),  ex=185, ey=430, alis=dict(miring=8, tebal=38, panjang=190, lengkung=-8, y=300),
                   mata=dict(lebar=140, tinggi=78, kelopak=0.15, lirik=0), bulu=False, iris=None, my=700, senyum="lebar", pipi=False),
    "buwati": dict(kulit=(0.62, 0.38, 0.25), ex=180, ey=425, alis=dict(miring=-22, tebal=20, panjang=165, lengkung=-18, y=280),
                   mata=dict(lebar=145, tinggi=86, kelopak=0.1, lirik=12), bulu=True, iris=(80, 45, 28, 255), my=650, senyum="lebar", pipi=True),
    "dodi":   dict(kulit=(0.55, 0.32, 0.2),  ex=185, ey=430, alis=dict(miring=4, tebal=26, panjang=175, lengkung=-10, y=300),
                   mata=dict(lebar=145, tinggi=80, kelopak=0.2, lirik=-14), bulu=False, iris=None, my=650, senyum="lebar", pipi=False),
    "lala":   dict(kulit=(0.68, 0.44, 0.31), ex=175, ey=440, alis=dict(miring=-12, tebal=16, panjang=140, lengkung=-14, y=310),
                   mata=dict(lebar=150, tinggi=100, kelopak=0.0, lirik=0), bulu=True, iris=(60, 36, 24, 255), my=660, senyum="buka", pipi=True),
    "busri":  dict(kulit=(0.6, 0.37, 0.24),  ex=180, ey=430, alis=dict(miring=-8, tebal=20, panjang=160, lengkung=-14, y=295),
                   mata=dict(lebar=140, tinggi=78, kelopak=0.25, lirik=8), bulu=True, iris=(60, 36, 24, 255), my=650, senyum="lembut", pipi=True),
}
# titik kanvas yang jatuh di (x=0, z=zc) kepala, dan geser tegak
PUSAT_Y = {"arga": 468, "nayla": 468, "bunda": 457, "abah": 489}
SKALA_M = 0.56 * 0.66 / 606            # meter per piksel kanvas

def _P(pts): return [(x * K, y * K) for x, y in pts]
def _kurva(p0, p1, p2, n=40):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2))
    return list(map(tuple, (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2))
def _garis(d, pts, w0, w1, col):
    w0 *= 1.5; w1 *= 1.5
    n = len(pts); kiri = []; kanan = []
    for i, (x, y) in enumerate(pts):
        a = pts[min(i + 1, n - 1)]; b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l; w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        kiri.append((x + nx * w, y + ny * w)); kanan.append((x - nx * w, y - ny * w))
    d.polygon(_P(kiri + kanan[::-1]), fill=col)

def _alis(d, cx, cy, sisi, miring, tebal, panjang, lengkung):
    dalam = (cx - sisi * panjang * 0.45, cy + miring); luar = (cx + sisi * panjang * 0.55, cy - miring * 0.4)
    mid = ((dalam[0] + luar[0]) / 2, (dalam[1] + luar[1]) / 2 + lengkung)
    _garis(d, _kurva(dalam, mid, luar), tebal, tebal * 0.35, HIT)

def _mata(im, d, cx, cy, sisi, kulit, *, lebar, tinggi, kelopak, lirik, bulu, iris, kedip, senyum_mata=False, iris_kecil=1.0, kerut=False):
    if senyum_mata and not kedip:
        _garis(d, _kurva((cx - lebar / 2 - 4, cy + 14), (cx, cy - tinggi * 1.0), (cx + lebar / 2 + 4, cy + 14)), 20, 20, HIT)
        if bulu:
            ex = cx + sisi * lebar / 2
            _garis(d, _kurva((ex - sisi * 2, cy + 4), (ex + sisi * 16, cy - 8), (ex + sisi * 30, cy - 18)), 11, 3, HIT)
        return
    if kedip:
        _garis(d, _kurva((cx - lebar / 2 - 6, cy + 4), (cx, cy + tinggi * 0.45), (cx + lebar / 2 + 6, cy + 4)), 18, 18, HIT)
        if bulu:
            ex = cx + sisi * lebar / 2
            _garis(d, _kurva((ex - sisi * 4, cy + 4), (ex + sisi * 16, cy - 4), (ex + sisi * 30, cy - 12)), 11, 3, HIT)
        return
    atas = _kurva((cx - lebar / 2, cy), (cx, cy - tinggi * 1.6), (cx + lebar / 2, cy))
    bawah = _kurva((cx + lebar / 2, cy), (cx, cy + tinggi * (0.35 if senyum_mata else 0.75)), (cx - lebar / 2, cy))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(_P(atas + bawah), fill=255)
    ir = Image.new("RGBA", im.size, (0, 0, 0, 0)); idr = ImageDraw.Draw(ir)
    idr.polygon(_P(atas + bawah), fill=PUT)
    r = tinggi * 0.62 * iris_kecil; ix = cx + lirik; iy = cy + 4
    idr.ellipse(_P([(ix - r, iy - r), (ix + r, iy + r)]), fill=iris or HIT)
    if iris: idr.ellipse(_P([(ix - r * 0.55, iy - r * 0.55), (ix + r * 0.55, iy + r * 0.55)]), fill=HIT)
    idr.ellipse(_P([(ix + r * 0.15, iy - r * 0.55), (ix + r * 0.5, iy - r * 0.2)]), fill=PUT)
    y_k = cy - tinggi * 0.8 + tinggi * 1.2 * kelopak
    if kelopak > 0:
        idr.polygon(_P([(cx - lebar, cy - tinggi * 2), (cx + lebar, cy - tinggi * 2), (cx + lebar, y_k - 6 * sisi), (cx - lebar, y_k + 6 * sisi)]), fill=kulit)
    im.paste(ir, (0, 0), Image.composite(ir, Image.new("RGBA", ir.size, (0, 0, 0, 0)), m).split()[3])
    if kelopak > 0:
        _garis(d, _kurva((cx - lebar / 2 - 8, cy + 2 + (-6 if sisi < 0 else 0)), (cx, y_k - 6), (cx + lebar / 2 + 8, cy + 2 + (-6 if sisi > 0 else 0))), 22, 22, HIT)
    else:
        _garis(d, _kurva((cx - lebar / 2 - 6, cy + 3), (cx, cy - tinggi * 1.65), (cx + lebar / 2 + 6, cy + 3)), 20, 20, HIT)
    if senyum_mata:
        _garis(d, _kurva((cx - lebar * 0.38, cy + tinggi * 0.32), (cx, cy + tinggi * 0.05), (cx + lebar * 0.38, cy + tinggi * 0.32)), 8, 8, HIT)
    else:
        _garis(d, _kurva((cx - lebar * 0.3, cy + tinggi * 0.55), (cx, cy + tinggi * 0.72), (cx + lebar * 0.35, cy + tinggi * 0.5)), 5, 2, (60, 40, 30, 200))
    if bulu:
        ex = cx + sisi * lebar / 2
        for k in range(2):
            _garis(d, _kurva((ex - sisi * 6, cy - 8 - k * 18), (ex + sisi * 18, cy - 22 - k * 20), (ex + sisi * 34, cy - 28 - k * 22)), 12, 3, HIT)
    if kerut:
        _garis(d, _kurva((cx + sisi * 90, cy + 30), (cx + sisi * 108, cy + 48), (cx + sisi * 112, cy + 70)), 6, 2, (90, 55, 40, 200))

def _mulut(d, cx, cy, bentuk, gaya):
    if bentuk == "miring":
        _garis(d, _kurva((cx - 72, cy), (cx + 18, cy + 22), (cx + 98, cy - 18)), 12, 9, HIT)
        _garis(d, _kurva((cx + 88, cy - 14), (cx + 108, cy - 28), (cx + 116, cy - 42)), 9, 4, HIT)
    elif bentuk == "lembut":
        _garis(d, _kurva((cx - 67, cy - 15), (cx, cy + 28), (cx + 68, cy - 15)), 10, 10, (110, 40, 35, 255))
    elif bentuk in ("lebar", "buka"):
        mul = _kurva((cx - 92, cy - 20), (cx, cy + 90), (cx + 92, cy - 20))
        d.polygon(_P(mul), fill=DALAM)
        d.polygon(_P(_kurva((cx - 82, cy - 16), (cx, cy + 10), (cx + 82, cy - 16)) + _kurva((cx + 82, cy - 16), (cx, cy + 4), (cx - 82, cy - 16))), fill=PUT)
        _garis(d, mul, 9, 9, HIT); _garis(d, [(cx - 92, cy - 20), (cx + 92, cy - 20)], 9, 9, HIT)
    elif bentuk == "sedih":
        _garis(d, _kurva((cx - 60, cy + 18), (cx, cy - 22), (cx + 60, cy + 18)), 10, 10, HIT)
    elif bentuk == "marah":
        _garis(d, _kurva((cx - 60, cy + 10), (cx, cy - 4), (cx + 60, cy + 10)), 12, 12, HIT)
    elif bentuk == "m":
        _garis(d, _kurva((cx - 50, cy), (cx, cy + 4), (cx + 50, cy)), 11, 11, HIT)
    elif bentuk in ("a", "buka_besar"):
        _elips(d, cx, cy + 12, 52, 50)
    elif bentuk == "buka_kata":
        _elips(d, cx, cy + 8, 50, 36)
    elif bentuk == "a_kecil":
        _elips(d, cx, cy + 4, 42, 22)
    elif bentuk == "o":
        _elips(d, cx, cy + 8, 32, 40)
    elif bentuk == "u":
        _elips(d, cx, cy + 4, 22, 24)
    elif bentuk in ("e", "i"):
        rx, ry = (62, 22) if bentuk == "e" else (66, 15)
        _elips(d, cx, cy + 2, rx, ry, gigi=True)

def _elips(d, cx, cy, rx, ry, gigi=False):
    d.ellipse(_P([(cx - rx - 7, cy - ry - 7), (cx + rx + 7, cy + ry + 7)]), fill=HIT)
    d.ellipse(_P([(cx - rx, cy - ry), (cx + rx, cy + ry)]), fill=DALAM)
    if gigi:
        d.rectangle(_P([(cx - rx * 0.75, cy - ry), (cx + rx * 0.75, cy - ry * 0.3)]), fill=PUT)
    elif ry > 26:
        d.ellipse(_P([(cx - rx * 0.6, cy + ry * 0.2), (cx + rx * 0.6, cy + ry * 0.95)]), fill=LIDAH)

UBAH = {   # ekspresi: (tambah miring alis, geser alis y, kelopak, tinggi mata x, mulut diam, senyum mata, iris)
    "netral": (0, 0, None, 1.0, None, False, 1.0),
    "senang": (-14, -8, 0.22, 1.0, "lebar", True, 1.0),
    "kaget":  (-30, -38, 0.0, 1.25, "o", False, 0.7),
    "sedih":  (-75, -6, 0.38, 0.95, "sedih", False, 1.0),
    "marah":  (48, 10, 0.4, 0.9, "marah", False, 0.9),
}

def buat(nama, ekspresi="netral", kedip=False, mulut=None):
    os.makedirs(TEX, exist_ok=True)
    f = os.path.join(TEX, f"{nama}_{ekspresi}_{int(kedip)}_{mulut or 'diam'}.png")
    if os.path.exists(f): return f
    c = TOKOH[nama]; kul = _lin2s(c["kulit"])
    tm, ty, kel, tx, mdiam, smata, irk = UBAH[ekspresi]
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = c["alis"]; m = dict(c["mata"])
    if kel is not None: m["kelopak"] = kel
    m["tinggi"] *= tx
    for s in (-1, 1):
        cx = 512 + s * c["ex"]
        _alis(d, cx, a["y"] + ty, s, a["miring"] + tm, a["tebal"], a["panjang"], a["lengkung"])
        _mata(im, d, cx, c["ey"], s, kul, bulu=c["bulu"], iris=c["iris"], kedip=kedip,
              senyum_mata=smata, iris_kecil=irk, kerut=c.get("kerut", False), **m)
        if c["pipi"] or ekspresi == "senang":
            d.ellipse(_P([(cx + s * 60 - 60, c["ey"] + 105), (cx + s * 60 + 60, c["ey"] + 145)]), fill=(240, 130, 120, 110))
    bentuk = mulut if mulut else (mdiam or c["senyum"])
    if mulut == "buka": bentuk = "buka_kata"
    _mulut(d, 512, c["my"], bentuk, c)
    im = im.resize((W, H), Image.LANCZOS).crop(POTONG)
    im.save(f)
    return f

def letak(nama):
    """(lebar_m, tinggi_m, zc) untuk menempel gambar di kepala."""
    x0, y0, x1, y1 = POTONG
    py = PUSAT_Y.get(nama, 470)
    fw, fh = (x1 - x0) * SKALA_M, (y1 - y0) * SKALA_M
    zc = -0.01 + (py - (y0 + y1) / 2) * SKALA_M
    if nama == "bunda": zc += 0.045
    return fw, fh, zc

if __name__ == "__main__":
    L = Image.new("RGBA", (724 * 5, 650 * 2), (200, 160, 120, 255))
    for i, e in enumerate(("netral", "senang", "kaget", "sedih", "marah")):
        L.alpha_composite(Image.open(buat("arga", e)), (i * 724, 0))
    for i, mu in enumerate(("m", "a", "o", "e", None)):
        L.alpha_composite(Image.open(buat("nayla", "netral", kedip=(mu is None), mulut=mu)), (i * 724, 650))
    L.convert("RGB").resize((1810, 650)).save("/tmp/cek_ekspresi.jpg")
