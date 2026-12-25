"""Tokoh figuran baru untuk meramaikan latar (gaya Kacaurus: dunia selalu ada orangnya).

Semua figuran di sini tokoh baru, tidak mengubah keluarga Arga. Figuran tetap hidup:
kepala menoleh dan mengangguk pelan, badan bernapas, sesekali berkedip, supaya tidak
terlihat seperti patung. Pakai:

    from tokoh import figuran as FG
    orang = FG.buat(folder_kerja, kol, kol_tg, ("pak_jual", "bu_tetangga"))
    FG.taruh_hidup(orang["pak_jual"], (1.2, 3.0), arah_derajat=200, frame_akhir=sc.frame_end)
"""
import math
import random
from pathlib import Path
from arga import bahan as M
from arga.tokoh import Tokoh

R = math.radians
SKALA = {"pak_jual": 1.3, "bu_tetangga": 1.26, "bocah": 1.0, "mas_ojek": 1.28, "nek_warung": 1.22}


def _peci(t):
    m = M.polos(f"{t.nama}_peci", "#1d1a1c", kasar=0.45)
    kw, kd, kh = t.ukuran_kepala
    t.bagian("peci", (kw * 0.9, kd * 0.9, 0.17), (0, 0.01, kh + 0.08), m, tumpul=0.03)
    m2 = M.polos(f"{t.nama}_rambut", "#2a221e", kasar=0.6)
    t.bagian("rambut_samping", (kw * 1.03, kd * 0.7, 0.1), (0, 0.06, kh - 0.04), m2, tumpul=0.03)


