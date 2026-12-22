"""Murid SMA Tunas Bangsa untuk "Mukaku Jadi Stiker WA" Bagian 1: teman sekelas Arga yang memegang HP dan
tertawa melihat stiker. Semuanya tokoh baru dengan wajah sendiri, seragam SMA (kemeja putih, celana atau rok abu),
dibuat dengan perakit tokoh balok arga.tokoh.Tokoh supaya bisa digerakkan dengan gerak_halus dan jalan_halus.
Mereka hanya tampil kecil dan agak buram di latar (lorong dan kelas).
"""
import math
from pathlib import Path

from arga import bahan as M
from arga import bentuk as B
from arga.tokoh import Tokoh

# kulit, celana/rok, rambut, gaya rambut, putri
MURID = {
    "dimas": ("#d9904e", "#7a7f86", "#1d1410", "jabrik", False),
    "sinta": ("#eaa463", "#80858c", "#2a1a12", "kuncir", True),
    "raka": ("#c98048", "#757a82", "#141010", "cepak", False),
    "bima": ("#e09a58", "#7c8188", "#2a2018", "poni", False),
    "wulan": ("#f0ad66", "#80858c", "#f2f0ea", "kerudung", True),
}
SKALA = {"dimas": 1.2, "sinta": 1.15, "raka": 1.22, "bima": 1.18, "wulan": 1.15}
WAJAH = {
    "dimas": {"jarak": 0.16, "y": 0.5, "rx": 0.034, "ry": 0.05, "alis": (36, 26, 22, 255), "tebal_alis": 0.016, "y_mulut": 0.67,
              "lebar_mulut": 0.046, "pipi": (236, 118, 96, 110)},
    "sinta": {"jarak": 0.15, "y": 0.51, "rx": 0.038, "ry": 0.056, "alis": (40, 28, 24, 255), "tebal_alis": 0.012, "bulu_mata": True,
              "y_mulut": 0.68, "lebar_mulut": 0.036, "pipi": (244, 122, 118, 150)},
    "raka": {"jarak": 0.17, "y": 0.49, "rx": 0.032, "ry": 0.046, "alis": (30, 22, 18, 255), "tebal_alis": 0.02, "y_mulut": 0.68,
             "lebar_mulut": 0.05, "pipi": (226, 112, 90, 110)},
    "bima": {"jarak": 0.155, "y": 0.5, "rx": 0.036, "ry": 0.052, "alis": (40, 30, 24, 255), "tebal_alis": 0.015, "y_mulut": 0.67,
             "lebar_mulut": 0.044, "pipi": (232, 116, 96, 120)},
    "wulan": {"jarak": 0.15, "y": 0.52, "rx": 0.039, "ry": 0.058, "alis": (60, 40, 30, 255), "tebal_alis": 0.011, "bulu_mata": True,
              "y_mulut": 0.68, "lebar_mulut": 0.035, "pipi": (246, 124, 120, 160)},
}


def _rambut(gaya, warna):
    def f(t):
        m = M.polos(t.nama + "_rambut_b", warna, kasar=0.75)
        kw, kd, kh = t.ukuran_kepala
        atas = kh + 0.02
        if gaya == "kerudung":
            t.bagian("kerudung", (kw * 1.1, kd * 1.1, kh * 1.02), (0, 0.02, kh * 0.5 + 0.02), m, tumpul=0.08)
            t.bagian("kerudung_dada", (kw * 0.95, kd * 0.75, 0.2), (0, 0.0, -0.04), m, tumpul=0.06)
            return
        t.bagian("rambut_atas", (kw * 1.05, kd * 1.05, 0.1), (0, 0, atas - 0.02), m, tumpul=0.045)
        t.bagian("rambut_belakang", (kw * 1.05, 0.1, kh * 0.5), (0, kd / 2 - 0.03, atas - kh * 0.25), m, tumpul=0.035)
        if gaya == "jabrik":
            for i in range(5):
                ob = t.bagian(f"jabrik_{i}", (0.1, 0.1, 0.12), (-kw * 0.36 + i * kw * 0.18, -kd * 0.1, atas + 0.06), m, tumpul=0.03, lancip=0.3)
                ob.rotation_euler = (math.radians(-15), math.radians((i - 2) * 10), 0)
        elif gaya == "poni":
            t.bagian("poni", (kw * 0.98, 0.08, 0.14), (0, -kd / 2 + 0.02, atas - 0.08), m, tumpul=0.035)
        elif gaya == "kuncir":
            t.bagian("rambut_samping", (kw * 1.08, kd * 0.7, kh * 0.55), (0, kd * 0.18, atas - kh * 0.3), m, tumpul=0.04)
            t.bulat("kuncir", 0.08, (0, kd / 2 + 0.06, atas - 0.1), m, (0.9, 1.0, 1.4))
    return f


def buat(nama, folder, kol, kol_tg):
    kulit, celana, rambut, gaya, putri = MURID[nama]
    spek = {
        "kulit": kulit,
        "kepala": (0.52, 0.45, 0.48) if not putri else (0.5, 0.44, 0.47),
        "badan": (0.44, 0.28, 0.46) if not putri else (0.42, 0.27, 0.42),
        "tinggi_kaki": 0.4 if not putri else 0.36,
        "celana_panjang": True,
        "lengan_panjang": gaya == "kerudung",
        "baju": "#f4f2ec",
        "celana": celana,
        "sepatu": "#1d1a18",
        "sarung": putri,
        "wajah": dict(WAJAH[nama]),
        "rambut": _rambut(gaya, rambut),
    }
    t = Tokoh(nama, spek, Path(folder) / "wajah_murid", kol, kol_tg)
    # HP kecil di tangan kanan, layar menghadap wajah
    hp = B.kotak(f"{nama}_hp", (0.12, 0.016, 0.22), (0, -0.09, -0.27), 0.015, bahan=M.polos(f"{nama}_hp_b", "#2b2f3a", 0.35, 0.4),
                 induk=t.bahu["R"], koleksi=kol)
    hp.rotation_euler = (math.radians(70), 0, 0)
    B.bidang(f"{nama}_hp_layar", 0.1, 0.19, (0, -0.0095, 0), (0, 0, 0), M.cahaya(f"{nama}_hp_layar_b", "#d9f0e4", 1.5), hp, kol_tg)
    return t
