"""Latar baru "Mukaku Jadi Stiker WA" Bagian 3, dibangun dari nol (tidak mengambil latar bagian 1 dan 2).

Satu adegan Blender, tiga tempat berjauhan:
  ruang tengah malam   pusat (0, 0)     sofa hijau tua menghadap selatan, lampu lantai di kanan sofa (sumber cahaya
                                         utama), lampu langit-langit redup, meja kecil dengan toples cupang di kiri depan
                                         sofa, karpet pandan, rak TV di dinding selatan, jendela bertirai di dinding
                                         timur (langit malam), jam dinding di dinding utara, pintu depan di dinding barat.
  rumah Nenek          pusat (40, 0)    rumah limasan kayu menghadap selatan, teras dengan kursi kayu panjang dan satu
                                         bohlam gantung, kandang ayam, pohon pisang, pohon jambu air, jemuran, pagar
                                         bambu dengan celah gerbang di y = -7, jalan tanah di depan pagar.
                                         Dipakai malam (13b-15, bohlam menyala, bulan sabit) dan Sabtu pagi (24a-27).
  jalan sawah pagi     pusat (120, 0)   jalan tanah berbatu ke timur diapit sawah, pohon kelapa, gunung samar.
Cahaya yang terlihat selalu sumber cahayanya; bayangan jatuh menjauhi lampu atau matahari.
"""
import math

import bpy

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import cahaya_lembut as CL
from . import benda as BD

# ---------------------------------------------------------------- ruang tengah
RT = {"x0": -3.0, "x1": 3.0, "y0": -2.6, "y1": 2.2, "z": 2.7}
SOFA = (0.0, 1.45)               # menghadap -y
SOFA_DUDUK_Z = 0.42
LAMPU_LANTAI = (1.45, 1.8)
LAMPU_LANGIT = (0.0, 0.3, 2.7)
MEJA = (-1.45, 0.7)
MEJA_Z = 0.45
TOPLES = (-1.5, 0.66)
KARPET = (0.0, 0.1)
JENDELA = (0.9, 1.45)            # y dan z pusat jendela di dinding timur
JAM = (-1.1, 2.0)                # x dan z jam di dinding utara
PINTU_DEPAN = (-1.4, -0.3)       # celah pintu di dinding barat (y0, y1)
TV = (0.0, -2.35)

# ---------------------------------------------------------------- rumah Nenek
NX = 40.0
RUMAH = (NX, 0.0)
TERAS_Z = 0.27
KURSI_TERAS = (NX - 1.9, -0.9)   # pusat kursi kayu panjang (menghadap -y)
KURSI_TERAS_Z = 0.42
BOHLAM_TERAS = (NX - 1.3, -1.25, 2.85)
KANDANG = (NX - 4.3, -1.6)
PAGAR_Y = -7.0
GERBANG = (NX - 1.0, NX + 1.0)
MOBIL_PARKIR = (NX - 0.9, -8.7)  # mobil berhenti di jalan depan gerbang, menghadap +x

# ---------------------------------------------------------------- jalan sawah
SX = 120.0


def _dinding(nama, ukuran, lokasi, bahan, kol):
    return B.kotak(nama, ukuran, lokasi, 0.0, bahan=bahan, koleksi=kol)


