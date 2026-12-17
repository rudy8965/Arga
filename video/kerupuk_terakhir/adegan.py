"""Video contoh 'Kerupuk Terakhir' (Bagian 1/3): Arga dan Kak Nayla rebutan kerupuk terakhir.

Storyboard per kalimat ada di storyboard.md di folder ini.
"""
from pathlib import Path
import bpy
from mathutils import Vector
from arga import gerak as G
from arga import render as R
from tokoh import keluarga
from . import latar, tekstur

FPS = 24
JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "KERUPUK TINGGAL SATU,", "baris2": "KAKAK IKUT NGINCER", "kecil": "Kerupuk Terakhir"}

# (frame mulai, frame selesai, teks subtitle)
SUBTITLE = [
    (1, 72, "Kerupuk di toples\ntinggal satu."),
    (73, 144, "Arga sudah mengincarnya\nsejak pulang sekolah."),
    (145, 216, "Sayangnya,\nKak Nayla juga."),
    (217, 300, "Dan malam itu,\ntidak ada yang mau mengalah."),
]
FRAME_AKHIR = 300
FRAME_SAMPUL = 292  # saat keduanya sama-sama meraih toples
_SIMPAN = {}


def _tengah_kepala(t):
    """Titik tengah kepala tokoh di dunia, untuk sasaran kamera."""
    bpy.context.view_layer.update()
    kh = t.ukuran_kepala[2]
    return tuple(t.kepala.matrix_world @ Vector((0, 0, kh / 2 + 0.02)))


