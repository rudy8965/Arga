"""Adegan 'Surat di Saku Seragam' (Bagian 1). Storyboard: storyboard.md, waktu kalimat: waktu_vo.py.

Satu adegan Blender berisi tiga tempat yang berjauhan (kamar Arga, rumah dengan ruang cuci dan ruang tengah,
meja kilas balik 1998). Tokoh dipindah antar tempat saat potongan shot, jadi tidak pernah terlihat berpindah.
Memakai alat yang sudah disetujui: gerak_halus, siku_halus, jalan_halus, gerak_perbaikan (DudukTinggi,
bangku_tinggi), wajah_hidup, ekspresi_wajah, mulut_sinkron, cahaya_lembut, kamera_hidup.

Pakai:
  python scripts/render.py surat_seragam --mutu video [--frame 1,40,...]
  python -m video.surat_seragam.adegan --mutu cepat --frame still     (satu frame per shot)
VO: variabel ARGA_VO, atau vo.mp3 di folder ini, atau /mnt/project-files/arga/surat-seragam/vo-surat-seragam.mp3.
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix, Euler

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from arga import render as R, bentuk as B, bahan as M                          # noqa: E402
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH        # noqa: E402
from arga import mulut_sinkron as MS, ekspresi_wajah as EW                     # noqa: E402
from arga import cahaya_lembut as CL, kamera_hidup as KH, gerak_perbaikan as GP  # noqa: E402
from arga import gerak_lanjut as GL                                            # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                      # noqa: E402

from . import tekstur, latar, benda as BD                                      # noqa: E402
from .waktu_vo import KALIMAT, TITIK                                                  # noqa: E402

FPS = 30
DURASI_VO = 93.0
SAMPEL_HD = 24


def F(detik):
    return int(round(detik * FPS)) + 1


PUDAR0 = F(93.2)             # VO selesai, Abah masih terpaku, lalu layar memudar ke hitam
PUDAR1 = PUDAR0 + 30         # hitam penuh
AKHIR = PUDAR1               # frame terakhir yang dirender
AKHIR_VIDEO = PUDAR1 + 80    # layar hitam dengan tulisan "Bersambung" sampai frame ini
FRAME_AKHIR = AKHIR


def T(n, p=0.0):
    a, b = KALIMAT[n]
    return a + (b - a) * p


def potong(n):
    """Detik potong shot sebelum kalimat n mulai (sedikit sebelum suara)."""
    if n == 1:
        return 0.0
    a = KALIMAT[n][0]
    b = KALIMAT[n - 1][1]
    return max(b + 0.04, a - 0.15)


def _vo():
    for p in (os.environ.get("ARGA_VO"), Path(__file__).with_name("vo.mp3"),
              "/mnt/project-files/arga/surat-seragam/vo-surat-seragam-v2.mp3"):
        if p and Path(p).exists():
            return str(p)
    raise FileNotFoundError("VO tidak ditemukan (ARGA_VO atau video/surat_seragam/vo.mp3)")


# ---------------------------------------------------------------- daftar shot (id, detik mulai, tempat)
SHOT = [
    ("1a", potong(1), "kamar"), ("1b", T(1, 0.42), "kamar"),
    ("2a", potong(2), "kamar"), ("2b", TITIK["dulu_2"] - 0.1, "kamar"),
    ("3a", potong(3), "cuci"), ("3b", T(3, 0.42), "cuci"),
    ("4a", potong(4), "cuci"), ("4b", TITIK["jatuh_4"] - 0.3, "cuci"),
    ("5", potong(5), "cuci"),
    ("6a", potong(6), "cuci"), ("6b", TITIK["kutip_6"] - 0.15, "cuci"),
    ("7", potong(7), "kamar"),
    ("8", potong(8), "cuci"),
    ("9a", potong(9), "cuci"), ("9b", TITIK["atasnya_9"] - 0.1, "cuci"),
    ("10a", potong(10), "cuci"), ("10b", TITIK["kutip_10"] - 0.12, "cuci"),
    ("11", potong(11), "cuci"),
    ("12", potong(12), "cuci"),
    ("13", potong(13), "cuci"),
    ("14a", potong(14), "cuci"), ("14b", TITIK["mesin_14"] - 0.12, "cuci"),
    ("15", potong(15), "cuci"),
    ("16", potong(16), "cuci"),
    ("17", potong(17), "cuci"),
    ("18", potong(18), "cuci"),
    ("19a", potong(19), "cuci"), ("19b", TITIK["kepang_19"] - 0.1, "kilas"),
    ("20a", potong(20), "cuci"), ("20b", TITIK["kutip_20"] - 0.12, "cuci"),
    ("21a", potong(21), "tengah"), ("21b", TITIK["abah_21"] - 0.1, "tengah"),
    ("22", potong(22), "tengah"),
    ("23a", potong(23), "tengah"), ("23b", TITIK["tomat_23"] - 0.1, "tengah"),
    ("24", potong(24), "tengah"),
    ("25a", potong(25), "tengah"), ("25b", TITIK["ludah_25"] - 0.1, "tengah"),
    ("26a", potong(26), "tengah"), ("26b", TITIK["menatap_26"] - 0.1, "tengah"),
    ("27", potong(27), "tengah"),
    ("28a", potong(28), "tengah"), ("28b", TITIK["tutup_28"] - 0.1, "tengah"),
]


def rentang_shot():
    """{id: (f0, f1)} dalam frame."""
    out = {}
    for i, (sid, t, _) in enumerate(SHOT):
        f0 = F(t) if i else 1
        f1 = (F(SHOT[i + 1][1]) - 1) if i + 1 < len(SHOT) else AKHIR
        out[sid] = (f0, f1)
    return out


SR = rentang_shot()
KILAS_BALIK = [SR["19b"]]   # frame yang diwarnai sepia saat dirakit


def S(sid):
    return SR[sid][0]


def E(sid):
    return SR[sid][1]


# ---------------------------------------------------------------- posisi (meter) dan arah (derajat, 0 = menghadap -Y)
OXK = latar.KAMAR_X
POS = {
    "arga_kamar": (OXK - 0.2, -0.05), "bunda_lemari": (OXK - 1.27, 0.45), "arga_cermin": (OXK + 1.05, -0.45),
    "bangku": (1.15, 2.45), "arga": (0.9, 1.3), "nayla": (-0.05, 1.55), "nayla_baca": (0.15, 1.75),
    "nayla_15": (0.6, 1.95), "arga_mesin": (2.35, 2.42),
    "bunda_pintu": (0.75, 0.95), "arga_pintu": (0.05, 1.5), "nayla_pintu": (1.6, 0.85),
    "abah_luar": (-4.0, -1.75), "abah_dalam": (-2.25, -1.6), "abah": (-1.4, -1.15),
}


def arah(dari, ke):
    return math.degrees(math.atan2(ke[0] - dari[0], -(ke[1] - dari[1])))


def depan(derajat, jarak=1.0):
    a = math.radians(derajat)
    return Vector((math.sin(a) * jarak, -math.cos(a) * jarak, 0.0))


def samping(derajat, jarak=1.0):
    """Sisi kanan tokoh (+X lokal) di dunia."""
    a = math.radians(derajat)
    return Vector((math.cos(a) * jarak, math.sin(a) * jarak, 0.0))


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ---------------------------------------------------------------- bantuan gerak
def pindah(g, j, f, xy, hadap=None):
    """Pindah tempat seketika (dipakai tepat sebelum potongan shot, jadi tidak terlihat)."""
    x, y = xy
    g._j("akar", "loc", 0).ke(f, 1, x)
    g._j("akar", "loc", 1).ke(f, 1, y)
    j.seg.append((f, f, (x, y), (x, y), [0.0], [0.0]))
    j.seg.sort(key=lambda s: s[0])
    j._posisi = (x, y)
    if hadap is not None:
        g._j("akar", "rot", 2).ke(f, 1, hadap)
        j._hadap = hadap


def pegang(ob, tokoh, sisi, f0, f1, geser=(0, 0, 0), rot_rel=(0, 0, 0)):
    """Benda ikut tangan (ikut arah tubuh) dari f0 sampai f1. Pada f0 benda ditaruh di tangan, digeser
    geser = (ke kanan tokoh, ke depan tokoh, ke atas) meter, diputar rot_rel derajat relatif arah tokoh."""
    return {"ob": ob, "tokoh": tokoh, "sisi": sisi, "f0": f0, "f1": f1, "geser": geser, "rot": rot_rel}


def tanam_pegang(p):
    sc = bpy.context.scene
    f0 = p["f0"]
    sc.frame_set(f0)
    t = p["tokoh"]
    yaw = t.akar.matrix_world.to_euler().z
    yaw_d = math.degrees(yaw)
    H = bpy.data.objects[f"{t.nama}_tangan_{p['sisi']}"].matrix_world.translation.copy()
    kn, dp, at = p["geser"]
    pos = H + samping(yaw_d, kn) + depan(yaw_d, dp) + V(0, 0, at)
    rx, ry, rz = (math.radians(v) for v in p["rot"])
    ob = p["ob"]
    ob.animation_data_clear()
    ob.location = pos
    ob.rotation_euler = (Matrix.Rotation(yaw + rz, 3, "Z") @ Euler((rx, ry, 0), "XYZ").to_matrix()).to_euler()
    bpy.context.view_layer.update()
    pg = SH.Pegang(ob, t, p["sisi"], ikut_putar="hadap")
    pg.ambil(f0)
    pg.tanam(f0, p["f1"])
    BD.tampil_antara(ob, f0, p["f1"])


def titik_badan(t, bagian, geser):
    return GL.titik(t, bagian, geser)


# ---------------------------------------------------------------- bangun
def bangun(folder_kerja, mutu="video"):
    folder = Path(folder_kerja)
    folder.mkdir(parents=True, exist_ok=True)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = {"cepat": 10, "video": 16, "pratinjau": 28, "akhir": SAMPEL_HD}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe9d2", 0.3)
    tx = tekstur.semua(folder / "tekstur")
    LK = latar.kamar(kol, kol_tg, tx)
    LR = latar.rumah(kol, kol_tg, tx)
    LB = latar.kilas(kol, kol_tg, tx)

    # ---- tokoh
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    arga, bunda, abah, nayla = kel["arga"], kel["bunda"], kel["abah"], kel["nayla"]
    awal = {"arga": (POS["arga_kamar"], 0.0), "bunda": (POS["bunda_lemari"], -90.0),
            "abah": (POS["abah_luar"], 90.0), "nayla": ((-0.75, -0.55), 0.0)}
    for n, t in kel.items():
        (x, y), h = awal[n]
        t.taruh(x, y, 0, math.radians(h), KC.SKALA[n])
        WH.pasang(t, folder)
    g = {n: GH.Gerak(t, 1, AKHIR, acak=i * 3 + 1) for i, (n, t) in enumerate(kel.items())}
    s = {n: SH.Siku(g[n]) for n in kel}
    j = {n: JH.Jalan(g[n]) for n in kel}
    e = {}
    TB = 0.29  # tinggi dudukan bangku Bunda (bangku cuci pendek; batas pinggul Bunda ~0.30 m)
    db = GP.DudukTinggi(g["bunda"], j["bunda"], tinggi_kursi=TB, duduk_awal=False, ayun_kaki=0)
    ga, sa, ja = g["arga"], s["arga"], j["arga"]
    gb, sb, jb = g["bunda"], s["bunda"], j["bunda"]
    gn, sn, jn = g["nayla"], s["nayla"], j["nayla"]
    gh, sh, jh = g["abah"], s["abah"], j["abah"]

    def BB(x, y, z):        # titik di depan badan Bunda (ukuran tokoh, ikut duduk dan arah tubuh)
        return titik_badan(bunda, "badan", (x, y, z))

    def BA(x, y, z):
        return titik_badan(arga, "badan", (x, y, z))

    def BN(x, y, z):
        return titik_badan(nayla, "badan", (x, y, z))

    def BH(x, y, z):
        return titik_badan(abah, "badan", (x, y, z))

    def tangan_turun(ss, t_, f, datang=1):
        ss.raih(f, "R", titik_badan(t_, "badan", (0.31, -0.04, 0.04)), datang=datang, pergi=None)
        ss.raih(f, "L", titik_badan(t_, "badan", (-0.31, -0.04, 0.04)), datang=datang, pergi=None)

    # ---- benda
    tg = {}
    tg["robek"] = BD.seragam_bentang("seragam_robek", kol, kol_tg, tx["seragam_robek"], tx["bordir"], tx["kancing"])
    tg["lipat_bunda"] = BD.seragam_lipat("seragam_lipat_bunda", kol, kol_tg, tx["seragam_lama"], tx["bordir_tua"])
    rak = LK["lemari_rak"]
    tg["lipat_rak"] = BD.seragam_lipat("seragam_lipat_rak", kol, kol_tg, tx["seragam_lama"], tx["bordir_tua"],
                                       (rak[0] + 0.12, rak[1], rak[2] - 0.03), math.radians(90))
    kx, ky = LK["kasur"]
    z_kasur = LK["kasur_atas"]
    BD.seragam_lipat("seragam_lipat_baru_kasur", kol, kol_tg, tx["seragam_baru"], tx["bordir"], (kx - 0.2, ky - 0.35, z_kasur), math.radians(-4))
    BD.seragam_lipat("seragam_lipat_lama_kasur", kol, kol_tg, tx["seragam_lama"], tx["bordir_tua"], (kx + 0.2, ky - 0.33, z_kasur), math.radians(5))
    tg["lama_bentang"] = BD.seragam_bentang("seragam_lama_bentang", kol, kol_tg, tx["seragam_lama"], tx["bordir_tua"], tx["kancing"])
    tg["surat_jatuh"] = BD.surat_lipat("surat_jatuh", kol, tx["surat_belakang"])
    surat = {k: BD.surat_buka(f"surat_{k}", kol, tx["surat"], tx["surat_belakang"])
             for k in ("bunda_baca", "bunda_tunjuk", "nayla", "bunda_peluk", "bunda_pintu")}
    sisip = buat_sisipan(kol, kol_tg, tx)
    sikat = BD.sikat_gigi("sikat_gigi", kol, kol_tg)
    kantong = BD.kantong_belanja("kantong_belanja", kol)
    kantong_jatuh = BD.kantong_belanja("kantong_jatuh", kol)
    tomat = [BD.tomat(f"tomat_{i}", kol) for i in range(3)]
    keringat = BD.tetes_keringat("keringat_abah", kol_tg, abah.kepala, (0.26, -0.2, 0.42))
    rona = BD.rona_pipi(bunda, kol_tg)

    PEG = []   # benda dipegang, ditanam setelah lengan
    sumber_suara = MS.Suara(_vo())
    U = {}

    def ucap(kunci, siapa, n, t0, t1, teks):
        """t0, t1: detik di VO, atau None untuk awal/akhir kalimat n."""
        a, b = KALIMAT[n]
        U[kunci] = MS.Ucapan(sumber_suara, siapa, a if t0 is None else t0, b if t1 is None else t1, teks)
        return U[kunci].rentang_frame(FPS)

    # surat dipegang dua tangan di depan dada (tangan kanan membawa surat, tangan kiri di sisi lain)
    SURAT_GESER = (-0.105, 0.02, -0.03)

    # ================================================================ KAMAR: kalimat 1-2 dan 7
    # 1b: Arga memegang seragam robek di depan dada, menunduk melihat robekan
    sa.raih(1, "R", BA(0.15, -0.4, 0.3), datang=2, pergi=None)
    sa.raih(1, "L", BA(-0.15, -0.4, 0.3), datang=2, pergi=None)
    PEG.append(pegang(tg["robek"], arga, "R", 4, F(3.2), geser=(-0.17, 0.03, 0.05)))
    ga.toleh(S("1b") + 4, -6, tunduk=16, durasi=14)
    ga.miring(S("1b") + 10, 6)
    # 2a: Bunda di depan lemari; pintu lemari terbuka, ambil seragam lama, berbalik ke Arga
    pl_ = LK["pintu_lemari"]
    pl_["kiri"].buka(F(2.4), -100, durasi=14)
    pl_["kanan"].buka(F(2.5), 100, durasi=14)
    tangan_turun(sa, arga, F(3.0), datang=12)
    titik_rak = V(rak[0] + 0.22, rak[1], rak[2] + 0.04)
    f_ambil = F(T(2, 0.22))
    sb.raih(f_ambil - 14, "R", tuple(titik_rak), datang=14, pergi=None)
    sb.raih(f_ambil - 14, "L", tuple(titik_rak + V(0, -0.2, 0)), datang=14, pergi=None)
    arah_ke_arga = arah(POS["bunda_lemari"], POS["arga_kamar"])
    f_balik = f_ambil + 12
    gb.hadap(f_balik, arah_ke_arga, durasi=20)
    sb.raih(f_balik + 4, "R", BB(0.1, -0.5, 0.32), datang=18, pergi=None)
    sb.raih(f_balik + 4, "L", BB(-0.1, -0.5, 0.32), datang=18, pergi=None)
    PEG.append(pegang(tg["lipat_bunda"], bunda, "R", f_ambil, F(8.2), geser=(-0.1, 0.04, -0.02), rot_rel=(0, 0, 0)))
    BD.tampil_antara(tg["lipat_rak"], 1, f_ambil - 1)
    ga.hadap(f_ambil, arah(POS["arga_kamar"], POS["bunda_lemari"]), durasi=18)
    # 7: Arga di depan cermin, sikat gigi di mulut, membeku
    A7 = POS["arga_cermin"]
    pindah(ga, ja, F(9.0), A7, 0.0)
    sa.raih(F(9.2), "R", titik_badan(arga, "kepala", (0.16, -0.36, 0.13)), datang=6, pergi=None)
    sa.raih(F(9.2), "L", BA(-0.31, -0.04, 0.04), datang=6, pergi=None)
    PEG.append(pegang(sikat, arga, "R", S("7") - 8, E("7"), geser=(-0.02, 0.02, 0.02), rot_rel=(0, -80, 0)))
    ga.condong(S("7") + 5, maju=-5, durasi=5)
    ga.toleh(S("7") + 5, 0, tunduk=-4, durasi=5)

    # ================================================================ RUMAH, ruang cuci: kalimat 3-20
    Bst = V(*POS["bangku"])
    hb = arah(POS["bangku"], ((POS["arga"][0] + POS["nayla"][0]) / 2, (POS["arga"][1] + POS["nayla"][1]) / 2))
    f_duduk = F(8.3)
    pindah(gb, jb, f_duduk, POS["bangku"], hb)
    db.duduk(f_duduk + 1, durasi=1)
    fb = depan(hb)
    kb = samping(hb)
    # 3-4: Bunda memegang seragam lama di tangan kiri (bagian depan menghadap keluar), tangan kanan merogoh saku
    sb.raih(f_duduk + 1, "L", BB(-0.14, -0.46, 0.34), datang=2, pergi=None)
    sb.raih(f_duduk + 1, "R", BB(0.2, -0.4, 0.05), datang=2, pergi=None)
    PEG.append(pegang(tg["lama_bentang"], bunda, "L", f_duduk + 4, E("4b"), geser=(0.12, 0.03, 0.02)))
    sb.raih(S("3b") + 4, "R", BB(0.08, -0.53, 0.19), datang=16, pergi=None)
    gb.toleh(S("3b"), 0, tunduk=14, durasi=14)
    f_jatuh = F(TITIK["jatuh_4"])
    sb.raih(f_jatuh - 10, "R", BB(0.1, -0.6, 0.26), datang=10, pergi=None)
    # surat jatuh dari saku ke lantai (dikunci setelah gerak ditanam)
    # 5: surat terbuka di tangan Bunda, menghadap Bunda
    f5 = S("5")
    sb.raih(f5 - 6, "R", BB(0.1, -0.44, 0.16), datang=5, pergi=None)
    sb.raih(f5 - 6, "L", BB(-0.1, -0.44, 0.16), datang=5, pergi=None)
    gb.toleh(f5 - 6, 0, tunduk=14, durasi=5)
    PEG.append(pegang(surat["bunda_baca"], bunda, "R", f5 - 2, S("9a") - 1, geser=SURAT_GESER, rot_rel=(0, 0, 180)))
    # 6: wajah datar, lalu memanggil ke arah lorong
    gb.toleh(S("6a"), 0, tunduk=0, durasi=14)
    fu0, fu1 = ucap("bunda6", "bunda", 6, TITIK["kutip_6"], None, "Arga, sini sebentar.")
    gb.toleh(fu0 - 8, -18, durasi=10)
    gb.bicara_kepala(fu0, fu1, kuat=0.8)
    # 8: Nayla masuk sambil mengendus, Arga menyusul
    hn = arah(POS["nayla"], POS["bangku"])
    ha = arah(POS["arga"], POS["bangku"])
    f_tiba_n = jn.jalan(S("8") - 75, POS["nayla"])
    gn.hadap(f_tiba_n, hn, durasi=12)
    gn.condong(S("8") - 40, maju=10, durasi=20)
    gn.condong(f_tiba_n + 6, maju=0, durasi=14)
    tangan_turun(sn, nayla, 1)
    pindah(ga, ja, S("8") - 3, (0.25, 0.1), arah((0.25, 0.1), POS["arga"]))
    tangan_turun(sa, arga, S("8") - 3)
    f_tiba_a = ja.jalan(S("8") + 4, POS["arga"])
    ga.hadap(f_tiba_a, ha, durasi=10)
    # 9a: Bunda mengangkat kertas (kertas menghadap anak-anak)
    gb.toleh(S("9a") - 2, 0, tunduk=-6, durasi=12)
    sb.raih(S("9a") - 2, "R", BB(0.12, -0.42, 0.72), datang=16, pergi=None)
    sb.raih(S("9a") - 2, "L", BB(-0.3, -0.1, 0.05), datang=16, pergi=None)
    f_rebut = F(T(12, 0.45))
    PEG.append(pegang(surat["bunda_tunjuk"], bunda, "R", S("9a") - 2, f_rebut - 1, geser=(-0.02, 0.02, -0.03), rot_rel=(0, 0, 0)))
    # 10a: Nayla menutup mulut; 10b: menunjuk Arga dan bicara
    for sisi, dx in (("R", 0.07), ("L", -0.07)):
        sn.raih(S("10a") - 2, sisi, titik_badan(nayla, "kepala", (dx, -0.36, 0.16)), datang=10, pergi=None)
    fu0, fu1 = ucap("nayla10", "nayla", 10, TITIK["kutip_10"], None, "Arga punya pacar!")
    An, Nn = V(*POS["arga"]), V(*POS["nayla"])
    ke_arga = (An - Nn).normalized()
    sn.raih(fu0 - 6, "L", tuple(Nn + ke_arga * 0.62 + V(0, 0, 1.18)), datang=8, pergi=None)
    sn.raih(fu0 - 6, "R", BN(0.31, -0.04, 0.04), datang=8, pergi=None)
    gn.toleh(fu0 - 6, max(-70, arah(POS["nayla"], POS["arga"]) - hn), durasi=8)
    gn.bicara_kepala(fu0, fu1, kuat=1.3)
    gn.condong(fu0 - 4, maju=6, durasi=8)
    # 11: Arga membantah sambil menggeleng dan mengangkat tangan
    fu0, fu1 = ucap("arga11", "arga", 11, None, None, "Bukan punyaku!")
    gn.toleh(S("11") + 4, 0, durasi=8)
    ga.toleh(fu0 - 4, -20, durasi=5)
    for k in range(4):
        ga.toleh(fu0 + 2 + k * 6, -6 if k % 2 == 0 else -34, durasi=5)
    ga.toleh(fu0 + 28, 0, durasi=8)
    sa.raih(fu0 - 4, "R", BA(0.2, -0.42, 0.42), datang=6, pergi=None)
    sa.raih(fu0 - 4, "L", BA(-0.2, -0.42, 0.42), datang=6, pergi=None)
    ga.bicara_kepala(fu0, fu1, kuat=1.5)
    tangan_turun(sa, arga, S("12") + 6, datang=12)
    # 12: Nayla maju merebut kertas, lalu mundur dan bersiap membaca
    gn.condong(S("12"), maju=0, durasi=6)
    ke_bunda = (Bst - Nn).normalized()
    N12 = Nn + ke_bunda * 0.4
    titik_rebut = BB(-0.12, -0.55, 0.3)
    sb.raih(S("12") + 2, "R", titik_rebut, datang=10, pergi=None)
    jn.jalan(S("12") + 2, tuple(N12[:2]))
    sn.raih(S("12") + 4, "R", titik_rebut, datang=f_rebut - S("12") - 4, pergi=None)
    sb.raih(f_rebut + 6, "R", BB(0.22, -0.3, 0.06), datang=14, pergi=None)
    sb.raih(f_rebut + 6, "L", BB(-0.22, -0.3, 0.06), datang=14, pergi=None)
    hnb = -20.0
    f_mundur = jn.jalan(f_rebut + 8, POS["nayla_baca"], hadap_dulu=False)
    gn.hadap(f_mundur - 6, hnb, durasi=12)
    sn.raih(f_mundur - 4, "R", BN(0.1, -0.44, 0.24), datang=10, pergi=None)
    sn.raih(f_mundur - 4, "L", BN(-0.1, -0.44, 0.24), datang=10, pergi=None)
    PEG.append(pegang(surat["nayla"], nayla, "R", f_rebut, S("19a") - 1, geser=SURAT_GESER, rot_rel=(0, 0, 180)))
    # 13: Nayla membaca keras-keras
    fu0, fu1 = ucap("nayla13", "nayla", 13, None, None, "Kalau kamu mau, tunggu aku di bawah pohon jambu, sepulang sekolah.")
    gn.bicara_kepala(fu0, fu1, kuat=1.6)
    gn.toleh(fu0, 0, tunduk=8, durasi=8)
    gn.miring(fu0 + 20, 8, durasi=20)
    gn.miring(fu0 + 60, -8, durasi=20)
    gn.miring(fu1, 0, durasi=10)
    # 14a: menahan tawa (tangan kiri menutup mulut, bahu bergetar)
    sn.raih(S("14a") - 2, "L", titik_badan(nayla, "kepala", (-0.02, -0.36, 0.15)), datang=8, pergi=None)
    sn.raih(S("14a") - 2, "R", BN(0.18, -0.36, 0.12), datang=8, pergi=None)
    for k in range(8):
        gn.condong(S("14a") + k * 4, maju=4 if k % 2 == 0 else -1, durasi=3)
    gn.condong(S("14a") + 34, maju=0, durasi=8)
    # 14b: Arga melongok ke dalam mesin cuci
    pindah(ga, ja, S("14b") - 3, POS["arga_mesin"], 180.0)
    ga.condong(S("14b") - 2, maju=18, durasi=1)
    ga.toleh(S("14b") - 2, 0, tunduk=32, durasi=1)
    for sisi, dx in (("R", 0.24), ("L", -0.24)):
        sa.raih(S("14b") - 2, sisi, (LR["mesin"][0] + dx, LR["mesin"][1] - 0.28, 0.9), datang=1, pergi=None)
    pindah(ga, ja, S("15") - 3, POS["arga"], ha)
    ga.condong(S("15") - 2, maju=0, durasi=1)
    ga.toleh(S("15") - 2, 0, tunduk=0, durasi=1)
    tangan_turun(sa, arga, S("15") - 2)
    # 15: Nayla dekat Bunda memegang kertas, Bunda menunjuk pojok kertas
    h15 = arah(POS["nayla_15"], POS["bangku"])
    pindah(gn, jn, S("15") - 3, POS["nayla_15"], h15)
    gn.toleh(S("15") - 2, 0, tunduk=10, durasi=1)
    gn.miring(S("15") - 2, 0, durasi=1)
    sn.raih(S("15") - 2, "R", BN(0.1, -0.44, 0.2), datang=1, pergi=None)
    sn.raih(S("15") - 2, "L", BN(-0.1, -0.44, 0.2), datang=1, pergi=None)
    pojok_n = BN(-0.07, -0.5, 0.2)    # pojok kanan bawah surat (dilihat dari depan surat), di sisi kiri Nayla
    sb.raih(S("15") + 6, "R", pojok_n, datang=18, pergi=None)
    gb.toleh(S("15") + 4, -12, tunduk=18, durasi=12)
    gb.condong(S("15") + 4, maju=8, durasi=14)
    # 17: semua terdiam; 18: Arga menghitung
    gb.condong(S("17"), maju=0, durasi=10)
    gb.toleh(S("17"), 0, tunduk=4, durasi=12)
    sb.raih(S("17"), "R", BB(0.22, -0.3, 0.06), datang=14, pergi=None)
    pindah(gn, jn, S("18") - 3, POS["nayla"], hn)
    tangan_turun(sn, nayla, S("18") - 2)
    gn.toleh(S("18") - 2, 0, tunduk=0, durasi=1)
    dagu = titik_badan(arga, "kepala", (0.1, -0.38, 0.04))
    GL.tepuk(sa, S("18") + 2, "R", dagu, kali=3, tinggi=0.04, tempo=14, datang=10, tahan=8, pergi=12)
    ga.toleh(S("18") + 4, 0, tunduk=-10, durasi=10)
    ga.angguk(S("18") + 16, 6)
    ga.angguk(S("18") + 30, 6)
    ga.angguk(S("18") + 44, 6)
    ga.toleh(E("18") - 6, 0, tunduk=0, durasi=10)
    # 19a-20b: Bunda tersenyum, pipi memerah, memeluk surat ke dada
    sb.raih(S("19a") - 2, "R", BB(0.1, -0.44, 0.14), datang=1, pergi=None)
    sb.raih(S("19a") - 2, "L", BB(-0.1, -0.44, 0.14), datang=1, pergi=None)
    gb.toleh(S("19a") - 2, 0, tunduk=6, durasi=1)
    PEG.append(pegang(surat["bunda_peluk"], bunda, "R", S("19a") - 1, S("21a") - 2, geser=SURAT_GESER, rot_rel=(0, 0, 180)))
    sb.raih(S("20b") + 2, "R", BB(0.06, -0.27, 0.3), datang=16, pergi=None)
    sb.raih(S("20b") + 4, "L", BB(-0.06, -0.28, 0.24), datang=16, pergi=None)
    fu0, fu1 = ucap("bunda20", "bunda", 20, TITIK["kutip_20"], None, "Jadi ini surat dari Abah... untuk Bunda.")
    gb.bicara_kepala(fu0, fu1, kuat=0.9)
    gb.miring(S("20a"), 8, durasi=20)
    gb.toleh(S("20a"), 0, tunduk=-4, durasi=14)
    for ob in rona:
        ob.scale = (0.0, 0.0, 0.0)
        ob.keyframe_insert("scale", frame=1)
        ob.keyframe_insert("scale", frame=S("20a"))
        ob.scale = (1.3, 0.12, 0.7)
        ob.keyframe_insert("scale", frame=S("20a") + 18)
        ob.keyframe_insert("scale", frame=E("20b") - 2)
        ob.scale = (0.0, 0.0, 0.0)
        ob.keyframe_insert("scale", frame=E("20b"))

    # ================================================================ RUMAH, ruang tengah: kalimat 21-28
    f21 = S("21a") - 3
    hbp = arah(POS["bunda_pintu"], POS["abah"])
    hap = arah(POS["arga_pintu"], POS["abah"])
    hnp = arah(POS["nayla_pintu"], POS["abah"])
    pindah(gb, jb, f21, POS["bunda_pintu"], hbp)
    db.berdiri(f21, durasi=1)
    pindah(ga, ja, f21, POS["arga_pintu"], hap)
    pindah(gn, jn, f21, POS["nayla_pintu"], hnp)
    gb.miring(f21, 0, durasi=1)
    gb.toleh(f21, 0, tunduk=4, durasi=1)
    sb.raih(f21 + 1, "R", BB(0.1, -0.44, 0.14), datang=1, pergi=None)
    sb.raih(f21 + 1, "L", BB(-0.1, -0.44, 0.14), datang=1, pergi=None)
    PEG.append(pegang(surat["bunda_pintu"], bunda, "R", f21 + 3, AKHIR, geser=SURAT_GESER, rot_rel=(0, 0, 180)))
    for t_, gg_, ss_ in ((arga, ga, sa), (nayla, gn, sn)):
        tangan_turun(ss_, t_, f21 + 1)
        gg_.toleh(f21 + 1, 0, tunduk=0, durasi=1)
        gg_.condong(f21 + 1, maju=0, durasi=1)
        gg_.miring(f21 + 1, 0, durasi=1)
    # pintu depan terbuka, cahaya pagi masuk
    pintu = LR["pintu_depan"]
    f_buka = S("21a") + 8
    pintu.buka(f_buka, -100, durasi=26)
    lp = LR["matahari_pintu"]
    lp.data.energy = 0
    lp.data.keyframe_insert("energy", frame=f_buka)
    lp.data.energy = 650
    lp.data.keyframe_insert("energy", frame=f_buka + 24)
    # Abah masuk membawa kantong belanja
    f1_ = jh.jalan(f_buka + 6, POS["abah_dalam"])
    f_tiba_h = jh.jalan(f1_, POS["abah"])
    hh = arah(POS["abah"], POS["bunda_pintu"])
    gh.hadap(f_tiba_h, hh, durasi=14)
    sh.raih(1, "R", BH(0.34, -0.08, -0.1), datang=2, pergi=None)
    sh.raih(1, "L", BH(-0.31, -0.04, 0.04), datang=2, pergi=None)
    f_lepas = F(TITIK["jatuh_23"]) - 9   # kantong menyentuh lantai tepat saat "jatuh"
    PEG.append(pegang(kantong, abah, "R", 4, f_lepas, geser=(0, 0.02, 0.02)))
    gh.toleh(S("22") + 6, 0, tunduk=0, durasi=8)
    # 24: Nayla menggoda Abah
    fu0, fu1 = ucap("nayla24", "nayla", 24, None, None, "Abah romantis juga ya, dulu,")
    gn.miring(fu0 - 4, 10, durasi=10)
    gn.bicara_kepala(fu0, fu1, kuat=1.4)
    gn.miring(fu1 + 6, 0, durasi=12)
    # 25: Abah kaku, menelan ludah
    gh.condong(S("25a"), maju=-3, durasi=8)
    gh.angguk(S("25b") + 10, -5, durasi=10)
    # 26: Bunda membaca lagi, lalu menatap Abah; anak-anak melirik Bunda
    gb.toleh(S("26a") - 2, 0, tunduk=22, durasi=12)
    gb.toleh(S("26b") + 2, 0, tunduk=-2, durasi=12)
    ga.toleh(S("26a"), max(-60, min(60, arah(POS["arga_pintu"], POS["bunda_pintu"]) - hap)), durasi=14)
    gn.toleh(S("26a"), max(-60, min(60, arah(POS["nayla_pintu"], POS["bunda_pintu"]) - hnp)), durasi=14)
    # 27: Bunda bertanya
    fu0, fu1 = ucap("bunda27", "bunda", 27, None, None, "Tapi Bah... kok surat ini tidak pernah sampai ke Bunda?")
    gb.bicara_kepala(fu0, fu1, kuat=0.9)
    gb.miring(fu0, -7, durasi=14)
    # 28: Bunda melipat tangan menunggu jawaban, anak-anak menoleh ke Abah, Abah terpaku
    sb.raih(S("28a"), "R", BB(-0.16, -0.26, 0.26), datang=18, pergi=None)
    sb.raih(S("28a") + 2, "L", BB(0.16, -0.28, 0.22), datang=18, pergi=None)
    for gg_ in (ga, gn):
        gg_.toleh(S("28a") + 6, 0, durasi=30)
    gh.toleh(S("28b"), 0, tunduk=-4, durasi=20)

    # ---- tanam gerak. Badan Bunda dulu (Nayla merebut kertas dari tangan Bunda),
    # lalu lengan Nayla, lalu lengan Bunda (Bunda menunjuk kertas di tangan Nayla).
    gb.tanam()
    jb.tanam()
    db.tanam()
    s["arga"].tanam([j["arga"]])
    s["nayla"].tanam([j["nayla"]])
    s["abah"].tanam([j["abah"]])
    s["bunda"].tanam([j["bunda"], db])
    for p in PEG:
        tanam_pegang(p)
    for p in LK["pintu_lemari"].values():
        p.tanam(1, AKHIR)
    pintu.tanam(1, AKHIR)

    # ---- surat jatuh dari saku ke lantai
    seragam = tg["lama_bentang"]
    sc.frame_set(f_jatuh)
    saku = seragam.matrix_world @ Vector((0.12, -0.03, -0.17))
    titik_lantai = Bst + fb * 0.62 + kb * 0.08 + V(0, 0, 0.004)
    sj = tg["surat_jatuh"]
    BD.tampil_antara(sj, f_jatuh, E("4b"))
    for i, (p, rr) in enumerate(((0.0, (0, 0, 0)), (0.25, (40, 30, 40)), (0.55, (70, -20, 110)), (0.85, (86, 10, 170)), (1.0, (90, 0, 180)))):
        f = f_jatuh + int(p * 24)
        pos = saku.lerp(titik_lantai, p) + V(0, 0, 0.05 * math.sin(p * math.pi))
        sj.location = titik_lantai if i == 4 else pos
        sj.rotation_euler = [math.radians(v) for v in rr]
        sj.keyframe_insert("location", frame=f)
        sj.keyframe_insert("rotation_euler", frame=f)

    # ---- kantong jatuh dan tomat menggelinding (dari posisi tangan Abah setelah ditanam)
    sc.frame_set(f_lepas)
    p_lepas = kantong.matrix_world.translation.copy()
    BD.tampil_antara(kantong_jatuh, f_lepas + 1, AKHIR)
    p_lantai = Vector((p_lepas.x + 0.05, p_lepas.y + 0.08, 0.43))
    for df, pos, rot in ((1, p_lepas, (0, 0, 0)), (9, p_lantai, (0, 12, 20)), (13, p_lantai + V(0, 0, 0.03), (0, 6, 22)),
                         (17, p_lantai + V(0.02, 0.02, -0.04), (0, 70, 25))):
        kantong_jatuh.location = pos
        kantong_jatuh.rotation_euler = [math.radians(v) for v in rot]
        kantong_jatuh.keyframe_insert("location", frame=f_lepas + df)
        kantong_jatuh.keyframe_insert("rotation_euler", frame=f_lepas + df)
    kaki_nayla = V(*POS["nayla_pintu"]) + depan(hnp, 0.34)
    f_gulir0 = f_lepas + 16
    f_gulir1 = E("23b") - 6
    for i, tm in enumerate(tomat):
        mulai = V(p_lantai.x + 0.06 * i, p_lantai.y - 0.05 * i, 0.04)
        akhir = kaki_nayla + samping(hnp, 0.12 * i) + V(0, 0, 0.04)
        akhir = akhir - (akhir - mulai).normalized() * (0.22 * i)
        d = akhir - mulai
        jarak = d.length
        sumbu = Vector((-d.y, d.x, 0)).normalized()
        f_b = f_gulir1 + i * 3
        for f in range(f_gulir0 - 2, f_b + 1):
            x = min(1.0, max(0.0, (f - f_gulir0) / max(1, (f_b - f_gulir0))))
            x = 1 - (1 - x) ** 2.2
            tm.location = mulai + d * x
            tm.rotation_euler = (Matrix.Rotation(jarak * x / 0.045, 3, sumbu) @ Euler((0, 0, i)).to_matrix()).to_euler()
            tm.keyframe_insert("location", frame=f)
            tm.keyframe_insert("rotation_euler", frame=f)
        BD.tampil_antara(tm, f_gulir0 - 2, AKHIR)

    # ---- keringat Abah (meluncur di pelipis)
    for f0_, f1_ in ((S("25b") + 4, S("25b") + 40), (S("28a") + 6, AKHIR)):
        keringat.location = (0.26, -0.2, 0.44)
        keringat.keyframe_insert("location", frame=f0_)
        keringat.location = (0.27, -0.21, 0.3)
        keringat.keyframe_insert("location", frame=min(f1_, f0_ + 36))
    BD.tampil_antara(keringat, S("25b") + 4, AKHIR)
    BD.sembunyi(keringat, S("26a"), True)
    BD.sembunyi(keringat, S("28a"), False)

    # ---- kilas balik: tangan menulis
    tangan = LB["tangan"]
    loc0 = tangan.location.copy()
    for f in range(1, AKHIR + 1, 2):
        dt = f / FPS
        tangan.location = loc0 + V(0.012 * math.sin(dt * 9.0) + 0.02 * ((dt * 0.6) % 1.0), 0.008 * math.cos(dt * 11.0), 0.006 * abs(math.sin(dt * 9.0)))
        tangan.keyframe_insert("location", frame=f)
    BD.tampil_antara(LB["foto"][1], AKHIR + 1, AKHIR + 1)

    # ---- wajah dan ekspresi
    for n, t in kel.items():
        e[n] = EW.Ekspresi(t, 1, AKHIR, acak=len(n) * 5)
    ea, eb, en, eh = e["arga"], e["bunda"], e["nayla"], e["abah"]
    ea.emosi(1, "sedih"); ea.lirik(S("1b") + 4, 0.2, -0.8, durasi=8)
    ea.emosi(F(4.0), "netral"); ea.lirik(F(4.0), 0, 0)
    ea.emosi(S("7") + 4, "kaget"); ea.lirik(S("7") + 4, 0, 0.2)
    ea.emosi(S("8"), "khawatir")
    ea.emosi(S("10b") + 6, "kaget")
    ea.emosi(S("11") - 2, "kesal"); ea.bicara(U["arga11"])
    ea.emosi(S("14b") - 2, "sedih"); ea.lirik(S("14b") - 2, 0, -0.6)
    ea.emosi(S("15"), "netral"); ea.lirik(S("15"), 0, 0)
    ea.emosi(S("16") + 10, "bingung")
    ea.emosi(S("18"), "bingung"); ea.lirik(S("18") + 2, 0.3, 0.9, durasi=8)
    ea.lirik(E("18") - 4, 0, 0); ea.emosi(E("18") - 4, "kaget")
    ea.emosi(S("19a") + 10, "ramah")
    ea.emosi(S("22"), "netral")
    ea.emosi(S("23a") + 6, "kaget")
    ea.emosi(S("24"), "senang")
    ea.emosi(S("27"), "curiga")
    ea.emosi(S("28a") + 10, "curiga")

    eb.emosi(1, "ramah")
    eb.lirik(S("3b"), 0, -0.6, durasi=8)
    eb.emosi(f_jatuh + 4, "kaget"); eb.lirik(f_jatuh + 2, 0, -0.9)
    eb.emosi(S("5"), "curiga"); eb.lirik(S("5"), 0, -0.5)
    eb.emosi(S("6a"), "netral"); eb.lirik(S("6a"), 0, 0); eb.alis(S("6a"), -0.3)
    eb.bicara(U["bunda6"], kuat=0.6)
    eb.emosi(S("9a"), "netral"); eb.alis(S("9a"), 0.0)
    eb.emosi(S("10b") + 4, "curiga")
    eb.emosi(S("12") + 10, "kaget")
    eb.emosi(S("13"), "curiga")
    eb.emosi(S("15") - 2, "netral"); eb.lirik(S("15") + 4, 0.4, -0.8, durasi=10)
    eb.lirik(S("17"), 0, -0.2)
    eb.emosi(S("19a") + 4, "senang", durasi=24)
    eb.emosi(S("20a"), "senang"); eb.lirik(S("20a"), -0.5, -0.4, durasi=10)
    eb.emosi(S("20b"), "ramah"); eb.bicara(U["bunda20"])
    eb.emosi(S("22"), "ramah"); eb.lirik(S("22"), 0, 0)
    eb.emosi(S("24"), "senang")
    eb.emosi(S("26a") + 4, "ramah"); eb.lirik(S("26a") + 4, 0, -0.8, durasi=8)
    eb.emosi(S("26a") + 26, "netral")
    eb.emosi(S("26b") + 4, "curiga"); eb.lirik(S("26b") + 2, 0, 0.1); eb.alis(S("26b") + 4, 0.6)
    eb.emosi(S("27"), "ramah"); eb.bicara(U["bunda27"]); eb.alis(S("27"), 0.5)
    eb.emosi(S("28a"), "curiga"); eb.alis(S("28a"), 0.4)

    en.emosi(1, "netral")
    en.emosi(S("8") - 60, "curiga")
    en.emosi(S("9b"), "netral")
    en.emosi(S("10a") - 2, "kaget")
    en.emosi(S("10b"), "senang"); en.bicara(U["nayla10"])
    en.emosi(S("11") + 10, "tawa")
    en.emosi(S("12"), "senang")
    en.emosi(S("13"), "senang"); en.bicara(U["nayla13"], kuat=1.3); en.lirik(S("13"), 0, -0.5)
    en.emosi(S("14a"), "tawa"); en.lirik(S("14a"), 0, 0)
    en.emosi(S("15"), "netral"); en.lirik(S("15"), 0.3, -0.7)
    en.emosi(S("16") + 10, "kaget")
    en.emosi(S("19a") + 10, "senang")
    en.emosi(S("22"), "netral")
    en.emosi(S("23a") + 6, "kaget")
    en.emosi(S("24"), "senang"); en.bicara(U["nayla24"]); en.lirik(S("24") + 2, 0.4, 0, durasi=6)
    en.emosi(S("27"), "kaget")
    en.emosi(S("28a") + 10, "curiga")

    eh.emosi(1, "ramah")
    eh.emosi(S("22") + 6, "curiga"); eh.lirik(S("22") + 6, 0, -0.1)
    eh.emosi(S("23a"), "kaget")
    eh.emosi(S("24") + 20, "khawatir")
    eh.emosi(S("25a"), "khawatir"); eh.lirik(S("25a") + 4, 0.7, 0, durasi=6, tahan=10); eh.lirik(S("25a") + 30, -0.7, 0, durasi=6, tahan=10)
    eh.emosi(S("26b"), "khawatir")
    eh.emosi(S("28a") + 2, "kaget")
    eh.emosi(S("28b") + 2, "khawatir")
    eh.emosi(E("28b") - 20, "kaget")
    for x in e.values():
        x.kedip_otomatis()
        x.tanam()

    # ---- latar yang bergerak: kain jemuran, tirai, daun, air mesin cuci, jarum detik
    for i, k in enumerate(LR["kain"] + LK["tirai"] + LR["tirai_tengah"]):
        r0 = tuple(k.rotation_euler)
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            k.rotation_euler = (r0[0] + 0.05 * math.sin(d * 1.1 + i * 1.7) + 0.02 * math.sin(d * 2.3 + i), r0[1] + 0.02 * math.sin(d * 0.9 + i), r0[2])
            k.keyframe_insert("rotation_euler", frame=f)
    for i, dn in enumerate(LR["daun"]):
        r0 = tuple(dn.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d = f / FPS
            dn.rotation_euler = (r0[0] + 0.03 * math.sin(d * 1.3 + i), r0[1] + 0.025 * math.sin(d * 1.1 + 2 * i), r0[2])
            dn.keyframe_insert("rotation_euler", frame=f)
    air = LR["air"]
    air.rotation_euler = (0, 0, 0)
    air.keyframe_insert("rotation_euler", frame=1)
    air.rotation_euler = (0, 0, AKHIR / FPS * 2.4)
    air.keyframe_insert("rotation_euler", frame=AKHIR)
    GH._linear(air)
    detik = LR["jarum"][2]
    for f in range(1, AKHIR + 1, FPS):
        detik.rotation_euler = (0, math.radians(-6 * (f // FPS)), 0)
        detik.keyframe_insert("rotation_euler", frame=f)

    # ---- cahaya lembut per tempat dan bayang kontak
    CL.pasang_lampu((OXK, 0.2, 0), arah_jendela=(0.3, 1.0), tinggi=2.4, kuat=0.9, koleksi=kol_tg)
    CL.pasang_lampu((0.9, 1.9, 0), arah_jendela=(-0.4, 1.0), tinggi=2.4, kuat=0.7, koleksi=kol_tg)
    CL.pasang_lampu((-0.6, -0.4, 0), arah_jendela=(-1.0, -0.3), tinggi=2.4, kuat=0.7, koleksi=kol_tg)
    for t in kel.values():
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    GP.bangku_tinggi("bangku_bunda", (POS["bangku"][0] - fb.x * 0.06, POS["bangku"][1] - fb.y * 0.06), TB, kol,
                     pijakan=0.18, warna_bantal="#e86a5a")
    CL.bayang_benda("bayang_bangku", (POS["bangku"][0], POS["bangku"][1], 0), (0.55, 0.55), kol_tg, kuat=0.5)
    CL.bayang_benda("bayang_mesin", (LR["mesin"][0], LR["mesin"][1], 0), (0.75, 0.75), kol_tg, kuat=0.45)

    # ---- kamera
    ketuk_sisipan(sisip, *SR["15"])
    # cahaya pantulan air di dalam tabung, hanya menyala di shot 14b (menerangi wajah Arga dari bawah)
    mx_, my_ = LR["mesin"]
    nyala = R.lampu_titik("tabung_pantul", (mx_, my_ - 0.02, 0.8), "#cfeaff", watt=0, jari=0.12, koleksi=kol_tg)
    f14b0, f14b1 = SR["14b"]
    for f, w in ((1, 0), (f14b0 - 1, 0), (f14b0, 14), (f14b1, 14), (f14b1 + 1, 0)):
        nyala.data.energy = w
        nyala.data.keyframe_insert("energy", frame=f)
    info = {"surat": surat, "tomat": tomat, "p_lepas": p_lepas, "seragam": seragam, "f_jatuh": f_jatuh,
            "titik_lantai": titik_lantai, "sisip": sisip}
    rencana = kamera_semua(sc, kel, info, LK, LR, LB)
    KH.pasang_potongan(sc, rencana)
    periksa_kamera(sc)
    sc.frame_set(1)
    return sc


# ================================================================ sisipan 15-16
SISIP_X = 200.0
POJOK_1998 = (0.063, -0.004, 0.025)   # letak tulisan 1998 di surat (lokal, dari tengah bawah)


def _bahan_tokoh(nama, kunci, cadangan):
    for ob in bpy.data.objects:
        if ob.name.startswith(nama + "_") and kunci in ob.name and ob.type == "MESH" and ob.material_slots:
            return ob.material_slots[0].material
    return M.polos(f"sisip_{nama}_{kunci}", cadangan, 0.5)


def buat_sisipan(kol, kol_tg, tx):
    """Sisipan dekat untuk kalimat 15-16: surat di tangan Kak Nayla, tangan Bunda mengetuk pojoknya.
    Dibuat terpisah (x=200) supaya kamera makro tidak tertabrak kepala tokoh yang besar."""
    ox, z0 = SISIP_X, 0.95
    L = {}
    kulit_n = _bahan_tokoh("nayla", "tangan", "#f0b070")
    baju_n = _bahan_tokoh("nayla", "lengan_baju", "#b8283a")
    kulit_b = _bahan_tokoh("bunda", "tangan", "#e8a868")
    baju_b = _bahan_tokoh("bunda", "lengan_baju", "#f2ece0")
    # latar: hoodie Nayla dekat di belakang surat, dinding ruang cuci jauh (buram)
    B.kotak("sisip_hoodie", (1.2, 0.05, 1.0), (ox, 0.55, z0 + 0.05), 0.04, bahan=baju_n, koleksi=kol)
    B.kotak("sisip_dinding", (6, 0.1, 4), (ox, 3.0, 1.5), 0.0, bahan=M.polos("sisip_dinding_b", "#cfe0d6", 0.9), koleksi=kol)
    B.lantai("sisip_lantai", 6, 6, (ox, 0, 0), bahan=M.polos("sisip_lantai_b", "#e8e8e4", 0.6), koleksi=kol)
    srt = BD.surat_buka("surat_sisip", kol, tx["surat"], tx["surat_belakang"], lokasi=(ox, 0.0, z0))
    srt.rotation_euler = (math.radians(-6), 0, math.radians(4))
    L["surat"] = srt
    # dua tangan Kak Nayla memegang tepi bawah
    for sx in (-1, 1):
        B.kotak(f"sisip_lengan_n_{sx}", (0.17, 0.4, 0.17), (ox + sx * 0.2, 0.3, z0 + 0.1), 0.05, bahan=baju_n, koleksi=kol)
        B.bola(f"sisip_tangan_n_{sx}", 0.1, (ox + sx * 0.16, 0.06, z0 + 0.17), (1.05, 0.95, 1.1), kulit_n, None, kol)
    # tangan Bunda dari kanan depan
    tb = B.kosong("sisip_tangan_bunda", (ox + 0.75, -0.45, z0 - 0.1), None, kol)
    B.bola("sisip_tangan_b_bola", 0.105, (0, 0, 0), (1.05, 0.95, 1.1), kulit_b, tb, kol)
    lb = B.kotak("sisip_lengan_b", (0.17, 0.45, 0.17), (0.08, -0.25, -0.02), 0.05, bahan=baju_b, induk=tb, koleksi=kol)
    lb.rotation_euler = (0, 0, math.radians(-35))
    L["tangan_bunda"] = tb
    # cahaya: lampu ruang cuci hangat dari kiri atas, isi lembut dari depan
    R.lampu_titik("sisip_kunci", (ox - 0.7, -0.6, z0 + 0.9), "#ffd9a0", watt=60, jari=0.25, koleksi=kol_tg)
    R.lampu_titik("sisip_isi", (ox + 0.5, -1.2, z0 + 0.2), "#fff4e6", watt=25, jari=0.4, koleksi=kol_tg)
    return L


def ketuk_sisipan(sisip, f0, f1):
    """Tangan Bunda masuk, mengetuk pojok surat dua kali, lalu keluar sebelum makro angka (16)."""
    tb = sisip["tangan_bunda"]
    srt = sisip["surat"]
    bpy.context.view_layer.update()
    pj = srt.matrix_world @ Vector(POJOK_1998)
    sisip["pojok"] = pj
    nrm = (srt.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    luar = pj + Vector((0.75, -0.45, -0.15))
    dekat = pj + nrm * 0.14 + Vector((0.075, 0, -0.06))
    sentuh = pj + nrm * 0.105 + Vector((0.07, 0, -0.055))
    kunci = [(f0, luar), (f0 + 14, dekat), (f0 + 20, sentuh), (f0 + 26, dekat), (f0 + 32, sentuh), (f0 + 40, dekat),
             (f1, dekat + Vector((0.01, -0.01, 0.0)))]
    for f, p in kunci:
        tb.location = p
        tb.keyframe_insert("location", frame=f)
    tb.location = luar
    tb.keyframe_insert("location", frame=f1 + 1)


# ================================================================ kamera
TEMPAT_KOTAK = {
    "kamar": [(OXK - 2.2, OXK + 2.2, -2.2, 1.95)],
    "rumah": [(-1.33, 2.93, 0.64, 3.55), (-3.1, 3.1, -4.0, 0.56), (-0.66, 1.66, 0.4, 0.8)],
}


ABAIKAN_SINAR = ("kaca", "sasaran", "debu", "sinar", "cahaya")


def sinar_bingkai(sc, cam, tgt, lensa, kolom=5, baris=9, lebar=0.85):
    """Tembak sinar dari kamera ke grid bingkai 9:16. Hasil: daftar (i, j, jarak|None, nama_benda)."""
    dg = bpy.context.evaluated_depsgraph_get()
    maju = (tgt - cam).normalized()
    kanan = maju.cross(Vector((0, 0, 1)))
    if kanan.length < 1e-4:
        kanan = Vector((1, 0, 0))
    kanan.normalize()
    atas = kanan.cross(maju).normalized()
    tv = 18.0 / lensa
    th = tv * 9 / 16
    out = []
    for j in range(baris):
        v = (j / (baris - 1) * 2 - 1) * tv * lebar
        for i in range(kolom):
            u = (i / (kolom - 1) * 2 - 1) * th * lebar
            d = (maju + kanan * u + atas * v).normalized()
            o = cam.copy()
            jarak = 0.0
            nama = None
            hasil = None
            for _ in range(6):
                hit, loc, _n, _idx, ob, _m = sc.ray_cast(dg, o, d)
                if not hit:
                    break
                jarak += (loc - o).length
                if any(k in ob.name.lower() for k in ABAIKAN_SINAR):
                    o = loc + d * 0.002
                    jarak += 0.002
                    continue
                hasil, nama = jarak, ob.name
                break
            out.append((i, j, hasil, nama))
    return out


TOKOH_AWALAN = ("arga_", "bunda_", "abah_", "nayla_")
SUBJEK_SHOT = {}


def nilai_bingkai(sc, cam, tgt, lensa, depan_boleh=0.0, subjek=()):
    """(ok, alasan). Tolak kalau kamera menempel benda, sasaran tertutup, latar depan menutup banyak,
    atau tokoh lain (bukan subjek) menghalangi bingkai."""
    D = (tgt - cam).length
    s = sinar_bingkai(sc, cam, tgt, lensa)
    n = len(s)
    subj = tuple(x + "_" for x in subjek)

    def milik_subjek(nm):
        return nm is not None and any(nm.startswith(x) for x in subj)

    dekat = [x for x in s if x[2] is not None and x[2] < min(0.3, D * 0.5)]
    if dekat:
        return False, f"menempel {dekat[0][3]} {dekat[0][2]:.2f}m"
    tengah = [x for x in s if 1 <= x[0] <= 3 and 3 <= x[1] <= 5]
    tutup = [x for x in tengah if x[2] is not None and x[2] < D - 0.45 and not milik_subjek(x[3])]
    if len(tutup) > (1 if depan_boleh > 0 else 0):
        return False, f"tengah tertutup {tutup[0][3]} {tutup[0][2]:.2f}m/{D:.2f}"
    depan_ = [x for x in s if x[2] is not None and x[2] < D * 0.55 and not milik_subjek(x[3])]
    if len(depan_) > max(depan_boleh, 0.25) * n:
        return False, f"latar depan {len(depan_)}/{n} ({depan_[0][3]})"
    if subj:
        lain = [x for x in s if x[2] is not None and x[2] < D - 0.3 and x[3].startswith(TOKOH_AWALAN) and not milik_subjek(x[3])]
        if len(lain) > max(depan_boleh * 0.5, 0.07) * n:
            return False, f"tokoh lain menutup {len(lain)}/{n} ({lain[0][3]})"
    return True, ""


def periksa_kamera(sc):
    """Laporan bingkai tiap shot (sinar dari kamera sungguhan) supaya shot tertutup/menempel kelihatan tanpa render."""
    for sid, (f0, f1) in SR.items():
        ob = bpy.data.objects.get(f"k_{sid}")
        if ob is None:
            print(f"[periksa] {sid}: tidak ada kamera")
            continue
        catat = []
        for f in (min(f1, f0 + 3), (f0 + f1) // 2, max(f0, f1 - 3)):
            sc.frame_set(f)
            cam = ob.matrix_world.translation.copy()
            tgt = bpy.data.objects[f"k_{sid}_sasaran"].matrix_world.translation.copy()
            ok, why = nilai_bingkai(sc, cam, tgt, ob.data.lens, 0.0, SUBJEK_SHOT.get(sid, ()))
            if not ok:
                catat.append(f"f{f}: {why}")
        print(f"[periksa] {sid}: " + ("OK" if not catat else " | ".join(catat)))


def _di_dalam(p, tempat):
    if tempat not in TEMPAT_KOTAK:
        return True
    if not (0.05 < p.z < 2.85):
        return False
    return any(x0 <= p.x <= x1 and y0 <= p.y <= y1 for x0, x1, y0, y1 in TEMPAT_KOTAK[tempat])


def kamera_semua(sc, kel, info, LK, LR, LB):
    arga, bunda, abah, nayla = kel["arga"], kel["bunda"], kel["abah"], kel["nayla"]
    W = {n: KH.wajah(t) for n, t in kel.items()}
    hasil = []
    tempat_shot = {sid: tp for sid, _, tp in SHOT}

    def tetap(sid, dari, ke, sas, sas_ke=None, lensa=35, fstop=2.8, fokus=None, kejut=None):
        f0, f1 = SR[sid]
        k = R.Kamera(f"k_{sid}", tuple(dari), tuple(sas), lensa=lensa, fstop=fstop)
        GH.KameraHalus(k, acak=len(hasil) + 3).shot(f0, f1, tuple(dari), tuple(ke), tuple(sas), tuple(sas_ke) if sas_ke is not None else None, lensa)
        if fokus is not None or kejut:
            kh = KH.KameraHidup(k, acak=len(hasil))
            if fokus is not None:
                kh.fokus(f0, fokus, durasi=1)
            if kejut:
                kh.kejut(f0 + kejut[0], kejut[1], kejut[2])
            kh.tanam(f0, f1)
        hasil.append((f0, k))
        return k

    def ikut(sid, fn_lok, fn_sas, lensa=40, fstop=2.0):
        f0, f1 = SR[sid]
        sc.frame_set(f0)
        k = R.Kamera(f"k_{sid}", tuple(fn_lok(f0)), tuple(fn_sas(f0)), lensa=lensa, fstop=fstop)
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            k.ke(f, tuple(fn_lok(f)), tuple(fn_sas(f)), lensa if f == f0 else None)
        GH._linear(k.ob)
        GH._linear(k.sasaran)
        hasil.append((f0, k))
        return k

    def yaw(t, f):
        sc.frame_set(f)
        return math.degrees(t.akar.matrix_world.to_euler().z)

    def wajah_tampak(cam, nama):
        """Sinar dari kamera ke wajah tokoh pertama kali mengenai tokoh itu sendiri."""
        dg = bpy.context.evaluated_depsgraph_get()
        p = W[nama](sc.frame_current)
        d = p - cam
        L = d.length
        d.normalize()
        o = cam.copy()
        jalan = 0.0
        for _ in range(6):
            hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, d, distance=L - jalan + 0.05)
            if not hit:
                return True
            if any(k in ob.name.lower() for k in ABAIKAN_SINAR):
                jalan += (loc - o).length + 0.002
                o = loc + d * 0.002
                continue
            return ob.name.startswith(nama + "_")
        return True

    def bebas(cam, tgt, fm, tempat, lensa=40, frames=(), depan_boleh=0.0, subjek=(), wajib=()):
        """Kamera di dalam ruangan dan bingkai tidak tertutup (dicek dengan sinar di beberapa frame)."""
        if not _di_dalam(cam, tempat):
            return False
        d = tgt - cam
        for i in range(1, 20):
            if not _di_dalam(cam + d * (i / 20), tempat):
                return False
        for f in (fm,) + tuple(frames):
            sc.frame_set(f)
            ok, _ = nilai_bingkai(sc, cam, tgt, lensa, depan_boleh, subjek)
            if not ok:
                return False
            if not all(wajah_tampak(cam, n) for n in wajib):
                return False
        return True

    def auto(sid, sasaran, arah_deg, jarak, naik=0.0, lensa=40, fstop=2.0, maju=0.12, fokus=None, kejut=None, geser_sas=(0, 0, 0),
             depan_boleh=0.0, subjek=None, wajib=None, menghadap=True):
        """Kamera di arah arah_deg (dari sasaran ke kamera) sejauh jarak; kalau tertutup, digeser memutar."""
        f0, f1 = SR[sid]
        fm = (f0 + f1) // 2
        sc.frame_set(fm)
        tgt = Vector(sasaran(fm) if callable(sasaran) else sasaran) + Vector(geser_sas)
        tempat = "kamar" if tempat_shot[sid] == "kamar" else ("rumah" if tempat_shot[sid] in ("cuci", "tengah") else None)
        pilih = None
        cek = (min(f1, f0 + 4), max(f0, f1 - 4))
        if subjek is None:
            subjek = tuple(n for n, fn in W.items() if fokus is fn)
        elif isinstance(subjek, str):
            subjek = (subjek,)
        SUBJEK_SHOT[sid] = subjek
        if wajib is None:
            wajib = subjek
        maju_kepala = None
        if menghadap and (len(subjek) == 1 or (wajib and len(wajib) == 1)):
            sc.frame_set(fm)
            v = kel[(wajib or subjek)[0]].kepala.matrix_world.to_3x3() @ Vector((0, -1, 0))
            v.z = 0
            if v.length > 1e-4:
                maju_kepala = v.normalized()
        for k in (0, 15, -15, 30, -30, 45, -45, 60, -60, 80, -80, 100, -100):
            for jj in (jarak, jarak * 0.8, jarak * 1.2, jarak * 0.65):
                for nz in (naik, naik + 0.25, naik - 0.15):
                    cam = tgt + depan(arah_deg + k, jj) + V(0, 0, nz)
                    if maju_kepala is not None:
                        u = depan(arah_deg + k, 1.0)
                        if u.dot(maju_kepala) < math.cos(math.radians(75)):
                            continue
                    if bebas(cam, tgt, fm, tempat, lensa, cek, depan_boleh, subjek, wajib):
                        pilih = (cam, arah_deg + k, jj)
                        naik = nz
                        break
                if pilih:
                    break
            if pilih:
                break
        if pilih is None and (menghadap or len(wajib) > 1 or depan_boleh < 0.3):
            print(f"[kamera] {sid}: belum ada sudut bersih, coba lagi dengan syarat lebih longgar")
            return auto(sid, sasaran, arah_deg, jarak, naik=naik, lensa=lensa, fstop=fstop, maju=maju, fokus=fokus, kejut=kejut,
                        geser_sas=geser_sas, depan_boleh=max(0.3, depan_boleh + 0.15), subjek=subjek, wajib=tuple(wajib[:1]),
                        menghadap=False)
        if pilih is None:
            print(f"[kamera] {sid}: tidak menemukan sudut bebas, pakai sudut asal")
            pilih = (tgt + depan(arah_deg, jarak) + V(0, 0, naik), arah_deg, jarak)
        cam, a, jj = pilih
        ke = tgt + depan(a, max(0.4, jj - maju)) + V(0, 0, naik)
        return tetap(sid, cam, ke, tgt, lensa=lensa, fstop=fstop, fokus=fokus, kejut=kejut)

    def muka(t, turun=0.08):
        return lambda f: W[t.nama](f) + V(0, 0, -turun)

    def hadap_ke(t, sid, tambah=0.0):
        f0, f1 = SR[sid]
        return yaw(t, (f0 + f1) // 2) + tambah

    OX = latar.KAMAR_X
    # 1a: paku di pagar; 1b: Arga memegang seragam robek
    paku = V(*LK["paku"])
    tetap("1a", paku + V(0.32, -0.62, 0.14), paku + V(0.26, -0.5, 0.12), paku + V(-0.05, 0.05, -0.04), lensa=35, fstop=2.8)
    auto("1b", muka(arga, 0.35), hadap_ke(arga, "1b"), 2.6, naik=0.05, lensa=32, fstop=2.4, fokus=W["arga"])
    # 2a: dari dalam lemari ke Bunda; 2b: dua lambang di kasur dari atas
    rak = LK["lemari_rak"]
    lx_ = rak[0] - 0.1
    yb = POS["bunda_lemari"][1]
    tetap("2a", (lx_ - 0.2, yb - 0.08, 1.3), (lx_ - 0.17, yb - 0.06, 1.3), W["bunda"](S("2a") + 20) + V(0, 0.08, -0.12),
          lensa=16, fstop=2.8, fokus=W["bunda"])
    kx, ky = LK["kasur"]
    z = LK["kasur_atas"]
    tetap("2b", (kx - 0.08, ky - 0.72, z + 0.72), (kx + 0.08, ky - 0.7, z + 0.7), (kx - 0.06, ky - 0.36, z + 0.06), (kx + 0.06, ky - 0.34, z + 0.06), lensa=32, fstop=2.8)
    # 3a: lebar ruang cuci dari ambang; 3b: Bunda di bangku memeriksa saku
    tetap("3a", (0.05, 0.75, 1.75), (0.12, 0.85, 1.7), (1.35, 2.6, 0.95), lensa=22, fstop=5.6)
    hb_ = hadap_ke(bunda, "3b")
    auto("3b", muka(bunda, 0.3), hb_ + 25, 2.2, naik=0.1, lensa=32, fstop=2.4, fokus=W["bunda"])
    # 4a: saku dekat (ikut seragam); 4b: surat jatuh, dari lantai
    seragam = info["seragam"]
    saku = lambda f: seragam.matrix_world @ Vector((0.12, -0.03, -0.18))   # noqa: E731
    ikut("4a", lambda f: saku(f) + depan(hb_, 0.62) + samping(hb_, 0.18) + V(0, 0, 0.1), lambda f: saku(f), lensa=40, fstop=2.0)
    tl = info["titik_lantai"]
    tetap("4b", tl + depan(hb_ + 20, 0.9) + V(0, 0, 0.1), tl + depan(hb_ + 20, 0.82) + V(0, 0, 0.1), tl + V(0, 0, 0.3), lensa=24, fstop=2.4)
    # 5: dari balik bahu Bunda ke surat
    sb_ = info["surat"]["bunda_baca"]
    sc.frame_set(S("5") + 10)
    ps = sb_.matrix_world @ Vector((0, 0, 0.14))
    kep = W["bunda"](S("5") + 10)
    cam5 = kep + depan(hb_, -0.55) + samping(hb_, 0.55) + V(0, 0, 0.3)
    auto("5", lambda f: sb_.matrix_world @ Vector((0, 0, 0.3)), hadap_ke(bunda, "5", -15), 1.35, naik=0.05, lensa=32, fstop=2.2,
         fokus=W["bunda"], depan_boleh=0.2)
    # 6a: wajah Bunda datar; 6b: dari ruang tengah ke ruang cuci
    auto("6a", muka(bunda), hb_ - 10, 1.85, lensa=40, fstop=1.8, fokus=W["bunda"])
    tetap("6b", (0.1, -0.9, 1.4), (0.12, -0.7, 1.4), W["bunda"](S("6b")) + V(0, 0, -0.25), lensa=32, fstop=2.8, fokus=W["bunda"])
    # 7: Arga di depan cermin
    auto("7", muka(arga, 0.05), hadap_ke(arga, "7"), 1.95, lensa=36, fstop=1.8, fokus=W["arga"], kejut=(6, 0.01, 10), maju=0.25)
    # 8: Nayla masuk dari samping (kamera di ruang cuci)
    tetap("8", (2.55, 1.0, 1.45), (2.45, 1.05, 1.45), (0.2, 1.0, 1.2), (0.2, 1.35, 1.2), lensa=24, fstop=3.2)
    # 9a: rendah dari belakang anak-anak ke Bunda yang mengangkat kertas
    Bst = V(*POS["bangku"])
    sc.frame_set(S("9a") + 20)
    anak9 = (W["arga"](S("9a") + 20) + W["nayla"](S("9a") + 20)) / 2
    muka9 = W["bunda"](S("9a") + 20)
    auto("9a", lambda f: W["bunda"](f) + V(0, 0, 0.05), arah(muka9, anak9), (anak9 - muka9).length + 0.75, naik=-0.45, lensa=26, fstop=3.2,
         fokus=W["bunda"], depan_boleh=0.45, subjek=("bunda", "arga", "nayla"), wajib=("bunda",), menghadap=False)
    # 9b: tulisan di kertas (ikut kertas yang menghadap anak-anak)
    st_ = info["surat"]["bunda_tunjuk"]
    pt = lambda f: st_.matrix_world @ Vector((0, 0, 0.15))                 # noqa: E731
    nt = lambda f: (st_.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()   # noqa: E731
    st3 = lambda f: (st_.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()   # noqa: E731
    f9b0, f9b1 = SR["9b"]
    baca = lambda f: st_.matrix_world @ Vector((-0.045 + 0.09 * min(1.0, max(0.0, (f - f9b0) / max(1, f9b1 - f9b0))), 0, 0.2))  # noqa: E731
    ikut("9b", lambda f: baca(f) + nt(f) * 0.5 - st3(f) * 0.02 + V(0, 0, 0.03), baca, lensa=55, fstop=2.8)
    # 10a: Nayla menutup mulut; 10b: Nayla menunjuk Arga (dari balik Bunda)
    auto("10a", muka(nayla), hadap_ke(nayla, "10a"), 2.0, lensa=42, fstop=1.8, fokus=W["nayla"])
    sc.frame_set(S("10b") + 10)
    tengah10 = (W["nayla"](S("10b") + 10) + W["arga"](S("10b") + 10)) / 2 + V(0, 0, -0.15)
    cam10 = Bst + depan(hb_, -0.75) + samping(hb_, 0.35) + V(0, 0, 1.8)
    na_, ar_ = W["nayla"](S("10b") + 10), W["arga"](S("10b") + 10)
    a10 = arah(na_, ar_) + 90
    if (tengah10 + depan(a10, 2.0) - Bst).length < (tengah10 + depan(a10 + 180, 2.0) - Bst).length:
        a10 += 180
    auto("10b", lambda f: W["nayla"](f) + V(0, 0, -0.25), arah(na_, ar_) + 20, (ar_ - na_).length + 0.9, naik=0.05, lensa=28, fstop=2.8,
         fokus=W["nayla"], depan_boleh=0.45, subjek=("nayla", "arga"), wajib=("nayla",))
    # 11: Arga membantah
    auto("11", muka(arga), hadap_ke(arga, "11", -15), 2.2, lensa=44, fstop=1.8, fokus=W["arga"])
    # 12: dari samping, Nayla merebut kertas
    auto("12", muka(nayla, 0.3), hadap_ke(nayla, "12", 35), 2.3, lensa=26, fstop=3.0, fokus=W["nayla"], depan_boleh=0.2)
    # 13: dari bawah, Nayla membaca
    auto("13", muka(nayla, 0.1), hadap_ke(nayla, "13"), 1.9, naik=-0.55, lensa=26, fstop=2.4, fokus=W["nayla"])
    # 14a: Nayla menahan tawa; 14b: dari dalam mesin cuci ke Arga
    auto("14a", muka(nayla), hadap_ke(nayla, "14a", 15), 1.8, lensa=40, fstop=1.8, fokus=W["nayla"])
    mx, my = LR["mesin"]
    tetap("14b", (mx + 0.27, my + 0.12, 0.95), (mx + 0.25, my + 0.11, 0.96), W["arga"](S("14b") + 10) + V(0, 0, -0.12),
          lensa=22, fstop=4.0, fokus=W["arga"])
    # 15: tangan Bunda menunjuk pojok kertas; 16: tahun 1998
    pj = info["sisip"]["pojok"]
    tetap("15", pj + V(-0.06, -0.62, 0.16), pj + V(-0.04, -0.56, 0.14), pj + V(0.0, 0, 0.06), lensa=40, fstop=2.8)
    tetap("16", pj + V(-0.015, -0.24, 0.03), pj + V(-0.01, -0.17, 0.02), pj + V(0.0, 0, 0.0), lensa=60, fstop=2.8)
    # 17: lebar dari atas, semua terdiam
    tengah17 = lambda f: (W["bunda"](f) + W["arga"](f) + W["nayla"](f)) / 3 + V(0, 0, -0.35)   # noqa: E731
    auto("17", tengah17, hb_ + 35, 3.1, naik=1.15, lensa=20, fstop=5.6, depan_boleh=0.3, subjek=("bunda", "arga", "nayla"))
    # 18: Arga menghitung dengan tangan di dagu
    auto("18", muka(arga, 0.15), hadap_ke(arga, "18", 20), 2.3, lensa=40, fstop=2.0, fokus=W["arga"])
    # 19a: Bunda tersenyum; 19b: kilas balik menulis
    auto("19a", muka(bunda), hb_ + 8, 1.75, lensa=40, fstop=1.8, fokus=W["bunda"], maju=0.2)
    OXB = latar.KILAS_X
    tetap("19b", (OXB - 0.25, -0.75, 1.25), (OXB - 0.15, -0.66, 1.2), (OXB + 0.05, 0.0, 0.8), (OXB + 0.2, 0.05, 0.79), lensa=30, fstop=2.4)
    # 20a: pipi memerah dari samping; 20b: memeluk surat
    auto("20a", muka(bunda), hb_ + 50, 1.6, lensa=42, fstop=1.8, fokus=W["bunda"])
    auto("20b", muka(bunda, 0.3), hb_ - 25, 2.6, lensa=30, fstop=2.4, fokus=W["bunda"])
    # 21a: lebar ruang tengah, pintu depan terbuka; 21b: Abah masuk
    tetap("21a", (1.9, -3.7, 1.6), (1.8, -3.55, 1.58), (-2.7, -1.6, 1.1), lensa=22, fstop=5.6)
    tetap("21b", (-0.6, -2.9, 1.0), (-0.7, -2.8, 1.0), (-2.5, -1.6, 1.25), (-1.7, -1.3, 1.3), lensa=24, fstop=3.2, fokus=W["abah"])
    # 22: dari balik bahu Abah ke Bunda
    Ab = V(*POS["abah"])
    Bp = V(*POS["bunda_pintu"])
    hh = arah(POS["abah"], POS["bunda_pintu"])
    sc.frame_set(S("22") + 10)
    kep_h = W["abah"](S("22") + 10)
    cam22 = kep_h + depan(hh, -0.7) + samping(hh, 0.62) + V(0, 0, 0.25)
    tb = W["bunda"](S("22") + 10) + V(0, 0, -0.2)
    jarak_ab = (V(*POS["abah"]) - V(*POS["bunda_pintu"])).length
    auto("22", lambda f: W["bunda"](f) + V(0, 0, -0.2), arah(POS["bunda_pintu"], POS["abah"]) + 8, jarak_ab + 0.7, naik=0.2,
         lensa=34, fstop=2.4, fokus=W["bunda"], depan_boleh=0.45, maju=0.05, subjek=("bunda", "abah"), wajib=("bunda",), menghadap=False)
    # 23a: kantong jatuh; 23b: tomat menggelinding (ikut tomat pertama)
    pl = info["p_lepas"]
    tetap("23a", pl + depan(hh + 50, 1.2) + V(0, 0, -0.05), pl + depan(hh + 50, 1.1) + V(0, 0, -0.05), pl + V(0, 0, -0.25), lensa=28, fstop=2.4, kejut=(8, 0.012, 10))
    t0 = info["tomat"][0]
    arah_g = (V(*POS["nayla_pintu"]) - Ab).normalized()
    sisi_g = Vector((arah_g.y, -arah_g.x, 0))
    ikut("23b", lambda f: t0.matrix_world.translation + sisi_g * 0.5 - arah_g * 0.25 + V(0, 0, 0.12),
         lambda f: t0.matrix_world.translation + arah_g * 0.3 + V(0, 0, 0.05), lensa=24, fstop=2.4)
    # 24: Abah di depan kiri, Nayla di belakang kanan
    tetap("24", (0.9, -2.9, 1.45), (0.85, -2.75, 1.45), (0.2, -0.1, 1.25), lensa=24, fstop=4.0, fokus=W["nayla"])
    # 25a, 25b: Abah kaku dan menelan ludah
    auto("25a", muka(abah), hh, 2.3, lensa=38, fstop=1.8, fokus=W["abah"])
    auto("25b", muka(abah, 0.04), hh + 18, 1.8, lensa=44, fstop=1.8, fokus=W["abah"], maju=0.2)
    # 26a: Bunda membaca lagi; 26b: dari balik bahu Abah
    hbp = arah(POS["bunda_pintu"], POS["abah"])
    auto("26a", muka(bunda, 0.2), hbp + 15, 2.2, lensa=34, fstop=2.2, fokus=W["bunda"])
    sc.frame_set(S("26b") + 10)
    kep_h = W["abah"](S("26b") + 10)
    cam26 = kep_h + depan(hh, -0.7) + samping(hh, -0.62) + V(0, 0, 0.22)
    tb = W["bunda"](S("26b") + 10) + V(0, 0, -0.12)
    auto("26b", lambda f: W["bunda"](f) + V(0, 0, -0.12), arah(POS["bunda_pintu"], POS["abah"]) - 8, jarak_ab + 0.6, naik=0.15,
         lensa=38, fstop=2.4, fokus=W["bunda"], depan_boleh=0.45, maju=0.05, subjek=("bunda", "abah"), wajib=("bunda",), menghadap=False)
    # 27: Bunda bertanya, dorong pelan
    auto("27", muka(bunda), hbp - 8, 2.0, lensa=40, fstop=1.8, fokus=W["bunda"], maju=0.3)
    # 28a, 28b: Abah membuka dan menutup mulut; dorong pelan sampai akhir
    auto("28a", muka(abah), hh - 15, 1.9, lensa=44, fstop=1.8, fokus=W["abah"])
    auto("28b", muka(abah, 0.04), hh, 2.0, lensa=42, fstop=1.8, fokus=W["abah"], maju=0.55)
    hasil.sort(key=lambda x: x[0])
    return hasil


# ================================================================ jalankan langsung
def frame_still():
    """Satu frame di tengah tiap shot (untuk pratinjau)."""
    return [(sid, (f0 + f1) // 2) for sid, (f0, f1) in SR.items()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="cepat")
    ap.add_argument("--frame", default="still")
    ap.add_argument("--keluar", default=str(AKAR / "build" / "surat_seragam"))
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    keluar = Path(a.keluar)
    sc = bangun(keluar / "aset", a.mutu)
    if a.frame == "still":
        daftar = [f for _, f in frame_still()]
    else:
        daftar = []
        for p in a.frame.split(","):
            if "-" in p:
                x, y = p.split("-")
                daftar += list(range(int(x), int(y) + 1))
            else:
                daftar.append(int(p))
    (keluar / f"frame_{a.mutu}").mkdir(parents=True, exist_ok=True)
    for f in daftar:
        sc.frame_set(f)
        sc.render.filepath = str(keluar / f"frame_{a.mutu}" / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
