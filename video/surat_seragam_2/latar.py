"""Latar baru "Surat di Saku Seragam" Bagian 2. Tiga tempat dibangun di satu adegan Blender, berjauhan di sumbu X:

  ruang makan pagi   x = 0     meja panjang bertaplak kotak-kotak, kursi plastik warna-warni, lampu gantung rotan
                               menyala, jam dinding, lemari piring kaca, jendela bertirai tipis, toples kerupuk
  koridor sekolah    x = 60    koridor kelas 3-B dan 3-C, jendela nako, lampu neon menyala, bangku panjang, tegel
                               (dipakai untuk kilas balik 1998 dan khayalan Arga di sekolah yang sama)
  meja kelas         x = 90    meja kayu kelas di bawah lampu neon, untuk sisipan dekat (menulis, menukar surat)
  halaman sekolah    x = 120   pohon jambu besar berbuah, bangku semen melingkari batang, pagar dan gerbang,
                               matahari sore rendah yang terlihat di langit

Lampu yang terlihat di gambar selalu menjadi sumber cahayanya, dan bayangan jatuh menjauhi lampu.
"""
import math
import random
import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import cahaya_lembut as CL
from . import benda as BD

# ruang makan
MEJA = (-0.85, 1.15, -0.45, 0.45)     # x0, x1, y0, y1
MEJA_Z = 0.64
KURSI = {"abah": (-0.2, 0.74, 0), "arga": (0.72, 0.74, 0), "bunda": (-0.2, -0.74, 180), "nayla": (0.72, -0.74, 180)}
TINGGI_KURSI = {"abah": 0.3, "bunda": 0.29, "arga": 0.36, "nayla": 0.36}
WARNA_KURSI = {"abah": "#3f9a6a", "bunda": "#d9534a", "arga": "#3f7fd0", "nayla": "#f0b63a"}
LAMPU = (0.15, 0.0, 1.95)
DINDING = {"x0": -2.4, "x1": 2.9, "y0": -2.1, "y1": 2.05, "z": 2.75}

KORIDOR_X = 60.0
KELAS_X = 90.0
BANGKU_JENDELA = (KORIDOR_X + 0.8, -0.85)   # bangku di sisi jendela: anak yang duduk di sini jadi siluet
HALAMAN_X = 120.0


def _lantai(nama, w, d, lok, bahan, ulang, kol):
    return B.lantai(nama, w, d, lok, ulang, bahan, kol)


