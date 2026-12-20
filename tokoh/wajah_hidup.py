"""Lapisan wajah hidup untuk keluarga Arga versi cerah (file baru, 20 Des 2026).

Dipakai bersama arga/mulut_sinkron.py dan arga/ekspresi_wajah.py supaya tokoh benar-benar terlihat bicara
dan berekspresi seperti video acuan 3D balok: mulut berganti bentuk per suku kata, alis bisa naik turun
sendiri, mata bisa melirik pelan dan berkedip dengan kelopak setengah.

Yang dibuat di sini (gambar PNG transparan 1024 persegi, tata letak sama dengan tokoh/wajah_cerah.py):
- mata tanpa alis  : buka, setengah, tutup, senang, kaget, sipit, sedih, curiga
- alis terpisah    : biasa, naik, marah, sedih, curiga
- mulut bicara     : rapat (m/b/p), kecil, a_kecil, a, e, i, o, u, f
- mulut diam       : diam, senyum, tawa, cemberut, miring, gelombang, kaget

Lapisan lama dari keluarga_cerah tidak diubah dan tidak dihapus; pasang() hanya menambah lapisan baru
dan menandai tokoh supaya ekspresi_wajah menyembunyikan lapisan lama. tokoh/wajah_cerah.py,
tokoh/keluarga_cerah.py dan arga/tokoh.py tidak disentuh.

Contoh:
    kel = KC.buat(folder, kol, kol_tg)
    for t in kel.values():
        WH.pasang(t, folder)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

from . import keluarga_cerah as KC
from . import wajah_cerah as WC

MATA = ["buka", "setengah", "tutup", "senang", "kaget", "sipit", "sedih", "curiga"]
ALIS = ["biasa", "naik", "marah", "sedih", "curiga"]
VISEME = ["rapat", "kecil", "a_kecil", "a", "e", "i", "o", "u", "f"]
MULUT_DIAM = ["diam", "senyum", "tawa", "cemberut", "miring", "gelombang", "kaget"]

HITAM = WC.HITAM
PUTIH = WC.PUTIH
GARIS_MULUT = (58, 24, 18, 255)
DALAM = (122, 36, 40, 255)
LIDAH = (232, 116, 118, 255)
GIGI = (255, 252, 246, 255)

# jarak lapisan baru di depan kepala (meter, sebelum dimajukan setebal tonjolan kepala)
DY = {"mulut": 0.0045, "mata": 0.0055, "alis": 0.0062}

_e, _g, _b, _p = WC._elips, WC._garis, WC._busur, WC._p


# ------------------------------------------------------------------ mata tanpa alis
def mata(keadaan, gaya):
    im = WC._kanvas()
    d = ImageDraw.Draw(im)
    j, y = gaya.get("jarak", 0.155), gaya.get("y", 0.5)
    rx, ry = gaya.get("rx", 0.04), gaya.get("ry", 0.06)
    bulu = gaya.get("bulu_mata")
    for sisi in (-1, 1):
        cx = 0.5 + sisi * j
        if keadaan == "tutup":
            _g(d, _b(cx, y - 0.004, rx * 1.1, ry * 0.32, 15, 165), 0.012, HITAM)
        elif keadaan == "senang":
            _g(d, _b(cx, y + 0.022, rx * 1.15, ry * 0.62, 195, 345), 0.013, HITAM)
        elif keadaan == "kaget":
            _e(d, cx, y, rx * 1.22 + 0.007, ry * 1.1 + 0.007, HITAM)
            _e(d, cx, y, rx * 1.22, ry * 1.1, PUTIH)
            _e(d, cx, y + ry * 0.05, rx * 0.46, ry * 0.4, HITAM)
            _e(d, cx + rx * 0.14, y - ry * 0.1, rx * 0.15, ry * 0.11, PUTIH)
        elif keadaan == "sipit":
            # menyipit kesal: oval pipih, kelopak atas miring turun ke arah hidung
            WC._mata_kilap(d, cx, y + ry * 0.12, rx * 1.02, ry * 0.5, kecil=0.7)
            luar, dalam = cx + sisi * rx * 1.2, cx - sisi * rx * 1.2
            d.polygon([_p(luar, y - ry * 1.8), _p(dalam, y - ry * 1.8), _p(dalam, y - ry * 0.02),
                       _p(luar, y - ry * 0.42)], fill=(0, 0, 0, 0))
            _g(d, [(luar, y - ry * 0.42), (dalam, y - ry * 0.02)], 0.012, HITAM)
        else:
            WC._mata_kilap(d, cx, y, rx, ry)
            # kelopak: bagian atas mata dihapus, lalu garis kelopak
            potong = {"setengah": 0.1, "curiga": -0.1}.get(keadaan)
            if potong is not None:
                batas = y + ry * potong
                x0, y0 = _p(cx - rx * 1.6, y - ry * 1.8)
                x1, y1 = _p(cx + rx * 1.6, batas)
                d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 0))
                _g(d, [(cx - rx * 1.15, batas), (cx + rx * 1.15, batas)], 0.011, HITAM)
            if keadaan == "sedih":
                # sudut luar kelopak turun
                d.polygon([_p(cx + rx * 1.6 * sisi, y - ry * 1.6), _p(cx - rx * 1.6 * sisi, y - ry * 1.6),
                           _p(cx + rx * 1.6 * sisi, y - ry * 0.15)], fill=(0, 0, 0, 0))
        if bulu and keadaan in ("buka", "sedih", "setengah"):
            lx, ly = cx + sisi * rx * 0.9, y - (ry * 0.62 if keadaan != "setengah" else -ry * 0.1)
            _g(d, [(lx, ly), (lx + sisi * 0.024, ly - 0.02)], 0.009, HITAM)
            if keadaan != "setengah":
                _g(d, [(lx - sisi * 0.016, ly - 0.022), (lx - sisi * 0.004, ly - 0.044)], 0.008, HITAM)
        if bulu and keadaan in ("tutup", "senang", "sipit", "curiga"):
            lx = cx + sisi * rx * 1.12
            ly = y + {"tutup": 0.0, "senang": 0.012}.get(keadaan, ry * 0.05)
            _g(d, [(lx, ly), (lx + sisi * 0.022, ly - 0.012)], 0.008, HITAM)
    return WC._kecil(im)


# ------------------------------------------------------------------ alis terpisah
def alis(keadaan, gaya):
    im = WC._kanvas()
    d = ImageDraw.Draw(im)
    warna = gaya.get("alis", (40, 28, 22, 255))
    j, y = gaya.get("jarak", 0.155), gaya.get("y", 0.5)
    rx, ry = gaya.get("rx", 0.04), gaya.get("ry", 0.06)
    ta = gaya.get("tebal_alis", 0.011)
    for sisi in (-1, 1):
        cx = 0.5 + sisi * j
        ay = y - ry - 0.058
        lb = rx + 0.028
        dalam, luar = cx - sisi * lb, cx + sisi * lb
        if keadaan == "naik":
            _g(d, _b(cx, ay - 0.012, lb, 0.026, 202, 338), ta, warna)
        elif keadaan == "marah":
            # ujung dalam turun tajam, ujung luar naik
            _g(d, [(luar, ay - 0.004), (cx, ay + 0.008), (dalam, ay + 0.03)], ta * 1.15, warna)
        elif keadaan == "sedih":
            _g(d, [(luar, ay + 0.016), (cx, ay - 0.002), (dalam, ay - 0.026)], ta, warna)
        elif keadaan == "curiga":
            # satu alis naik, satu datar turun
            if sisi < 0:
                _g(d, [(luar, ay + 0.018), (dalam, ay + 0.014)], ta, warna)
            else:
                _g(d, _b(cx, ay - 0.008, lb, 0.024, 205, 335), ta, warna)
        else:
            _g(d, _b(cx, ay + 0.01, lb, 0.018, 205, 335), ta, warna)
    return WC._kecil(im)


# ------------------------------------------------------------------ mulut
def _bentuk_d(cx, cy, rx, atas, bawah, n=48):
    """Mulut terbuka berbentuk huruf D telungkup: tepi atas melengkung tipis, tepi bawah dalam."""
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((cx - rx * math.cos(a), cy + bawah * math.sin(a)))
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((cx + rx * math.cos(a), cy - atas * math.sin(a)))
    return pts


def _mulut_buka(d, cx, cy, rx, atas, bawah, gigi_atas=0.0, gigi_bawah=0.0, lidah=True, tebal=0.006):
    luar = [_p(x, y) for x, y in _bentuk_d(cx, cy, rx + tebal, atas + tebal, bawah + tebal)]
    d.polygon(luar, fill=GARIS_MULUT)
    dalam_pts = _bentuk_d(cx, cy, rx, atas, bawah)
    d.polygon([_p(x, y) for x, y in dalam_pts], fill=DALAM)
    if lidah and bawah > 0.014:
        _e(d, cx, cy + bawah * 0.7, rx * 0.6, bawah * 0.42, LIDAH)
    # gigi dipotong mengikuti bentuk dalam mulut
    if gigi_atas:
        x0, y0 = _p(cx - rx, cy - atas)
        x1, y1 = _p(cx + rx, cy - atas + gigi_atas)
        _isi_dalam(d, dalam_pts, (x0, y0, x1, y1), GIGI)
    if gigi_bawah:
        x0, y0 = _p(cx - rx, cy + bawah - gigi_bawah)
        x1, y1 = _p(cx + rx, cy + bawah)
        _isi_dalam(d, dalam_pts, (x0, y0, x1, y1), GIGI)


def _isi_dalam(d, dalam_pts, kotak, warna):
    """Isi persegi 'kotak' hanya di dalam bentuk mulut (gigi tidak keluar dari bibir)."""
    s = WC.UK * WC.SS
    topeng = Image.new("L", (s, s), 0)
    td = ImageDraw.Draw(topeng)
    td.polygon([_p(x, y) for x, y in dalam_pts], fill=255)
    kotak_m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(kotak_m).rectangle(kotak, fill=255)
    from PIL import ImageChops
    gabung = ImageChops.multiply(topeng, kotak_m)
    lapis = Image.new("RGBA", (s, s), warna)
    d._image.paste(lapis, (0, 0), gabung)


def mulut(keadaan, gaya):
    im = WC._kanvas()
    d = ImageDraw.Draw(im)
    d._image = im
    cx, cy = 0.5, gaya.get("y_mulut", 0.675)
    w = gaya.get("lebar_mulut", 0.04)
    t = 0.01
    if keadaan == "diam":
        _g(d, _b(cx, cy - 0.01, w * 0.7, 0.012, 30, 150), t, GARIS_MULUT)
    elif keadaan == "rapat":
        # bibir terkatup rapat (m, b, p): garis lurus lebih tebal, sedikit melebar
        _g(d, [(cx - w * 0.62, cy - 0.002), (cx, cy + 0.002), (cx + w * 0.62, cy - 0.002)], t * 1.25, GARIS_MULUT)
    elif keadaan == "senyum":
        _g(d, _b(cx, cy - 0.016, w, 0.026, 15, 165), t, GARIS_MULUT)
    elif keadaan == "cemberut":
        _g(d, _b(cx, cy + 0.016, w * 0.75, 0.017, 205, 335), t, GARIS_MULUT)
    elif keadaan == "miring":
        _g(d, [(cx - w * 0.7, cy + 0.004), (cx, cy - 0.002), (cx + w * 0.75, cy - 0.016)], t, GARIS_MULUT)
    elif keadaan == "gelombang":
        n = 24
        _g(d, [(cx - w + 2 * w * i / n, cy + 0.008 * math.sin(i / n * 3 * math.pi)) for i in range(n + 1)], t, GARIS_MULUT)
    elif keadaan == "tawa":
        _mulut_buka(d, cx, cy - 0.006, w * 1.25, 0.004, 0.05, gigi_atas=0.014)
    elif keadaan == "kaget":
        _mulut_buka(d, cx, cy, w * 0.42, 0.026, 0.03, lidah=False)
    elif keadaan == "kecil":
        _mulut_buka(d, cx, cy - 0.004, w * 0.5, 0.005, 0.016, lidah=False)
    elif keadaan == "a_kecil":
        _mulut_buka(d, cx, cy - 0.004, w * 0.78, 0.007, 0.032)
    elif keadaan == "a":
        _mulut_buka(d, cx, cy - 0.004, w * 0.95, 0.01, 0.058, gigi_atas=0.011)
    elif keadaan == "e":
        _mulut_buka(d, cx, cy - 0.004, w * 1.08, 0.008, 0.034, gigi_atas=0.012)
    elif keadaan == "i":
        _mulut_buka(d, cx, cy - 0.004, w * 1.08, 0.006, 0.02, gigi_atas=0.009, gigi_bawah=0.007, lidah=False)
    elif keadaan == "o":
        _mulut_buka(d, cx, cy - 0.006, w * 0.6, 0.03, 0.044)
    elif keadaan == "u":
        _mulut_buka(d, cx, cy - 0.004, w * 0.38, 0.019, 0.025, tebal=0.0085)
    elif keadaan == "f":
        # gigi atas menggigit bibir bawah (f, v)
        _mulut_buka(d, cx, cy - 0.004, w * 0.92, 0.005, 0.016, gigi_atas=0.015, lidah=False)
    return WC._kecil(im)


# ------------------------------------------------------------------ simpan dan pasang
def buat_semua(folder, nama, gaya):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    hasil = {"mata": {}, "alis": {}, "mulut": {}}
    for k in MATA:
        p = folder / f"{nama}_hmata_{k}.png"
        mata(k, gaya).save(p)
        hasil["mata"][k] = p
    for k in ALIS:
        p = folder / f"{nama}_halis_{k}.png"
        alis(k, gaya).save(p)
        hasil["alis"][k] = p
    for k in VISEME + MULUT_DIAM:
        p = folder / f"{nama}_hmulut_{k}.png"
        mulut(k, gaya).save(p)
        hasil["mulut"][k] = p
    return hasil


def _tonjol(t):
    kw, kd, kh = t.ukuran_kepala
    return kd * (t.spek.get("lancip_kepala", 1.04) - 1.0) / 2 + 0.003


def pasang(t, folder, gaya=None):
    """Tambah lapisan wajah hidup ke tokoh dari keluarga_cerah.buat(). Mengembalikan dict lapisan baru.
    Lapisan lama tetap ada; ekspresi_wajah.Ekspresi menyembunyikannya."""
    gaya = dict(gaya or KC.WAJAH[t.nama])
    gambar = buat_semua(Path(folder) / "wajah_hidup", t.nama, gaya)
    maju = _tonjol(t)
    lapis = {"mata": {}, "alis": {}, "mulut": {}}
    for jenis, daftar in gambar.items():
        for k, p in daftar.items():
            ob = t.tempel_wajah(f"h{jenis}_{k}", p, DY[jenis])
            ob.location.y -= maju
            ob.hide_render = True
            lapis[jenis][k] = ob
    t.wajah_hidup = lapis
    # titik mulut di ruang kepala, untuk minum dan untuk kamera
    kw, kd, kh = t.ukuran_kepala
    t.titik_mulut = (0.0, -kd / 2 - maju - 0.01, kh / 2 + 0.02 - (gaya.get("y_mulut", 0.675) - 0.5) * t.ukuran_wajah)
    t.titik_mata = (0.0, -kd / 2 - maju - 0.01, kh / 2 + 0.02 - (gaya.get("y", 0.5) - 0.5) * t.ukuran_wajah)
    return lapis
