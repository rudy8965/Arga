"""Tokoh kilas balik 1998 untuk "Surat di Saku Seragam" Bagian 2: Abah muda, Darto, Ratih dan Bunda muda, ditambah
dua teman sekolah samar untuk adegan khayalan. Semuanya tokoh baru dengan wajah sendiri (permintaan Xb 21 Des:
"Buat berwajah"), seragam SMA 1998 (kemeja putih, celana atau rok abu-abu), memakai perakit tokoh balok
arga.tokoh.Tokoh supaya bisa digerakkan dengan gerak_halus, jalan_halus dan duduk_halus. Di video mereka tampil sepia.

Anak laki-laki: rambut pendek belah tengah (Abah muda) atau ikal mengembang (Darto), kemeja seragam, celana panjang.
Anak perempuan: dua kepang panjang yang bergoyang, rok sekolah panjang.
"""
import math
from pathlib import Path

from arga import bahan as M
from arga import bentuk as B
from arga.tokoh import Tokoh

# kulit, kemeja seragam, celana/rok abu-abu SMA, rambut, sepatu
MUDA = {"abah_muda": ("#d98e4a", "#f3efe4", "#7a7f86", "#1d1410", "#1a1612"),
        "darto": ("#c9824a", "#efeadd", "#757a82", "#241811", "#1a1612"),
        "ratih": ("#eaa463", "#f5f1e6", "#80858c", "#1a120e", "#2a2420"),
        "bunda_muda": ("#f0ad66", "#f6f2e8", "#7c8188", "#2a1a12", "#2a2420")}
# wajah tiap tokoh muda berbeda: jarak dan ukuran mata, tebal alis, letak mulut, warna pipi
WAJAH_MUDA = {
    "abah_muda": {"jarak": 0.16, "y": 0.5, "rx": 0.036, "ry": 0.052, "alis": (36, 26, 22, 255), "tebal_alis": 0.016,
                  "y_mulut": 0.67, "lebar_mulut": 0.042, "pipi": (236, 118, 96, 120)},
    "darto": {"jarak": 0.17, "y": 0.49, "rx": 0.032, "ry": 0.046, "alis": (30, 22, 18, 255), "tebal_alis": 0.02,
              "y_mulut": 0.68, "lebar_mulut": 0.05, "pipi": (226, 112, 90, 110)},
    "ratih": {"jarak": 0.15, "y": 0.51, "rx": 0.038, "ry": 0.056, "alis": (40, 28, 24, 255), "tebal_alis": 0.012,
              "bulu_mata": True, "y_mulut": 0.68, "lebar_mulut": 0.034, "pipi": (244, 122, 118, 150)},
    "bunda_muda": {"jarak": 0.15, "y": 0.5, "rx": 0.04, "ry": 0.06, "alis": (70, 44, 32, 255), "tebal_alis": 0.01,
                   "bulu_mata": True, "y_mulut": 0.67, "lebar_mulut": 0.036, "pipi": (248, 126, 120, 170)},
}
# teman sekolah di adegan khayalan (berwarna, jauh dan buram)
TEMAN = {"teman_a": ("#e0a066", "#f2f0ea", "#8a8f96", "#2a2018"), "teman_b": ("#d99458", "#f2f0ea", "#6f7c94", "#201812")}

SKALA = {"abah_muda": 1.22, "darto": 1.2, "ratih": 1.15, "bunda_muda": 1.15, "teman_a": 1.18, "teman_b": 1.16}


def _wajah_samar():
    return {"jarak": 0.15, "y": 0.5, "rx": 0.03, "ry": 0.04, "alis": (60, 44, 34, 255), "tebal_alis": 0.01, "y_mulut": 0.66,
            "lebar_mulut": 0.03, "pipi": (230, 120, 100, 90)}


def _rambut_belah(warna):
    def f(t):
        m = M.polos(t.nama + "_rambut_b", warna, kasar=0.75)
        kw, kd, kh = t.ukuran_kepala
        atas = kh + 0.02
        t.bagian("rambut_atas", (kw * 1.05, kd * 1.05, 0.1), (0, 0, atas - 0.02), m, tumpul=0.045)
        t.bagian("rambut_belakang", (kw * 1.05, 0.1, kh * 0.5), (0, kd / 2 - 0.03, atas - kh * 0.25), m, tumpul=0.035)
        for sisi in (-1, 1):
            ob = t.bagian(f"rambut_jambul_{sisi}", (kw * 0.5, kd * 0.5, 0.06), (sisi * kw * 0.24, -kd * 0.18, atas + 0.035), m,
                          tumpul=0.028)
            ob.rotation_euler = (0, math.radians(-sisi * 12), 0)
    return f