def _kumis(t):
    m = M.polos(f"{t.nama}_kumis", "#3a2a22", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    t.bagian("kumis", (0.16, 0.03, 0.035), (0, -kd / 2 - 0.012, kh * 0.36), m, tumpul=0.012)


def _kerudung(warna):
    def f(t):
        m = M.polos(f"{t.nama}_kerudung", warna, kasar=0.75)
        kw, kd, kh = t.ukuran_kepala
        t.bagian("kerudung_atas", (kw * 1.1, kd * 1.1, 0.12), (0, 0.0, kh + 0.04), m, tumpul=0.05)
        t.bagian("kerudung_belakang", (kw * 1.1, 0.12, kh * 0.95), (0, kd / 2 + 0.01, kh * 0.5), m, tumpul=0.04)
        for sisi in (-1, 1):
            t.bagian(f"kerudung_sisi_{sisi}", (0.07, kd * 1.05, kh * 0.9), (sisi * (kw / 2 + 0.03), 0.0, kh * 0.52), m, tumpul=0.03)
        t.bagian("kerudung_dada", (t.ukuran_badan[0] * 0.95, t.ukuran_badan[1] * 1.08, 0.16),
                 (0, 0, t.ukuran_badan[2] - 0.04), m, tumpul=0.05, induk=t.badan)
    return f


def _topi_bocah(t):
    m = M.polos(f"{t.nama}_topi", "#d8432f", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    t.bagian("topi", (kw * 1.04, kd * 1.04, 0.12), (0, 0.0, kh + 0.05), m, tumpul=0.05)
    t.bagian("topi_lidah", (kw * 0.8, 0.2, 0.03), (0, -kd / 2 - 0.08, kh + 0.0), m, tumpul=0.012)


def _helm(t):
    m = M.polos(f"{t.nama}_helm", "#e9a21f", kasar=0.35, kilap=0.3)
    kw, kd, kh = t.ukuran_kepala
    t.bagian("helm", (kw * 1.14, kd * 1.14, kh * 0.55), (0, 0.02, kh * 0.82), m, tumpul=0.09)
    kaca = M.polos(f"{t.nama}_kaca", "#2c3440", kasar=0.15, kilap=0.5)
    t.bagian("helm_kaca", (kw * 0.9, 0.03, 0.08), (0, -kd / 2 - 0.06, kh * 0.98), kaca, tumpul=0.012)


def _sanggul(t):
    m = M.polos(f"{t.nama}_rambut", "#d9d4cc", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    t.bagian("rambut_atas", (kw * 1.05, kd * 1.05, 0.11), (0, 0.0, kh - 0.0), m, tumpul=0.045)
    t.bagian("rambut_belakang", (kw * 1.05, 0.11, kh * 0.5), (0, kd / 2 - 0.03, kh * 0.72), m, tumpul=0.04)
    t.bulat("sanggul", 0.11, (0, kd / 2 + 0.06, kh * 0.85), m)


def _gabung(*fs):
    def f(t):
        for g in fs:
            g(t)
    return f


def _wajah(rx=0.06, ry=0.085, jarak=0.16, alis=(36, 26, 20, 255), tebal=0.022, mulut=0.062, pipi=(230, 110, 96, 120), **lain):
    # ukuran wajah ekspresif ala Kacaurus: mata besar, alis tebal, mulut lebar
    d = {"jarak": jarak, "y": 0.5, "rx": rx, "ry": ry, "alis": alis, "tebal_alis": tebal,
         "y_mulut": 0.7, "lebar_mulut": mulut, "pipi": pipi}
    d.update(lain)
    return d


SPEK = {
    "pak_jual": {
        "kulit": "#b8743f", "kepala": (0.6, 0.5, 0.52), "badan": (0.6, 0.36, 0.44), "lancip_badan": 0.9,
        "tinggi_kaki": 0.32, "celana_panjang": True, "baju": "#5f7f4a", "celana": "#3b3a44", "sepatu": "#5a4030",
        "rambut": _gabung(_peci, _kumis), "wajah": _wajah(rx=0.05, ry=0.068, alis=(30, 24, 20, 255), tebal=0.026),
    },
    "bu_tetangga": {
        "kulit": "#d08a52", "kepala": (0.55, 0.47, 0.49), "badan": (0.5, 0.33, 0.44), "tinggi_kaki": 0.3,
        "sarung": True, "lengan_panjang": True, "baju": "#b8507a", "celana": "#7d3a5c", "sepatu": "#6a4a38",
        "rambut": _kerudung("#3f8f7e"), "wajah": _wajah(rx=0.056, ry=0.078, tebal=0.014, bulu_mata=True, mulut=0.05),
    },
    "bocah": {
        "kulit": "#c9783f", "kepala": (0.54, 0.46, 0.48), "badan": (0.4, 0.27, 0.34), "tinggi_kaki": 0.24,
        "baju": "#f0f0ea", "celana": "#c0392b", "sepatu": "#2d2d34",
        "rambut": _topi_bocah, "wajah": _wajah(rx=0.064, ry=0.09, mulut=0.055, pipi=(236, 110, 100, 150)),
    },
    "mas_ojek": {
        "kulit": "#a86a3a", "kepala": (0.57, 0.48, 0.5), "badan": (0.52, 0.34, 0.44), "tinggi_kaki": 0.32,
        "celana_panjang": True, "lengan_panjang": True, "baju": "#2f6aa8", "celana": "#24262e", "sepatu": "#1e1e22",
        "rambut": _helm, "wajah": _wajah(rx=0.05, ry=0.07, mulut=0.058),
    },
    "nek_warung": {
        "kulit": "#c3804e", "kepala": (0.55, 0.47, 0.49), "badan": (0.5, 0.33, 0.42), "tinggi_kaki": 0.28,
        "sarung": True, "lengan_panjang": True, "baju": "#c9a24a", "celana": "#6b4a2e", "sepatu": "#5a4030",
        "rambut": _sanggul, "wajah": _wajah(rx=0.046, ry=0.062, tebal=0.016, mulut=0.052, kacamata=False),
    },
}


def buat(folder, kol, kol_tg, siapa=tuple(SPEK)):
    """Bangun figuran yang diminta. Kembalikan dict nama -> Tokoh."""
    wajah = Path(folder) / "wajah_figuran"
    hasil = {}
    for n in siapa:
        spek = dict(SPEK[n])
        spek["wajah"] = {k: v for k, v in spek["wajah"].items() if k != "kacamata"}
        hasil[n] = Tokoh(n, spek, wajah, kol, kol_tg)
    return hasil


def taruh_hidup(t, xy, arah_derajat=0.0, frame_akhir=2000, benih=None, kuat=1.0, ganti_mata=None):
    """Taruh figuran lalu beri gerak hidup sepanjang video: kepala menoleh, mengangguk,
    napas di badan, dan kedip. arah_derajat 0 = menghadap kamera (-Y)."""
    rnd = random.Random(benih if benih is not None else t.nama)
    t.taruh(xy[0], xy[1], 0.0, R(arah_derajat), SKALA.get(t.nama, 1.25))
    fase = rnd.uniform(0, 6.28)
    langkah = 12
    for f in range(1, frame_akhir + 1, langkah):
        s = f / 24.0
        t.kepala.rotation_euler = (R(4 * kuat * math.sin(s * 0.9 + fase)),
                                   R(3 * kuat * math.sin(s * 0.6 + fase * 2)),
                                   R(14 * kuat * math.sin(s * 0.35 + fase)))
        t.kepala.keyframe_insert("rotation_euler", frame=f)
        t.badan.scale = (1.0, 1.0, 1.0 + 0.012 * math.sin(s * 1.6 + fase))
        t.badan.keyframe_insert("scale", frame=f)
    mulut = t.lapis_mulut.get("senyum" if rnd.random() < 0.5 else "diam")
    for ob in t.lapis_mulut.values():
        ob.hide_render = ob is not mulut
    # kedip: tukar lapisan mata 'buka' dengan 'tutup' sebentar (kalau ada)
    buka = t.lapis_mata.get("buka") or next(iter(t.lapis_mata.values()))
    tutup = t.lapis_mata.get("tutup") or t.lapis_mata.get("pejam")
    if tutup is None:
        return t
    for ob in t.lapis_mata.values():
        ob.hide_render = ob is not buka
        ob.keyframe_insert("hide_render", frame=1)
    f = rnd.randint(30, 80)
    while f < frame_akhir - 4:
        for ob, nilai in ((buka, True), (tutup, False)):
            ob.hide_render = nilai
            ob.keyframe_insert("hide_render", frame=f)
        for ob, nilai in ((buka, False), (tutup, True)):
            ob.hide_render = nilai
            ob.keyframe_insert("hide_render", frame=f + 3)
        f += rnd.randint(70, 140)
    return t