# ================================================================== ruang makan
def ruang_makan(kol, kol_tg, tx):
    L = {}
    D = DINDING
    lantai = M.gambar("rm_lantai", tx["lantai"], kasar=0.35, ulang=(1, 1))
    lebar, dalam = D["x1"] - D["x0"], D["y1"] - D["y0"]
    _lantai("rm_lantai", lebar, dalam, ((D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2, 0), lantai, (lebar / 1.6, dalam / 1.6), kol)
    cat = M.polos("rm_cat", "#f5e3c6", kasar=0.9)
    cat_bawah = M.polos("rm_cat_bawah", "#c98f5f", kasar=0.8)
    lis = M.polos("rm_lis", "#fbf4e6", kasar=0.5)
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    # dinding belakang (+y), dinding depan (-y), kiri (-x). Dinding kanan (+x) punya pintu ke ruang tengah.
    B.kotak("rm_dinding_utara", (lebar, 0.1, D["z"]), (cx, D["y1"] + 0.05, D["z"] / 2), 0.0, bahan=cat, koleksi=kol)
    B.kotak("rm_dinding_selatan", (lebar, 0.1, D["z"]), (cx, D["y0"] - 0.05, D["z"] / 2), 0.0, bahan=cat, koleksi=kol)
    B.kotak("rm_dinding_barat", (0.1, dalam, D["z"]), (D["x0"] - 0.05, cy, D["z"] / 2), 0.0, bahan=cat, koleksi=kol)
    for nama, y0, y1 in (("a", D["y0"], -0.15), ("b", 1.05, D["y1"])):
        B.kotak(f"rm_dinding_timur_{nama}", (0.1, y1 - y0, D["z"]), (D["x1"] + 0.05, (y0 + y1) / 2, D["z"] / 2), 0.0, bahan=cat, koleksi=kol)
    B.kotak("rm_dinding_timur_atas", (0.1, 1.2, 0.6), (D["x1"] + 0.05, 0.45, D["z"] - 0.3), 0.0, bahan=cat, koleksi=kol)
    # lorong di balik pintu (lebih redup)
    B.kotak("rm_lorong_dinding", (0.1, 2.0, D["z"]), (D["x1"] + 1.4, 0.45, D["z"] / 2), 0.0, bahan=M.polos("rm_lorong", "#e8d2b0", 0.9), koleksi=kol)
    _lantai("rm_lorong_lantai", 1.4, 2.0, (D["x1"] + 0.7, 0.45, 0), lantai, (1, 1.3), kol)
    # panel kayu bawah dan lis
    for nama, a, b, nrm in (("utara", (D["x0"], D["y1"]), (D["x1"], D["y1"]), (0, -1)), ("selatan", (D["x0"], D["y0"]), (D["x1"], D["y0"]), (0, 1)),
                            ("barat", (D["x0"], D["y0"]), (D["x0"], D["y1"]), (1, 0))):
        tengah = ((a[0] + b[0]) / 2 + nrm[0] * 0.02, (a[1] + b[1]) / 2 + nrm[1] * 0.02)
        pj = math.dist(a, b)
        uk = (pj, 0.03, 0.85) if nrm[1] else (0.03, pj, 0.85)
        B.kotak(f"rm_panel_{nama}", uk, (tengah[0], tengah[1], 0.425), 0.0, bahan=cat_bawah, koleksi=kol)
        uk2 = (pj, 0.05, 0.05) if nrm[1] else (0.05, pj, 0.05)
        B.kotak(f"rm_lis_{nama}", uk2, (tengah[0], tengah[1], 0.86), 0.01, bahan=lis, koleksi=kol)
    B.kotak("rm_plafon", (lebar, dalam, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=M.polos("rm_plafon_b", "#fbf6ec", 0.9), koleksi=kol)

    # jendela pagi di dinding utara, tirai tipis
    jx, jz = -1.15, 1.5
    langit = M.cahaya("rm_luar_pagi", "#fff4dc", kuat=3.2)
    B.bidang("rm_kaca_luar", 1.1, 1.0, (jx, D["y1"] + 0.02, jz), (0, 0, math.pi), langit, None, kol_tg)
    bingkai = M.polos("rm_bingkai_jendela", "#fffaf0", 0.5)
    for dx in (-0.57, 0.0, 0.57):
        B.kotak(f"rm_jendela_v_{dx}", (0.05, 0.09, 1.08), (jx + dx, D["y1"] - 0.01, jz), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.52, 0.52):
        B.kotak(f"rm_jendela_h_{dz}", (1.2, 0.09, 0.05), (jx, D["y1"] - 0.01, jz + dz), 0.01, bahan=bingkai, koleksi=kol)
    B.kotak("rm_ambang", (1.3, 0.18, 0.04), (jx, D["y1"] - 0.08, jz - 0.56), 0.01, bahan=bingkai, koleksi=kol)
    tirai_b = M.polos("rm_tirai", "#fff1d6", kasar=0.95)
    tirai_b.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.35
    L["tirai"] = []
    for i, dx in enumerate((-0.42, -0.27, 0.27, 0.42)):
        ob = B.kotak(f"rm_tirai_{i}", (0.16, 0.03, 1.25), (jx + dx, D["y1"] - 0.09, jz + 0.02), 0.012, bahan=tirai_b, koleksi=kol)
        L["tirai"].append(ob)
    B.silinder("rm_gorden_rel", 0.012, 1.5, (jx, D["y1"] - 0.09, jz + 0.67), bahan=M.polos("rm_rel", "#8a5a3a", 0.4), koleksi=kol,
               seg=10).rotation_euler = (0, math.pi / 2, 0)
    # cahaya pagi dari jendela (masuk miring ke meja)
    L["matahari_pagi"] = R.lampu_bidang("rm_cahaya_jendela", (jx, D["y1"] + 0.4, jz + 0.4), (0.0, 0.0, 0.5), "#fff0d0",
                                        watt=260, ukuran=1.1, koleksi=kol_tg)

    # jam dinding di dinding utara (kanan jendela)
    L["jam"], L["jarum"] = BD.jam_dinding(kol, kol_tg, tx, (0.55, D["y1"] - 0.04, 1.95), normal_y=-1)

    # lemari piring kaca di dinding barat
    kayu = M.polos("rm_lemari_kayu", "#7d4b2b", kasar=0.45, kilap=0.2)
    lx = D["x0"] + 0.25
    B.kotak("rm_lemari_badan", (0.42, 1.2, 1.7), (lx, 0.2, 0.85), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("rm_lemari_dalam", (0.02, 1.06, 0.9), (lx + 0.2, 0.2, 1.2), 0.0, bahan=M.polos("rm_lemari_dalam_b", "#f1dfc0", 0.8), koleksi=kol)
    R.lampu_titik("rm_lemari_lampu", (lx + 0.12, 0.2, 1.6), "#ffe2b8", watt=6, jari=0.05, koleksi=kol_tg)
    for z in (0.95, 1.35):
        B.kotak(f"rm_rak_{z}", (0.36, 1.06, 0.02), (lx + 0.02, 0.2, z), 0.0, bahan=kayu, koleksi=kol)
    rnd = random.Random(4)
    warna_piring = ["#f7f3ea", "#9cc9d6", "#f2c94c", "#e58b6d"]
    for i in range(6):
        z = 0.97 if i < 3 else 1.37
        y = -0.2 + (i % 3) * 0.38
        ob = B.silinder(f"rm_piring_{i}", 0.12, 0.015, (lx + 0.02, y, z + 0.12), bahan=M.polos(f"rm_piring_{i}_b", warna_piring[i % 4], 0.3, 0.4),
                        koleksi=kol, seg=28)
        ob.rotation_euler = (0, math.radians(75), 0)
    for i in range(4):
        B.silinder(f"rm_cangkir_{i}", 0.04, 0.08, (lx + 0.03, -0.25 + i * 0.22, 1.4), bahan=M.polos(f"rm_cangkir_{i}_b", warna_piring[(i + 1) % 4], 0.3, 0.3),
                   koleksi=kol, seg=18)
    # pigura keluarga di dinding selatan, kalender di dinding barat
    for i, (x, w, h, isi) in enumerate(((-0.9, 0.42, 0.32, "#a9cbb8"), (-0.25, 0.3, 0.38, "#e4b78f"), (0.45, 0.5, 0.36, "#9fb7d9"))):
        B.kotak(f"rm_pigura_{i}", (w, 0.03, h), (x, D["y0"] + 0.02, 1.65), 0.01, bahan=M.polos(f"rm_pigura_{i}_b", "#6d4429", 0.4), koleksi=kol)
        B.kotak(f"rm_pigura_isi_{i}", (w - 0.06, 0.02, h - 0.06), (x, D["y0"] + 0.035, 1.65), 0.0, bahan=M.polos(f"rm_pigura_isi_{i}_b", isi, 0.7), koleksi=kol)
    # tanaman pot di sudut timur laut, daun bergoyang
    pot = M.polos("rm_pot", "#c26a45", kasar=0.7)
    B.silinder("rm_pot", 0.17, 0.34, (2.45, 1.7, 0.17), jari_atas=0.21, bahan=pot, koleksi=kol, tumpul=0.02)
    daun = M.polos("rm_daun", "#4f9550", kasar=0.6)
    L["daun"] = []
    for i in range(8):
        a = i * 2 * math.pi / 8
        ob = B.bola(f"rm_daun_{i}", 0.16, (2.45 + math.cos(a) * 0.13, 1.7 + math.sin(a) * 0.13, 0.62 + (i % 3) * 0.13),
                    (0.55, 0.32, 1.35), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.55, -math.cos(a) * 0.55, a)
        L["daun"].append(ob)

    # meja, kursi, lampu
    x0, x1, y0, y1 = MEJA
    BD.meja_makan(kol, x0, x1, y0, y1, MEJA_Z, tx)
    L["kursi"] = {}
    for n, (x, y, rot) in KURSI.items():
        L["kursi"][n] = BD.kursi_plastik(f"kursi_{n}", (x, y + (0.04 if rot == 0 else -0.04)), TINGGI_KURSI[n], rot, WARNA_KURSI[n], kol)
        CL.bayang_benda(f"bayang_kursi_{n}", (x, y, 0), (0.6, 0.6), kol_tg, kuat=0.5)
    CL.bayang_benda("bayang_meja", ((x0 + x1) / 2, 0, 0), (x1 - x0 + 0.3, y1 - y0 + 0.3), kol_tg, kuat=0.4)
    BD.lampu_rotan(kol, kol_tg, tx, LAMPU)
    L["lampu_rotan"] = R.lampu_titik("rm_lampu_rotan", (LAMPU[0], LAMPU[1], LAMPU[2] - 0.05), "#ffcf8a", watt=95, jari=0.07, koleksi=kol_tg)
    # gelas teh di meja (milik Abah dan Bunda), toples kerupuk dekat Nayla
    BD.gelas_teh("gelas_abah", kol, kol_tg, (-0.55, 0.28, MEJA_Z))
    BD.gelas_teh("gelas_bunda", kol, kol_tg, (-0.62, -0.25, MEJA_Z))
    CL.bayang_benda("bayang_gelas_abah", (-0.55, 0.28, MEJA_Z), (0.12, 0.12), kol_tg, kuat=0.45)
    CL.bayang_benda("bayang_gelas_bunda", (-0.62, -0.25, MEJA_Z), (0.12, 0.12), kol_tg, kuat=0.45)
    L["toples"], L["toples_tutup"] = BD.toples_kerupuk(kol, kol_tg, (0.85, -0.2), MEJA_Z)
    CL.bayang_benda("bayang_toples", (0.85, -0.2, MEJA_Z), (0.24, 0.24), kol_tg, kuat=0.5)
    # sudut ruangan
    CL.bayang_sudut("rm_sudut_utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(0, -1, 0))
    CL.bayang_sudut("rm_sudut_selatan", (D["x0"], D["y0"], 0), (D["x1"], D["y0"], 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(0, 1, 0))
    CL.bayang_sudut("rm_sudut_barat", (D["x0"], D["y0"], 0), (D["x0"], D["y1"], 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(1, 0, 0))
    CL.pasang_lampu((0.15, 0.0, 0.6), arah_jendela=(-0.4, 1.0), tinggi=2.2, kuat=0.75, koleksi=kol_tg)
    # pantulan cahaya pagi di lantai antara kursi Abah dan Arga (kolong meja tidak gelap pekat)
    R.lampu_bidang("rm_pantul_lantai", (0.3, 1.45, 0.45), (0.3, 0.6, 0.0), "#ffe0b8", watt=18, ukuran=0.8, koleksi=kol_tg)
    return L


# ================================================================== koridor sekolah
def koridor(kol, kol_tg, tx, x0=KORIDOR_X):
    """Koridor kelas memanjang di sumbu X. Kelas di sisi +y (dinding berpintu), jendela nako ke halaman di sisi -y."""
    L = {}
    pj, lb, tg = 12.0, 2.6, 2.9
    tegel = M.gambar("kr_tegel", tx["tegel"], kasar=0.5, ulang=(1, 1))
    _lantai("kr_lantai", pj, lb, (x0, 0, 0), tegel, (pj / 1.4, lb / 1.4), kol)
    hijau = M.polos("kr_cat_hijau", "#7fa48a", kasar=0.85)
    krem = M.polos("kr_cat_krem", "#ece2c6", kasar=0.9)
    # dinding kelas (+y) dengan dua pintu
    yk = lb / 2
    pintu = [(-2.6, "3-B", "papan_3b"), (2.4, "3-C", "papan_3c")]
    titik = [-pj / 2] + [p for c, _, _ in pintu for p in (c - 0.5, c + 0.5)] + [pj / 2]
    for i in range(0, len(titik), 2):
        a, b = titik[i], titik[i + 1]
        B.kotak(f"kr_dinding_kelas_{i}", (b - a, 0.15, 1.0), (x0 + (a + b) / 2, yk + 0.075, 0.5), 0.0, bahan=hijau, koleksi=kol)
        B.kotak(f"kr_dinding_kelas_atas_{i}", (b - a, 0.15, tg - 1.0), (x0 + (a + b) / 2, yk + 0.075, 1.0 + (tg - 1.0) / 2), 0.0,
                bahan=krem, koleksi=kol)
    for c, _, papan in pintu:
        B.kotak(f"kr_atas_pintu_{c}", (1.0, 0.15, tg - 2.1), (x0 + c, yk + 0.075, 2.1 + (tg - 2.1) / 2), 0.0, bahan=krem, koleksi=kol)
        kus = M.polos("kr_kusen", "#6b4a32", 0.5)
        for dx in (-0.52, 0.52):
            B.kotak(f"kr_kusen_{c}_{dx}", (0.06, 0.18, 2.1), (x0 + c + dx, yk + 0.06, 1.05), 0.01, bahan=kus, koleksi=kol)
        B.kotak(f"kr_kusen_atas_{c}", (1.1, 0.18, 0.06), (x0 + c, yk + 0.06, 2.12), 0.01, bahan=kus, koleksi=kol)
        B.bidang(f"kr_{papan}", 0.62, 0.2, (x0 + c, yk - 0.01, 2.4), (0, 0, 0), M.gambar(f"kr_{papan}_b", tx[papan], 0.6), None, kol)
        # isi kelas di balik pintu: dinding belakang kelas dan papan tulis samar
        B.kotak(f"kr_kelas_dalam_{c}", (3.0, 0.1, tg), (x0 + c, yk + 3.0, tg / 2), 0.0, bahan=krem, koleksi=kol)
        B.kotak(f"kr_kelas_lantai_{c}", (3.0, 3.0, 0.02), (x0 + c, yk + 1.5, 0.0), 0.0, bahan=M.polos("kr_kelas_lantai_b", "#bdb4a2", 0.8), koleksi=kol)
        B.kotak(f"kr_papan_tulis_{c}", (1.6, 0.04, 0.9), (x0 + c, yk + 2.93, 1.5), 0.01, bahan=M.polos("kr_papan_tulis_b", "#2f4a3c", 0.7), koleksi=kol)
        for j in range(3):
            B.kotak(f"kr_meja_dalam_{c}_{j}", (0.6, 0.45, 0.06), (x0 + c - 0.7 + j * 0.7, yk + 1.6, 0.72), 0.01,
                    bahan=M.polos("kr_meja_dalam_b", "#9a6a42", 0.5), koleksi=kol)
        R.lampu_titik(f"kr_kelas_lampu_{c}", (x0 + c, yk + 1.5, 2.6), "#f4f8ff", watt=80, jari=0.3, koleksi=kol_tg)
    # sisi jendela (-y): dinding rendah + jendela nako + pemandangan terang
    B.kotak("kr_dinding_rendah", (pj, 0.15, 0.95), (x0, -yk - 0.075, 0.475), 0.0, bahan=hijau, koleksi=kol)
    B.kotak("kr_dinding_atas_jendela", (pj, 0.15, 0.5), (x0, -yk - 0.075, tg - 0.25), 0.0, bahan=krem, koleksi=kol)
    luar = M.gambar("kr_luar_b", tx["luar_jendela"], kasar=1.0, emisi=1.6)
    B.bidang("kr_luar", pj + 4, 3.2, (x0, -yk - 2.5, 1.6), (0, 0, 0), luar, None, kol_tg).rotation_euler = (0, 0, 0)
    kaca = M.kaca("kr_nako_kaca", "#e8f2f0", 0.08)
    kus = M.polos("kr_kusen_nako", "#6b4a32", 0.5)
    L["nako"] = []
    for i in range(-5, 6):
        xx = x0 + i * 1.05
        B.kotak(f"kr_tiang_{i}", (0.07, 0.17, tg - 1.45), (xx + 0.52, -yk - 0.075, 0.95 + (tg - 1.45) / 2), 0.01, bahan=kus, koleksi=kol)
        for k in range(8):
            ob = B.kotak(f"kr_nako_{i}_{k}", (0.98, 0.006, 0.13), (xx, -yk - 0.075, 1.02 + k * 0.165), 0.0, bahan=kaca, koleksi=kol_tg)
            ob.rotation_euler = (math.radians(28), 0, 0)
    # matahari pagi lewat jendela: garis cahaya di lantai
    L["cahaya_jendela"] = R.lampu_bidang("kr_cahaya_jendela", (x0 + 1.0, -yk - 1.8, 2.6), (x0 - 0.5, 0.3, 0.0), "#fff3dc", watt=1300,
                                         ukuran=4.0, koleksi=kol_tg)
    # plafon dan lampu neon menyala (terlihat)
    B.kotak("kr_plafon", (pj, lb + 0.3, 0.06), (x0, 0, tg + 0.03), 0.0, bahan=M.polos("kr_plafon_b", "#f4f0e4", 0.9), koleksi=kol)
    neon = M.cahaya("kr_neon_nyala", "#f2f8ff", 9)
    rumah = M.polos("kr_neon_rumah", "#e8e4da", 0.4)
    L["neon"] = []
    for i, xx in enumerate((-4.0, -1.2, 1.6, 4.4)):
        B.kotak(f"kr_neon_rumah_{i}", (1.25, 0.16, 0.05), (x0 + xx, 0.1, tg - 0.03), 0.01, bahan=rumah, koleksi=kol)
        ob = B.silinder(f"kr_neon_{i}", 0.018, 1.15, (x0 + xx, 0.1, tg - 0.075), bahan=neon, koleksi=kol_tg, seg=12)
        ob.rotation_euler = (0, math.pi / 2, 0)
        L["neon"].append(R.lampu_bidang(f"kr_neon_cahaya_{i}", (x0 + xx, 0.1, tg - 0.1), (x0 + xx, 0.1, 0), "#eef4ff", watt=110,
                                        ukuran=1.1, koleksi=kol_tg))
    # bangku panjang kayu di depan dinding kelas
    kayu = M.polos("kr_bangku_kayu", "#8b5d38", 0.5)
    for i, (xx, yy) in enumerate(((-0.9, yk - 0.3), (4.0, yk - 0.3), (BANGKU_JENDELA[0] - x0, BANGKU_JENDELA[1]))):
        B.kotak(f"kr_bangku_{i}", (1.6, 0.36, 0.05), (x0 + xx, yy, 0.36), 0.012, bahan=kayu, koleksi=kol)
        for dx in (-0.7, 0.7):
            B.kotak(f"kr_bangku_kaki_{i}_{dx}", (0.05, 0.32, 0.34), (x0 + xx + dx, yy, 0.17), 0.01, bahan=kayu, koleksi=kol)
        CL.bayang_benda(f"kr_bayang_bangku_{i}", (x0 + xx, yy, 0), (1.9, 0.6), kol_tg, kuat=0.45)
    # mading dan pot bunga
    B.kotak("kr_mading", (1.2, 0.04, 0.8), (x0 - 0.9, yk - 0.01, 1.6), 0.01, bahan=M.polos("kr_mading_b", "#c9a06a", 0.8), koleksi=kol)
    for i, (dx, dz, w) in enumerate(((-0.25, 0.1, "#f7f3e8"), (0.2, -0.05, "#f3d36b"), (-0.05, -0.2, "#9fd0e8"))):
        B.kotak(f"kr_mading_kertas_{i}", (0.32, 0.01, 0.24), (x0 - 0.9 + dx, yk - 0.035, 1.6 + dz), 0.0, bahan=M.polos(f"kr_mading_k_{i}", w, 0.8), koleksi=kol)
    for i, xx in enumerate((-5.2, 0.6, 5.3)):
        B.silinder(f"kr_pot_{i}", 0.14, 0.3, (x0 + xx, -yk + 0.25, 0.15), jari_atas=0.17, bahan=M.polos("kr_pot_b", "#b8643d", 0.7), koleksi=kol)
        for k in range(5):
            a = k * 1.25
            B.bola(f"kr_pot_daun_{i}_{k}", 0.12, (x0 + xx + math.cos(a) * 0.08, -yk + 0.25 + math.sin(a) * 0.08, 0.45 + k % 2 * 0.1),
                   (0.6, 0.35, 1.3), M.polos("kr_daun_b", "#4f8f4c", 0.6), None, kol)
    CL.bayang_sudut("kr_sudut_kelas", (x0 - pj / 2, yk, 0), (x0 + pj / 2, yk, 0), kol_tg, tinggi=0.5, kuat=0.4, normal=(0, -1, 0))
    CL.bayang_sudut("kr_sudut_jendela", (x0 - pj / 2, -yk, 0), (x0 + pj / 2, -yk, 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(0, 1, 0))
    B.kotak("kr_ujung_barat", (0.1, lb, tg), (x0 - pj / 2, 0, tg / 2), 0.0, bahan=krem, koleksi=kol)
    B.kotak("kr_ujung_timur", (0.1, lb, tg), (x0 + pj / 2, 0, tg / 2), 0.0, bahan=krem, koleksi=kol)
    return L


# ================================================================== meja kelas (sisipan dekat)
def meja_kelas(kol, kol_tg, tx, x0=KELAS_X):
    L = {}
    kayu = M.polos("mk_kayu", "#a2703f", kasar=0.5, kilap=0.1)
    B.kotak("mk_meja", (1.2, 0.6, 0.04), (x0, 0, 0.74), 0.008, bahan=kayu, koleksi=kol)
    gurat = M.polos("mk_gurat", "#8a5a30", 0.6)
    rnd = random.Random(7)
    for i in range(14):
        ob = B.kotak(f"mk_gurat_{i}", (rnd.uniform(0.05, 0.25), 0.002, 0.0012), (x0 + rnd.uniform(-0.5, 0.5), rnd.uniform(-0.25, 0.25), 0.7605),
                     0.0, segmen=1, bahan=gurat, koleksi=kol_tg)
        ob.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
    for sx in (-0.55, 0.55):
        for sy in (-0.25, 0.25):
            B.kotak(f"mk_kaki_{sx}_{sy}", (0.04, 0.04, 0.72), (x0 + sx, sy, 0.36), 0.008, bahan=M.polos("mk_besi", "#3a3a38", 0.4), koleksi=kol)
    B.kotak("mk_laci", (1.1, 0.5, 0.12), (x0, 0.02, 0.66), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("mk_laci_dalam", (1.05, 0.02, 0.1), (x0, -0.23, 0.66), 0.0, bahan=M.polos("mk_laci_gelap", "#3a2618", 0.9), koleksi=kol)
    _lantai("mk_lantai", 4, 4, (x0, 0, 0), M.gambar("mk_tegel", tx["tegel"], 0.5), (3, 3), kol)
    B.kotak("mk_dinding", (4, 0.1, 3), (x0, 1.4, 1.5), 0.0, bahan=M.polos("mk_cat", "#ece2c6", 0.9), koleksi=kol)
    B.kotak("mk_buku", (0.17, 0.23, 0.012), (x0 + 0.42, 0.08, 0.766), 0.004, bahan=M.gambar("mk_buku_b", tx["buku"], 0.7), koleksi=kol).rotation_euler = (0, 0, 0.25)
    neon = M.cahaya("mk_neon_nyala", "#f2f8ff", 9)
    ob = B.silinder("mk_neon", 0.018, 1.15, (x0, 0.1, 2.3), bahan=neon, koleksi=kol_tg, seg=12)
    ob.rotation_euler = (0, math.pi / 2, 0)
    B.kotak("mk_neon_rumah", (1.25, 0.16, 0.05), (x0, 0.1, 2.35), 0.01, bahan=M.polos("mk_neon_rumah_b", "#e8e4da", 0.4), koleksi=kol)
    L["neon"] = R.lampu_bidang("mk_neon_cahaya", (x0, 0.1, 2.25), (x0, 0.0, 0.7), "#eef4ff", watt=38, ukuran=1.2, koleksi=kol_tg)
    R.lampu_bidang("mk_isi", (x0 - 1.2, -1.8, 1.6), (x0, 0, 0.74), "#fff2de", watt=55, ukuran=2.0, koleksi=kol_tg)
    B.kotak("mk_bangku", (1.0, 0.3, 0.04), (x0, -0.55, 0.45), 0.01, bahan=kayu, koleksi=kol)
    # cahaya lembut dari jendela yang memantul ke kolong meja (shot tukar surat di bawah meja)
    R.lampu_bidang("mk_kolong", (x0, -0.6, 0.3), (x0, -0.12, 0.57), "#ffe9c8", watt=4, ukuran=0.5, koleksi=kol_tg)
    return L


# ================================================================== halaman sekolah, pohon jambu, sore
def halaman(kol, kol_tg, tx, x0=HALAMAN_X):
    L = {}
    tanah = M.gambar("hl_tanah", tx["tanah"], kasar=0.95, ulang=(1, 1))
    _lantai("hl_tanah", 40, 40, (x0, 0, 0), tanah, (10, 10), kol)
    # langit sore di latar (melengkung di belakang gerbang, sisi -y) dan matahari rendah terlihat
    langit = M.gambar("hl_langit_b", tx["langit"], kasar=1.0, emisi=1.4)
    for i, rz in enumerate((0, 0.9, -0.9)):
        ob = B.bidang(f"hl_langit_{i}", 34, 14, (x0 + math.sin(rz) * 15, -15 * math.cos(rz) + 0.0, 5.5), (0, 0, -rz), langit, None, kol_tg)
    B.bidang("hl_langit_belakang", 40, 14, (x0, 14, 5.5), (0, 0, math.pi), langit, None, kol_tg)
    matahari_pos = (x0 + 2.6, -13.5, 1.6)
    B.bola("hl_matahari", 0.75, matahari_pos, (1, 1, 1), M.cahaya("hl_matahari_b", "#fff1c4", 14), None, kol_tg, seg=32)
    B.bola("hl_matahari_halo", 1.6, (matahari_pos[0], matahari_pos[1] + 0.2, matahari_pos[2]), (1, 0.2, 1),
           M.cahaya("hl_halo_b", "#ffc77a", 1.6), None, kol_tg, seg=32)
    sun = bpy.data.lights.new("hl_sinar_sore", "SUN")
    sun.energy = 3.2
    sun.color = M.warna("#ffc68a")[:3]
    sun.angle = math.radians(2.5)
    ob = bpy.data.objects.new("hl_sinar_sore", sun)
    kol_tg.objects.link(ob)
    arah = Vector((x0, 0, 0)) - Vector(matahari_pos)
    ob.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    L["matahari"] = ob
    R.lampu_bidang("hl_isi_langit", (x0 - 3, 6, 6), (x0, 0, 0.5), "#b8c4ff", watt=500, ukuran=8, koleksi=kol_tg)
    # pohon jambu besar di tengah, bangku semen melingkar
    batang = M.polos("hl_batang", "#6b4a33", kasar=0.9)
    B.silinder("hl_batang", 0.22, 2.4, (x0, 0.6, 1.2), jari_atas=0.16, bahan=batang, koleksi=kol, seg=16)
    for i, (rx, ry, pj) in enumerate(((35, 10, 1.3), (-30, -15, 1.2), (10, 40, 1.1), (-15, -40, 1.0))):
        ob = B.silinder(f"hl_dahan_{i}", 0.08, pj, (x0, 0.6, 2.1), jari_atas=0.04, bahan=batang, koleksi=kol, seg=10)
        ob.rotation_euler = (math.radians(rx), math.radians(ry), 0)
        ob.location = (x0 + math.sin(math.radians(ry)) * pj / 2, 0.6 - math.sin(math.radians(rx)) * pj / 2, 2.1 + pj * 0.4)
    daun = [M.polos("hl_daun_tua", "#3f7a3a", 0.7), M.polos("hl_daun_muda", "#5d9a45", 0.7)]
    buah = M.polos("hl_jambu", "#e8505e", kasar=0.3, kilap=0.4)
    rnd = random.Random(23)
    L["daun"] = []
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.3, 1.5)
        z = rnd.uniform(2.3, 3.6)
        ob = B.bola(f"hl_rimbun_{i}", rnd.uniform(0.45, 0.7), (x0 + math.cos(a) * r, 0.6 + math.sin(a) * r, z), (1.2, 1.1, 0.75),
                    daun[i % 2], None, kol, seg=20)
        L["daun"].append(ob)
    L["buah"] = []
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.6, 1.7)
        ob = B.bola(f"hl_jambu_{i}", 0.055, (x0 + math.cos(a) * r, 0.6 + math.sin(a) * r, rnd.uniform(2.0, 2.5)), (1, 1, 1.3), buah, None, kol, seg=14)
        L["buah"].append(ob)
    semen = M.polos("hl_semen", "#c8c2b4", kasar=0.85)
    for k in range(12):
        a = k * 2 * math.pi / 12
        # ruas bangku melingkar: hanya sedikit bertumpuk, tinggi berselang 2 mm supaya permukaan tidak sebidang
        tg = 0.42 + 0.002 * (k % 2)
        ob = B.kotak(f"hl_bangku_{k}", (0.34, 0.4, tg), (x0 + math.cos(a) * 0.62, 0.6 + math.sin(a) * 0.62, tg / 2), 0.02, bahan=semen, koleksi=kol)
        ob.rotation_euler = (0, 0, a + math.pi / 2)
    CL.bayang_benda("hl_bayang_pohon", (x0 - 0.6, 2.6, 0), (3.6, 5.5), kol_tg, kuat=0.45, putar=0.2)
    # pagar sekolah dan gerbang di sisi -y (arah matahari)
    besi = M.polos("hl_pagar", "#3f5a4a", 0.5)
    tembok = M.polos("hl_tembok", "#e9dcc0", 0.9)
    yg = -6.0
    for i in range(-14, 15):
        xx = x0 + i * 0.5
        if abs(xx - x0 - 2.6) < 1.2:
            continue
        B.kotak(f"hl_jeruji_{i}", (0.04, 0.04, 1.4), (xx, yg, 0.7 + 0.45), 0.005, bahan=besi, koleksi=kol)
    for side in (-1, 1):
        xs = x0 + 2.6 + side * 1.25
        B.kotak(f"hl_tiang_gerbang_{side}", (0.3, 0.3, 1.9), (xs, yg, 0.95), 0.02, bahan=tembok, koleksi=kol)
    B.kotak("hl_tembok_bawah", (15, 0.2, 0.45), (x0, yg, 0.22), 0.01, bahan=tembok, koleksi=kol)
    B.kotak("hl_rel_atas", (15, 0.05, 0.05), (x0, yg, 1.85), 0.005, bahan=besi, koleksi=kol)
    # gedung sekolah di belakang (+y)
    B.kotak("hl_gedung", (16, 1.0, 3.2), (x0, 6.0, 1.6), 0.0, bahan=M.polos("hl_gedung_b", "#eadfc4", 0.9), koleksi=kol)
    for i in range(-6, 7):
        B.kotak(f"hl_gedung_jendela_{i}", (0.9, 0.05, 1.0), (x0 + i * 1.2, 5.48, 1.8), 0.0, bahan=M.polos("hl_jendela_gelap", "#5a6a6a", 0.4), koleksi=kol)
    B.kotak("hl_atap", (16.5, 1.6, 0.25), (x0, 6.0, 3.3), 0.0, bahan=M.polos("hl_genteng", "#b0563a", 0.8), koleksi=kol)
    # debu melayang di cahaya sore
    L["debu"] = []
    debu_b = M.cahaya("hl_debu_b", "#fff0c8", 2.5)
    for i in range(40):
        ob = B.bola(f"hl_debu_{i}", rnd.uniform(0.006, 0.012), (x0 + rnd.uniform(-2.5, 3.5), rnd.uniform(-3.5, 1.5), rnd.uniform(0.3, 2.2)),
                    (1, 1, 1), debu_b, None, kol_tg, seg=6)
        L["debu"].append(ob)
    return L
