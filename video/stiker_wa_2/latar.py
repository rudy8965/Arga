"""Latar baru "Mukaku Jadi Stiker WA" Bagian 2: rumah keluarga Arga menjelang magrib, dibangun ulang dari nol.

  ruang tengah  x = -3.2 .. 1.4   sofa korduroi hijau tua (menghadap pintu dapur), bantal kotak-kotak, meja rotan
                                  bundar dengan toples cupang, lampu lantai berkaki tiga menyala (sumber cahaya utama),
                                  karpet anyaman, jendela bertirai bunga dengan langit jingga-ungu, rak TV, jam dinding,
                                  kipas angin berdiri berputar pelan, pot tanaman.
  dapur         x = 1.4 .. 5.0    meja dapur berkeramik kuning di dinding utara: kompor dua tungku dengan wajan sayur
                                  bening beruap, rice cooker, rak centong; meja kayu dengan HP Bunda dan toples kerupuk;
                                  bohlam gantung berkap seng menyala (sumber cahaya utama); pintu belakang terbuka ke
                                  teras dengan lampu teras dan jemuran.
Dinding antara keduanya (x = 1.4) berlubang pintu di y = 0.3 .. 1.3.
Lampu yang terlihat di gambar selalu sumber cahayanya; bayangan jatuh menjauhi lampu.
"""
import math

import bpy

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import cahaya_lembut as CL
from . import benda as BD

RT = {"x0": -3.2, "x1": 1.4, "y0": -2.0, "y1": 2.0, "z": 2.7}
DP = {"x0": 1.4, "x1": 5.0, "y0": -2.0, "y1": 2.0, "z": 2.7}
PINTU = (0.3, 1.3)
SOFA = (-2.65, 0.0)              # menghadap +x
SOFA_DUDUK_Z = 0.37
MEJA_ROTAN = (-1.65, -0.15)
MEJA_ROTAN_Z = 0.42
TOPLES = (-1.62, -0.22)
LAMPU_LANTAI = (-2.78, 1.32)
KARPET = (-1.25, 0.2)
JENDELA_RT = (-1.2, 1.45)        # x dan z pusat jendela di dinding utara
TV = (1.17, -1.05)
KIPAS = (-0.15, 1.62)
# dapur
MEJA_DINDING = (2.9, 5.0, 1.4, 2.0)   # x0, x1, y0, y1 meja dapur di dinding utara
MEJA_DINDING_Z = 0.62
KOMPOR = (3.9, 1.68)
WAJAN = (3.73, 1.68, MEJA_DINDING_Z + 0.12)
MEJA_KAYU = (2.7, 3.7, -0.55, 0.15)    # x0, x1, y0, y1
MEJA_KAYU_Z = 0.6
HP_BUNDA = (3.22, 0.1)
BOHLAM = (3.25, 0.45, 1.95)
PINTU_BLK = (-1.25, -0.35)            # celah pintu belakang di dinding timur (y0, y1)
LANTAI_DAPUR_Z = 0.0


def _dinding(nama, ukuran, lokasi, bahan, kol):
    return B.kotak(nama, ukuran, lokasi, 0.0, bahan=bahan, koleksi=kol)


