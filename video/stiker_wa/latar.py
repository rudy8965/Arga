"""Latar baru "Mukaku Jadi Stiker WA" Bagian 1. Semua tempat dibangun di satu adegan Blender, berjauhan di sumbu X:

  rumah, sore        x = -3 .. 5   ruang tengah (sofa hijau "TKP", bantal kotak-kotak, lampu lantai menyala, toples
                                   cupang, TV tabung, jam dinding, jendela bertirai) bersambung lewat pintu ke dapur
                                   (meja kayu, bohlam gantung menyala, kompor dan panci beruap, kalender, jendela).
                                   Di balik jendela dapur: teras samping dengan rak toples cupang Abah, lalu deretan
                                   rumah kampung yang lampunya menyala satu per satu saat senja.
  halaman sekolah    x = 40        gerbang sekolah dan papan nama, pagar, pos satpam dengan bohlam kuning, kentongan
                                   dan meja jaga, gedung kelas di belakang, langit pagi-sore hangat
  lorong sekolah     x = 60        lorong kelas dengan papan pengumuman, jendela, lampu neon menyala
  ruang kelas        x = 80        bangku dan meja, papan tulis, lampu neon menyala, kipas angin plafon berputar

Lampu yang terlihat di gambar selalu menjadi sumber cahayanya, dan bayangan jatuh menjauhi lampu.
"""
import math
import random

import bpy

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import cahaya_lembut as CL
from . import benda as BD

# ---------------------------------------------------------------- rumah
RT = {"x0": -3.0, "x1": 1.6, "y0": -2.0, "y1": 2.0, "z": 2.75}       # ruang tengah
DP = {"x0": 1.6, "x1": 5.0, "y0": -2.0, "y1": 2.0, "z": 2.75}        # dapur
PINTU = (0.25, 1.2)                                                  # celah pintu di dinding x = 1.6 (y0, y1), tinggi 2.1
SOFA = (-2.5, 0.0)            # sofa menghadap +x (ke pintu dapur)
SOFA_DUDUK_Z = 0.36
MEJA_KECIL = (-1.6, 0.05)
MEJA_KECIL_Z = 0.42
TOPLES_RT = (-1.55, 0.25)
LAMPU_LANTAI = (-2.65, 1.25)
MEJA_DAPUR = (2.6, 4.0, -0.55, 0.2)   # x0, x1, y0, y1
MEJA_DAPUR_Z = 0.64
BANGKU_Z = 0.36
KOMPOR = (4.62, 0.75)
MEJA_KOMPOR_Z = 0.6
PANCI = (4.47, 0.75, MEJA_KOMPOR_Z + 0.13)
BOHLAM_DAPUR = (3.3, -0.15, 1.95)
JENDELA_DAPUR = (3.3, 1.35)             # pusat x dan pusat z jendela di dinding selatan (y = -2)
TERAS_Y = -2.9
RAK_TERAS_Y = -2.75
ABAH_TERAS = (3.45, -3.3)

# ---------------------------------------------------------------- sekolah
SX = 40.0                       # halaman: gerbang di y = -3, pos satpam di kanan gerbang
GERBANG_Y = -3.0
POS = (SX + 2.6, -0.9)
LX = 60.0                       # lorong memanjang di sumbu x
KX = 80.0                       # ruang kelas
MEJA_KELAS = (KX, -0.4)
BANGKU_ARGA = (KX - 0.25, -0.92)
MEJA_KELAS_Z = 0.66
BANGKU_KELAS_Z = 0.36


def _dinding(nama, ukuran, lokasi, bahan, kol):
    return B.kotak(nama, ukuran, lokasi, 0.0, bahan=bahan, koleksi=kol)


