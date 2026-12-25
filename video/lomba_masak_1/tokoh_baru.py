"""Tokoh baru Lomba Masak bagian 1: Pak RT, Bu Wati (peserta lomba), dan warga figuran pos ronda.

Semua tokoh di sini baru (gaya balok yang sama dengan keluarga Arga), tidak mengubah tokoh lama mana pun.
Pak RT dan Bu Wati diberi wajah hidup (WH.pasang dengan gaya sendiri) supaya ekspresi dan mulut bicara jalan.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

from arga import bahan as M, bentuk as B
from arga.tokoh import Tokoh

r = math.radians
SKALA = {"pak_rt": 1.32, "bu_wati": 1.27, "pak_catur_a": 1.3, "pak_catur_b": 1.3, "bocah_sepeda": 1.0, "bu_jemur": 1.26}


def _batik(folder, nama, dasar=(120, 74, 40), motif=(230, 190, 120), garis=(70, 40, 22)):
    p = Path(folder) / f"{nama}.png"
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    for i in range(0, 512, 64):
        for j in range(0, 512, 64):
            cx, cy = i + 32 + (32 if (j // 64) % 2 else 0), j + 32
            d.ellipse([cx - 20, cy - 12, cx + 20, cy + 12], outline=motif, width=5)
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=motif)
            d.line([(cx - 30, cy + 26), (cx + 30, cy + 26)], fill=garis, width=3)
    im.save(p)
    return p


def _bunga(folder, nama, dasar=(244, 226, 200), warna=((230, 90, 90), (90, 150, 220), (240, 190, 60))):
    p = Path(folder) / f"{nama}.png"
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    rnd = random.Random(nama)
    for _ in range(70):
        x, y = rnd.randint(0, 512), rnd.randint(0, 512)
        c = rnd.choice(warna)
        for k in range(5):
            a = k / 5 * 6.28
            d.ellipse([x + math.cos(a) * 9 - 6, y + math.sin(a) * 9 - 6, x + math.cos(a) * 9 + 6, y + math.sin(a) * 9 + 6], fill=c)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(250, 230, 120))
    im.save(p)
    return p


def _wajah(rx=0.05, ry=0.07, jarak=0.16, alis=(36, 26, 20, 255), tebal=0.02, mulut=0.058, pipi=(230, 110, 96, 120), y=0.5,
           y_mulut=0.69, **lain):
    d = {"jarak": jarak, "y": y, "rx": rx, "ry": ry, "alis": alis, "tebal_alis": tebal, "y_mulut": y_mulut,
         "lebar_mulut": mulut, "pipi": pipi}
    d.update(lain)
    return d


# ------------------------------------------------------------------ aksesori
def _pak_rt_rambut(t):
    kw, kd, kh = t.ukuran_kepala
    peci = M.polos("pak_rt_peci", "#141216", kasar=0.4)
    t.bagian("peci", (kw * 0.92, kd * 0.92, 0.19), (0, 0.01, kh + 0.09), peci, tumpul=0.03)
    rambut = M.polos("pak_rt_rambut", "#5a5550", kasar=0.6)
    t.bagian("rambut_samping", (kw * 1.03, kd * 0.72, 0.12), (0, 0.06, kh - 0.05), rambut, tumpul=0.03)
    kumis = M.polos("pak_rt_kumis", "#2a201c", kasar=0.6)
    t.bagian("kumis", (0.2, 0.035, 0.05), (0, -kd / 2 - 0.014, kh * 0.38), kumis, tumpul=0.015)
    # kacamata bulat
    bingkai = M.polos("pak_rt_kacamata", "#3a2a1e", kasar=0.3, kilap=0.3)
    for s in (-1, 1):
        ob = B.silinder(f"pak_rt_lensa_{s}", 0.075, 0.012, (s * 0.085, -kd / 2 - 0.02, kh * 0.55), bahan=bingkai, induk=t.kepala, koleksi=t.kol, seg=24, tutup=False)
        ob.rotation_euler = (r(90), 0, 0)
    t.bagian("kacamata_jembatan", (0.05, 0.012, 0.012), (0, -kd / 2 - 0.02, kh * 0.57), bingkai, tumpul=0.004)


def _pak_rt_aksesori(t):
    # pulpen di saku kemeja
    bw, bd, bh = t.ukuran_badan
    B.kotak("pak_rt_saku", (0.12, 0.01, 0.1), (0.12, -bd / 2 - 0.005, bh * 0.72), 0.01,
            bahan=M.polos("pak_rt_saku", "#6e4022"), induk=t.badan, koleksi=t.kol)
    B.silinder("pak_rt_pulpen", 0.01, 0.12, (0.14, -bd / 2 - 0.012, bh * 0.78), bahan=M.polos("pulpen", "#2f5fc0", kilap=0.4), induk=t.badan, koleksi=t.kol, seg=8)


def _bu_wati_rambut(t):
    kw, kd, kh = t.ukuran_kepala
    m = M.polos("bu_wati_kerudung", "#ee8a2e", kasar=0.75)
    t.bagian("kerudung_atas", (kw * 1.12, kd * 1.12, 0.13), (0, 0.0, kh + 0.04), m, tumpul=0.05)
    t.bagian("kerudung_belakang", (kw * 1.12, 0.12, kh * 0.95), (0, kd / 2 + 0.01, kh * 0.5), m, tumpul=0.04)
    for s in (-1, 1):
        t.bagian(f"kerudung_sisi_{s}", (0.07, kd * 1.06, kh * 0.9), (s * (kw / 2 + 0.03), 0.0, kh * 0.52), m, tumpul=0.03)
    t.bagian("kerudung_dada", (t.ukuran_badan[0] * 1.0, t.ukuran_badan[1] * 1.1, 0.18),
             (0, 0, t.ukuran_badan[2] - 0.05), m, tumpul=0.05, induk=t.badan)
    bros = M.polos("bu_wati_bros", "#f6e27a", kilap=0.6)
    B.bola("bu_wati_bros", 0.025, (0, -t.ukuran_badan[1] * 0.56, t.ukuran_badan[2] - 0.05), bahan=bros, induk=t.badan, koleksi=t.kol, seg=12)


def _celemek(folder):
    def f(t):
        bw, bd, bh = t.ukuran_badan
        m = M.gambar("bu_wati_celemek", _bunga(folder, "celemek_bu_wati"), kasar=0.8)
        B.kotak_uv("bu_wati_celemek", (bw * 0.78, 0.015, bh * 0.92), (0, -bd / 2 - 0.008, bh * 0.46), m, t.badan, t.kol, tumpul=0.01)
        B.kotak_uv("bu_wati_celemek_bawah", (bw * 0.82, 0.015, 0.34), (0, -bd / 2 - 0.02, -0.1), m, t.pinggul, t.kol, tumpul=0.01)
    return f


def _topi_caping(t):
    kw, kd, kh = t.ukuran_kepala
    m = M.polos("caping", "#d9b46a", kasar=0.9)
    ob = B.silinder("pak_catur_b_caping", 0.48, 0.16, (0, 0, kh + 0.08), jari_atas=0.05, bahan=m, induk=t.kepala, koleksi=t.kol, seg=24)
    return ob


def _rambut_putih(t):
    kw, kd, kh = t.ukuran_kepala
    m = M.polos("pak_catur_a_rambut", "#e4e0d8", kasar=0.6)
    t.bagian("rambut_atas", (kw * 1.04, kd * 1.04, 0.1), (0, 0.02, kh + 0.0), m, tumpul=0.04)
    t.bagian("rambut_belakang", (kw * 1.04, 0.1, kh * 0.45), (0, kd / 2 - 0.02, kh * 0.75), m, tumpul=0.03)
    kumis = M.polos("pak_catur_a_jenggot", "#e4e0d8", kasar=0.7)
    t.bagian("jenggot", (0.22, 0.05, 0.08), (0, -kd / 2 - 0.01, kh * 0.18), kumis, tumpul=0.02)


def _topi_sekolah(t):
    kw, kd, kh = t.ukuran_kepala
    m = M.polos("bocah_sepeda_topi", "#2f6fd0", kasar=0.6)
    t.bagian("topi", (kw * 1.04, kd * 1.04, 0.12), (0, 0.0, kh + 0.05), m, tumpul=0.05)
    t.bagian("topi_lidah", (kw * 0.8, 0.2, 0.03), (0, -kd / 2 - 0.08, kh + 0.0), m, tumpul=0.012)


def _kerudung_ungu(t):
    kw, kd, kh = t.ukuran_kepala
    m = M.polos("bu_jemur_kerudung", "#8a5ab8", kasar=0.75)
    t.bagian("kerudung_atas", (kw * 1.1, kd * 1.1, 0.12), (0, 0.0, kh + 0.04), m, tumpul=0.05)
    t.bagian("kerudung_belakang", (kw * 1.1, 0.12, kh * 0.95), (0, kd / 2 + 0.01, kh * 0.5), m, tumpul=0.04)
    for s in (-1, 1):
        t.bagian(f"kerudung_sisi_{s}", (0.07, kd * 1.05, kh * 0.9), (s * (kw / 2 + 0.03), 0.0, kh * 0.52), m, tumpul=0.03)


def spek(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    batik_rt = _batik(folder, "batik_pak_rt")
    return {
        "pak_rt": {
            "kulit": "#c98448", "kepala": (0.62, 0.52, 0.53), "badan": (0.66, 0.42, 0.46), "lancip_badan": 0.92,
            "tinggi_kaki": 0.31, "celana_panjang": True, "celana": "#2e2e36", "sepatu": "#3a2a20",
            "baju": lambda t: M.gambar("pak_rt_batik", batik_rt, kasar=0.75),
            "rambut": _pak_rt_rambut, "aksesori": _pak_rt_aksesori,
            "wajah": _wajah(rx=0.05, ry=0.068, alis=(40, 30, 26, 255), tebal=0.026, mulut=0.06),
        },
        "bu_wati": {
            "kulit": "#d99a60", "kepala": (0.56, 0.48, 0.5), "badan": (0.56, 0.36, 0.45), "tinggi_kaki": 0.3,
            "sarung": True, "lengan_panjang": True, "baju": "#3d8f7a", "celana": "#5a3a6a", "sepatu": "#6a4a38",
            "rambut": _bu_wati_rambut, "aksesori": _celemek(folder),
            "wajah": _wajah(rx=0.055, ry=0.076, tebal=0.016, bulu_mata=True, mulut=0.058, pipi=(240, 110, 110, 160)),
        },
        "pak_catur_a": {
            "kulit": "#b8784a", "kepala": (0.58, 0.5, 0.5), "badan": (0.56, 0.36, 0.42), "tinggi_kaki": 0.3,
            "sarung": True, "baju": "#f0ece2", "celana": "#4a5f8a", "sepatu": "#5a4030",
            "rambut": _rambut_putih, "wajah": _wajah(rx=0.044, ry=0.058, alis=(220, 216, 208, 255), tebal=0.02, mulut=0.05),
        },
        "pak_catur_b": {
            "kulit": "#a86a3a", "kepala": (0.58, 0.49, 0.5), "badan": (0.54, 0.35, 0.43), "tinggi_kaki": 0.31,
            "celana_panjang": True, "baju": "#c84a3a", "celana": "#3a3a3a", "sepatu": "#2a2a2a",
            "rambut": _topi_caping, "wajah": _wajah(rx=0.048, ry=0.064, mulut=0.055),
        },
        "bocah_sepeda": {
            "kulit": "#d08a50", "kepala": (0.54, 0.46, 0.48), "badan": (0.4, 0.27, 0.34), "tinggi_kaki": 0.24,
            "baju": "#f4f4ee", "celana": "#2f5fa8", "sepatu": "#2d2d34",
            "rambut": _topi_sekolah, "wajah": _wajah(rx=0.062, ry=0.088, mulut=0.055, pipi=(236, 110, 100, 150)),
        },
        "bu_jemur": {
            "kulit": "#c88850", "kepala": (0.55, 0.47, 0.49), "badan": (0.5, 0.33, 0.44), "tinggi_kaki": 0.3,
            "sarung": True, "lengan_panjang": True, "baju": "#e8b04a", "celana": "#6a4a8a", "sepatu": "#6a4a38",
            "rambut": _kerudung_ungu, "wajah": _wajah(rx=0.052, ry=0.074, tebal=0.014, bulu_mata=True, mulut=0.05),
        },
    }


def buat(folder, kol, kol_tg, siapa=None):
    folder = Path(folder)
    S = spek(folder / "tokoh_baru")
    siapa = siapa or tuple(S)
    hasil = {}
    for n in siapa:
        s = dict(S[n])
        hasil[n] = Tokoh(n, s, folder / "wajah_tokoh_baru", kol, kol_tg)
    return hasil


def gaya_wajah(nama, folder):
    """Gaya wajah hidup (untuk WH.pasang) dari spek tokoh baru."""
    g = dict(spek(Path(folder) / "tokoh_baru")[nama]["wajah"])
    return g


def sepeda(nama, kol, lokasi=(0, 0, 0), putar=0.0):
    """Sepeda anak sederhana (rangka merah, roda hitam)."""
    akar = B.kosong(nama, lokasi, koleksi=kol)
    akar.rotation_euler = (0, 0, putar)
    roda = M.polos(f"{nama}_roda", "#1c1c20", kasar=0.6)
    rangka = M.polos(f"{nama}_rangka", "#d0332e", kasar=0.35, kilap=0.4)
    for s in (-1, 1):
        ob = B.silinder(f"{nama}_roda_{s}", 0.26, 0.05, (s * 0.42, 0, 0.26), bahan=roda, induk=akar, koleksi=kol, seg=28)
        ob.rotation_euler = (0, r(90), r(90))
        ob.rotation_euler = (r(90), 0, r(90))
    B.kotak(f"{nama}_rangka", (0.84, 0.05, 0.05), (0, 0, 0.5), 0.01, bahan=rangka, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_tiang_sadel", (0.05, 0.05, 0.3), (-0.15, 0, 0.62), 0.01, bahan=rangka, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_sadel", (0.22, 0.12, 0.05), (-0.15, 0, 0.78), 0.02, bahan=M.polos(f"{nama}_sadel", "#222222"), induk=akar, koleksi=kol)
    B.kotak(f"{nama}_stang_tiang", (0.05, 0.05, 0.36), (0.36, 0, 0.66), 0.01, bahan=rangka, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_stang", (0.05, 0.5, 0.04), (0.36, 0, 0.84), 0.01, bahan=M.polos(f"{nama}_stang", "#c9c9c9", kilap=0.5), induk=akar, koleksi=kol)
    return akar