def ruang_tengah(kol, kol_tg, tx):
    L = {"tirai": [], "daun": []}
    D = RT
    lb, dl = D["x1"] - D["x0"], D["y1"] - D["y0"]
    cx, cy = (D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2
    B.lantai("r3_lantai", lb, dl, (cx, cy, 0), (lb / 0.9, dl / 0.9), M.gambar("r3_teraso", tx["teraso"], 0.3), kol)
    cat = M.polos("r3_cat", "#e9d6b8", kasar=0.9)
    lis = M.polos("r3_lis", "#6e4a2e", 0.5)
    # dinding utara (jam), selatan (rak TV), timur dengan jendela, barat dengan pintu depan
    _dinding("r3_dinding_utara", (lb, 0.1, D["z"]), (cx, D["y1"] + 0.05, D["z"] / 2), cat, kol)
    _dinding("r3_dinding_selatan", (lb, 0.1, D["z"]), (cx, D["y0"] - 0.05, D["z"] / 2), cat, kol)
    jy, jz = JENDELA
    ja, jb, jbw, jat = jy - 0.6, jy + 0.6, jz - 0.55, jz + 0.55
    xT = D["x1"] + 0.05
    _dinding("r3_timur_a", (0.1, ja - D["y0"], D["z"]), (xT, (D["y0"] + ja) / 2, D["z"] / 2), cat, kol)
    _dinding("r3_timur_b", (0.1, D["y1"] - jb, D["z"]), (xT, (jb + D["y1"]) / 2, D["z"] / 2), cat, kol)
    _dinding("r3_timur_bawah", (0.1, jb - ja, jbw), (xT, jy, jbw / 2), cat, kol)
    _dinding("r3_timur_atas", (0.1, jb - ja, D["z"] - jat), (xT, jy, (jat + D["z"]) / 2), cat, kol)
    p0, p1 = PINTU_DEPAN
    xB = D["x0"] - 0.05
    _dinding("r3_barat_a", (0.1, p0 - D["y0"], D["z"]), (xB, (D["y0"] + p0) / 2, D["z"] / 2), cat, kol)
    _dinding("r3_barat_b", (0.1, D["y1"] - p1, D["z"]), (xB, (p1 + D["y1"]) / 2, D["z"] / 2), cat, kol)
    _dinding("r3_barat_atas", (0.1, p1 - p0, D["z"] - 2.1), (xB, (p0 + p1) / 2, 2.1 + (D["z"] - 2.1) / 2), cat, kol)
    kayu_pintu = M.gambar("r3_pintu_b", tx["kayu"], 0.5)
    B.kotak_uv("r3_pintu_depan", (0.05, p1 - p0, 2.08), (D["x0"] - 0.01, (p0 + p1) / 2, 1.04), kayu_pintu, None, kol)
    B.kotak("r3_gagang_pintu", (0.04, 0.12, 0.03), (D["x0"] + 0.03, p1 - 0.12, 1.0), 0.01, bahan=M.polos("r3_logam", "#c8a850", 0.3, 0.7), koleksi=kol)
    for y in (p0, p1):
        B.kotak(f"r3_kusen_{y}", (0.08, 0.07, 2.12), (D["x0"], y, 1.06), 0.01, bahan=lis, koleksi=kol)
    for nama, uk, lok in (("utara", (lb, 0.03, 0.1), (cx, D["y1"] - 0.015, 0.05)), ("selatan", (lb, 0.03, 0.1), (cx, D["y0"] + 0.015, 0.05))):
        B.kotak(f"r3_plin_{nama}", uk, lok, 0.0, bahan=lis, koleksi=kol)
    B.kotak("r3_plafon", (lb, dl, 0.08), (cx, cy, D["z"] + 0.04), 0.0, bahan=M.polos("r3_plafon_b", "#f8f2e6", 0.9), koleksi=kol)
    # jendela bertirai di dinding timur, langit malam dan siluet rumah tetangga di luar
    B.bidang("r3_luar", 1.7, 1.5, (D["x1"] + 0.45, jy, jz), (0, 0, math.pi / 2), M.gambar("r3_luar_b", tx["langit_jendela"], 1.0, emisi=1.0),
             None, kol_tg)
    bingkai = M.polos("r3_bingkai", "#f4eedc", 0.5)
    for dy in (-0.58, 0.0, 0.58):
        B.kotak(f"r3_jendela_v_{dy}", (0.1, 0.05, 1.1), (D["x1"] - 0.01, jy + dy, jz), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.53, 0.0, 0.53):
        B.kotak(f"r3_jendela_h_{dz}", (0.1, 1.2, 0.05), (D["x1"] - 0.01, jy, jz + dz), 0.01, bahan=bingkai, koleksi=kol)
    tirai_b = M.gambar("r3_tirai_b", tx["tirai"], 0.95)
    tirai_b.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.3
    for i, dy in enumerate((-0.62, -0.46, 0.46, 0.62)):
        L["tirai"].append(B.kotak_uv(f"r3_tirai_{i}", (0.03, 0.17, 1.42), (D["x1"] - 0.12, jy + dy, jz + 0.03), tirai_b, None, kol, tumpul=0.012))
    ob = B.silinder("r3_rel_tirai", 0.012, 1.7, (D["x1"] - 0.12, jy, jz + 0.75), bahan=lis, koleksi=kol, seg=10)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    R.lampu_bidang("r3_cahaya_bulan", (D["x1"] + 0.8, jy, jz + 0.3), (0.0, jy, 0.3), "#8aa4e0", watt=25, ukuran=1.2, koleksi=kol_tg)
    # karpet, sofa, bantal, meja kecil, toples cupang, lampu lantai, lampu langit-langit
    kx, ky = KARPET
    B.lantai("r3_karpet", 3.0, 2.3, (kx, ky, 0.004), (1, 1), M.gambar("r3_karpet_b", tx["karpet"], 0.95), kol)
    sofa, titik = BD.sofa("sofa3", kol, tx, (SOFA[0], SOFA[1], 0), putar=0, lebar=2.0)
    L["sofa_titik"] = [(SOFA[0] + t, SOFA[1] - 0.06) for t in titik]
    L["bantal"] = [BD.bantal("bantal3_kiri", kol, tx, (SOFA[0] - 0.82, SOFA[1] + 0.12, 0.6), putar=(-12, 0, 18)),
                   BD.bantal("bantal3_kanan", kol, tx, (SOFA[0] + 0.84, SOFA[1] + 0.12, 0.6), putar=(-12, 0, -14), ukuran=(0.3, 0.12, 0.3))]
    CL.bayang_benda("bayang3_sofa", (SOFA[0], SOFA[1], 0.006), (2.2, 1.05), kol_tg, kuat=0.5)
    mx, my = MEJA
    BD.meja_kecil("meja3", kol, tx, (mx, my, 0.004), sisi=0.5, tinggi=MEJA_Z)
    CL.bayang_benda("bayang3_meja", (mx, my, 0.007), (0.7, 0.7), kol_tg, kuat=0.45)
    tp, ikan, sirip = BD.toples_cupang("toples3", kol, kol_tg, (TOPLES[0], TOPLES[1], MEJA_Z), "#3a5fd0", acak=3)
    L["ikan"] = (ikan, sirip)
    B.silinder("r3_gelas_teh", 0.034, 0.09, (mx + 0.13, my - 0.1, MEJA_Z + 0.045), bahan=M.kaca("r3_gelas_b", "#f0f6f8", 0.05), koleksi=kol, seg=18)
    B.silinder("r3_teh", 0.03, 0.06, (mx + 0.13, my - 0.1, MEJA_Z + 0.035), bahan=M.polos("r3_teh_b", "#a0521e", 0.15), koleksi=kol, seg=18)
    lx, ly = LAMPU_LANTAI
    L["lampu_lantai"] = BD.lampu_lantai("lampu3", kol, kol_tg, (lx, ly, 0), tinggi=1.45, watt=95)
    CL.bayang_benda("bayang3_lampu", (lx, ly, 0.006), (0.4, 0.4), kol_tg, kuat=0.5)
    L["lampu_langit"] = BD.lampu_langit("lampu_langit3", kol, kol_tg, LAMPU_LANGIT, watt=30)
    BD.rak_tv("rak_tv3", kol, kol_tg, tx, (TV[0], TV[1], 0), putar=180)
    jx_, jz_ = JAM
    L["jarum"] = BD.jam_dinding("jam3", kol, kol_tg, (jx_, D["y1"] - 0.03, jz_), normal=(0, -1, 0))
    # pigura foto keluarga di dinding utara, tanaman di pojok
    for i, (x, w, h, isi) in enumerate(((0.55, 0.5, 0.38, "#c8a07a"), (1.15, 0.3, 0.4, "#9ab8d0"), (-2.2, 0.4, 0.5, "#b8cfa0"))):
        B.kotak(f"r3_pigura_{i}", (w, 0.03, h), (x, D["y1"] - 0.02, 1.85), 0.01, bahan=M.polos("r3_pigura_b", "#3e2a1a", 0.4), koleksi=kol)
        B.kotak(f"r3_pigura_isi_{i}", (w - 0.06, 0.02, h - 0.06), (x, D["y1"] - 0.035, 1.85), 0.0, bahan=M.polos(f"r3_pigura_isi_{i}_b", isi, 0.7), koleksi=kol)
    B.silinder("r3_pot", 0.15, 0.3, (2.55, 1.85, 0.15), jari_atas=0.18, bahan=M.polos("r3_pot_b", "#b8643a", 0.6), koleksi=kol, tumpul=0.02)
    daun = M.polos("r3_daun_b", "#3e8a4a", 0.55)
    for i in range(7):
        a = i * 2 * math.pi / 7
        ob = B.bola(f"r3_daun_{i}", 0.09, (2.55 + math.cos(a) * 0.1, 1.85 + math.sin(a) * 0.1, 0.62 + (i % 3) * 0.08), (0.5, 1.6, 0.18), daun, None, kol)
        ob.rotation_euler = (math.radians(30), 0, a)
        L["daun"].append(ob)
    for nama, a, b, nrm in (("utara", (D["x0"], D["y1"], 0), (D["x1"], D["y1"], 0), (0, -1, 0)),
                            ("selatan", (D["x0"], D["y0"], 0), (D["x1"], D["y0"], 0), (0, 1, 0)),
                            ("barat", (D["x0"], D["y0"], 0), (D["x0"], D["y1"], 0), (1, 0, 0))):
        CL.bayang_sudut("r3_sudut_" + nama, a, b, kol_tg, tinggi=0.5, kuat=0.35, normal=nrm)
    for ob in CL.pasang_lampu((0.0, 0.6, 0.5), arah_jendela=(1.0, 0.3), tinggi=1.9, kuat=0.3, koleksi=kol_tg).values():
        ob.name = "r3_" + ob.name
    return L


def rumah_nenek(kol, kol_tg, tx):
    L = {"daun": [], "jemuran": [], "ayam": []}
    # halaman: tanah di depan rumah, rumput di sekitarnya, jalan tanah di luar pagar
    B.lantai("n3_tanah", 13, 9, (NX, -2.6, 0.0), (5, 4), M.gambar("n3_tanah_b", tx["jalan"], 0.95), kol)
    B.lantai("n3_rumput", 80, 60, (NX, 0, -0.02), (24, 18), M.gambar("n3_rumput_b", tx["rumput"], 0.95), kol)
    B.lantai("n3_jalan", 70, 3.2, (NX, PAGAR_Y - 1.9, 0.003), (24, 1.2), M.gambar("n3_jalan_b", tx["jalan"], 0.95), kol)
    L["rumah"] = BD.rumah_limasan("limasan3", kol, kol_tg, tx, (NX, 0, 0), putar=0)
    kx, ky = KURSI_TERAS
    BD.kursi_panjang("kursi_teras3", kol, tx, (kx, ky, TERAS_Z), putar=0, lebar=1.6, tinggi=KURSI_TERAS_Z - 0.02)
    CL.bayang_benda("bayang3_kursi", (kx, ky, TERAS_Z + 0.004), (1.8, 0.6), kol_tg, kuat=0.45)
    L["bohlam"], L["bohlam_b"] = BD.bohlam_teras("bohlam_teras3", kol, kol_tg, BOHLAM_TERAS, panjang_kabel=0.35, watt=80)
    # meja kecil teras dengan gelas teh dan toples
    B.kotak("n3_meja", (0.5, 0.4, 0.04), (NX - 0.55, -0.85, TERAS_Z + 0.4), 0.01, bahan=M.gambar("n3_meja_b", tx["kayu_muda"], 0.5), koleksi=kol)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.kotak(f"n3_meja_kaki_{sx}_{sy}", (0.04, 0.04, 0.4), (NX - 0.55 + sx * 0.2, -0.85 + sy * 0.15, TERAS_Z + 0.2), 0.005,
                    bahan=M.gambar("n3_meja_b2", tx["kayu_muda"], 0.5), koleksi=kol)
    B.silinder("n3_gelas", 0.035, 0.1, (NX - 0.6, -0.85, TERAS_Z + 0.47), bahan=M.polos("n3_gelas_b", "#f4f0e8", 0.3), koleksi=kol, seg=16)
    # kandang ayam dan ayam jago di dalam, satu ayam jago lagi di pagar
    BD.kandang_ayam("kandang3", kol, tx, (KANDANG[0], KANDANG[1], 0), putar=15)
    a1 = BD.ayam_jago("ayam_kandang3", kol, (KANDANG[0] + 0.05, KANDANG[1] - 0.05, 0.08), putar=200, skala=1.0)
    a2 = BD.ayam_jago("ayam_pagar3", kol, (NX + 2.6, PAGAR_Y, 0.97), putar=160, skala=1.0)
    a3 = BD.ayam_jago("ayam_halaman3", kol, (NX - 3.4, -4.6, 0.0), putar=120, skala=0.9)
    L["ayam"] = [a1, a2, a3]
    # pohon
    L["daun"] += BD.pohon_pisang("pisang3_a", kol, (NX + 4.4, -2.4, 0), tinggi=2.5, acak=1)
    L["daun"] += BD.pohon_pisang("pisang3_b", kol, (NX - 5.6, -3.6, 0), tinggi=2.3, acak=2)
    L["daun"] += BD.pohon_pisang("pisang3_c", kol, (NX + 1.8, PAGAR_Y - 4.5, 0), tinggi=2.4, acak=5)
    L["gumpal"] = BD.pohon_jambu("jambu3", kol, (NX + 3.4, -5.0, 0), tinggi=2.8, acak=3)
    L["kelapa"] = BD.pohon_kelapa("kelapa3_a", kol, (NX - 8.0, 4.0, 0), tinggi=6.5, acak=1) + \
        BD.pohon_kelapa("kelapa3_b", kol, (NX + 8.5, 2.0, 0), tinggi=7.0, condong=-6, acak=2)
    L["jemuran"] = BD.jemuran("jemuran3", kol, (NX - 3.6, -4.0, 0), panjang=2.0, putar=-10)
    # pagar bambu dengan celah gerbang
    BD.pagar_bambu("pagar3_kiri", kol, (NX - 6.5, PAGAR_Y), (GERBANG[0], PAGAR_Y))
    BD.pagar_bambu("pagar3_kanan", kol, (GERBANG[1], PAGAR_Y), (NX + 6.5, PAGAR_Y))
    BD.pagar_bambu("pagar3_sisi_kiri", kol, (NX - 6.5, PAGAR_Y), (NX - 6.5, 1.0))
    BD.pagar_bambu("pagar3_sisi_kanan", kol, (NX + 6.5, PAGAR_Y), (NX + 6.5, 1.0))
    # pot-pot bunga di depan teras
    for i, x in enumerate((-2.9, -2.4, 2.4, 2.9)):
        B.silinder(f"n3_pot_{i}", 0.13, 0.22, (NX + x, -2.6, 0.11), jari_atas=0.16, bahan=M.polos("n3_pot_b", "#b0603a", 0.7), koleksi=kol, tumpul=0.01)
        for k in range(4):
            ob = B.bola(f"n3_bunga_daun_{i}_{k}", 0.07, (NX + x + (k - 1.5) * 0.05, -2.6, 0.32 + k % 2 * 0.05), (0.5, 0.5, 1.4),
                        M.polos("n3_bunga_daun_b", "#4a8a3a", 0.6), None, kol, seg=10)
            L["daun"].append(ob)
        B.bola(f"n3_bunga_{i}", 0.05, (NX + x, -2.62, 0.46), (1, 1, 0.8), M.polos(f"n3_bunga_{i}_b", ("#e84a6a", "#f0c040")[i % 2], 0.5), None, kol, seg=12)
    # langit: silinder besar malam dan pagi (salah satu tampak, diatur di adegan)
    L["langit_malam"] = _langit("n3_langit_malam", (NX, 0, -2), tx["langit_malam"], 0.35, kol_tg)
    L["langit_pagi"] = _langit("n3_langit_pagi", (NX, 0, -2), tx["langit_pagi"], 1.1, kol_tg)
    return L


def _langit(nama, pusat, gambar, emisi, kol_tg, jari=34.0, tinggi=26.0):
    ob = B.silinder(nama, jari, tinggi, (pusat[0], pusat[1], pusat[2] + tinggi / 2), bahan=M.gambar(nama + "_b", gambar, 1.0, emisi=emisi),
                    koleksi=kol_tg, seg=64, tutup=False)
    for p in ob.data.polygons:
        p.flip()
    uv = ob.data.uv_layers.active
    if uv is None:
        uv = ob.data.uv_layers.new()
    for p in ob.data.polygons:
        for li in p.loop_indices:
            v = ob.data.vertices[ob.data.loops[li].vertex_index].co
            a = math.atan2(v.y, v.x)
            uv.data[li].uv = ((a / (2 * math.pi)) % 1.0 * 2.0, 1.0 if v.z > 0 else 0.0)
    ob.visible_shadow = False
    # pita atas berwarna polos (warna baris teratas gambar langit) agar tepi atas silinder tidak terlihat di shot sudut lebar
    from PIL import Image
    im = Image.open(str(gambar)).convert("RGB")
    atas = im.crop((0, 0, im.width, max(1, im.height // 60))).resize((1, 1)).getpixel((0, 0))
    hx = "#%02x%02x%02x" % atas
    tutup = B.silinder(nama + "_atas", jari, tinggi * 2, (pusat[0], pusat[1], pusat[2] + tinggi * 2 - 0.05), bahan=M.cahaya(nama + "_atas_b", hx, emisi),
                       koleksi=kol_tg, seg=64, tutup=True)
    for p in tutup.data.polygons:
        p.flip()
    tutup.visible_shadow = False
    bpy.context.view_layer.update()
    mw = tutup.matrix_world.copy()
    tutup.parent = ob
    tutup.matrix_world = mw
    return ob


def jalan_sawah(kol, kol_tg, tx):
    L = {"padi": [], "kelapa": []}
    B.lantai("s3_jalan", 120, 3.0, (SX, 0, 0.004), (40, 1), M.gambar("s3_jalan_b", tx["jalan"], 0.95), kol)
    sawah = M.gambar("s3_sawah_b", tx["sawah"], 0.85)
    for s in (-1, 1):
        B.lantai(f"s3_sawah_{s}", 120, 40, (SX, s * 21.5, -0.02), (30, 10), sawah, kol)
        B.kotak(f"s3_pematang_{s}", (120, 0.4, 0.12), (SX, s * 1.7, 0.03), 0.04, bahan=M.polos("s3_pematang_b", "#7a8a4a", 0.9), koleksi=kol)
    for s in (-1, 1):
        for k in range(3):
            L["padi"].append(BD.rumpun_padi(f"s3_padi_{s}_{k}", kol, SX - 20 + k * 13.4, SX - 6.6 + k * 13.4, 1.95 if s > 0 else -9.0,
                                            9.0 if s > 0 else -1.95, jarak=0.34, acak=k + (s > 0) * 3))
    for i, (x, y, h) in enumerate(((SX - 12, 6.5, 7.0), (SX - 3, 9.0, 6.0), (SX + 6, 5.5, 7.5), (SX + 15, 8.5, 6.5), (SX - 8, -7.0, 6.8),
                                   (SX + 9, -9.0, 7.2), (SX + 22, -6.0, 6.0))):
        L["kelapa"] += BD.pohon_kelapa(f"s3_kelapa_{i}", kol, (x, y, 0), tinggi=h, condong=(-1) ** i * 7, acak=i)
    for i, x in enumerate((SX - 16, SX + 2, SX + 18)):
        B.kotak(f"s3_gubuk_{i}", (1.4, 1.2, 1.1), (x, 12 + i * 2, 0.55), 0.03, bahan=M.gambar("s3_gubuk_b", tx["gedek"], 0.9), koleksi=kol)
        ob = B.kotak(f"s3_gubuk_atap_{i}", (1.8, 1.6, 0.1), (x, 12 + i * 2, 1.2), 0.02, bahan=M.polos("s3_jerami", "#c8a860", 0.9), koleksi=kol)
        ob.rotation_euler = (math.radians(12), 0, 0)
    L["langit"] = _langit("s3_langit", (SX, 0, -2), tx["langit_pagi"], 1.1, kol_tg, jari=55, tinggi=36)
    return L


def matahari(kol_tg, arah=(-0.45, -0.75, -0.48), kuat=3.2, warna="#ffe2b8", nama="matahari3"):
    """Matahari pagi (lampu matahari) dari timur laut-atas: bayangan jatuh ke barat daya."""
    d = bpy.data.lights.new(nama, "SUN")
    d.energy = kuat
    d.color = M.warna(warna)[:3]
    d.angle = math.radians(3.0)
    ob = bpy.data.objects.new(nama, d)
    kol_tg.objects.link(ob)
    from mathutils import Vector
    ob.rotation_euler = Vector(arah).to_track_quat("-Z", "Y").to_euler()
    return ob
