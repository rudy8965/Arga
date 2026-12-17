"""Video 'Kerupuk Terakhir' versi 1 menit (Bagian 1/3): Arga dan Kak Nayla rebutan kerupuk terakhir,
lampu dapur padam sebentar, dan saat menyala lagi kerupuknya sudah hilang.

Storyboard per kalimat ada di storyboard.md di folder ini. Semua adegan dan kamera di file ini baru.
"""
import math
import random
from pathlib import Path
import bpy
from mathutils import Vector
from arga import gerak as G
from arga import render as R
from arga import bentuk as B
from arga import bahan as M
from tokoh import keluarga
from . import latar, tekstur

FPS = 24
JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "KERUPUK TINGGAL SATU,", "baris2": "LAMPU PADAM, KERUPUK HILANG", "kecil": "Kerupuk Terakhir"}

# (frame mulai, frame selesai, teks subtitle) satu kalimat utuh per baris, dua baris
SUBTITLE = [
    (1, 96, "Kerupuk di toples\ntinggal satu."),
    (97, 192, "Arga sudah mengincarnya\nsejak pulang sekolah."),
    (193, 276, "Sayangnya,\nKak Nayla juga."),
    (277, 372, "Dan malam itu,\ntidak ada yang mau mengalah."),
    (373, 480, "Arga pura-pura membaca buku,\ntapi matanya terus melirik toples."),
    (481, 576, "Kak Nayla pura-pura main HP,\npadahal layarnya mati."),
    (577, 660, "Jam dinding berdetak.\nTik. Tok."),
    (661, 744, "Arga bergeser\nsedikit lebih dekat."),
    (745, 816, "Kak Nayla\nikut bergeser."),
    (817, 912, "Pelan-pelan, dua tangan\nmendekati toples."),
    (913, 1008, "Lalu berhenti.\nMereka saling pandang."),
    (1009, 1080, "Tiba-tiba,\nlampu dapur berkedip..."),
    (1081, 1128, "...dan padam."),
    (1129, 1200, "Saat lampu\nmenyala lagi,"),
    (1201, 1320, "tutup toples sudah terbuka,\ndan kerupuknya hilang!"),
    (1321, 1392, "Siapa yang\nmengambilnya?"),
    (1393, 1440, "Bersambung..."),
]
# pergantian shot (frame pertama tiap shot)
POTONG = [1, 97, 193, 277, 373, 481, 577, 661, 745, 817, 913, 1009, 1081, 1129, 1201, 1273, 1321]
FRAME_AKHIR = 1440
FRAME_SAMPUL = 1290  # keduanya kaget di depan toples kosong
# kejadian untuk suara latar (detik dihitung dari frame)
KEJADIAN = {
    "kedip": [1012, 1018, 1026, 1031, 1040, 1047, 1058, 1063, 1071],
    "padam": 1081,
    "nyala": 1129,
    "kaget": 1201,
    "geser": [(680, 716), (760, 792)],
    "jam_dekat": (577, 660),
}
_SIMPAN = {}


def _tengah_kepala(t, f=None):
    sc = bpy.context.scene
    if f is not None:
        sc.frame_set(f)
    bpy.context.view_layer.update()
    kh = t.ukuran_kepala[2]
    return tuple(t.kepala.matrix_world @ Vector((0, 0, kh / 2 + 0.02)))


def _tampak(ob, f, nyala):
    """Munculkan atau sembunyikan benda mulai frame f (beserta anak-anaknya)."""
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = not nyala
        o.keyframe_insert("hide_render", frame=f)


def _kunci_nilai(soket_atau_data, jalur, f, nilai):
    setattr(soket_atau_data, jalur, nilai)
    soket_atau_data.keyframe_insert(jalur, frame=f)


def _konstan(id_data):
    ad = id_data.animation_data
    if not ad or not ad.action:
        return
    for lay in ad.action.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"