def rumah(kol, kol_tg, tx):
    L = {"daun": [], "tirai": [], "ikan": []}
    plafon = M.polos("r2_plafon", "#fbf6ec", 0.9)
    # ------------------------------------------------------------ ruang tengah
    D = RT
    lb, dl = D["x1"] - D["x0"], D["y1"] - D["y0"]
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    B.lantai("r2_lantai", lb, dl, (cx, cy, 0), (lb / 0.8, dl / 0.8), M.gambar("r2_ubin", tx["ubin_krem"], 0.25), kol)
    cat = M.polos("r2_cat", "#f0dcc0", kasar=0.9)
    lis = M.polos("r2_lis", "#7c5634", 0.5)
    jx, jz = JENDELA_RT
    ja, jb, jbw, jat = jx - 0.63, jx + 0.63, jz - 0.58, jz + 0.58     # lubang jendela di dinding utara
    yU = D["y1"] + 0.05
    _dinding("r2_dinding_utara_a", (ja - D["x0"], 0.1, D["z"]), ((D["x0"] + ja) / 2, yU, D["z"] / 2), cat, kol)
    _dinding("r2_dinding_utara_b", (D["x1"] - jb, 0.1, D["z"]), ((jb + D["x1"]) / 2, yU, D["z"] / 2), cat, kol)
    _dinding("r2_dinding_utara_bawah", (jb - ja, 0.1, jbw), (jx, yU, jbw / 2), cat, kol)
    _dinding("r2_dinding_utara_atas", (jb - ja, 0.1, D["z"] - jat), (jx, yU, (jat + D["z"]) / 2), cat, kol)
    _dinding("r2_dinding_selatan", (lb, 0.1, D["z"]), (cx, D["y0"] - 0.05, D["z"] / 2), cat, kol)
    _dinding("r2_dinding_barat", (0.1, dl, D["z"]), (D["x0"] - 0.05, cy, D["z"] / 2), cat, kol)
    for nama, uk, lok in (("utara", (lb, 0.03, 0.1), (cx, D["y1"] - 0.015, 0.05)), ("selatan", (lb, 0.03, 0.1), (cx, D["y0"] + 0.015, 0.05)),
                          ("barat", (0.03, dl, 0.1), (D["x0"] + 0.015, cy, 0.05))):
        B.kotak(f"r2_plin_{nama}", uk, lok, 0.0, bahan=lis, koleksi=kol)
    B.kotak("r2_plafon", (lb, dl, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=plafon, koleksi=kol)
    # dinding antara dengan pintu dapur (kusen hijau tua, tanpa daun pintu)
    xd = D["x1"]
    py0, py1 = PINTU
    cat_dp = M.polos("d2_cat", "#f6ecd2", kasar=0.9)
    for nama, a, b in (("a", D["y0"], py0), ("b", py1, D["y1"])):
        _dinding(f"r2_tengah_{nama}", (0.12, b - a, D["z"]), (xd, (a + b) / 2, D["z"] / 2), cat, kol)
    _dinding("r2_tengah_atas", (0.12, py1 - py0, D["z"] - 2.05), (xd, (py0 + py1) / 2, 2.05 + (D["z"] - 2.05) / 2), cat, kol)
    kus = M.polos("r2_kusen", "#2f5a46", 0.45)
    for y in (py0, py1):
        B.kotak(f"r2_kusen_{y}", (0.16, 0.06, 2.05), (xd, y, 1.025), 0.01, bahan=kus, koleksi=kol)
    B.kotak("r2_kusen_atas", (0.16, py1 - py0 + 0.06, 0.06), (xd, (py0 + py1) / 2, 2.07), 0.01, bahan=kus, koleksi=kol)
    # jendela bertirai bunga di dinding utara, langit menjelang magrib
    jx, jz = JENDELA_RT
    B.bidang("r2_luar", 1.6, 1.4, (jx, D["y1"] + 0.35, jz), (0, 0, math.pi), M.gambar("r2_luar_b", tx["langit"], 1.0, emisi=2.2), None, kol_tg)
    bingkai = M.polos("r2_bingkai", "#f7f1e2", 0.5)
    for dx in (-0.6, 0.0, 0.6):
        B.kotak(f"r2_jendela_v_{dx}", (0.05, 0.1, 1.15), (jx + dx, D["y1"] - 0.01, jz), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.55, 0.0, 0.55):
        B.kotak(f"r2_jendela_h_{dz}", (1.25, 0.1, 0.05), (jx, D["y1"] - 0.01, jz + dz), 0.01, bahan=bingkai, koleksi=kol)
    B.kotak("r2_jendela_ambang", (1.45, 0.2, 0.04), (jx, D["y1"] - 0.08, jz - 0.6), 0.01, bahan=bingkai, koleksi=kol)
    tirai_b = M.gambar("r2_tirai_b", tx["tirai"], 0.95)
    tirai_b.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.35
    for i, dx in enumerate((-0.62, -0.47, 0.47, 0.62)):
        L["tirai"].append(B.kotak_uv(f"r2_tirai_{i}", (0.16, 0.03, 1.4), (jx + dx, D["y1"] - 0.12, jz + 0.04), tirai_b, None, kol, tumpul=0.012))
    B.silinder("r2_rel_tirai", 0.012, 1.7, (jx, D["y1"] - 0.12, jz + 0.76), bahan=lis, koleksi=kol, seg=10).rotation_euler = (0, math.pi / 2, 0)
    R.lampu_bidang("r2_cahaya_jendela", (jx, D["y1"] + 0.7, jz + 0.4), (jx - 0.3, 0.0, 0.3), "#ff9e7a", watt=110, ukuran=1.2, koleksi=kol_tg)
    # karpet anyaman, sofa, bantal, meja rotan, toples cupang, lampu lantai
    kx, ky = KARPET
    B.lantai("r2_karpet", 2.6, 2.1, (kx, ky, 0.004), (1, 1), M.gambar("r2_karpet_b", tx["karpet"], 0.95), kol)
    sofa, titik = BD.sofa("sofa2", kol, tx, (SOFA[0], SOFA[1], 0), putar=90, lebar=1.9)
    L["sofa_titik"] = [(SOFA[0] + 0.08, SOFA[1] + t) for t in titik]
    L["bantal"] = [BD.bantal("bantal2_kiri", kol, tx, (SOFA[0] + 0.0, SOFA[1] - 0.66, 0.56), putar=(0, 10, 90 - 10)),
                   BD.bantal("bantal2_kanan", kol, tx, (SOFA[0] + 0.0, SOFA[1] + 0.68, 0.55), putar=(0, -12, 90 + 8), ukuran=(0.32, 0.12, 0.3))]
    CL.bayang_benda("bayang2_sofa", (SOFA[0] + 0.05, SOFA[1], 0.006), (1.05, 2.1), kol_tg, kuat=0.5)
    mx, my = MEJA_ROTAN
    BD.meja_rotan("meja_rotan", kol, tx, (mx, my, 0.004), jari=0.36, tinggi=MEJA_ROTAN_Z)
    CL.bayang_benda("bayang2_meja", (mx, my, 0.007), (0.85, 0.85), kol_tg, kuat=0.45)
    tp, ikan, sirip = BD.toples_cupang("toples2", kol, kol_tg, (TOPLES[0], TOPLES[1], MEJA_ROTAN_Z), "#d0303c", jari=0.1, acak=1)
    L["ikan"].append((ikan, sirip))
    L["toples"] = tp
    B.silinder("r2_cangkir", 0.035, 0.08, (mx + 0.14, my + 0.18, MEJA_ROTAN_Z + 0.04), bahan=M.polos("r2_cangkir_b", "#3d6f9e", 0.3, 0.2),
               koleksi=kol, seg=20)
    B.silinder("r2_teh", 0.032, 0.005, (mx + 0.14, my + 0.18, MEJA_ROTAN_Z + 0.078), bahan=M.polos("r2_teh_b", "#9a4a1a", 0.15), koleksi=kol, seg=20)
    BD.tisu("r2_tisu", kol, (mx - 0.12, my + 0.2, MEJA_ROTAN_Z))
    lx, ly = LAMPU_LANTAI
    L["lampu_lantai"] = BD.lampu_lantai("lampu2", kol, kol_tg, (lx, ly, 0), tinggi=1.5, watt=85)
    CL.bayang_benda("bayang2_lampu", (lx, ly, 0.006), (0.45, 0.45), kol_tg, kuat=0.5)
    tx_, ty_ = TV
    BD.rak_tv("rak_tv", kol, kol_tg, tx, (tx_, ty_, 0), putar=-90)
    L["jarum"] = BD.jam_dinding("jam2", kol, kol_tg, (D["x0"] + 0.04, 0.0, 2.02), normal=(1, 0, 0))
    for i, (x, w, h, isi, ys) in enumerate(((-2.2, 0.42, 0.55, "#b9d4a8", D["y0"]), (-0.7, 0.6, 0.42, "#f1c08a", D["y0"]),
                                             (0.55, 0.36, 0.36, "#a9c4e2", D["y1"]))):
        nrm = -1 if ys == D["y1"] else 1
        B.kotak(f"r2_pigura_{i}", (w, 0.03, h), (x, ys + nrm * 0.02, 1.68), 0.01, bahan=M.polos("r2_pigura_b", "#4e3220", 0.4), koleksi=kol)
        B.kotak(f"r2_pigura_isi_{i}", (w - 0.07, 0.02, h - 0.07), (x, ys + nrm * 0.035, 1.68), 0.0, bahan=M.polos(f"r2_pigura_isi_{i}_b", isi, 0.7),
                koleksi=kol)
    # pot tanaman lidah mertua di sudut barat daya
    B.silinder("r2_pot", 0.14, 0.32, (-2.95, -1.75, 0.16), jari_atas=0.17, bahan=M.polos("r2_pot_b", "#d9d2c2", 0.6), koleksi=kol, tumpul=0.02)
    daun = M.polos("r2_daun_b", "#3f8a4a", 0.55)
    for i in range(8):
        a = i * 2 * math.pi / 8
        ob = B.bola(f"r2_daun_{i}", 0.05, (-2.95 + math.cos(a) * 0.06, -1.75 + math.sin(a) * 0.06, 0.62 + (i % 3) * 0.06), (0.6, 0.25, 5.0), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.25, -math.cos(a) * 0.25, a)
        L["daun"].append(ob)
    # kipas angin berdiri di pojok timur laut, berputar pelan
    L["kipas_akar"], L["kipas"] = BD.kipas_berdiri("kipas2", kol, (KIPAS[0], KIPAS[1], 0), putar=200)
    for nama, a, b, nrm in (("barat", (D["x0"], D["y0"], 0), (D["x0"], D["y1"], 0), (1, 0, 0)),
                            ("utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), (0, -1, 0)),
                            ("selatan", (D["x0"], D["y0"], 0), (D["x1"], D["y0"], 0), (0, 1, 0))):
        CL.bayang_sudut("r2_sudut_" + nama, a, b, kol_tg, tinggi=0.5, kuat=0.35, normal=nrm)
    for ob in CL.pasang_lampu((-1.7, 0.4, 0.5), arah_jendela=(-0.6, 0.8), tinggi=1.9, kuat=0.42, koleksi=kol_tg).values():
        ob.name = "r2_" + ob.name

    # ------------------------------------------------------------ dapur
    D = DP
    lb, dl = D["x1"] - D["x0"], D["y1"] - D["y0"]
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    B.lantai("d2_lantai", lb, dl, (cx, cy, 0), (lb / 0.9, dl / 0.9), M.gambar("d2_lantai_b", tx["lantai_dapur"], 0.3), kol)
    keramik = M.gambar("d2_keramik", tx["keramik_dapur"], 0.25, ulang=(1, 1))
    _dinding("d2_dinding_utara", (lb, 0.1, D["z"]), (cx, D["y1"] + 0.05, D["z"] / 2), cat_dp, kol)
    _dinding("d2_dinding_selatan", (lb, 0.1, D["z"]), (cx, D["y0"] - 0.05, D["z"] / 2), cat_dp, kol)
    b0, b1 = PINTU_BLK
    xt = D["x1"] + 0.05
    _dinding("d2_timur_a", (0.1, b0 - D["y0"], D["z"]), (xt, (D["y0"] + b0) / 2, D["z"] / 2), cat_dp, kol)
    _dinding("d2_timur_b", (0.1, D["y1"] - b1, D["z"]), (xt, (b1 + D["y1"]) / 2, D["z"] / 2), cat_dp, kol)
    _dinding("d2_timur_atas", (0.1, b1 - b0, D["z"] - 2.0), (xt, (b0 + b1) / 2, 2.0 + (D["z"] - 2.0) / 2), cat_dp, kol)
    kus2 = M.polos("d2_kusen", "#6b4224", 0.5)
    for y in (b0, b1):
        B.kotak(f"d2_kusen_blk_{y}", (0.14, 0.05, 2.0), (D["x1"], y, 1.0), 0.01, bahan=kus2, koleksi=kol)
    B.kotak("d2_kusen_blk_atas", (0.14, b1 - b0 + 0.05, 0.05), (D["x1"], (b0 + b1) / 2, 2.02), 0.01, bahan=kus2, koleksi=kol)
    daun_pintu = B.kotak("d2_daun_pintu", (0.04, 0.88, 1.95), (D["x1"] + 0.46, b1 + 0.02, 0.98), 0.01, bahan=M.polos("d2_daun_pintu_b", "#8a5a34", 0.5),
                         koleksi=kol)
    daun_pintu.rotation_euler = (0, 0, math.radians(-70))
    B.kotak("d2_plafon", (lb, dl, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=plafon, koleksi=kol)
    # meja dapur berkeramik di dinding utara dengan kompor, wajan, rice cooker
    x0, x1, y0, y1 = MEJA_DINDING
    B.kotak("d2_meja_dinding", (x1 - x0, y1 - y0, MEJA_DINDING_Z), ((x0 + x1) / 2, (y0 + y1) / 2, MEJA_DINDING_Z / 2), 0.01,
            bahan=M.polos("d2_meja_dinding_b", "#efe6d6", 0.35), koleksi=kol)
    B.kotak("d2_meja_dinding_tepi", (x1 - x0, 0.04, 0.05), ((x0 + x1) / 2, y0 - 0.01, MEJA_DINDING_Z - 0.02), 0.01,
            bahan=M.polos("d2_tepi_b", "#2f5a46", 0.4), koleksi=kol)
    B.kotak_uv("d2_keramik_utara", (x1 - x0 + 0.4, 0.02, 0.8), ((x0 + x1) / 2 - 0.2, D["y1"] - 0.012, MEJA_DINDING_Z + 0.4), keramik, None, kol)
    kx, ky = KOMPOR
    L["api"], L["kenop"] = BD.kompor("kompor2", kol, kol_tg, (kx, ky, MEJA_DINDING_Z))
    L["wajan"], L["uap"] = BD.wajan("wajan2", kol, kol_tg, WAJAN)
    L["wajan_pusat"] = WAJAN
    BD.rice_cooker("rice_cooker", kol, (4.62, 1.72, MEJA_DINDING_Z), putar=0)
    L["alat"] = BD.rak_centong("rak_centong2", kol, (3.95, D["y1"] - 0.03, 1.5), normal=(0, -1, 0))
    B.kotak("d2_rak_bumbu", (0.7, 0.18, 0.03), (3.05, D["y1"] - 0.1, 1.55), 0.01, bahan=M.polos("d2_rak_bumbu_b", "#8a5a34", 0.5), koleksi=kol)
    for i, w in enumerate(("#c8352c", "#e8b84a", "#f4f1e8", "#6aa84f", "#8a4a2a")):
        B.silinder(f"d2_bumbu_{i}", 0.04, 0.12, (2.8 + i * 0.12, D["y1"] - 0.1, 1.63), bahan=M.polos(f"d2_bumbu_{i}_b", w, 0.4, 0.2), koleksi=kol, seg=16)
    # meja kayu, kursi, HP Bunda (dipasang di adegan), toples kerupuk
    x0, x1, y0, y1 = MEJA_KAYU
    BD.meja_kayu("meja_kayu2", kol, tx, x0, x1, y0, y1, MEJA_KAYU_Z)
    CL.bayang_benda("bayang2_meja_kayu", ((x0 + x1) / 2, (y0 + y1) / 2, 0.006), (x1 - x0 + 0.3, y1 - y0 + 0.3), kol_tg, kuat=0.45)
    BD.toples_kerupuk("toples_kerupuk", kol, (2.92, -0.12, MEJA_KAYU_Z))
    BD.kursi_kayu("kursi2_a", kol, (3.0, -0.85, 0), putar=0)
    BD.kursi_kayu("kursi2_b", kol, (3.5, -0.85, 0), putar=10)
    B.silinder("d2_gelas", 0.035, 0.1, (3.6, -0.3, MEJA_KAYU_Z + 0.05), bahan=M.kaca("d2_gelas_b", "#eef8ff", 0.05), koleksi=kol, seg=20)
    B.bidang("d2_kalender", 0.34, 0.5, (D["x1"] - 0.006, 0.75, 1.55), (0, 0, math.pi / 2), M.gambar("d2_kalender_b", tx["kalender"], 0.7), None, kol)
    L["bohlam"] = BD.bohlam_gantung("bohlam2", kol, kol_tg, BOHLAM, panjang_kabel=0.62, watt=95)
    CL.bayang_sudut("d2_sudut_utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), kol_tg, tinggi=0.5, kuat=0.3, normal=(0, -1, 0))
    CL.bayang_sudut("d2_sudut_selatan", (D["x0"], D["y0"], 0), (D["x1"], D["y0"], 0), kol_tg, tinggi=0.5, kuat=0.3, normal=(0, 1, 0))
    for ob in CL.pasang_lampu((3.0, 0.6, 0.6), arah_jendela=(0.2, -1.0), tinggi=1.9, kuat=0.42, koleksi=kol_tg).values():
        ob.name = "d2_" + ob.name

    # ------------------------------------------------------------ teras belakang (terlihat dari pintu belakang)
    B.lantai("t2_lantai", 3.5, 5.0, (D["x1"] + 1.75, -0.6, -0.02), (3, 4), M.polos("t2_semen_b", "#b9b2a4", 0.9), kol)
    L["jemuran"] = BD.jemuran("jemuran2", kol, tx, (D["x1"] + 2.0, -0.8, 0))
    B.lantai("t2_rumput", 30, 30, (D["x1"] + 12, -0.6, -0.04), (8, 8), M.polos("t2_rumput_b", "#5f8a4a", 0.9), kol)
    B.bidang("t2_langit", 26, 12, (D["x1"] + 9, -0.6, 5), (0, 0, -math.pi / 2), M.gambar("t2_langit_b", tx["langit"], 1.0, emisi=1.6), None, kol_tg)
    B.bola("t2_bohlam", 0.04, (D["x1"] + 0.15, -0.8, 2.15), (1, 1, 1.2), M.cahaya("t2_bohlam_b", "#fff4d8", 16), None, kol_tg, seg=12)
    R.lampu_titik("t2_cahaya", (D["x1"] + 0.2, -0.8, 2.1), "#ffe2b0", watt=40, jari=0.05, koleksi=kol_tg)
    R.lampu_bidang("t2_senja", (D["x1"] + 7, -0.6, 3.5), (D["x1"], -0.6, 0.5), "#ff9a6a", watt=500, ukuran=4, koleksi=kol_tg)
    return L