# ================================================================== rumah
def rumah(kol, kol_tg, tx):
    L = {"daun": [], "tirai": []}
    teraso = M.gambar("rt_teraso", tx["teraso"], kasar=0.3)
    D = RT
    lb, dl = D["x1"] - D["x0"], D["y1"] - D["y0"]
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    B.lantai("rt_lantai", lb, dl, (cx, cy, 0), (lb / 0.9, dl / 0.9), teraso, kol)
    cat = M.polos("rt_cat", "#e9d7b4", kasar=0.9)
    cat_bawah = M.polos("rt_cat_bawah", "#8aa58a", kasar=0.85)
    plafon = M.polos("rt_plafon", "#fbf6ec", 0.9)
    _dinding("rt_dinding_utara", (lb, 0.1, D["z"]), (cx, D["y1"] + 0.05, D["z"] / 2), cat, kol)
    _dinding("rt_dinding_selatan", (lb, 0.1, D["z"]), (cx, D["y0"] - 0.05, D["z"] / 2), cat, kol)
    _dinding("rt_dinding_barat", (0.1, dl, D["z"]), (D["x0"] - 0.05, cy, D["z"] / 2), cat, kol)
    for nama, a, b, nrm in (("utara", (D["x0"], D["y1"]), (D["x1"], D["y1"]), (0, -1)), ("selatan", (D["x0"], D["y0"]), (D["x1"], D["y0"]), (0, 1)),
                            ("barat", (D["x0"], D["y0"]), (D["x0"], D["y1"]), (1, 0))):
        tengah = ((a[0] + b[0]) / 2 + nrm[0] * 0.02, (a[1] + b[1]) / 2 + nrm[1] * 0.02)
        pj = math.dist(a, b)
        uk = (pj, 0.03, 0.9) if nrm[1] else (0.03, pj, 0.9)
        B.kotak(f"rt_panel_{nama}", uk, (tengah[0], tengah[1], 0.45), 0.0, bahan=cat_bawah, koleksi=kol)
    B.kotak("rt_plafon", (lb, dl, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=plafon, koleksi=kol)

    # dinding tengah (x = 1.6) dengan pintu ke dapur
    xd = D["x1"]
    py0, py1 = PINTU
    cat_dp = M.polos("dp_cat", "#f1e6cc", kasar=0.9)
    for nama, a, b in (("a", D["y0"], py0), ("b", py1, D["y1"])):
        _dinding(f"tengah_dinding_{nama}", (0.12, b - a, D["z"]), (xd, (a + b) / 2, D["z"] / 2), cat, kol)
    _dinding("tengah_dinding_atas", (0.12, py1 - py0, D["z"] - 2.1), (xd, (py0 + py1) / 2, 2.1 + (D["z"] - 2.1) / 2), cat, kol)
    kus = M.polos("tengah_kusen", "#7a4e30", 0.5)
    for y in (py0, py1):
        B.kotak(f"tengah_kusen_{y}", (0.16, 0.05, 2.1), (xd, y, 1.05), 0.01, bahan=kus, koleksi=kol)
    B.kotak("tengah_kusen_atas", (0.16, py1 - py0 + 0.05, 0.05), (xd, (py0 + py1) / 2, 2.12), 0.01, bahan=kus, koleksi=kol)
    # tirai pintu (kain manik setengah) supaya pintu terlihat sebagai pintu dapur
    tirai_p = M.polos("tengah_tirai_b", "#c9573d", 0.9)
    L["tirai_pintu"] = []
    for i in range(6):
        y = py0 + 0.08 + i * (py1 - py0 - 0.16) / 5
        ob = B.kotak(f"tengah_tirai_{i}", (0.02, 0.15, 0.5), (xd + 0.02, y, 1.82), 0.01, bahan=tirai_p, koleksi=kol)
        L["tirai_pintu"].append(ob)

    # jendela bertirai di dinding utara ruang tengah (sore hangat di luar)
    jx, jz = -1.1, 1.45
    B.bidang("rt_luar", 1.4, 1.3, (jx, D["y1"] + 0.3, jz), (0, 0, math.pi), M.gambar("rt_luar_b", tx["langit_sore"], 1.0, emisi=2.4), None, kol_tg)
    bingkai = M.polos("rt_bingkai", "#fff8ea", 0.5)
    for dx in (-0.57, 0.0, 0.57):
        B.kotak(f"rt_jendela_v_{dx}", (0.05, 0.1, 1.1), (jx + dx, D["y1"] - 0.01, jz), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.53, 0.53):
        B.kotak(f"rt_jendela_h_{dz}", (1.2, 0.1, 0.05), (jx, D["y1"] - 0.01, jz + dz), 0.01, bahan=bingkai, koleksi=kol)
    tirai_b = M.gambar("rt_tirai_b", tx["tirai"], 0.95)
    tirai_b.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.3
    for i, dx in enumerate((-0.5, -0.36, 0.36, 0.5)):
        ob = B.kotak_uv(f"rt_tirai_{i}", (0.15, 0.03, 1.3), (jx + dx, D["y1"] - 0.1, jz + 0.02), tirai_b, None, kol, tumpul=0.012)
        L["tirai"].append(ob)
    L["matahari"] = R.lampu_bidang("rt_cahaya_jendela", (jx, D["y1"] + 0.6, jz + 0.5), (jx - 0.4, 0.0, 0.2), "#ffd29a", watt=180, ukuran=1.1,
                                   koleksi=kol_tg)

    # karpet, sofa, bantal, meja kecil, toples cupang, lampu lantai
    kp = B.lantai("rt_karpet", 2.2, 1.7, (-1.8, 0.05, 0.004), (1, 1), M.gambar("rt_karpet_b", tx["karpet"], 0.95), kol)
    kp.rotation_euler = (0, 0, math.pi / 2)
    sofa, titik = BD.sofa("sofa", kol, tx, (SOFA[0], SOFA[1], 0), putar=90, lebar=1.8)
    L["sofa_titik"] = [(SOFA[0] + 0.08, SOFA[1] + t) for t in titik]   # pusat dudukan (dunia)
    L["bantal"] = BD.bantal("bantal_tkp", kol, tx, (SOFA[0] + 0.02, SOFA[1] - 0.6, 0.53), putar=(0, 12, 90 - 8))
    BD.bantal("bantal_2", kol, tx, (SOFA[0] + 0.02, SOFA[1] + 0.64, 0.51), putar=(0, -14, 90 + 10), ukuran=(0.3, 0.11, 0.28))
    CL.bayang_benda("bayang_sofa", (SOFA[0] + 0.05, SOFA[1], 0.005), (1.0, 2.0), kol_tg, kuat=0.5)
    mx, my = MEJA_KECIL
    kayu = M.gambar("rt_meja_kayu", tx["kayu"], 0.45)
    B.kotak_uv("rt_meja_kecil_atas", (0.55, 0.85, 0.04), (mx, my, MEJA_KECIL_Z - 0.02), kayu, None, kol, tumpul=0.01)
    for dx in (-0.22, 0.22):
        for dy in (-0.36, 0.36):
            B.kotak(f"rt_meja_kecil_kaki_{dx}_{dy}", (0.04, 0.04, MEJA_KECIL_Z - 0.04), (mx + dx, my + dy, (MEJA_KECIL_Z - 0.04) / 2), 0.01,
                    bahan=M.polos("rt_meja_kaki", "#5a3a22", 0.5), koleksi=kol)
    CL.bayang_benda("bayang_meja_kecil", (mx, my, 0.006), (0.7, 1.0), kol_tg, kuat=0.45)
    tp, ikan, sirip = BD.toples_cupang("toples_rt", kol, kol_tg, (TOPLES_RT[0], TOPLES_RT[1], MEJA_KECIL_Z), "#2f66e8", acak=0)
    L["ikan"] = [(ikan, sirip)]
    CL.bayang_benda("bayang_toples_rt", (TOPLES_RT[0], TOPLES_RT[1], MEJA_KECIL_Z + 0.002), (0.24, 0.24), kol_tg, kuat=0.5)
    # gelas kopi Abah dan piring kecil di meja
    B.silinder("rt_gelas_kopi", 0.035, 0.09, (mx + 0.08, my - 0.25, MEJA_KECIL_Z + 0.045), bahan=M.polos("rt_gelas_b", "#f4efe6", 0.3, 0.3),
               koleksi=kol, seg=20)
    B.silinder("rt_kopi", 0.032, 0.005, (mx + 0.08, my - 0.25, MEJA_KECIL_Z + 0.085), bahan=M.polos("rt_kopi_b", "#3a2216", 0.2), koleksi=kol, seg=20)
    L["lampu_lantai"] = BD.lampu_lantai("lampu_lantai", kol, kol_tg, (LAMPU_LANTAI[0], LAMPU_LANTAI[1], 0), tinggi=1.5, watt=75)
    CL.bayang_benda("bayang_lampu_lantai", (LAMPU_LANTAI[0], LAMPU_LANTAI[1], 0.005), (0.4, 0.4), kol_tg, kuat=0.5)
    # TV tabung di sudut tenggara, menghadap ke sofa
    BD.tv_tabung("tv", kol, kol_tg, tx, (0.95, -1.55, 0), putar=55)
    # jam dinding di atas sofa, pigura di dinding utara dan selatan
    L["jarum"] = BD.jam_dinding("jam_rt", kol, kol_tg, tx, (D["x0"] + 0.04, 0.0, 2.05), normal=(1, 0, 0))
    for i, (x, w, h, isi, ys) in enumerate(((-2.1, 0.5, 0.36, "#a9cbb8", D["y1"]), (0.3, 0.4, 0.5, "#e4b78f", D["y1"]), (-1.4, 0.6, 0.42, "#9fb7d9", D["y0"]))):
        nrm = -1 if ys == D["y1"] else 1
        B.kotak(f"rt_pigura_{i}", (w, 0.03, h), (x, ys + nrm * 0.02, 1.7), 0.01, bahan=M.polos(f"rt_pigura_{i}_b", "#5d3a22", 0.4), koleksi=kol)
        B.kotak(f"rt_pigura_isi_{i}", (w - 0.06, 0.02, h - 0.06), (x, ys + nrm * 0.035, 1.7), 0.0, bahan=M.polos(f"rt_pigura_isi_{i}_b", isi, 0.7),
                koleksi=kol)
    # tanaman pot dekat jendela
    B.silinder("rt_pot", 0.15, 0.3, (0.15, 1.65, 0.15), jari_atas=0.18, bahan=M.polos("rt_pot_b", "#b96a42", 0.7), koleksi=kol, tumpul=0.02)
    daun = M.polos("rt_daun_b", "#4f9550", 0.6)
    for i in range(7):
        a = i * 2 * math.pi / 7
        ob = B.bola(f"rt_daun_{i}", 0.15, (0.15 + math.cos(a) * 0.12, 1.65 + math.sin(a) * 0.12, 0.55 + (i % 3) * 0.12), (0.5, 0.3, 1.3), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, a)
        L["daun"].append(ob)
    for nama, a, b, nrm in (("rt_sudut_barat", (D["x0"], D["y0"], 0), (D["x0"], D["y1"], 0), (1, 0, 0)),
                            ("rt_sudut_utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), (0, -1, 0)),
                            ("rt_sudut_selatan", (D["x0"], D["y0"], 0), (D["x1"], D["y0"], 0), (0, 1, 0))):
        CL.bayang_sudut(nama, a, b, kol_tg, tinggi=0.5, kuat=0.35, normal=nrm)
    CL.pasang_lampu((-1.6, 0.2, 0.5), arah_jendela=(0.4, 1.0), tinggi=2.0, kuat=0.55, koleksi=kol_tg)

    # ------------------------------------------------------------ dapur
    D = DP
    lb, dl = D["x1"] - D["x0"], D["y1"] - D["y0"]
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    B.lantai("dp_lantai", lb, dl, (cx, cy, 0), (lb / 1.6, dl / 1.6), M.gambar("dp_lantai_b", tx["lantai_dapur"], 0.35), kol)
    keramik = M.gambar("dp_keramik", tx["keramik_dapur"], 0.25, ulang=(1, 1))
    _dinding("dp_dinding_utara", (lb, 0.1, D["z"]), (cx, D["y1"] + 0.05, D["z"] / 2), cat_dp, kol)
    _dinding("dp_dinding_timur", (0.1, dl, D["z"]), (D["x1"] + 0.05, cy, D["z"] / 2), cat_dp, kol)
    # dinding selatan dengan jendela besar (pusat JENDELA_DAPUR, 1,2 x 1,0 m)
    jx, jz = JENDELA_DAPUR
    jw, jh = 1.3, 1.0
    yS = D["y0"] - 0.05
    _dinding("dp_dinding_s_kiri", (jx - jw / 2 - D["x0"], 0.1, D["z"]), ((D["x0"] + jx - jw / 2) / 2, yS, D["z"] / 2), cat_dp, kol)
    _dinding("dp_dinding_s_kanan", (D["x1"] - jx - jw / 2, 0.1, D["z"]), ((D["x1"] + jx + jw / 2) / 2, yS, D["z"] / 2), cat_dp, kol)
    _dinding("dp_dinding_s_bawah", (jw, 0.1, jz - jh / 2), (jx, yS, (jz - jh / 2) / 2), cat_dp, kol)
    _dinding("dp_dinding_s_atas", (jw, 0.1, D["z"] - jz - jh / 2), (jx, yS, (jz + jh / 2 + D["z"]) / 2), cat_dp, kol)
    bk = M.polos("dp_bingkai", "#2f6f8f", 0.45)
    for dx in (-jw / 2, 0.0, jw / 2):
        B.kotak(f"dp_jendela_v_{dx}", (0.05, 0.12, jh), (jx + dx, yS, jz), 0.01, bahan=bk, koleksi=kol)
    for dz in (-jh / 2, jh / 2):
        B.kotak(f"dp_jendela_h_{dz}", (jw + 0.05, 0.12, 0.05), (jx, yS, jz + dz), 0.01, bahan=bk, koleksi=kol)
    B.kotak("dp_ambang", (jw + 0.2, 0.2, 0.04), (jx, yS + 0.08, jz - jh / 2 - 0.02), 0.01, bahan=M.polos("dp_ambang_b", "#e9e2d0", 0.4),
            koleksi=kol)
    # keramik setinggi meja di dinding timur (belakang kompor)
    B.kotak_uv("dp_keramik_timur", (0.02, dl, 0.7), (D["x1"] - 0.01, cy, MEJA_KOMPOR_Z + 0.35), keramik, None, kol)
    B.kotak("dp_plafon", (lb, dl, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=plafon, koleksi=kol)
    # meja kompor (beton berkeramik) di dinding timur, kompor dan panci
    kmx, kmy = KOMPOR
    B.kotak("dp_meja_kompor", (0.62, 1.8, MEJA_KOMPOR_Z), (D["x1"] - 0.31, 0.6, MEJA_KOMPOR_Z / 2), 0.01,
            bahan=M.polos("dp_meja_kompor_b", "#e6ddd0", 0.4), koleksi=kol)
    BD.kompor("kompor", kol, kol_tg, (kmx, kmy, MEJA_KOMPOR_Z))
    L["panci"], L["uap"] = BD.panci("panci", kol, kol_tg, PANCI)
    L["panci_pusat"] = PANCI
    # rak centong dan sutil di dinding timur
    B.kotak("dp_rak_alat", (0.04, 0.5, 0.04), (D["x1"] - 0.04, 1.2, 1.5), 0.01, bahan=M.polos("dp_rak_b", "#9b6a42", 0.5), koleksi=kol)
    for i in range(4):
        ob = BD.centong(f"dp_alat_{i}", kol)
        ob.location = (D["x1"] - 0.06, 1.02 + i * 0.12, 1.38)
        ob.rotation_euler = (0, 0, math.pi / 2)
    # kalender di dinding timur
    B.bidang("dp_kalender", 0.3, 0.42, (D["x1"] - 0.005, -0.95, 1.6), (0, 0, math.pi / 2), M.gambar("dp_kalender_b", tx["kalender"], 0.7), None, kol)
    # rak piring di dinding utara
    B.kotak("dp_rak_piring", (0.9, 0.3, 0.04), (3.4, D["y1"] - 0.16, 1.6), 0.01, bahan=M.polos("dp_rak_piring_b", "#9b6a42", 0.5), koleksi=kol)
    for i in range(5):
        ob = B.silinder(f"dp_piring_{i}", 0.11, 0.012, (3.05 + i * 0.17, D["y1"] - 0.14, 1.73), bahan=M.polos(f"dp_piring_{i}_b",
                        ("#f2f2ee", "#8fc0d8", "#f4cf5a")[i % 3], 0.3, 0.3), koleksi=kol, seg=24)
        ob.rotation_euler = (math.radians(80), 0, 0)
    # meja dapur, bangku panjang di sisi selatan dan utara
    x0, x1, y0, y1 = MEJA_DAPUR
    BD.meja_dapur("meja_dapur", kol, tx, x0, x1, y0, y1, MEJA_DAPUR_Z)
    CL.bayang_benda("bayang_meja_dapur", ((x0 + x1) / 2, (y0 + y1) / 2, 0.005), (x1 - x0 + 0.3, y1 - y0 + 0.3), kol_tg, kuat=0.45)
    BD.bangku_kayu("bangku_selatan", kol, ((x0 + x1) / 2, y0 - 0.32), BANGKU_Z, lebar=1.4)
    L["krupuk"] = BD.piring_kerupuk("piring_kerupuk", kol, (x0 + 0.3, y0 + 0.22, MEJA_DAPUR_Z))
    # tudung saji dan termos kecil
    B.bola("dp_tudung", 0.18, (x1 - 0.25, y1 - 0.2, MEJA_DAPUR_Z), (1, 1, 0.55), M.polos("dp_tudung_b", "#d64848", 0.7), None, kol, seg=24)
    B.silinder("dp_termos", 0.06, 0.26, (x1 - 0.12, y0 + 0.15, MEJA_DAPUR_Z + 0.13), bahan=M.polos("dp_termos_b", "#3f8f6a", 0.35, 0.3),
               koleksi=kol, seg=20)
    L["bohlam"] = BD.bohlam_gantung("bohlam_dapur", kol, kol_tg, BOHLAM_DAPUR, panjang_kabel=0.7, watt=90)
    CL.bayang_sudut("dp_sudut_timur", (D["x1"], D["y0"], 0), (D["x1"], D["y1"], 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(-1, 0, 0))
    CL.bayang_sudut("dp_sudut_utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), kol_tg, tinggi=0.5, kuat=0.35, normal=(0, -1, 0))
    for ob in CL.pasang_lampu((3.4, -0.2, 0.6), arah_jendela=(0.3, -1.0), tinggi=2.0, kuat=0.45, koleksi=kol_tg).values():
        ob.name = "dp_" + ob.name

    # ------------------------------------------------------------ teras samping dan kampung (di balik jendela dapur)
    ty = TERAS_Y
    B.lantai("teras_lantai", 4.0, 1.6, (jx, ty, -0.02), (3, 1.2), M.gambar("teras_lantai_b", tx["paving"], 0.6), kol)
    ry = RAK_TERAS_Y
    B.kotak("teras_rak", (1.4, 0.35, 0.04), (jx + 0.2, ry, 0.62), 0.01, bahan=M.polos("teras_rak_b", "#8a6040", 0.6), koleksi=kol)
    for dx in (-0.45, 0.85):
        B.kotak(f"teras_rak_kaki_{dx}", (0.04, 0.3, 0.62), (jx + dx, ry, 0.31), 0.01, bahan=M.polos("teras_rak_b2", "#7a5034", 0.6), koleksi=kol)
    warna_ikan = ("#d6342c", "#f0a020", "#6b3fd0", "#20a0a0")
    L["toples_teras"] = []
    for i, w in enumerate(warna_ikan):
        x = jx - 0.3 + i * 0.3
        tp2, ik2, sp2 = BD.toples_cupang(f"toples_teras_{i}", kol, kol_tg, (x, ry, 0.64), w, jari=0.07, tinggi=0.17, acak=i + 1)
        L["ikan"].append((ik2, sp2))
        L["toples_teras"].append((x, ry, 0.64))
    # pagar teras dan kampung
    for i in range(9):
        B.kotak(f"teras_pagar_{i}", (0.06, 0.06, 0.9), (jx - 2 + i * 0.5, ty - 1.15, 0.45), 0.01, bahan=M.polos("teras_pagar_b", "#e8e0cc", 0.6),
                koleksi=kol)
    B.kotak("teras_pagar_atas", (4.2, 0.08, 0.06), (jx, ty - 1.15, 0.9), 0.01, bahan=M.polos("teras_pagar_b2", "#e8e0cc", 0.6), koleksi=kol)
    B.lantai("kampung_tanah", 40, 30, (jx, ty - 16, -0.04), (20, 15), M.gambar("kampung_tanah_b", tx["paving"], 0.9), kol)
    rnd = random.Random(21)
    L["jendela_kampung"] = []
    warna_rumah = ("#d9c9a8", "#c8d6b0", "#e4c6a4", "#b9cfd8", "#e8dcc0")
    for i in range(11):
        x = jx - 9 + i * 1.8 + rnd.uniform(-0.3, 0.3)
        y = ty - 5.5 - (i % 3) * 2.6 - rnd.uniform(0, 1)
        jendela = BD.rumah_kampung(f"rumah_{i}", kol, kol_tg, (x, y, 0), lebar=rnd.uniform(1.8, 2.6), tinggi=rnd.uniform(2.1, 2.7),
                                   warna=warna_rumah[i % 5], putar=rnd.uniform(-8, 8))
        L["jendela_kampung"].extend(jendela)
    # tiang listrik dan kabel (siluet kampung)
    for i, x in enumerate((jx - 5, jx + 3.5)):
        B.silinder(f"tiang_{i}", 0.06, 6.0, (x, ty - 4.0, 3.0), bahan=M.polos("tiang_b", "#5a5a5a", 0.6), koleksi=kol, seg=10)
    langit = M.gambar("kampung_langit_b", tx["langit_senja"], 1.0, emisi=1.8)
    B.bidang("kampung_langit", 40, 16, (jx, ty - 22, 6.0), (0, 0, math.pi), langit, None, kol_tg)
    L["senja"] = R.lampu_bidang("kampung_senja", (jx, ty - 12, 5), (jx, ty, 0), "#ff9a5a", watt=2500, ukuran=10, koleksi=kol_tg)
    R.lampu_bidang("teras_isi", (jx + 1.5, ty + 0.2, 2.2), (jx, ty - 0.6, 0.6), "#ffd6a8", watt=90, ukuran=1.5, koleksi=kol_tg)
    return L


# ================================================================== halaman sekolah
def halaman_sekolah(kol, kol_tg, tx):
    L = {}
    x0 = SX
    B.lantai("hs_halaman", 16, 14, (x0, 2.0, 0), (10, 9), M.gambar("hs_paving", tx["paving"], 0.7), kol)
    B.lantai("hs_jalan", 30, 10, (x0, GERBANG_Y - 5.5, -0.01), (2, 1), M.polos("hs_aspal", "#5c5a58", 0.85), kol)
    tembok = M.polos("hs_tembok", "#e9e1cf", 0.85)
    biru = M.polos("hs_biru", "#2f5d9a", 0.5)
    # pilar gerbang dan papan nama
    for s in (-1, 1):
        B.kotak(f"hs_pilar_{s}", (0.5, 0.5, 2.4), (x0 + s * 2.0, GERBANG_Y, 1.2), 0.02, bahan=tembok, koleksi=kol)
        B.kotak(f"hs_pilar_topi_{s}", (0.62, 0.62, 0.12), (x0 + s * 2.0, GERBANG_Y, 2.46), 0.02, bahan=biru, koleksi=kol)
    B.kotak("hs_papan_rangka", (4.6, 0.18, 0.75), (x0, GERBANG_Y, 2.95), 0.02, bahan=biru, koleksi=kol)
    for sisi, rot in ((-1, 0), (1, math.pi)):
        B.bidang(f"hs_papan_{sisi}", 4.3, 0.62, (x0, GERBANG_Y + sisi * 0.095, 2.95), (0, 0, rot), M.gambar("hs_papan_b", tx["papan_sekolah"], 0.6),
                 None, kol)
    # pagar besi geser (terbuka sebagian) dan pagar tembok
    besi = M.polos("hs_besi", "#3c4a5a", 0.45, 0.3)
    for i in range(12):
        B.kotak(f"hs_jeruji_{i}", (0.03, 0.03, 1.6), (x0 - 1.7 + i * 0.12, GERBANG_Y + 0.1, 0.85), 0.005, bahan=besi, koleksi=kol)
    for z in (0.15, 1.6):
        B.kotak(f"hs_pagar_h_{z}", (1.5, 0.04, 0.05), (x0 - 1.04, GERBANG_Y + 0.1, z), 0.005, bahan=besi, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"hs_tembok_pagar_{s}", (5.0, 0.25, 1.6), (x0 + s * 4.75, GERBANG_Y, 0.8), 0.02, bahan=tembok, koleksi=kol)
    # gedung sekolah di belakang: dua lantai, jendela, lorong terbuka
    gd = M.polos("hs_gedung", "#f1e3c4", 0.85)
    B.kotak("hs_gedung", (16, 2.5, 6.4), (x0, 6.6, 3.2), 0.02, bahan=gd, koleksi=kol)
    for lt in range(2):
        for i in range(9):
            B.kotak(f"hs_jendela_{lt}_{i}", (0.9, 0.05, 1.0), (x0 - 7 + i * 1.75, 5.33, 1.5 + lt * 3.0), 0.01,
                    bahan=M.polos("hs_jendela_b", "#7fa6c0", 0.2, 0.4), koleksi=kol)
        B.kotak(f"hs_lis_{lt}", (16, 0.3, 0.15), (x0, 5.3, 2.9 + lt * 3.0), 0.01, bahan=biru, koleksi=kol)
    B.kotak("hs_atap", (16.6, 3.2, 0.3), (x0, 6.6, 6.55), 0.02, bahan=M.polos("hs_atap_b", "#a3442f", 0.6), koleksi=kol)
    # tiang bendera dan pohon
    B.silinder("hs_tiang_bendera", 0.04, 6, (x0 - 4.5, 2.8, 3.0), bahan=M.polos("hs_tiang_b", "#dcdcdc", 0.3, 0.4), koleksi=kol, seg=12)
    L["bendera"] = []
    for i, w in enumerate(("#d62d20", "#f7f7f2")):
        ob = B.kotak(f"hs_bendera_{i}", (0.9, 0.01, 0.3), (x0 - 4.0, 2.8, 5.65 - i * 0.3), 0.002, bahan=M.polos(f"hs_bendera_{i}_b", w, 0.8), koleksi=kol)
        L["bendera"].append(ob)
    L["daun"] = []
    daun = M.polos("hs_daun", "#4d8a46", 0.7)
    for j, (px, py) in enumerate(((x0 + 5.5, 1.0), (x0 - 6.0, 0.5), (x0 + 6.8, 4.0))):
        B.silinder(f"hs_batang_{j}", 0.14, 2.6, (px, py, 1.3), jari_atas=0.1, bahan=M.polos("hs_batang_b", "#6a4a32", 0.8), koleksi=kol, seg=12)
        for i in range(7):
            a = i * 2 * math.pi / 7
            ob = B.bola(f"hs_rimbun_{j}_{i}", 0.7, (px + math.cos(a) * 0.6, py + math.sin(a) * 0.6, 2.9 + (i % 2) * 0.4), (1, 1, 0.8), daun, None, kol, seg=16)
            L["daun"].append(ob)
    # pos satpam: bilik kecil berjendela, atap, bohlam kuning menyala, kentongan, meja jaga dengan HP
    px, py = POS
    dinding = M.polos("pos_dinding", "#f4f0e6", 0.85)
    w, d, h = 1.6, 1.4, 2.3
    B.kotak("pos_belakang", (w, 0.1, h), (px, py + d / 2, h / 2), 0.01, bahan=dinding, koleksi=kol)
    B.kotak("pos_kanan", (0.1, d, h), (px + w / 2, py, h / 2), 0.01, bahan=dinding, koleksi=kol)
    B.kotak("pos_kiri_bawah", (0.1, d, 0.9), (px - w / 2, py, 0.45), 0.01, bahan=dinding, koleksi=kol)
    B.kotak("pos_depan_bawah", (w, 0.1, 0.9), (px, py - d / 2, 0.45), 0.01, bahan=biru, koleksi=kol)
    B.kotak("pos_depan_atas", (w, 0.1, 0.35), (px, py - d / 2, h - 0.17), 0.01, bahan=dinding, koleksi=kol)
    B.kotak("pos_atap", (w + 0.5, d + 0.5, 0.12), (px, py, h + 0.06), 0.02, bahan=M.polos("pos_atap_b", "#2f5d9a", 0.5), koleksi=kol)
    B.bidang("pos_papan", 1.1, 0.3, (px, py - d / 2 - 0.06, h - 0.17), (0, 0, 0), M.gambar("pos_papan_b", tx["papan_pos"], 0.6), None, kol)
    B.kotak("pos_meja", (1.0, 0.5, 0.05), (px - 0.05, py - d / 2 + 0.28, 0.88), 0.01, bahan=M.gambar("pos_meja_b", tx["kayu"], 0.5), koleksi=kol)
    BD.kentongan("pos_kentongan", kol, (px + w / 2 + 0.12, py - 0.3, 1.5))
    B.silinder("pos_kabel", 0.004, 0.3, (px, py, h - 0.15), bahan=M.polos("pos_kabel_b", "#202020", 0.5), koleksi=kol, seg=6)
    B.bola("pos_bohlam", 0.05, (px, py, h - 0.33), (1, 1, 1.2), M.cahaya("pos_bohlam_b", "#ffd27a", 20), None, kol_tg, seg=16)
    L["pos_cahaya"] = R.lampu_titik("pos_cahaya", (px, py, h - 0.38), "#ffc060", watt=55, jari=0.05, koleksi=kol_tg)
    # kursi plastik satpam dan topi satpam di meja
    B.kotak("pos_kursi", (0.4, 0.4, 0.05), (px + 0.2, py + 0.2, 0.45), 0.02, bahan=M.polos("pos_kursi_b", "#2f7a4a", 0.5), koleksi=kol)
    B.silinder("pos_topi", 0.12, 0.06, (px + 0.3, py - d / 2 + 0.3, 0.94), bahan=M.polos("pos_topi_b", "#2a3550", 0.6), koleksi=kol, seg=20)
    # langit dan matahari pagi-sore yang hangat
    B.bidang("hs_langit", 60, 22, (x0, 30, 9), (0, 0, math.pi), M.gambar("hs_langit_b", tx["langit_sore"], 1.0, emisi=1.6), None, kol_tg)
    B.bidang("hs_langit_selatan", 60, 22, (x0, -30, 9), (0, 0, 0), M.gambar("hs_langit_b2", tx["langit_sore"], 1.0, emisi=1.6), None, kol_tg)
    sun = bpy.data.lights.new("hs_matahari", "SUN")
    sun.energy = 3.2
    sun.color = M.warna("#ffd9a8")[:3]
    sun.angle = math.radians(6)
    ob = bpy.data.objects.new("hs_matahari", sun)
    kol_tg.objects.link(ob)
    ob.location = (x0, 0, 10)
    ob.rotation_euler = (math.radians(58), 0, math.radians(200))
    L["matahari_ob"] = ob
    B.bola("hs_matahari_bola", 1.6, (x0 + 8, -28, 5.5), (1, 1, 1), M.cahaya("hs_matahari_bola_b", "#fff0c0", 12), None, kol_tg, seg=24)
    R.lampu_bidang("hs_isi_langit", (x0 - 3, -8, 6), (x0, 0, 1), "#cfd8ff", watt=600, ukuran=8, koleksi=kol_tg)
    return L


# ================================================================== lorong sekolah
def lorong(kol, kol_tg, tx):
    L = {"neon": []}
    x0 = LX
    pj, lb, tg = 14.0, 2.8, 3.0
    B.lantai("lr_lantai", pj, lb, (x0, 0, 0), (pj / 1.2, lb / 1.2), M.gambar("lr_lantai_b", tx["teraso"], 0.3), kol)
    krem = M.polos("lr_krem", "#efe5cc", 0.9)
    hijau = M.polos("lr_hijau", "#6f9c86", 0.85)
    yk = lb / 2
    B.kotak("lr_dinding_kelas_bawah", (pj, 0.15, 1.0), (x0, yk + 0.075, 0.5), 0.0, bahan=hijau, koleksi=kol)
    B.kotak("lr_dinding_kelas_atas", (pj, 0.15, tg - 1.0), (x0, yk + 0.075, 1.0 + (tg - 1.0) / 2), 0.0, bahan=krem, koleksi=kol)
    B.kotak("lr_dinding_jendela_bawah", (pj, 0.15, 0.95), (x0, -yk - 0.075, 0.475), 0.0, bahan=hijau, koleksi=kol)
    B.kotak("lr_dinding_jendela_atas", (pj, 0.15, 0.45), (x0, -yk - 0.075, tg - 0.225), 0.0, bahan=krem, koleksi=kol)
    for i in range(8):
        B.kotak(f"lr_tiang_jendela_{i}", (0.15, 0.17, tg), (x0 - pj / 2 + i * 2.0, -yk - 0.075, tg / 2), 0.0, bahan=krem, koleksi=kol)
    B.bidang("lr_luar", pj + 6, 3.4, (x0, -yk - 3.0, 1.7), (0, 0, 0), M.gambar("lr_luar_b", tx["langit_sore"], 1.0, emisi=2.0), None, kol_tg)
    B.kotak("lr_ujung", (0.1, lb, tg), (x0 + pj / 2, 0, tg / 2), 0.0, bahan=krem, koleksi=kol)
    B.kotak("lr_plafon", (pj, lb + 0.3, 0.08), (x0, 0, tg + 0.04), 0.0, bahan=M.polos("lr_plafon_b", "#fbf8f0", 0.9), koleksi=kol)
    # pintu kelas dan papan pengumuman di dinding kelas
    kus = M.polos("lr_kusen", "#6b4a32", 0.5)
    for c in (-4.0, 2.5):
        B.kotak(f"lr_pintu_{c}", (0.9, 0.06, 2.05), (x0 + c, yk - 0.01, 1.03), 0.01, bahan=M.polos("lr_pintu_b", "#8a5a36", 0.6), koleksi=kol)
        B.bidang(f"lr_papan_kelas_{c}", 0.5, 0.17, (x0 + c, yk - 0.05, 2.3), (0, 0, 0), M.gambar("lr_papan_kelas_b", tx["papan_kelas"], 0.6), None, kol)
    B.kotak("lr_bingkai_pengumuman", (2.2, 0.05, 1.3), (x0 - 1.0, yk - 0.03, 1.55), 0.01, bahan=kus, koleksi=kol)
    B.bidang("lr_pengumuman", 2.05, 1.18, (x0 - 1.0, yk - 0.06, 1.55), (0, 0, 0), M.gambar("lr_pengumuman_b", tx["papan_pengumuman"], 0.8), None, kol)
    # lampu neon menyala di plafon
    for i, xx in enumerate((-4.5, -1.5, 1.5, 4.5)):
        B.kotak(f"lr_neon_{i}", (1.2, 0.08, 0.04), (x0 + xx, 0, tg - 0.03), 0.01, bahan=M.cahaya("lr_neon_b", "#f2f8ff", 10), koleksi=kol_tg)
        L["neon"].append(R.lampu_bidang(f"lr_neon_cahaya_{i}", (x0 + xx, 0, tg - 0.1), (x0 + xx, 0, 0), "#f0f4ff", watt=120, ukuran=1.2,
                                        koleksi=kol_tg))
    R.lampu_bidang("lr_cahaya_jendela", (x0, -yk - 1.6, 2.4), (x0, 0.5, 0.3), "#fff0d8", watt=900, ukuran=5, koleksi=kol_tg)
    for nama, a, b, nrm in (("lr_sudut_kelas", (x0 - pj / 2, yk, 0), (x0 + pj / 2, yk, 0), (0, -1, 0)),
                            ("lr_sudut_jendela", (x0 - pj / 2, -yk, 0), (x0 + pj / 2, -yk, 0), (0, 1, 0))):
        CL.bayang_sudut(nama, a, b, kol_tg, tinggi=0.5, kuat=0.35, normal=nrm)
    # tempat sampah dan pot
    B.silinder("lr_sampah", 0.18, 0.5, (x0 + 4.0, yk - 0.3, 0.25), bahan=M.polos("lr_sampah_b", "#2f8f5a", 0.5), koleksi=kol, seg=20)
    return L


# ================================================================== ruang kelas
def kelas(kol, kol_tg, tx):
    L = {"neon": []}
    x0 = KX
    w, d, tg = 7.0, 7.0, 3.0
    B.lantai("kl_lantai", w, d, (x0, 0, 0), (w / 0.6, d / 0.6), M.gambar("kl_lantai_b", tx["teraso"], 0.3), kol)
    krem = M.polos("kl_krem", "#f2e8cf", 0.9)
    hijau = M.polos("kl_hijau", "#79a28d", 0.85)
    for nama, uk, lok in (("utara", (w, 0.1, tg), (x0, d / 2, tg / 2)), ("selatan", (w, 0.1, tg), (x0, -d / 2, tg / 2)),
                          ("barat", (0.1, d, tg), (x0 - w / 2, 0, tg / 2)), ("timur", (0.1, d, tg), (x0 + w / 2, 0, tg / 2))):
        B.kotak(f"kl_dinding_{nama}", uk, lok, 0.0, bahan=krem, koleksi=kol)
    B.kotak("kl_plafon", (w, d, 0.08), (x0, 0, tg + 0.04), 0.0, bahan=M.polos("kl_plafon_b", "#fbf8f0", 0.9), koleksi=kol)
    B.kotak("kl_lis_hijau", (w, 0.12, 0.9), (x0, d / 2 - 0.06, 0.45), 0.0, bahan=hijau, koleksi=kol)
    # papan tulis di dinding utara
    B.kotak("kl_papan_bingkai", (3.4, 0.06, 1.3), (x0, d / 2 - 0.05, 1.6), 0.01, bahan=M.polos("kl_papan_bingkai_b", "#8a5a36", 0.5), koleksi=kol)
    B.bidang("kl_papan", 3.2, 1.15, (x0, d / 2 - 0.09, 1.6), (0, 0, 0), M.gambar("kl_papan_b", tx["papan_tulis"], 0.85), None, kol)
    # jendela di dinding timur (terang)
    for i in range(3):
        B.bidang(f"kl_jendela_{i}", 1.2, 1.2, (x0 + w / 2 - 0.06, -2.0 + i * 1.6, 1.6), (0, 0, math.pi / 2),
                 M.gambar("kl_jendela_b", tx["langit_sore"], 1.0, emisi=2.2), None, kol_tg)
    R.lampu_bidang("kl_cahaya_jendela", (x0 + w / 2 + 1.0, -0.4, 2.2), (x0, 0, 0.5), "#fff0d8", watt=500, ukuran=4, koleksi=kol_tg)
    # bangku dan meja murid: barisan
    kayu = M.gambar("kl_kayu", tx["kayu_muda"], 0.55)
    kaki = M.polos("kl_kaki", "#3c4a5a", 0.4, 0.3)
    L["meja"] = []
    for r in range(3):
        for c in range(3):
            mx, my = x0 - 1.6 + c * 1.6, 0.9 - r * 1.3
            B.kotak_uv(f"kl_meja_{r}_{c}", (1.1, 0.5, 0.04), (mx, my, MEJA_KELAS_Z - 0.02), kayu, None, kol, tumpul=0.01)
            for dx in (-0.5, 0.5):
                B.kotak(f"kl_meja_kaki_{r}_{c}_{dx}", (0.035, 0.45, 0.035), (mx + dx, my, 0.05), 0.005, bahan=kaki, koleksi=kol)
                B.kotak(f"kl_meja_kaki_t_{r}_{c}_{dx}", (0.035, 0.035, MEJA_KELAS_Z - 0.04), (mx + dx, my, (MEJA_KELAS_Z - 0.04) / 2), 0.005,
                        bahan=kaki, koleksi=kol)
            B.kotak(f"kl_bangku_{r}_{c}", (1.0, 0.3, 0.04), (mx, my - 0.52, BANGKU_KELAS_Z - 0.02), 0.01, bahan=kayu, koleksi=kol)
            for dx in (-0.42, 0.42):
                B.kotak(f"kl_bangku_kaki_{r}_{c}_{dx}", (0.035, 0.28, BANGKU_KELAS_Z - 0.04), (mx + dx, my - 0.52, (BANGKU_KELAS_Z - 0.04) / 2), 0.005,
                        bahan=kaki, koleksi=kol)
            L["meja"].append((mx, my))
    # meja Arga (tengah, baris kedua) = MEJA_KELAS; buku dan tas
    B.kotak("kl_buku_arga", (0.22, 0.3, 0.02), (MEJA_KELAS[0] - 0.25, MEJA_KELAS[1] + 0.05, MEJA_KELAS_Z + 0.01), 0.004,
            bahan=M.polos("kl_buku_b", "#3a78c0", 0.6), koleksi=kol)
    for i, (dx, dy, w_) in enumerate(((-1.6, 0.9, "#c0392b"), (1.6, -0.4, "#27ae60"), (0.0, -1.7, "#8e44ad"))):
        B.kotak(f"kl_buku_{i}", (0.22, 0.3, 0.02), (x0 + dx, dy, MEJA_KELAS_Z + 0.01), 0.004, bahan=M.polos(f"kl_buku_{i}_b", w_, 0.6), koleksi=kol)
    # lampu neon menyala dan kipas plafon
    for i, (xx, yy) in enumerate(((-1.6, 1.4), (1.6, 1.4), (-1.6, -1.4), (1.6, -1.4))):
        B.kotak(f"kl_neon_{i}", (1.2, 0.08, 0.04), (x0 + xx, yy, tg - 0.03), 0.01, bahan=M.cahaya("kl_neon_b", "#f2f8ff", 10), koleksi=kol_tg)
        L["neon"].append(R.lampu_bidang(f"kl_neon_cahaya_{i}", (x0 + xx, yy, tg - 0.1), (x0 + xx, yy, 0), "#f0f4ff", watt=110, ukuran=1.2,
                                        koleksi=kol_tg))
    L["kipas"] = BD.kipas_plafon("kl_kipas", kol, (x0, 0.2, tg))
    for nama, a, b, nrm in (("kl_sudut_utara", (x0 - w / 2, d / 2, 0), (x0 + w / 2, d / 2, 0), (0, -1, 0)),
                            ("kl_sudut_barat", (x0 - w / 2, -d / 2, 0), (x0 - w / 2, d / 2, 0), (1, 0, 0))):
        CL.bayang_sudut(nama, a, b, kol_tg, tinggi=0.5, kuat=0.35, normal=nrm)
    R.lampu_bidang("kl_isi", (x0 - 1.5, -3.0, 1.8), (x0, 0, 0.9), "#fff2de", watt=120, ukuran=3, koleksi=kol_tg)
    return L