def _buku_tangan(arga, kol, bahan_buku):
    """Buku cerita terbuka yang dipegang Arga di depan dada, sampulnya menghadap kamera."""
    sampul_png, halaman_png = bahan_buku
    bw, bd, bh = arga.ukuran_badan
    induk = B.kosong("buku_tangan", (0, -bd / 2 - 0.2, bh * 0.78), arga.badan, kol)
    kertas = M.polos("kertas_buku_tangan", "#f6f0dc", 0.8)
    biru = M.polos("sampul_belakang", "#3468ba", 0.6)
    depan = M.gambar("sampul_buku_tangan", sampul_png, 0.6)
    for sisi, bahan_luar in ((-1, biru), (1, depan)):
        engsel = B.kosong(f"buku_engsel_{sisi}", (0, 0, 0), induk, kol)
        engsel.rotation_euler = (0, 0, math.radians(-sisi * 22))
        B.kotak(f"buku_halaman_{sisi}", (0.19, 0.022, 0.26), (sisi * 0.098, 0.012, 0), 0.003, bahan=kertas, induk=engsel, koleksi=kol)
        B.bidang(f"buku_sampul_{sisi}", 0.2, 0.27, (sisi * 0.1, -0.001, 0), (0, 0, 0), bahan_luar, engsel, kol)
    return induk


def _hp_tangan(nayla, kol):
    """HP hitam dipegang dua tangan di depan dada Kak Nayla, layarnya mati."""
    bw, bd, bh = nayla.ukuran_badan
    hp = B.kotak("hp_tangan", (0.09, 0.014, 0.17), (0, -bd / 2 - 0.2, bh * 0.74), 0.008,
                 bahan=M.polos("hp_tangan_hitam", "#141418", 0.12, kilap=0.7), induk=nayla.badan, koleksi=kol)
    hp.rotation_euler = (math.radians(-35), 0, 0)
    B.kotak("hp_tangan_kamera", (0.02, 0.004, 0.02), (0.025, 0.009, 0.055), 0.003,
            bahan=M.polos("hp_lensa", "#3a3a44", 0.2), induk=hp, koleksi=kol)
    return hp