def _rambut_ikal(warna):
    def f(t):
        m = M.polos(t.nama + "_rambut_b", warna, kasar=0.85)
        kw, kd, kh = t.ukuran_kepala
        atas = kh + 0.02
        t.bagian("rambut_dasar", (kw * 1.06, kd * 1.06, 0.12), (0, 0, atas - 0.03), m, tumpul=0.05)
        for i in range(10):
            a = i * 2 * math.pi / 10
            t.bulat(f"ikal_{i}", 0.085, (math.cos(a) * kw * 0.38, math.sin(a) * kd * 0.36 + 0.02, atas + 0.03), m, (1, 1, 0.8))
        t.bulat("ikal_tengah", 0.12, (0, 0.02, atas + 0.06), m, (1.3, 1.2, 0.8))
    return f


def _rambut_kepang(warna):
    """Rambut lurus berponi dan dua kepang panjang di belakang telinga. Ruas kepang disimpan di t.kepang untuk diayun."""
    def f(t):
        m = M.polos(t.nama + "_rambut_b", warna, kasar=0.75)
        pita = M.polos(t.nama + "_pita_b", "#5a4030", kasar=0.6)
        kw, kd, kh = t.ukuran_kepala
        atas = kh + 0.02
        t.bagian("rambut_atas", (kw * 1.06, kd * 1.06, 0.12), (0, 0.01, atas - 0.03), m, tumpul=0.05)
        t.bagian("rambut_belakang", (kw * 1.06, 0.12, kh * 0.85), (0, kd / 2 - 0.03, atas - kh * 0.42), m, tumpul=0.04)
        t.bagian("rambut_poni", (kw * 0.95, 0.06, 0.1), (0, -kd / 2 + 0.01, atas - 0.06), m, tumpul=0.03)
        t.kepang = {}
        for sisi in (-1, 1):
            akar = B.kosong(f"{t.nama}_kepang_akar_{sisi}", (sisi * (kw / 2 + 0.01), kd * 0.12, kh * 0.38), t.kepala, t.kol)
            ruas = []
            induk = akar
            for i in range(6):
                sendi = B.kosong(f"{t.nama}_kepang_{sisi}_{i}", (0, 0, 0 if i == 0 else -0.07), induk, t.kol)
                B.bola(f"{t.nama}_kepang_{sisi}_{i}_simpul", 0.042 - i * 0.003, (0, 0, -0.035), (1, 0.9, 1.15), m, sendi, t.kol, seg=14)
                ruas.append(sendi)
                induk = sendi
            B.bola(f"{t.nama}_kepang_{sisi}_pita", 0.03, (0, 0, -0.08), (1.4, 0.8, 0.7), pita, induk, t.kol, seg=12)
            t.kepang[sisi] = ruas
    return f


def buat(nama, folder, kol, kol_tg):
    folder = Path(folder)
    if nama in TEMAN:
        kulit, baju, celana, rambut = TEMAN[nama]
        sepatu = "#2a2622"
    else:
        kulit, baju, celana, rambut, sepatu = MUDA[nama]
    putri = nama in ("ratih", "bunda_muda")
    spek = {
        "kulit": kulit,
        "kepala": (0.52, 0.45, 0.48) if not putri else (0.5, 0.44, 0.47),
        "badan": (0.44, 0.28, 0.46) if not putri else (0.42, 0.27, 0.42),
        "tinggi_kaki": 0.4 if not putri else 0.36,
        "celana_panjang": True,
        "baju": baju,
        "celana": celana,
        "sepatu": sepatu,
        "sarung": putri,
        "wajah": dict(WAJAH_MUDA.get(nama) or _wajah_samar()),
        "rambut": {"abah_muda": _rambut_belah(rambut), "darto": _rambut_ikal(rambut), "teman_a": _rambut_belah(rambut),
                   "teman_b": _rambut_ikal(rambut)}.get(nama, _rambut_kepang(rambut)),
    }
    t = Tokoh(nama, spek, folder / "wajah_muda", kol, kol_tg)
    if not hasattr(t, "kepang"):
        t.kepang = {}
    return t


def ayun_kepang(t, f0, f1, fps=30, kuat=1.0, angin=0.0, fase=0.0):
    """Kepang bergoyang pelan mengikuti waktu (dan sedikit tertiup angin ke arah +x kalau angin > 0)."""
    for sisi, ruas in t.kepang.items():
        for i, s in enumerate(ruas):
            for f in range(f0, f1 + 1, 2):
                d = f / fps
                gx = math.radians(kuat * (4 + i * 1.5) * math.sin(2 * math.pi * 0.7 * d + fase + i * 0.5 + sisi))
                gy = math.radians(kuat * (3 + i) * math.sin(2 * math.pi * 0.5 * d + fase + i * 0.4) + angin * (2 + i * 1.2))
                s.rotation_euler = (gx, gy, 0)
                s.keyframe_insert("rotation_euler", frame=f)