def bangun(folder_kerja, mutu="pratinjau"):
    folder_kerja = Path(folder_kerja)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS)
    # kerupuk ada di dalam toples kaca berdinding: perlu pantulan tembus lebih banyak
    sc.cycles.max_bounces = 8
    sc.cycles.transmission_bounces = 8
    sc.frame_start, sc.frame_end = 1, FRAME_AKHIR
    kol = bpy.data.collections.new("bergaris")
    kol_tg = bpy.data.collections.new("tanpa_garis")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.garis_tepi(sc, kol)
    R.dunia(sc, "#1c1a22", 0.25)

    tx = tekstur.semua(folder_kerja / "tekstur")
    toples = latar.buat(kol, kol_tg, tx)
    kel = keluarga.buat(folder_kerja, kol, kol_tg, siapa=("arga", "nayla"))
    arga, nayla = kel["arga"], kel["nayla"]
    arga.taruh(-0.48, 0.76, skala=1.28)
    nayla.taruh(0.48, 0.74, skala=1.34)

    # ---------- gerak dasar sepanjang video ----------
    for i, t in enumerate((arga, nayla)):
        G.napas(t, 1, FRAME_AKHIR, tempo=44 + i * 6, acak=i)
        G.goyang_kepala(t, 1, FRAME_AKHIR, besar=1.5, tempo=40, acak=i)
        for s in ("L", "R"):
            G.lengan(t, s, 1, (0, 0, 0))

    # S1 (1-72): Arga memandangi toples, tangannya pelan maju; Kak Nayla menunduk ke tehnya
    G.toleh(arga, 1, 30, 10, 22, angguk=(8, 16))
    G.ekspresi(arga, 1, mata="buka", mulut="diam")
    G.ekspresi(arga, 40, mata="kaget", mulut="o")
    G.ekspresi(arga, 58, mata="senang", mulut="senyum")
    G.lengan(arga, "R", 30, (0, 0, 0))
    G.lengan(arga, "R", 72, (-38, 0, 8))
    G.toleh(nayla, 1, 72, -4, -2, angguk=(14, 16))
    G.ekspresi(nayla, 1, mata="buka", mulut="diam")
    G.lengan(nayla, "R", 1, (-25, 0, -5))

    # S2 (73-144): close-up Arga, senyum lebar, kepala miring, tangan terus maju
    G.miring(arga, 73, 0)
    G.miring(arga, 100, -8)
    G.ekspresi(arga, 73, mata="senang", mulut="lebar")
    G.ekspresi(arga, 118, mata="lirik_kanan", mulut="senyum")
    G.lengan(arga, "R", 144, (-55, 0, 12))
    G.toleh(arga, 73, 120, 22, 26, angguk=(16, 18))

    # S3 (145-216): close-up Kak Nayla, melirik curiga lalu menoleh ke Arga
    G.ekspresi(nayla, 145, mata="lirik_kiri", mulut="diam")
    G.toleh(nayla, 150, 190, -2, -24, angguk=(16, 4))
    G.ekspresi(nayla, 168, mata="curiga", mulut="miring")
    G.lengan(nayla, "R", 150, (-25, 0, -5))
    G.lengan(nayla, "L", 170, (0, 0, 0))
    G.lengan(nayla, "L", 214, (-40, 0, -10))
    G.kedip(nayla, 200, "curiga")

    # S4 (217-300): keduanya saling tatap, lalu sama-sama melirik toples
    G.miring(arga, 217, -8)
    G.miring(arga, 228, 0)
    G.toleh(arga, 217, 232, 26, 34, angguk=(18, 2))
    G.ekspresi(arga, 222, mata="kaget", mulut="o")
    G.ekspresi(arga, 250, mata="curiga", mulut="cemberut")
    G.toleh(nayla, 217, 232, -24, -30, angguk=(4, 2))
    G.toleh(arga, 262, 278, 34, 22, angguk=(2, 18))
    G.toleh(nayla, 266, 282, -30, -20, angguk=(2, 18))
    G.ekspresi(nayla, 262, mata="curiga", mulut="cemberut")
    G.lengan(arga, "R", 260, (-55, 0, 12))
    G.lengan(arga, "R", 290, (-62, 0, 16))
    G.lengan(nayla, "L", 260, (-40, 0, -10))
    G.lengan(nayla, "L", 290, (-55, 0, -18))

    for i, t in enumerate((arga, nayla)):
        G.kedip_rutin(t, 1, FRAME_AKHIR, acak=i + 3)
        G.terapkan(t)

    # ---------- kamera ----------
    sc.frame_set(1)
    ka = _tengah_kepala(arga)
    kn = _tengah_kepala(nayla)
    zt = (ka[2] + kn[2]) / 2
    k1 = R.Kamera("kam_s1", (0, -2.6, zt + 0.05), (0, 0.5, zt - 0.2), lensa=34, fstop=2.8, fokus=arga.kepala)
    k1.ke(1, (0.06, -2.65, zt + 0.06), (0, 0.5, zt - 0.19))
    k1.ke(72, (0.0, -2.3, zt + 0.02), (-0.05, 0.5, zt - 0.22))
    # close-up: kepala mengisi sekitar dua pertiga lebar layar, meja dan toples tampak di bawah
    k2 = R.Kamera("kam_s2", (ka[0] + 0.5, ka[1] - 2.35, ka[2] - 0.02), ka, lensa=42, fstop=1.8, fokus=arga.kepala)
    k2.ke(73, (ka[0] + 0.55, ka[1] - 2.4, ka[2] - 0.02), (ka[0] + 0.05, ka[1], ka[2] - 0.2))
    k2.ke(144, (ka[0] + 0.42, ka[1] - 2.15, ka[2] - 0.01), (ka[0] + 0.03, ka[1], ka[2] - 0.17))
    k3 = R.Kamera("kam_s3", (kn[0] - 0.5, kn[1] - 2.33, kn[2] - 0.02), kn, lensa=42, fstop=1.8, fokus=nayla.kepala)
    k3.ke(145, (kn[0] - 0.4, kn[1] - 2.38, kn[2] - 0.02), (kn[0] - 0.05, kn[1], kn[2] - 0.2))
    k3.ke(216, (kn[0] - 0.55, kn[1] - 2.13, kn[2]), (kn[0] - 0.03, kn[1], kn[2] - 0.17))
    k4 = R.Kamera("kam_s4", (0, -0.95, 0.86), (0, 0.6, zt - 0.28), lensa=28, fstop=2.4, fokus=toples["kaca"])
    k4.ke(217, (0, -1.0, 0.84), (0, 0.6, zt - 0.3))
    k4.ke(300, (0, -0.82, 0.88), (0, 0.6, zt - 0.26))
    _SIMPAN.update(zt=zt, toples=toples, arga=arga, nayla=nayla)
    R.potong(sc, 1, k1)
    R.potong(sc, 73, k2)
    R.potong(sc, 145, k3)
    R.potong(sc, 217, k4)
    return sc


def kamera_sampul(sc):
    """Kamera khusus sampul: rendah di depan toples, kedua tokoh di bagian atas layar."""
    zt = _SIMPAN["zt"]
    return R.Kamera("kam_sampul", (0, -1.75, 1.0), (0, 0.6, zt - 0.52), lensa=28, fstop=4.0,
                    fokus=_SIMPAN["toples"]["kaca"])