def bangun(folder_kerja, mutu="pratinjau"):
    folder_kerja = Path(folder_kerja)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS)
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
    L = latar.buat(kol, kol_tg, tx)
    toples, jarum, buku, hp, lampu = L["toples"], L["jarum"], L["buku"], L["hp"], L["lampu"]
    kel = keluarga.buat(folder_kerja, kol, kol_tg, siapa=("arga", "nayla"))
    arga, nayla = kel["arga"], kel["nayla"]
    arga.taruh(-0.48, 0.76, skala=1.28)
    nayla.taruh(0.48, 0.74, skala=1.34)

    buku_tg = _buku_tangan(arga, kol, L["bahan_buku"])
    hp_tg = _hp_tangan(nayla, kol)

    # ---------- gerak dasar sepanjang video ----------
    for i, t in enumerate((arga, nayla)):
        G.napas(t, 1, FRAME_AKHIR, tempo=44 + i * 6, acak=i)
        G.goyang_kepala(t, 1, FRAME_AKHIR, besar=1.5, tempo=40, acak=i)
        for s in ("L", "R"):
            G.lengan(t, s, 1, (0, 0, 0))

    # S1 (1-96) "Kerupuk di toples tinggal satu." wide, kamera mendekat pelan
    G.toleh(arga, 1, 40, 10, 22, angguk=(8, 16))
    G.ekspresi(arga, 1, mata="buka", mulut="diam")
    G.ekspresi(arga, 50, mata="senang", mulut="senyum")
    G.toleh(nayla, 1, 96, -4, -2, angguk=(14, 16))
    G.ekspresi(nayla, 1, mata="buka", mulut="diam")
    G.lengan(nayla, "R", 1, (-25, 0, -5))

    # S2 (97-192) close-up Arga: senyum lebar, kepala miring, melirik toples
    G.miring(arga, 97, 0)
    G.miring(arga, 130, -9)
    G.ekspresi(arga, 97, mata="senang", mulut="lebar")
    G.ekspresi(arga, 150, mata="lirik_kanan", mulut="senyum")
    G.toleh(arga, 97, 160, 22, 26, angguk=(16, 18))
    G.lengan(arga, "R", 97, (0, 0, 0))
    G.lengan(arga, "R", 192, (-35, 0, 8))

    # S3 (193-276) close-up Kak Nayla: melirik curiga, lalu menoleh ke Arga
    G.ekspresi(nayla, 193, mata="lirik_kiri", mulut="diam")
    G.toleh(nayla, 200, 236, -2, -24, angguk=(16, 4))
    G.ekspresi(nayla, 214, mata="curiga", mulut="miring")
    G.kedip(nayla, 250, "curiga")
    G.lengan(nayla, "R", 200, (-25, 0, -5))
    G.lengan(nayla, "R", 240, (0, 0, 0))

    # S4 (277-372) dari balik toples: saling tatap, lalu sama-sama melirik toples
    G.miring(arga, 277, -9)
    G.miring(arga, 290, 0)
    G.toleh(arga, 277, 296, 26, 34, angguk=(18, 2))
    G.ekspresi(arga, 282, mata="kaget", mulut="o")
    G.ekspresi(arga, 306, mata="curiga", mulut="cemberut")
    G.toleh(nayla, 277, 296, -24, -30, angguk=(4, 2))
    G.toleh(arga, 330, 346, 34, 20, angguk=(2, 18))
    G.toleh(nayla, 334, 350, -30, -18, angguk=(2, 18))
    G.ekspresi(nayla, 320, mata="curiga", mulut="cemberut")
    G.lengan(arga, "R", 300, (-35, 0, 8))
    G.lengan(arga, "R", 372, (0, 0, 0))

    # S5 (373-480) Arga pura-pura membaca buku, mata melirik toples
    _tampak(buku_tg, 1, False)
    _tampak(buku_tg, 373, True)
    _tampak(buku["meja"], 1, True)
    _tampak(buku["meja"], 373, False)
    for s, z in (("L", -14), ("R", 14)):
        G.lengan(arga, s, 373, (-58, 0, z))
        G.lengan(arga, s, 655, (-58, 0, z))
        G.lengan(arga, s, 661, (0, 0, 0))
    G.toleh(arga, 373, 400, 4, 2, angguk=(14, 18))
    G.ekspresi(arga, 373, mata="buka", mulut="diam")
    G.ekspresi(arga, 405, mata="lirik_kanan", mulut="diam")
    G.ekspresi(arga, 445, mata="buka", mulut="diam")
    G.ekspresi(arga, 458, mata="lirik_kanan", mulut="miring")
    G.toleh(arga, 440, 452, 2, 8, angguk=(18, 16))
    _tampak(buku_tg, 661, False)
    _tampak(buku["meja"], 661, True)

    # S6 (481-576) Kak Nayla pura-pura main HP yang layarnya mati
    _tampak(hp_tg, 1, False)
    _tampak(hp_tg, 481, True)
    _tampak(hp["meja"], 1, True)
    _tampak(hp["meja"], 481, False)
    for sd, z in (("L", -14), ("R", 14)):
        G.lengan(nayla, sd, 481, (-60, 0, z))
        G.lengan(nayla, sd, 655, (-60, 0, z))
        G.lengan(nayla, sd, 745, (0, 0, 0))
    G.toleh(nayla, 481, 500, -18, -6, angguk=(18, 24))
    G.ekspresi(nayla, 481, mata="buka", mulut="diam")
    G.ekspresi(nayla, 515, mata="lirik_kiri", mulut="diam")
    G.ekspresi(nayla, 545, mata="buka", mulut="diam")
    G.ekspresi(nayla, 556, mata="lirik_kiri", mulut="miring")
    _tampak(hp_tg, 745, False)
    _tampak(hp["meja"], 745, True)

    # S8 (661-744) Arga bergeser lebih dekat ke toples, sambil curiga
    G.geser(arga.akar, 1, (-0.48, None, None))
    G.geser(arga.akar, 680, (-0.48, None, None))
    G.geser(arga.akar, 716, (-0.42, None, None))
    z0 = arga.pinggul.location[2]
    for f, z in ((680, 0.0), (689, 0.025), (698, 0.0), (707, 0.025), (716, 0.0)):
        G.geser(arga.pinggul, f, (None, None, z0 + z))
    z0n = nayla.pinggul.location[2]
    for f, z in ((760, 0.0), (768, 0.025), (776, 0.0), (784, 0.025), (792, 0.0)):
        G.geser(nayla.pinggul, f, (None, None, z0n + z))
    G.toleh(arga, 661, 690, 8, 26, angguk=(16, 14))
    G.ekspresi(arga, 661, mata="curiga", mulut="miring")
    G.ekspresi(arga, 718, mata="senang", mulut="senyum")

    # S9 (745-816) Kak Nayla ikut bergeser
    G.geser(nayla.akar, 1, (0.48, None, None))
    G.geser(nayla.akar, 760, (0.48, None, None))
    G.geser(nayla.akar, 792, (0.42, None, None))
    G.toleh(nayla, 745, 770, -6, -26, angguk=(22, 12))
    G.ekspresi(nayla, 745, mata="curiga", mulut="cemberut")
    G.toleh(arga, 770, 790, 26, 34, angguk=(14, 4))
    G.ekspresi(arga, 782, mata="kaget", mulut="o")

    # S10 (817-912) dari atas: dua tangan pelan-pelan mendekati toples
    G.lengan(arga, "R", 817, (-10, 0, 6))
    G.lengan(arga, "R", 905, (-86, 0, 0))
    G.lengan(nayla, "L", 817, (-10, 0, -6))
    G.lengan(nayla, "L", 905, (-86, 0, 0))
    # badan condong ke depan supaya tangan benar-benar sampai dekat toples
    for t in (arga, nayla):
        G.putar(t.pinggul, 1, (0, None, None))
        G.putar(t.pinggul, 835, (0, None, None))
        G.putar(t.pinggul, 905, (10, None, None))
        G.putar(t.pinggul, 1272, (10, None, None))
        G.putar(t.pinggul, 1286, (0, None, None))
    G.toleh(arga, 817, 860, 34, 18, angguk=(4, 22))
    G.toleh(nayla, 817, 860, -26, -16, angguk=(12, 22))
    G.ekspresi(arga, 817, mata="senang", mulut="diam")
    G.ekspresi(nayla, 817, mata="senang", mulut="diam")

    # S11 (913-1008) berhenti, saling pandang
    G.lengan(arga, "R", 1180, (-86, 0, 0))
    G.lengan(nayla, "L", 1180, (-86, 0, 0))
    G.toleh(arga, 920, 940, 18, 40, angguk=(22, 6))
    G.toleh(nayla, 926, 946, -16, -40, angguk=(22, 6))
    G.ekspresi(arga, 918, mata="kaget", mulut="o")
    G.ekspresi(nayla, 924, mata="kaget", mulut="o")
    G.ekspresi(arga, 960, mata="curiga", mulut="cemberut")
    G.ekspresi(nayla, 966, mata="curiga", mulut="cemberut")

    # S12 (1009-1080) lampu berkedip; keduanya menengadah
    G.toleh(arga, 1009, 1024, 40, 20, angguk=(6, -18))
    G.toleh(nayla, 1012, 1027, -40, -20, angguk=(6, -18))
    G.ekspresi(arga, 1012, mata="kaget", mulut="o")
    G.ekspresi(nayla, 1015, mata="kaget", mulut="o")

    # lampu: menyala normal, berkedip, padam, lalu menyala lagi
    emisi = lampu["bohlam"].node_tree.nodes["Emission"].inputs["Strength"]
    titik, isi = lampu["titik"].data, lampu["isi"].data

    def _lampu(f, kuat):
        _kunci_nilai(emisi, "default_value", f, 25 * kuat)
        _kunci_nilai(titik, "energy", f, 130 * kuat)
        _kunci_nilai(isi, "energy", f, 110 * (0.08 + 0.92 * kuat))

    _lampu(1, 1.0)
    rnd = random.Random(21)
    redup = KEJADIAN["kedip"]
    for f in range(1009, 1081):
        _lampu(f, 1.0)
    for f in redup:
        _lampu(f, rnd.uniform(0.05, 0.25))
        _lampu(f + 1, rnd.uniform(0.0, 0.15))
    for f in range(1081, 1129):
        _lampu(f, 0.0)
    for f, k in ((1129, 1.0), (1131, 0.2), (1133, 1.0), (1136, 0.4), (1138, 1.0)):
        _lampu(f, k)
    for idb in (lampu["bohlam"].node_tree, titik, isi):
        _konstan(idb)

    # S13 (1081-1128) gelap: kerupuk hilang, tutup terbuka (tidak terlihat dalam gelap)
    _tampak(toples["kerupuk"], 1, True)
    _tampak(toples["kerupuk"], 1100, False)
    tutup = toples["tutup"]
    G.geser(tutup, 1, tuple(tutup.location))
    G.putar(tutup, 1, (0, 0, 0))
    G.geser(tutup, 1099, tuple(tutup.location))
    G.putar(tutup, 1099, (0, 0, 0))
    G.geser(tutup, 1100, (0.2, -0.16, 0.672))
    G.putar(tutup, 1100, (68, 0, 25))
    _konstan(tutup)
    G.ekspresi(arga, 1081, mata="kaget", mulut="o")
    G.ekspresi(nayla, 1081, mata="kaget", mulut="o")

    # S14a (1129-1200) lampu menyala lagi: keduanya berkedip
    G.toleh(arga, 1129, 1150, 20, 24, angguk=(-18, 16))
    G.toleh(nayla, 1129, 1150, -20, -22, angguk=(-18, 16))
    G.kedip(arga, 1140, "buka")
    G.kedip(nayla, 1146, "buka")
    G.kedip(arga, 1160, "buka")

    # S14b-c (1201-1320) toples kosong; keduanya kaget dan menarik tangan
    G.ekspresi(arga, 1201, mata="kaget", mulut="buka")
    G.ekspresi(nayla, 1201, mata="kaget", mulut="buka")
    G.lengan(arga, "R", 1272, (-86, 0, 0))
    G.lengan(arga, "R", 1284, (-20, 0, 10))
    G.lengan(nayla, "L", 1272, (-86, 0, 0))
    G.lengan(nayla, "L", 1286, (-20, 0, -10))
    G.lengan(arga, "L", 1272, (0, 0, 0))
    G.lengan(arga, "L", 1282, (-30, 0, -40))
    G.lengan(nayla, "R", 1272, (0, 0, 0))
    G.lengan(nayla, "R", 1284, (-30, 0, 40))
    G.miring(arga, 1272, 0)
    G.miring(arga, 1285, 8)
    G.miring(nayla, 1272, 0)
    G.miring(nayla, 1287, -8)

    # S15 (1321-1440) saling tuduh, lalu sama-sama menatap ke depan
    G.lengan(arga, "R", 1321, (-20, 0, 10))
    G.lengan(arga, "R", 1340, (-80, 0, 30))
    G.lengan(nayla, "L", 1326, (-20, 0, -10))
    G.lengan(nayla, "L", 1345, (-80, 0, -30))
    G.lengan(arga, "L", 1321, (-30, 0, -40))
    G.lengan(arga, "L", 1340, (0, 0, 0))
    G.lengan(nayla, "R", 1321, (-30, 0, 40))
    G.lengan(nayla, "R", 1345, (0, 0, 0))
    G.miring(arga, 1321, 8)
    G.miring(arga, 1335, 0)
    G.miring(nayla, 1321, -8)
    G.miring(nayla, 1335, 0)
    G.toleh(arga, 1321, 1336, 24, 42, angguk=(16, 4))
    G.toleh(nayla, 1321, 1338, -22, -42, angguk=(16, 4))
    G.ekspresi(arga, 1330, mata="curiga", mulut="cemberut")
    G.ekspresi(nayla, 1332, mata="curiga", mulut="cemberut")
    G.toleh(arga, 1392, 1406, 42, 6, angguk=(4, 6))
    G.toleh(nayla, 1394, 1408, -42, -6, angguk=(4, 6))
    G.ekspresi(arga, 1400, mata="lirik_kanan", mulut="miring")
    G.ekspresi(nayla, 1402, mata="lirik_kiri", mulut="miring")
    G.lengan(arga, "R", 1392, (-80, 0, 30))
    G.lengan(arga, "R", 1410, (0, 0, 0))
    G.lengan(nayla, "L", 1394, (-80, 0, -30))
    G.lengan(nayla, "L", 1412, (0, 0, 0))

    for i, t in enumerate((arga, nayla)):
        G.kedip_rutin(t, 1, FRAME_AKHIR, acak=i + 3)
        G.terapkan(t)

    # ---------- jam dinding berdetak sepanjang video (sekitar pukul 7.58 malam) ----------
    detik0 = 18
    for k in range(0, FRAME_AKHIR // FPS + 2):
        f = 1 + k * FPS
        sudut = (detik0 + k) * 6
        G.putar(jarum["detik"], f, (0, sudut - 6, 0))
        G.putar(jarum["detik"], f + 2, (0, sudut, 0))
    G.putar(jarum["menit"], 1, (0, 348, 0))
    G.putar(jarum["menit"], FRAME_AKHIR, (0, 354, 0))
    G.putar(jarum["jam"], 1, (0, 239, 0))
    G.putar(jarum["jam"], FRAME_AKHIR, (0, 239.5, 0))
    for nama in ("menit", "jam"):
        for cb in jarum[nama].animation_data.action.layers[0].strips[0].channelbags:
            for fc in cb.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"

    _SIMPAN.update(toples=toples, arga=arga, nayla=nayla, jarum=jarum)
    _kamera(sc, arga, nayla, toples, buku_tg, hp_tg)
    return sc


def _kamera(sc, arga, nayla, toples, buku_tg, hp_tg):
    ka = _tengah_kepala(arga, 1)
    kn = _tengah_kepala(nayla, 1)
    zt = (ka[2] + kn[2]) / 2
    _SIMPAN["zt"] = zt
    kaca = toples["kaca"]
    kam = []

    # S1 wide dari depan agak tinggi, mendorong pelan
    k = R.Kamera("kam_01", (0.3, -3.0, zt + 0.35), (0, 0.5, zt - 0.25), lensa=30, fstop=3.2, fokus=kaca)
    k.ke(1, (0.3, -3.0, zt + 0.35), (0, 0.5, zt - 0.25))
    k.ke(96, (0.12, -2.45, zt + 0.18), (0, 0.5, zt - 0.25))
    kam.append(k)
    # S2 close-up Arga dari kiri depan
    k = R.Kamera("kam_02", (ka[0] - 0.55, ka[1] - 2.2, ka[2] + 0.05), ka, lensa=44, fstop=1.8, fokus=arga.kepala)
    k.ke(97, (ka[0] - 0.6, ka[1] - 2.25, ka[2] + 0.05), (ka[0] + 0.03, ka[1], ka[2] - 0.18))
    k.ke(192, (ka[0] - 0.48, ka[1] - 2.0, ka[2] + 0.04), (ka[0] + 0.03, ka[1], ka[2] - 0.15))
    kam.append(k)
    # S3 close-up Kak Nayla dari kanan depan
    k = R.Kamera("kam_03", (kn[0] + 0.55, kn[1] - 2.2, kn[2] + 0.04), kn, lensa=44, fstop=1.8, fokus=nayla.kepala)
    k.ke(193, (kn[0] + 0.62, kn[1] - 2.25, kn[2] + 0.04), (kn[0] - 0.03, kn[1], kn[2] - 0.18))
    k.ke(276, (kn[0] + 0.5, kn[1] - 2.02, kn[2] + 0.03), (kn[0] - 0.03, kn[1], kn[2] - 0.15))
    kam.append(k)
    # S4 rendah dari balik toples
    k = R.Kamera("kam_04", (0, -0.9, 0.84), (0, 0.6, zt - 0.3), lensa=27, fstop=2.4, fokus=kaca)
    k.ke(277, (0.05, -0.95, 0.83), (0, 0.6, zt - 0.3))
    k.ke(372, (-0.05, -0.8, 0.86), (0, 0.6, zt - 0.27))
    kam.append(k)
    # S5 Arga dengan buku, setengah badan dari depan
    ka5 = _tengah_kepala(arga, 400)
    k = R.Kamera("kam_05", (ka5[0] + 0.1, ka5[1] - 1.9, ka5[2] - 0.05), (ka5[0], ka5[1], ka5[2] - 0.22), lensa=40, fstop=2.2, fokus=buku_tg)
    k.ke(373, (ka5[0] + 0.15, ka5[1] - 1.95, ka5[2] - 0.06), (ka5[0], ka5[1], ka5[2] - 0.24))
    k.ke(480, (ka5[0] + 0.05, ka5[1] - 1.75, ka5[2] - 0.04), (ka5[0], ka5[1], ka5[2] - 0.2))
    kam.append(k)
    # S6 Kak Nayla dengan HP, dari kanan agak tinggi supaya layar HP yang mati terlihat
    kn6 = _tengah_kepala(nayla, 520)
    k = R.Kamera("kam_06", (kn6[0] + 0.75, kn6[1] - 1.55, kn6[2] + 0.3), (kn6[0] - 0.02, kn6[1] - 0.15, kn6[2] - 0.32), lensa=40, fstop=2.2, fokus=hp_tg)
    k.ke(481, (kn6[0] + 0.8, kn6[1] - 1.6, kn6[2] + 0.3), (kn6[0] - 0.02, kn6[1] - 0.15, kn6[2] - 0.32))
    k.ke(576, (kn6[0] + 0.68, kn6[1] - 1.42, kn6[2] + 0.27), (kn6[0] - 0.02, kn6[1] - 0.15, kn6[2] - 0.3))
    kam.append(k)
    # S7 close-up jam dinding
    jam = (0.95, 1.97, 1.9)
    k = R.Kamera("kam_07", (0.85, 1.0, 1.82), jam, lensa=50, fstop=2.8, fokus=bpy.data.objects["jam_muka"])
    k.ke(577, (0.88, 1.05, 1.83), jam)
    k.ke(660, (0.9, 1.25, 1.85), jam)
    kam.append(k)
    # S8 dari samping kiri, setinggi meja: Arga bergeser
    k = R.Kamera("kam_08", (-2.3, -0.35, 1.0), (-0.2, 0.55, 0.95), lensa=32, fstop=2.6, fokus=arga.kepala)
    k.ke(661, (-2.3, -0.35, 1.0), (-0.3, 0.6, 0.95))
    k.ke(744, (-2.1, -0.3, 1.0), (-0.15, 0.6, 0.95))
    kam.append(k)
    # S9 dari samping kanan: Kak Nayla bergeser
    k = R.Kamera("kam_09", (2.3, -0.35, 1.0), (0.2, 0.55, 0.95), lensa=32, fstop=2.6, fokus=nayla.kepala)
    k.ke(745, (2.3, -0.35, 1.0), (0.3, 0.6, 0.95))
    k.ke(816, (2.1, -0.3, 1.0), (0.15, 0.6, 0.95))
    kam.append(k)
    # S10 dari atas: dua tangan mendekati toples
    k = R.Kamera("kam_10", (0.0, -0.75, 1.72), (0.0, 0.15, 0.68), lensa=30, fstop=3.0, fokus=kaca)
    k.ke(817, (0.0, -0.8, 1.74), (0.0, 0.15, 0.68))
    k.ke(912, (0.0, -0.62, 1.66), (0.0, 0.15, 0.7))
    kam.append(k)
    # S11 berdua dari depan, setinggi wajah
    k = R.Kamera("kam_11", (0, -2.2, zt - 0.05), (0, 0.6, zt - 0.2), lensa=36, fstop=2.4, fokus=kaca)
    k.ke(913, (0, -2.2, zt - 0.05), (0, 0.6, zt - 0.2))
    k.ke(1008, (0, -2.0, zt - 0.05), (0, 0.6, zt - 0.19))
    kam.append(k)
    # S12 lampu dari bawah, keduanya di bawah lampu
    k = R.Kamera("kam_12", (0.35, -0.75, 1.15), (0, 0.1, 1.9), lensa=28, fstop=3.2, fokus=bpy.data.objects["kap_lampu"])
    k.ke(1009, (0.35, -0.75, 1.15), (0, 0.1, 1.9))
    k.ke(1080, (0.3, -0.65, 1.2), (0, 0.1, 1.88))
    kam.append(k)
    # S13 gelap, wide dari depan
    k = R.Kamera("kam_13", (-0.2, -2.8, zt + 0.15), (0, 0.5, zt - 0.3), lensa=30, fstop=3.2, fokus=kaca)
    k.ke(1081, (-0.2, -2.8, zt + 0.15), (0, 0.5, zt - 0.3))
    kam.append(k)
    # S14a lampu menyala lagi, wide dari atas kanan
    k = R.Kamera("kam_14", (1.1, -2.4, zt + 0.7), (0, 0.4, zt - 0.35), lensa=30, fstop=3.2, fokus=kaca)
    k.ke(1129, (1.1, -2.4, zt + 0.7), (0, 0.4, zt - 0.35))
    k.ke(1200, (0.95, -2.2, zt + 0.62), (0, 0.4, zt - 0.35))
    kam.append(k)
    # S14b toples kosong, tutup tergeletak, kamera mendorong
    k = R.Kamera("kam_15", (0.3, -0.85, 1.08), (0.04, -0.05, 0.74), lensa=36, fstop=2.2, fokus=kaca)
    k.ke(1201, (0.34, -0.92, 1.1), (0.05, -0.05, 0.74))
    k.ke(1272, (0.26, -0.72, 1.04), (0.04, -0.05, 0.75))
    kam.append(k)
    # S14c keduanya kaget, berdua lebih dekat
    k = R.Kamera("kam_16", (0, -1.75, zt - 0.02), (0, 0.6, zt - 0.12), lensa=38, fstop=2.2, fokus=kaca)
    k.ke(1273, (0, -1.75, zt - 0.02), (0, 0.6, zt - 0.12))
    k.ke(1320, (0, -1.6, zt - 0.02), (0, 0.6, zt - 0.11))
    kam.append(k)
    # S15 saling tuduh, kamera mundur pelan ke wide
    k = R.Kamera("kam_17", (0, -1.7, zt + 0.05), (0, 0.6, zt - 0.2), lensa=34, fstop=2.6, fokus=kaca)
    k.ke(1321, (0, -1.7, zt + 0.05), (0, 0.6, zt - 0.2))
    k.ke(1440, (0, -2.9, zt + 0.25), (0, 0.5, zt - 0.25))
    kam.append(k)

    for f, k in zip(POTONG, kam):
        R.potong(sc, f, k)
    sc.frame_set(1)


def kamera_sampul(sc):
    """Kamera sampul: rendah di depan toples kosong, kedua tokoh kaget di atasnya."""
    zt = _SIMPAN["zt"]
    return R.Kamera("kam_sampul", (0, -1.7, 1.0), (0, 0.6, zt - 0.5), lensa=28, fstop=4.0,
                    fokus=_SIMPAN["toples"]["kaca"])
