"""Video 'Remot yang Hilang': malam Jumat, remot TV Abah hilang lima menit sebelum pertandingan bola.
Semua saling tuduh, rumah diacak-acak, dan Bunda menemukan remotnya membeku di freezer, di samping es batu.

Storyboard per kalimat ada di storyboard.md. Latar, benda, pose dan kamera di folder ini semuanya baru.
Waktu tiap shot mengikuti rekaman VO Xb (104,28 detik).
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
from . import latar, tekstur, benda

FPS = 24
FRAME_AKHIR = 2503


def F(detik):
    return int(round(detik * FPS)) + 1


JUDUL = {"bagian": "BAGIAN 1", "baris1": "REMOT ABAH HILANG,", "baris2": "SIAPA YANG MENYEMBUNYIKAN?", "kecil": "Remot yang Hilang"}

# kalimat narasi: (detik mulai, teks dua baris). Subtitle berlaku sampai kalimat berikutnya mulai.
_KALIMAT = [
    (0.0, "Malam Jumat,\nrumahku terasa tenang."),
    (2.30, "Abah sudah duduk manis\ndi sofa,"),
    (4.20, "segelas es kopi di tangan,\nmata ke arah TV."),
    (7.40, "Pertandingan bola kesayangannya\ntinggal lima menit lagi."),
    (10.54, "Abah meraba meja kecil\ndi sampingnya."),
    (12.95, "Kosong."),
    (13.79, "Remot TV tidak ada\ndi tempatnya."),
    (15.93, "Abah meraba lagi,\nkali ini lebih pelan."),
    (18.62, "Tetap kosong."),
    (19.74, "Lalu Abah melirik aku,\nyang sedang tiduran di karpet."),
    (23.11, "Aku langsung duduk\ndan angkat tangan."),
    (25.19, "\"Bukan aku, Bah!\""),
    (26.51, "Kak Nayla, dari kursi makan,\nmenunjuk aku"),
    (28.51, "sambil menahan tawa."),
    (30.40, "Aku balas menunjuk dia."),
    (32.20, "\"Tadi sore Kakak\nyang nonton drama!\""),
    (34.27, "\"Tapi kamu yang terakhir\nmain game!\""),
    (36.50, "jawab Kak Nayla."),
    (37.56, "Kami saling tunjuk,\nmakin lama makin cepat."),
    (40.27, "Lalu Bunda keluar dari dapur,\nmasih memegang sendok sayur."),
    (43.80, "Kami langsung diam."),
    (45.23, "\"Siapa yang terakhir\npegang remot?\""),
    (47.10, "tanya Bunda pelan."),
    (48.41, "Tidak ada yang\nberani menjawab."),
    (50.14, "Jam dinding berdetak."),
    (51.58, "Abah berdiri."),
    (52.96, "\"Oke. Semua cari.\""),
    (54.67, "Aku mengangkat bantal sofa\nsatu per satu."),
    (57.00, "Kak Nayla merangkak dan mengintip\nke kolong sofa dengan senter HP."),
    (60.64, "Yang dia temukan hanya kelereng,\nkaus kaki, dan satu kerupuk tua."),
    (64.86, "Abah membuka laci, lemari,\nsampai tas sekolahku."),
    (68.30, "Bunda memeriksa\nkeranjang cucian."),
    (70.29, "Tetap tidak ketemu."),
    (71.45, "Dari rumah tetangga,\nterdengar sorak keras."),
    (74.40, "Gol!"),
    (75.45, "Abah menutup wajahnya\ndengan dua tangan."),
    (77.93, "Aku dan Kak Nayla saling pandang,\nmerasa bersalah."),
    (81.06, "Bunda menghela napas, lalu membuka\nkulkas untuk mengambil es."),
    (84.98, "Bunda terdiam."),
    (85.91, "Di samping es batu, ada remot TV,\ndingin membeku."),
    (89.59, "Bunda mengangkatnya pelan,\nseperti barang bukti."),
    (92.33, "Aku menoleh ke Kak Nayla."),
    (93.96, "Kak Nayla menoleh ke Abah."),
    (95.62, "Abah menatap gelas es kopinya,"),
    (97.70, "yang tadi dia buat\ndengan es dari kulkas."),
    (100.07, "Pelan-pelan, kami semua\nmenoleh ke satu orang."),
    (103.27, "Bersambung."),
]
SUBTITLE = []
for _i, (_t, _teks) in enumerate(_KALIMAT):
    _akhir = F(_KALIMAT[_i + 1][0]) - 1 if _i + 1 < len(_KALIMAT) else FRAME_AKHIR
    SUBTITLE.append((F(_t), _akhir, _teks))

# daftar shot: (kode, detik mulai)
SHOT = [("1a", 0.0), ("1b", 1.0), ("2a", 2.3), ("2b", 4.2), ("2c", 6.0), ("3a", 7.4), ("3b", 9.0), ("4", 10.54),
        ("5", 12.95), ("6", 13.79), ("7a", 15.93), ("7b", 17.27), ("8", 18.62), ("9a", 19.74), ("9b", 21.61),
        ("10a", 23.11), ("10b", 25.19), ("11a", 26.51), ("11b", 28.51), ("12a", 30.40), ("12b", 32.2), ("13a", 34.27),
        ("13b", 36.5), ("14a", 37.56), ("14b", 38.83), ("14c", 39.4), ("14d", 39.85), ("15a", 40.27), ("15b", 42.2),
        ("16", 43.80), ("17a", 45.23), ("17b", 47.1), ("18", 48.41), ("19", 50.14), ("20a", 51.58), ("20b", 52.96),
        ("21", 54.67), ("22a", 57.0), ("22b", 58.8), ("23a", 60.64), ("23b", 62.63), ("23c", 63.7), ("24a", 64.86),
        ("24b", 66.03), ("24c", 66.6), ("25", 68.3), ("26", 70.29), ("27a", 71.45), ("27b", 72.81), ("27c", 74.4),
        ("28", 75.45), ("29a", 77.93), ("29b", 79.95), ("30a", 81.06), ("30b", 82.5), ("31", 84.98), ("32a", 85.91),
        ("32b", 87.23), ("32c", 88.2), ("33a", 89.59), ("33b", 91.13), ("34", 92.33), ("35", 93.96), ("36a", 95.62),
        ("36b", 97.8), ("36c", 99.1), ("37a", 100.07), ("37b", 101.2), ("38", 103.27)]
S = {}
for _i, (_k, _t) in enumerate(SHOT):
    S[_k] = (F(_t), (F(SHOT[_i + 1][1]) - 1) if _i + 1 < len(SHOT) else FRAME_AKHIR)
POTONG = [S[k][0] for k, _ in SHOT]
KILAS_BALIK = S["36b"]          # frame yang diberi warna sepia saat perakitan
FRAME_SAMPUL = S["38"][0] + 12

# kejadian untuk suara latar
# kejadian bersuara (frame), dipakai suara_latar.py; nilainya sama dengan yang dipasang di _animasi
_BANTAL = [F(55.05), F(55.75), F(56.45)]
KEJADIAN = {
    "bantal": [m + 6 for m in _BANTAL],
    "bantal_jatuh": [m + 16 for m in _BANTAL],
    "laci": S["24a"][0] + 6,
    "lemari": S["24b"][0] + 2,
    "tas": S["24c"][0] + 6,
    "cucian": S["25"][0] + 8,
    "gol": F(74.45),
    "kulkas_buka": S["30b"][0] + 12,
}
_SIMPAN = {}

SKALA = {"abah": 1.34, "bunda": 1.28, "nayla": 1.2, "arga": 1.1}
SOFA_ABAH = (-2.3, 2.36)
KURSI_NAYLA = (1.6, 2.37)


def _r(d):
    return math.radians(d)


# ---------------------------------------------------------------- bantuan pose
def _bagian(t):
    return {"akar": t.akar, "pinggul": t.pinggul, "badan": t.badan, "kepala": t.kepala, "L": t.bahu["L"], "R": t.bahu["R"]}


def _kunci_semua(t, f):
    for k, ob in _bagian(t).items():
        ob.keyframe_insert("rotation_euler", frame=f)
        if k == "akar":
            ob.keyframe_insert("location", frame=f)


def pose(t, f, lok=None, rz=None, rot=None, pinggul=None, badan=None, kepala=None, L=None, Rk=None):
    """Pose lengkap mulai frame f. Nilai yang tidak diberi tetap seperti frame sebelumnya.
    Frame f-1 dikunci dulu supaya shot sebelumnya tidak ikut bergerak."""
    sc = bpy.context.scene
    if f > 1:
        sc.frame_set(f - 1)
        _kunci_semua(t, f - 1)
    if lok is not None:
        t.akar.location = lok
    if rot is not None:
        t.akar.rotation_euler = tuple(_r(a) for a in rot)
    if rz is not None:
        t.akar.rotation_euler[2] = _r(rz)
    for ob, v in ((t.pinggul, pinggul), (t.badan, badan), (t.kepala, kepala), (t.bahu["L"], L), (t.bahu["R"], Rk)):
        if v is not None:
            ob.rotation_euler = tuple(_r(a) for a in v)
    _kunci_semua(t, f)


def gerak(t, fa, fb, lok=None, rz=None, rot=None, pinggul=None, badan=None, kepala=None, L=None, Rk=None):
    """Bergerak halus dari keadaan di frame fa ke nilai baru di frame fb (hanya bagian yang diberi)."""
    sc = bpy.context.scene
    sc.frame_set(fa)
    obs = []
    if lok is not None or rot is not None or rz is not None:
        obs.append(t.akar)
    for ob, v in ((t.pinggul, pinggul), (t.badan, badan), (t.kepala, kepala), (t.bahu["L"], L), (t.bahu["R"], Rk)):
        if v is not None:
            obs.append(ob)
    for ob in obs:
        ob.keyframe_insert("rotation_euler", frame=fa)
        if ob is t.akar:
            ob.keyframe_insert("location", frame=fa)
    if lok is not None:
        t.akar.location = lok
    if rot is not None:
        t.akar.rotation_euler = tuple(_r(a) for a in rot)
    if rz is not None:
        t.akar.rotation_euler[2] = _r(rz)
    for ob, v in ((t.pinggul, pinggul), (t.badan, badan), (t.kepala, kepala), (t.bahu["L"], L), (t.bahu["R"], Rk)):
        if v is not None:
            ob.rotation_euler = tuple(_r(a) for a in v)
    for ob in obs:
        ob.keyframe_insert("rotation_euler", frame=fb)
        if ob is t.akar:
            ob.keyframe_insert("location", frame=fb)


def _tampak(ob, f, nyala):
    for o in [ob] + list(ob.children_recursive):
        if o.type == "EMPTY":
            continue
        o.hide_render = not nyala
        o.keyframe_insert("hide_render", frame=f)


def _tampak_daftar(obs, f, nyala):
    for o in obs:
        _tampak(o, f, nyala)


def _jadwal_tampak(ob, rentang):
    """Benda terlihat hanya di rentang frame [(a, b), ...]."""
    _tampak(ob, 1, False)
    for a, b in rentang:
        _tampak(ob, a, True)
        _tampak(ob, b + 1, False)


def _kunci(ob, jalur, f, nilai, i=None):
    G.kunci(ob, jalur, f, nilai, i)


def _linear(id_data):
    ad = id_data.animation_data
    if not ad or not ad.action:
        return
    for fc in G._fcurves(id_data) if hasattr(id_data, "rotation_euler") else _fc_data(id_data):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def _fc_data(id_data):
    act = id_data.animation_data.action
    return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]


def _konstan_ob(ob):
    for fc in G._fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def _kepala(t, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    kh = t.ukuran_kepala[2]
    return Vector(t.kepala.matrix_world @ Vector((0, 0, kh / 2 + 0.02)))


def _posisi(ob, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    return Vector(ob.matrix_world.translation)


def _arah_wajah(t, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    m = t.kepala.matrix_world.to_3x3().normalized()
    return (m @ Vector((0, -1, 0))).normalized(), (m @ Vector((1, 0, 0))).normalized()


def depan(t, f, jarak, naik=0.0, samping=0.0, dz=0.0):
    """Titik kamera di depan wajah tokoh pada frame f. samping positif = ke sisi kanan layar."""
    p = _kepala(t, f)
    maju, kanan = _arah_wajah(t, f)
    maju.z = 0
    maju.normalize()
    kanan_layar = Vector((-maju.y, maju.x, 0))  # dilihat dari kamera di depan wajah
    return tuple(p + maju * jarak + kanan_layar * (-samping) + Vector((0, 0, naik))), tuple(p + Vector((0, 0, dz)))


def arah_ke(dari, ke):
    """Sudut rz (derajat) supaya tokoh di 'dari' menghadap titik 'ke'."""
    dx, dy = ke[0] - dari[0], ke[1] - dari[1]
    return math.degrees(math.atan2(dx, -dy))


# ---------------------------------------------------------------- bangun
SAMPEL_HD = 24


def bangun(folder_kerja, mutu="pratinjau"):
    folder_kerja = Path(folder_kerja)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS)
    if mutu == "akhir":
        # HD 1080x1920 tetap, sampel dikurangi supaya render di GitHub selesai dalam waktu wajar;
        # derau dibersihkan OpenImageDenoise (permintaan Xb 17 Des: "Visual buat lebih hd")
        sc.cycles.samples = SAMPEL_HD
    sc.cycles.max_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.frame_start, sc.frame_end = 1, FRAME_AKHIR
    kol = bpy.data.collections.new("bergaris")
    kol_tg = bpy.data.collections.new("tanpa_garis")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.garis_tepi(sc, kol)
    R.dunia(sc, "#161a2a", 0.22)

    tx = tekstur.semua(folder_kerja / "tekstur")
    L = latar.buat(kol, kol_tg, tx)
    kel = keluarga.buat(folder_kerja, kol, kol_tg)
    abah, bunda, nayla, arga = kel["abah"], kel["bunda"], kel["nayla"], kel["arga"]
    for n, t in kel.items():
        t.taruh(0, 0, 0, 0, SKALA[n])

    # ---- benda
    kaki = {
        "abah": {"berdiri": benda.kaki_asli(abah), "kursi": benda.kaki_kursi(abah, kol, (latar.DUDUK_Z + 0.01) / SKALA["abah"])},
        "nayla": {"berdiri": benda.kaki_asli(nayla), "kursi": benda.kaki_kursi(nayla, kol, 0.49 / SKALA["nayla"])},
        "arga": {"berdiri": benda.kaki_asli(arga), "sila": benda.kaki_bersila(arga, kol)},
    }

    def mode_kaki(nama, f, mode):
        for m, obs in kaki[nama].items():
            for o in obs:
                o.hide_render = m != mode
                o.keyframe_insert("hide_render", frame=f)

    pegang_abah_R = benda.tempel_tangan(abah, "R", "gelas", kol)
    pegang_abah_R.rotation_euler = (_r(55), 0, 0)
    gelas_tangan = benda.gelas_es_kopi("gelas_tangan", kol, kol_tg, pegang_abah_R, (0, 0, -0.06))
    mx, my, mz = latar.MEJA_KECIL
    gelas_meja = benda.gelas_es_kopi("gelas_meja", kol, kol_tg, None, (mx + 0.12, my + 0.12, mz + 0.008))
    pegang_abah_L = benda.tempel_tangan(abah, "L", "remot", kol)
    pegang_abah_L.rotation_euler = (_r(70), 0, _r(0))
    remot_fb, _ = benda.remot("remot_kilas", kol, kol_tg, tx, pegang_abah_L, (0, -0.02, -0.02))
    kx, ky = latar.KULKAS
    remot_letak, _ = benda.remot("remot_letak", kol, kol_tg, tx, None, (kx + 0.17, ky - 0.02, 1.275))
    remot_letak.rotation_euler = (_r(-90), 0, _r(8))
    remot_beku, lapis_beku = benda.remot("remot_beku", kol, kol_tg, tx, None, (kx + 0.17, ky - 0.02, 1.275), beku=True)
    remot_beku.rotation_euler = (_r(-90), 0, _r(8))
    pegang_bunda_R = benda.tempel_tangan(bunda, "R", "remot", kol)
    remot_bunda, _ = benda.remot("remot_bunda", kol, kol_tg, tx, pegang_bunda_R, (0, -0.03, -0.02), beku=True)
    remot_bunda.rotation_euler = (_r(80), 0, 0)
    pegang_bunda_L = benda.tempel_tangan(bunda, "L", "sendok", kol)
    pegang_bunda_L.rotation_euler = (_r(60), 0, 0)
    sendok = benda.sendok_sayur("sendok_sayur", kol, pegang_bunda_L, (0, 0, -0.08))
    pegang_nayla_R = benda.tempel_tangan(nayla, "R", "hp", kol)
    pegang_nayla_R.rotation_euler = (_r(90), 0, 0)
    hp_tangan, sorot_tangan = benda.hp_senter("hp_tangan", kol, kol_tg, pegang_nayla_R, (0, -0.02, 0.0))
    hp_lantai, sorot_lantai = benda.hp_senter("hp_lantai", kol, kol_tg, None, (-1.22, 1.98, 0.09))
    hp_lantai.rotation_euler = (_r(-8), 0, _r(180))  # berdiri di lantai, senter menyorot ke kolong sofa
    sorot_lantai.data.energy = 45
    pantul = R.lampu_titik("pantul_kolong", (-1.3, 2.25, 0.14), "#fff3df", watt=6, jari=0.05, koleksi=kol_tg)
    hp_meja = benda.hp_meja("hp_meja", kol, (KURSI_NAYLA[0] + 0.3, 1.62, latar.MEJA_MAKAN[2] + 0.008), 20)
    konsol = benda.konsol_game("konsol", kol, kol_tg, (-1.42, 0.28, 0.045), (0, 0, 8))
    keringat = benda.tetes_keringat("keringat_abah", kol_tg, abah.kepala, (0.27, -0.2, 0.48))
    es_tangan = benda.es_batu("es_tangan_abah", kol_tg, pegang_abah_L, (0, -0.04, 0.0))

    # ---- jadwal tampak benda
    f_bangkit = S["20a"][0] + 14
    _jadwal_tampak(gelas_tangan, [(1, f_bangkit), (S["36a"][0], FRAME_AKHIR)])
    _jadwal_tampak(gelas_meja, [(f_bangkit + 1, S["36a"][0] - 1)])
    fb0, fb1 = S["36b"]
    f_taruh = fb0 + 16
    _jadwal_tampak(remot_fb, [(fb0, f_taruh)])
    _jadwal_tampak(remot_letak, [(f_taruh + 1, fb1)])
    _jadwal_tampak(es_tangan, [(f_taruh + 8, fb1)])
    f_ambil = S["33a"][0] + 14
    _jadwal_tampak(remot_beku, [(1, f_ambil)])
    _jadwal_tampak(remot_bunda, [(f_ambil + 1, fb0 - 1), (fb1 + 1, FRAME_AKHIR)])
    _jadwal_tampak(sendok, [(1, S["24a"][0] - 1)])
    _jadwal_tampak(hp_tangan, [(S["22a"][0], S["22b"][0] - 1)])
    _jadwal_tampak(hp_lantai, [(S["22b"][0], S["24a"][0] - 1)])
    for f, nyala in ((1, False), (S["22b"][0], True), (S["24a"][0], False)):
        pantul.hide_render = not nyala
        pantul.keyframe_insert("hide_render", frame=f)
    _jadwal_tampak(hp_meja, [(1, S["22a"][0] - 1), (S["24a"][0], FRAME_AKHIR)])
    _jadwal_tampak(keringat, [(S["37b"][0] + 20, FRAME_AKHIR)])
    for sorot, (a, b) in ((sorot_tangan, (S["22a"][0], S["22b"][0] - 1)), (sorot_lantai, (S["22b"][0], S["24a"][0] - 1))):
        sorot.hide_render = True
        sorot.keyframe_insert("hide_render", frame=1)
        sorot.hide_render = False
        sorot.keyframe_insert("hide_render", frame=a)
        sorot.hide_render = True
        sorot.keyframe_insert("hide_render", frame=b + 1)

    # ---- gerak dasar semua tokoh
    for i, t in enumerate((abah, bunda, nayla, arga)):
        G.napas(t, 1, FRAME_AKHIR, tempo=44 + i * 5, acak=i)
        G.goyang_kepala(t, 1, FRAME_AKHIR, besar=1.6, tempo=38, acak=i)
    for n in ("abah", "nayla", "arga"):
        mode_kaki(n, 1, "berdiri")

    _SIMPAN["kel"] = kel
    _animasi(sc, L, kel, mode_kaki, dict(remot_bunda=remot_bunda, keringat=keringat, tx=tx))
    _latar_hidup(sc, L)
    for i, t in enumerate((abah, bunda, nayla, arga)):
        G.kedip_rutin(t, 1, FRAME_AKHIR, acak=i + 3, jarak=(55, 95))
        G.terapkan(t)
    _kamera(sc, L, kel)
    sc.frame_set(1)
    return sc


# ---------------------------------------------------------------- latar yang hidup
def _latar_hidup(sc, L):
    # teks berjalan di TV
    pita = L["pita_bahan"]
    mp = [n for n in pita.node_tree.nodes if n.type == "MAPPING"][0]
    mp.inputs["Location"].default_value[0] = 0.0
    mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=1)
    mp.inputs["Location"].default_value[0] = 0.09 * FRAME_AKHIR / FPS
    mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=FRAME_AKHIR)
    for fc in _fc_data(pita.node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    # jarum jam: 19.55.00 di detik 9, waktu cerita dipadatkan (menit berjalan cepat), jarum detik berdetak tiap detik
    j = L["jarum"]
    t0 = 19 * 3600 + 55 * 60 - 9 * 4  # waktu cerita di frame 1

    def waktu(detik_video):
        return t0 + detik_video * (1 if detik_video < 12 else 1) + max(0.0, detik_video - 12) * 9.0

    f = 1
    while f <= FRAME_AKHIR:
        dv = (f - 1) / FPS
        w = waktu(dv)
        detik = int(dv) % 60
        G.putar(j["detik"], f, (0, (int(w) % 60) * 6 if dv < 12 else (detik * 6 + 12) % 360, 0))
        G.putar(j["menit"], f, (0, (w / 60.0) % 60 * 6, 0))
        G.putar(j["jam"], f, (0, ((w / 3600.0) % 12) * 30, 0))
        f += FPS
    _konstan_ob(j["detik"])
    # cahaya TV sedikit berubah-ubah seperti tayangan drama
    rnd = random.Random(5)
    lampu_tv = L["cahaya_tv"].data
    for f in range(1, FRAME_AKHIR + 1, 18):
        lampu_tv.energy = rnd.uniform(25, 45)
        lampu_tv.keyframe_insert("energy", frame=f)
    # tirai dan daun pohon bergerak pelan
    for k, ob in enumerate(L["tirai"]):
        for f in range(1, FRAME_AKHIR + 1, 60):
            G.putar(ob, f + k * 13, (0, (1.2 if (f // 60) % 2 else -1.2), 0))
    for k, ob in enumerate(L["pohon"]):
        for f in range(1, FRAME_AKHIR + 1, 48):
            G.putar(ob, f + k * 7, ((1.5 if (f // 48) % 2 else -1.5), 0, 0))
    # lampu freezer mati sampai pintunya dibuka
    lf = L["titik_freezer"].data
    lf.energy = 0
    lf.keyframe_insert("energy", frame=1)


# ---------------------------------------------------------------- animasi per shot
def _animasi(sc, L, kel, mode_kaki, ex):
    abah, bunda, nayla, arga = kel["abah"], kel["bunda"], kel["nayla"], kel["arga"]
    sa = SKALA["abah"]
    z_duduk_abah = latar.DUDUK_Z - 0.32 * sa
    z_duduk_nayla = 0.485 - 0.32 * SKALA["nayla"]
    ABAH_SOFA = (SOFA_ABAH[0], SOFA_ABAH[1], z_duduk_abah)
    NAYLA_KURSI = (KURSI_NAYLA[0], KURSI_NAYLA[1], z_duduk_nayla)
    ARGA_REBAH = (-1.45, 1.55, 0.2)
    ARGA_SILA = (-1.45, 1.05, 0.06 - 0.3 * SKALA["arga"])
    tangan_gelas = (-55, 0, 6)       # lengan kanan Abah memegang gelas di depan dada
    tangan_raba = (-18, 52, 0)       # lengan kiri Abah meraba meja di samping kiri
    BUNDA_PINTU = (0.47, 3.9, 0)
    BUNDA_RUANG = (0.45, 1.95, 0)
    rz_arga_abah = arah_ke(ARGA_SILA, SOFA_ABAH)
    rz_arga_nayla = arah_ke(ARGA_SILA, KURSI_NAYLA)
    rz_nayla_arga = arah_ke(KURSI_NAYLA, ARGA_SILA)

    # ===== awal: semua di tempat (shot 1a-9a)
    mode_kaki("abah", 1, "kursi")
    pose(abah, 1, lok=ABAH_SOFA, rot=(0, 0, 4), pinggul=(-6, 0, 0), badan=(0, 0, 0), kepala=(4, 0, 0), L=(0, 0, 0), Rk=tangan_gelas)
    pose(arga, 1, lok=ARGA_REBAH, rot=(90, 0, 0), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(-58, 0, 0), L=(-150, 0, 18), Rk=(-150, 0, -18))
    mode_kaki("nayla", 1, "kursi")
    pose(nayla, 1, lok=NAYLA_KURSI, rot=(0, 0, -10), pinggul=(0, 0, 0), badan=(6, 0, 0), kepala=(22, 0, 6), L=(-62, 0, 12), Rk=(-62, 0, -12))
    pose(bunda, 1, lok=(0.6, 4.3, 0), rot=(0, 0, 0), kepala=(0, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(abah, 1, "senang", "senyum")
    G.ekspresi(arga, 1, "buka", "senyum")
    G.ekspresi(nayla, 1, "senang", "senyum")
    G.ekspresi(bunda, 1, "buka", "diam")
    # Arga menekan tombol game: tangan naik turun kecil
    for f in range(1, S["10a"][0], 10):
        G.lengan(arga, "R", f, (-150 + (4 if (f // 10) % 2 else 0), 0, -18))
    # Nayla main HP di meja (tangan di atas meja), kepala menunduk

    # 2a Abah duduk manis: kepala sedikit miring senang
    f0, f1 = S["2a"]
    G.miring(abah, f0, 0)
    G.miring(abah, f0 + 20, -6)
    G.miring(abah, f1, -4)
    # 2b gelas: Abah menyesap sedikit
    f0, f1 = S["2b"]
    gerak(abah, f0 + 6, f0 + 18, Rk=(-80, 0, 14))
    gerak(abah, f0 + 30, f0 + 40, Rk=tangan_gelas)
    # 2c mata ke TV
    f0, f1 = S["2c"]
    G.ekspresi(abah, f0, "buka", "senyum")
    # 4 meraba meja tanpa menoleh
    f0, f1 = S["4"]
    gerak(abah, f0 + 4, f0 + 20, L=tangan_raba, badan=(0, -8, 0))
    for k in range(3):
        a = f0 + 22 + k * 12
        gerak(abah, a, a + 6, L=(-10, 56, 6))
        gerak(abah, a + 6, a + 12, L=(-24, 50, -4))
    G.ekspresi(abah, f0, "buka", "diam")
    # 5 kosong: tangan menepuk
    f0, f1 = S["5"]
    gerak(abah, f0, f0 + 6, L=(-12, 55, 2))
    gerak(abah, f0 + 6, f0 + 10, L=(-22, 51, 0))
    # 6 kotak remot (tangan diam)
    # 7a mata melirik ke kiri
    f0, f1 = S["7a"]
    G.ekspresi(abah, f0, "lirik_kiri", "diam")
    G.ekspresi(abah, f0 + 18, "curiga", "miring")
    # 7b meraba lebih pelan
    f0, f1 = S["7b"]
    gerak(abah, f0, f0 + 16, L=(-8, 57, 8))
    gerak(abah, f0 + 16, f1, L=(-26, 52, -8))
    # 8 tetap kosong: wajah datar
    f0, f1 = S["8"]
    G.ekspresi(abah, f0, "curiga", "diam")
    # 9a melirik ke Arga di karpet (ke kanan bawah)
    f0, f1 = S["9a"]
    gerak(abah, f0, f0 + 4, L=(0, 0, 0), badan=(0, 0, 0))
    G.toleh(abah, f0 + 6, f0 + 20, 0, 14, angguk=(4, 18))
    G.ekspresi(abah, f0 + 6, "lirik_kanan", "diam")
    G.ekspresi(abah, f0 + 24, "curiga", "cemberut")
    # 9b Arga asyik main game
    f0, f1 = S["9b"]
    G.ekspresi(arga, f0, "senang", "senyum")

    # ===== 10a Arga langsung duduk dan angkat tangan
    f0, f1 = S["10a"]
    G.ekspresi(arga, f0 + 2, "kaget", "o")
    pose(arga, f0, lok=ARGA_REBAH, rot=(90, 0, 0), kepala=(-58, 0, 0))
    gerak(arga, f0 + 2, f0 + 9, lok=ARGA_SILA, rot=(0, 0, rz_arga_abah), kepala=(-12, 0, 0), L=(-170, 20, 0), Rk=(-170, -20, 0))
    mode_kaki("arga", f0 + 6, "sila")
    G.toleh(abah, f0, f0 + 1, 14, 14, angguk=(18, 18))
    # tangan bergoyang sedikit di atas
    for k in range(4):
        a = f0 + 12 + k * 8
        gerak(arga, a, a + 4, L=(-176, 26, 0), Rk=(-176, -26, 0))
        gerak(arga, a + 4, a + 8, L=(-168, 18, 0), Rk=(-168, -18, 0))
    # 10b "Bukan aku, Bah!"
    f0, f1 = S["10b"]
    G.bicara(arga, f0 + 1, f0 + 26, acak=1, tutup="cemberut")
    G.ekspresi(arga, f0, "kaget", None)
    gerak(arga, f0 + 2, f0 + 8, kepala=(-12, 0, -8))
    gerak(arga, f0 + 14, f0 + 20, kepala=(-12, 0, 8))
    gerak(arga, f0 + 24, f1, L=(-150, 20, 0), Rk=(-150, -20, 0), kepala=(-8, 0, 0))

    # ===== 11 Nayla menunjuk Arga sambil menahan tawa
    f0, f1 = S["11a"]
    pose(nayla, f0, rot=(0, 0, -30), kepala=(4, 0, -16), badan=(0, 0, 0), L=(-62, 0, 12), Rk=(-62, 0, -12))
    gerak(nayla, f0 + 10, f0 + 22, Rk=(-92, 0, -22), kepala=(2, 0, -24))
    G.ekspresi(nayla, f0, "buka", "diam")
    G.ekspresi(nayla, f0 + 14, "senang", "miring")
    f0, f1 = S["11b"]
    G.ekspresi(nayla, f0, "senang", "miring")
    for k in range(5):  # bahu bergetar menahan tawa
        a = f0 + 4 + k * 8
        gerak(nayla, a, a + 4, badan=(4, 0, 2), kepala=(6, 4, -24))
        gerak(nayla, a + 4, a + 8, badan=(0, 0, -2), kepala=(2, -3, -24))
    gerak(nayla, f0 + 44, f1, L=(-75, 0, 30))
    G.ekspresi(nayla, f0 + 30, "tutup", "lebar")
    G.ekspresi(nayla, f0 + 36, "senang", "miring")

    # ===== 12 Arga balas menunjuk
    f0, f1 = S["12a"]
    pose(arga, f0, lok=ARGA_SILA, rot=(0, 0, rz_arga_abah), kepala=(-6, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    gerak(arga, f0 + 4, f0 + 16, rz=rz_arga_nayla, Rk=(-96, 0, 4), kepala=(-4, 0, 0))
    G.ekspresi(arga, f0, "curiga", "cemberut")
    f0, f1 = S["12b"]
    G.bicara(arga, f0 + 3, f1 - 4, acak=2, tutup="cemberut")
    G.ekspresi(arga, f0, "curiga", None)
    for k in range(3):
        a = f0 + 6 + k * 14
        gerak(arga, a, a + 5, Rk=(-104, 0, 4))
        gerak(arga, a + 5, a + 10, Rk=(-94, 0, 4))
    # ===== 13 Nayla membalas
    f0, f1 = S["13a"]
    pose(nayla, f0, rot=(0, 0, -30), kepala=(2, 0, -24), Rk=(-92, 0, -22), L=(-75, 0, 30))
    G.bicara(nayla, f0 + 2, f0 + 50, acak=3, tutup="cemberut")
    G.ekspresi(nayla, f0, "curiga", None)
    for k in range(3):
        a = f0 + 4 + k * 14
        gerak(nayla, a, a + 5, Rk=(-100, 0, -24))
        gerak(nayla, a + 5, a + 10, Rk=(-90, 0, -20))
    # ===== 14 saling tunjuk makin cepat
    f0, f1 = S["14a"]
    a = f0
    jeda = 9
    tukar = 0
    while a < S["14d"][1] - 2:
        for t, dasar in ((arga, (-96, 0, 4)), (nayla, (-92, 0, -22))):
            gerak(t, a, a + max(2, jeda // 2), Rk=(dasar[0] - 12, dasar[1], dasar[2] + (8 if tukar else -8)))
            gerak(t, a + max(2, jeda // 2), a + jeda, Rk=dasar)
        tukar = 1 - tukar
        a += jeda
        jeda = max(4, jeda - 1)
    G.ekspresi(arga, f0, "curiga", "cemberut")
    G.ekspresi(nayla, f0, "curiga", "cemberut")
    G.bicara(arga, S["14b"][0], S["14b"][1], acak=4, tutup="cemberut")
    G.bicara(nayla, S["14c"][0], S["14c"][1], acak=5, tutup="cemberut")
    G.bicara(arga, S["14d"][0], S["14d"][1], acak=6, tutup="cemberut")

    # ===== 15 Bunda keluar dari dapur membawa sendok sayur
    f0, f1 = S["15a"]
    pose(bunda, f0 - 1, lok=BUNDA_PINTU, rot=(0, 0, 0), kepala=(0, 0, 0), L=(-50, 0, 10), Rk=(0, 0, 0))
    _jalan(bunda, f0 + 2, S["15b"][0] + 12, BUNDA_PINTU, BUNDA_RUANG, langkah=10)
    G.ekspresi(bunda, f0, "buka", "diam")
    f0, f1 = S["15b"]
    gerak(bunda, f0 + 14, f0 + 24, L=(-70, 0, 10))
    # ===== 16 Arga dan Nayla membeku, menoleh ke Bunda
    f0, f1 = S["16"]
    pose(arga, f0, rz=rz_arga_nayla, Rk=(-96, 0, 4))
    pose(nayla, f0, rot=(0, 0, -30), Rk=(-92, 0, -22))
    G.toleh(arga, f0 + 2, f0 + 8, 0, -38, angguk=(-4, -6))
    G.toleh(nayla, f0 + 2, f0 + 8, -24, 12, angguk=(2, 4))
    G.ekspresi(arga, f0 + 2, "kaget", "o")
    G.ekspresi(nayla, f0 + 2, "kaget", "o")
    G.ekspresi(abah, f0, "kaget", "diam")
    pose(abah, f0, kepala=(4, 0, 30))
    # ===== 17 Bunda bertanya pelan
    f0, f1 = S["17a"]
    pose(bunda, f0, lok=BUNDA_RUANG, rot=(0, 0, -20), kepala=(6, 0, 0), L=(-70, 0, 10), Rk=(-30, 0, -45))
    G.bicara(bunda, f0 + 2, f0 + 40, acak=7, tutup="diam")
    G.ekspresi(bunda, f0, "curiga", None)
    G.toleh(bunda, f0 + 10, f0 + 36, -10, 14, angguk=(6, 8))
    f0, f1 = S["17b"]
    G.ekspresi(bunda, f0, "curiga", "diam")
    G.miring(bunda, f0, 0)
    G.miring(bunda, f0 + 14, 7)
    # ===== 18 tidak ada yang menjawab
    f0, f1 = S["18"]
    pose(arga, f0, Rk=(-20, 0, 0), L=(-20, 0, 0), kepala=(14, 0, 30))
    pose(nayla, f0, Rk=(-62, 0, -12), L=(-62, 0, 12), kepala=(20, 0, 30))
    pose(abah, f0, kepala=(-6, 0, -4))
    G.ekspresi(arga, f0, "lirik_kiri", "miring")
    G.ekspresi(nayla, f0, "lirik_kanan", "miring")
    G.ekspresi(abah, f0, "lirik_kiri", "diam")
    G.ekspresi(bunda, f0, "curiga", "diam")
    G.toleh(bunda, f0, f0 + 20, 14, -30, angguk=(8, 6))

    # ===== 20 Abah berdiri: "Oke. Semua cari."
    f0, f1 = S["20a"]
    ABAH_BERDIRI = (SOFA_ABAH[0] + 0.05, 1.92, 0)
    pose(abah, f0, lok=ABAH_SOFA, rot=(0, 0, 0), pinggul=(-6, 0, 0), kepala=(0, 0, 0), L=(0, 0, 0), Rk=tangan_gelas)
    G.ekspresi(abah, f0, "curiga", "cemberut")
    gerak(abah, f0 + 2, f0 + 10, pinggul=(24, 0, 0), kepala=(-20, 0, 0), L=(-30, 10, 0), Rk=(-30, -10, 0))
    gerak(abah, f0 + 10, f0 + 22, lok=ABAH_BERDIRI, pinggul=(0, 0, 0), kepala=(-4, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    mode_kaki("abah", f0 + 14, "berdiri")
    f0, f1 = S["20b"]
    pose(abah, f0, lok=ABAH_BERDIRI, rz=0, kepala=(-4, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    G.bicara(abah, f0 + 2, f0 + 12, acak=8, tutup="diam")
    G.bicara(abah, f0 + 14, f0 + 36, acak=9, tutup="cemberut")
    gerak(abah, f0 + 12, f0 + 20, Rk=(-120, 0, -10), kepala=(-8, 0, 0))
    G.ekspresi(abah, f0, "curiga", None)
    # Arga, Nayla, Bunda tegang mendengar
    G.ekspresi(arga, f0, "kaget", "diam")
    G.ekspresi(nayla, f0, "kaget", "diam")

    # ===== 21 Arga mengangkat bantal satu per satu
    f0, f1 = S["21"]
    ARGA_SOFA = (-1.8, 1.72, 0)
    mode_kaki("arga", f0, "berdiri")
    pose(arga, f0, lok=ARGA_SOFA, rot=(0, 0, 180), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(8, 0, 0), L=(-40, 0, 0), Rk=(-40, 0, 0))
    pose(abah, f0, lok=(-2.4, -1.5, 0), rz=0, L=(0, 0, 0), Rk=(0, 0, 0), kepala=(0, 0, 0))
    G.ekspresi(arga, f0, "curiga", "cemberut")
    gx, gy = latar.KERANJANG
    pose(bunda, f0, lok=(gx - 0.62, gy, 0), rz=90, pinggul=(18, 0, 0), kepala=(16, 0, 0), L=(-50, 0, 0), Rk=(-50, 0, 0))
    sx, sy = latar.SOFA_X, latar.SOFA_Y
    bantal = L["bantal"]
    jatuh = [(-2.9, 1.55, 0.08, 70), (-1.0, 1.25, 0.08, -30), (-0.55, 2.0, 0.08, 120)]
    mulai = _BANTAL
    for i, ob in enumerate(bantal):
        a = mulai[i]
        x0 = ob.location.copy()
        r0 = ob.rotation_euler.copy()
        G.geser(ob, 1, tuple(x0))
        G.putar(ob, 1, tuple(math.degrees(v) for v in r0))
        G.geser(ob, a, tuple(x0))
        G.putar(ob, a, tuple(math.degrees(v) for v in r0))
        G.geser(ob, a + 6, (x0.x * 0.6 + ARGA_SOFA[0] * 0.4, sy - 0.35, 1.45))
        G.putar(ob, a + 6, (-60, 10, 0))
        jx, jy, jz, jr = jatuh[i]
        G.geser(ob, a + 14, (jx, jy, jz + 0.16))
        G.putar(ob, a + 14, (-90, 0, jr))
        G.geser(ob, a + 16, (jx, jy, jz))
        rz_badan = (-25, 0, 25)[i]
        gerak(arga, a - 4, a, badan=(0, 0, rz_badan), L=(-80, 0, 0), Rk=(-80, 0, 0))
        gerak(arga, a, a + 6, L=(-165, 0, 0), Rk=(-165, 0, 0), kepala=(-14, 0, 0))
        gerak(arga, a + 6, a + 12, L=(-60, 0, 0), Rk=(-60, 0, 0), kepala=(6, 0, 0))
    gerak(arga, S["21"][1] - 8, S["21"][1], badan=(0, 0, 0))
    KEJADIAN["bantal"] = [m + 6 for m in mulai]
    KEJADIAN["bantal_jatuh"] = [m + 16 for m in mulai]

    # ===== 22 Nayla merangkak lalu mengintip kolong dengan senter HP
    f0, f1 = S["22a"]
    mode_kaki("nayla", f0, "berdiri")
    pose(nayla, f0, lok=(-0.7, 0.75, -0.03), rot=(0, 0, 160), pinggul=(0, 0, 0), badan=(78, 0, 0), kepala=(-62, 0, 0),
         L=(-90, 0, 0), Rk=(-90, 0, 0))
    G.ekspresi(nayla, f0, "curiga", "diam")
    a = f0
    pos = Vector((-0.7, 0.75, -0.03))
    tuju = Vector((-1.35, 1.55, -0.03))
    langkah = 6
    for k in range(langkah):
        p = pos.lerp(tuju, (k + 1) / langkah)
        b = a + (f1 - f0) // langkah
        gerak(nayla, a, b, lok=tuple(p), L=(-90 + (14 if k % 2 else -14), 0, 0), Rk=(-90 - (14 if k % 2 else -14), 0, 0))
        a = b
    pose(arga, f0, lok=(-2.55, 1.6, 0), rot=(0, 0, 150), badan=(0, 0, 0), kepala=(10, 0, 0), L=(-40, 0, 0), Rk=(-120, 0, -20))
    G.ekspresi(arga, f0, "curiga", "cemberut")
    f0, f1 = S["22b"]
    # tengkurap, kepala ke arah sofa (+y), wajah terangkat
    pose(nayla, f0, lok=(-1.45, 0.7, 0.17), rot=(90, 0, 180), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(-72, 0, 0),
         L=(-160, 0, 12), Rk=(-160, 0, -12))
    G.ekspresi(nayla, f0, "curiga", "diam")
    G.toleh(nayla, f0 + 4, f1, -10, 10, angguk=(-72, -70))
    for k, (kode, mata) in enumerate((("23a", "kaget"), ("23b", "curiga"), ("23c", "senang"))):
        a, b = S[kode]
        pose(nayla, a, kepala=(-72, 0, (-6, 4, 0)[k]))
        G.ekspresi(nayla, a, mata, ("o", "cemberut", "miring")[k])

    # ===== 24 Abah membuka laci, lemari, tas sekolah
    f0, f1 = S["24a"]
    bx, by = latar.BUFET
    pose(abah, f0, lok=(bx - 0.55, by + 0.85, 0), rz=0, pinggul=(18, 0, 0), kepala=(16, 0, 0), L=(-40, 0, 0), Rk=(-40, 0, 0))
    G.ekspresi(abah, f0, "curiga", "cemberut")
    gerak(abah, f0 + 2, f0 + 10, L=(-70, 0, 8), Rk=(-70, 0, -8))
    laci = L["laci"][0]
    y0 = laci.location.y
    G.geser(laci, 1, (None, y0, None))
    G.geser(laci, f0 + 6, (None, y0, None))
    G.geser(laci, f0 + 14, (None, y0 + 0.34, None))
    gerak(abah, f0 + 6, f0 + 14, L=(-55, 0, 8), Rk=(-55, 0, -8))
    KEJADIAN["laci"] = f0 + 6
    f0, f1 = S["24b"]
    pose(abah, f0, lok=(bx + 0.6, by + 0.85, 0), rz=0, pinggul=(18, 0, 0), kepala=(16, 0, 0), L=(0, 0, 0), Rk=(-70, 0, 0))
    lem = L["lemari"]
    G.putar(lem, 1, (0, 0, 0))
    G.putar(lem, f0 + 2, (0, 0, 0))
    G.putar(lem, f0 + 9, (0, 0, -105))
    gerak(abah, f0 + 2, f0 + 9, Rk=(-60, 0, 40))
    KEJADIAN["lemari"] = f0 + 2
    f0, f1 = S["24c"]
    tx_, ty_ = L["tas"]
    pose(abah, f0, lok=(tx_, ty_ - 0.62, 0), rz=180, pinggul=(26, 0, 0), kepala=(24, 0, 0), L=(-70, 0, 6), Rk=(-70, 0, -6))
    tutup = L["tas_tutup"]
    G.putar(tutup, 1, (0, 0, 0))
    G.putar(tutup, f0 + 6, (0, 0, 0))
    G.putar(tutup, f0 + 14, (-115, 0, 0))
    gerak(abah, f0 + 6, f0 + 14, Rk=(-130, 0, -6))
    gerak(abah, f0 + 18, f0 + 30, L=(-85, 0, 10), Rk=(-85, 0, -10))
    KEJADIAN["tas"] = f0 + 6

    # ===== 25 Bunda memeriksa keranjang cucian
    f0, f1 = S["25"]
    gx, gy = latar.KERANJANG
    pose(bunda, f0, lok=(gx - 0.62, gy, 0), rz=90, pinggul=(22, 0, 0), kepala=(20, 0, 0), L=(-60, 0, 0), Rk=(-60, 0, 0))
    G.ekspresi(bunda, f0, "curiga", "diam")
    kaos = L["kaos_diangkat"]
    k0 = kaos.location.copy()
    G.geser(kaos, 1, tuple(k0))
    G.putar(kaos, 1, (0, 0, 90))
    G.geser(kaos, f0 + 8, tuple(k0))
    G.geser(kaos, f0 + 18, (gx - 0.2, gy, 1.05))
    G.putar(kaos, f0 + 8, (0, 0, 90))
    G.putar(kaos, f0 + 18, (0, 0, 90))
    gerak(bunda, f0 + 8, f0 + 18, pinggul=(4, 0, 0), kepala=(0, 0, 0), L=(-100, 0, 8), Rk=(-100, 0, -8))
    G.geser(kaos, f0 + 34, (gx - 0.2, gy, 1.05))
    G.geser(kaos, f0 + 44, (gx - 0.75, gy - 0.5, 0.03))
    G.putar(kaos, f0 + 44, (90, 0, 130))
    gerak(bunda, f0 + 34, f0 + 44, L=(-60, 0, 0), Rk=(-40, 0, -50), pinggul=(20, 0, 0))
    KEJADIAN["cucian"] = f0 + 8
    for i, ob in enumerate(L["cucian"]):
        G.geser(ob, 1, tuple(ob.location))
        G.geser(ob, f0 + 20 + i * 5, tuple(ob.location))
        G.geser(ob, f0 + 28 + i * 5, (ob.location.x - 0.3 - i * 0.2, ob.location.y - 0.35 + i * 0.15, 0.06))

    # ===== 26-27 rumah berantakan, sorak dari tetangga
    f0, f1 = S["26"]
    TEMPAT = {"abah": (-2.15, 0.55, 0), "arga": (-1.6, -0.15, 0), "nayla": (-0.9, 1.0, 0), "bunda": (-0.55, 0.15, 0)}
    mode_kaki("nayla", f0, "berdiri")
    pose(abah, f0, lok=TEMPAT["abah"], rz=-20, pinggul=(0, 0, 0), kepala=(10, 0, 0), L=(-20, 40, 60), Rk=(-20, -40, -60))
    pose(arga, f0, lok=TEMPAT["arga"], rot=(0, 0, 10), badan=(0, 0, 0), kepala=(14, 0, 0), L=(0, 0, 0), Rk=(-160, 0, -40))
    pose(nayla, f0, lok=TEMPAT["nayla"], rot=(0, 0, 30), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(16, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    pose(bunda, f0, lok=TEMPAT["bunda"], rz=-30, pinggul=(0, 0, 0), kepala=(10, 0, 0), L=(-30, 30, 50), Rk=(-30, -30, -50))
    for t in (abah, arga, nayla, bunda):
        G.ekspresi(t, f0, "sedih", "cemberut")
    f0, f1 = S["27b"]
    for i, (t, n) in enumerate(((abah, "abah"), (arga, "arga"), (nayla, "nayla"), (bunda, "bunda"))):
        a = f0 + 4 + i * 3
        gerak(t, a, a + 10, rz=-90 + (i - 1.5) * 6, kepala=(-2, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
        G.ekspresi(t, a + 4, "kaget", "o")
    f0, f1 = S["27c"]
    for k, (akar, lengan) in enumerate(L["tetangga"]):
        z0 = akar.location.z
        G.geser(akar, 1, (None, None, z0))
        for s, bahu in zip((-1, 1), lengan):
            G.putar(bahu, 1, (0, 0, 0))
            G.putar(bahu, f0 + k, (0, 0, 0))
            G.putar(bahu, f0 + 4 + k, (s * 160, 0, 0))
        for j in range(3):
            a = f0 + 2 + k + j * 8
            G.geser(akar, a, (None, None, z0))
            G.geser(akar, a + 4, (None, None, z0 + 0.22))
            G.geser(akar, a + 8, (None, None, z0))
    KEJADIAN["gol"] = F(74.45)

    # ===== 28 Abah menutup wajah dengan dua tangan (kembali ke sofa)
    f0, f1 = S["28"]
    mode_kaki("abah", f0, "kursi")
    pose(abah, f0, lok=ABAH_SOFA, rot=(0, 0, 0), pinggul=(-8, 0, 0), kepala=(4, 0, 0), L=(-40, 0, 0), Rk=(-40, 0, 0))
    gerak(abah, f0 + 3, f0 + 12, L=(-95, 0, 40), Rk=(-95, 0, -40), kepala=(40, 0, 0), pinggul=(10, 0, 0))
    G.ekspresi(abah, f0, "tutup", "cemberut")
    for k in range(3):  # kepala menggeleng pelan
        a = f0 + 16 + k * 12
        gerak(abah, a, a + 6, kepala=(40, 0, 7))
        gerak(abah, a + 6, a + 12, kepala=(40, 0, -7))

    # Bunda mulai berjalan ke arah dapur (keluar dari tengah ruangan)
    pose(bunda, f0, lok=(1.7, 1.05, 0), rz=arah_ke((1.7, 1.05), latar.KULKAS), pinggul=(0, 0, 0), kepala=(0, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    # ===== 29 Arga dan Nayla saling pandang, merasa bersalah
    f0, f1 = S["29a"]
    pose(arga, f0, lok=(-1.05, 0.9, 0), rot=(0, 0, 60), badan=(0, 0, 0), kepala=(-4, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    pose(nayla, f0, lok=(-0.15, 0.9, 0), rot=(0, 0, -60), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(8, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(arga, f0, "lirik_kanan", "diam")
    G.ekspresi(nayla, f0, "lirik_kiri", "diam")
    G.toleh(arga, f0 + 4, f0 + 14, -20, 0, angguk=(-4, -4))
    G.toleh(nayla, f0 + 8, f0 + 18, 20, 0, angguk=(8, 8))
    G.ekspresi(arga, f0 + 16, "sedih", "cemberut")
    G.ekspresi(nayla, f0 + 20, "sedih", "cemberut")
    f0, f1 = S["29b"]
    gerak(arga, f0, f0 + 10, kepala=(20, 0, 0), L=(-30, 0, 20), Rk=(-30, 0, -20))
    gerak(nayla, f0 + 2, f0 + 12, kepala=(24, 0, 0), L=(-30, 0, 20), Rk=(-30, 0, -20))
    G.ekspresi(arga, f0, "sedih", "cemberut")
    G.ekspresi(nayla, f0, "sedih", "cemberut")

    # ===== 30 Bunda menghela napas lalu membuka freezer
    f0, f1 = S["30a"]
    BUNDA_KULKAS = (kx_ := latar.KULKAS[0] - 0.05, 1.66, 0)
    pose(bunda, f0, lok=(2.45, 1.3, 0), rz=150, pinggul=(0, 0, 0), kepala=(0, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(bunda, f0, "buka", "diam")
    G.ekspresi(bunda, f0 + 6, "tutup", "o")
    gerak(bunda, f0 + 4, f0 + 14, kepala=(-14, 0, 0), pinggul=(-6, 0, 0), L=(0, 18, 0), Rk=(0, -18, 0))
    gerak(bunda, f0 + 14, f0 + 28, kepala=(10, 0, 0), pinggul=(4, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(bunda, f0 + 26, "sedih", "diam")
    f0, f1 = S["30b"]
    pose(bunda, f0, lok=BUNDA_KULKAS, rz=180, pinggul=(0, 0, 0), kepala=(-4, 0, 0), L=(0, 0, 0), Rk=(-20, 0, 0))
    G.ekspresi(bunda, f0, "buka", "diam")
    frz = L["freezer"]
    f_buka = f0 + 12
    G.putar(frz, 1, (0, 0, 0))
    G.putar(frz, f_buka, (0, 0, 0))
    gerak(bunda, f0 + 2, f_buka, Rk=(-75, 0, 18))
    G.putar(frz, f_buka + 10, (0, 0, 105))
    gerak(bunda, f_buka, f_buka + 10, Rk=(-60, 0, 60))
    gerak(bunda, f_buka + 14, f1, L=(-70, 0, -6), Rk=(-40, 0, 20), kepala=(-12, 0, 0))
    lf = L["titik_freezer"].data
    lf.energy = 0
    lf.keyframe_insert("energy", frame=f_buka)
    lf.energy = 40
    lf.keyframe_insert("energy", frame=f_buka + 3)
    KEJADIAN["kulkas_buka"] = f_buka
    # ===== 31 Bunda terdiam
    f0, f1 = S["31"]
    pose(bunda, f0, kepala=(-12, 0, 0))
    G.ekspresi(bunda, f0, "kaget", "diam")
    # ===== 33 Bunda mengangkat remot pelan, seperti barang bukti
    f0, f1 = S["33a"]
    pose(bunda, f0, lok=BUNDA_KULKAS, rz=180, kepala=(-12, 0, 0), L=(0, 0, 0), Rk=(-40, 0, 20))
    gerak(bunda, f0 + 2, f_ambil := f0 + 14, Rk=(-88, 0, 8))
    gerak(bunda, f_ambil, f1, Rk=(-120, 0, 10), kepala=(-20, 0, 0))
    G.ekspresi(bunda, f0, "kaget", "diam")
    f0, f1 = S["33b"]
    pose(bunda, f0, lok=(BUNDA_KULKAS[0] - 0.1, 1.5, 0), rz=180, kepala=(-16, 0, 0), Rk=(-125, 0, 10), L=(0, 0, 0))
    gerak(bunda, f0 + 2, f0 + 22, rz=250, kepala=(-6, 0, 0), Rk=(-135, 0, 0))
    G.ekspresi(bunda, f0, "curiga", "diam")

    # ===== 34-38 semua menoleh ke Abah
    ARGA_A = (0.15, 0.75, 0)
    NAYLA_A = (0.75, 0.05, 0)
    BUNDA_A = (BUNDA_KULKAS[0] - 0.1, 1.5, 0)
    f0, f1 = S["34"]
    rz_ab = arah_ke(ARGA_A, BUNDA_A)
    rz_an = arah_ke(ARGA_A, NAYLA_A)
    pose(arga, f0, lok=ARGA_A, rot=(0, 0, rz_ab), badan=(0, 0, 0), kepala=(-6, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    nz_b = arah_ke(NAYLA_A, BUNDA_A)
    pose(nayla, f0, lok=NAYLA_A, rot=(0, 0, nz_b), pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(-6, 0, 0), L=(0, 0, 0), Rk=(0, 0, 0))
    pose(bunda, f0, lok=BUNDA_A, rz=arah_ke(BUNDA_A, ARGA_A), kepala=(-6, 0, 0), Rk=(-135, 0, 0), L=(0, 0, 0))
    G.ekspresi(arga, f0, "kaget", "o")
    G.ekspresi(nayla, f0, "kaget", "o")
    gerak(arga, f0 + 8, f0 + 22, rz=(rz_ab + rz_an) / 2, kepala=(0, 0, (rz_an - rz_ab) / 2))
    G.ekspresi(arga, f0 + 20, "curiga", "diam")
    f0, f1 = S["35"]
    nz_a = arah_ke(NAYLA_A, SOFA_ABAH) + 360
    gerak(nayla, f0 + 4, f0 + 20, rz=(nz_b + nz_a) / 2, kepala=(0, 0, (nz_a - nz_b) / 2))
    G.ekspresi(nayla, f0 + 4, "lirik_kiri", "diam")
    G.ekspresi(nayla, f0 + 20, "curiga", "diam")
    # 36a Abah menatap gelasnya
    f0, f1 = S["36a"]
    pose(abah, f0, lok=ABAH_SOFA, rot=(0, 0, 0), pinggul=(-6, 0, 0), kepala=(10, 0, 0), L=(0, 0, 0), Rk=(-70, 0, 14))
    gerak(abah, f0 + 6, f0 + 26, kepala=(26, 0, 6), Rk=(-88, 0, 18))
    G.ekspresi(abah, f0, "buka", "diam")
    G.ekspresi(abah, f0 + 22, "curiga", "diam")
    # 36b kilas balik: Abah sendiri menaruh remot di freezer sambil mengambil es
    f0, f1 = S["36b"]
    mode_kaki("abah", f0, "berdiri")
    pose(abah, f0, lok=(latar.KULKAS[0] - 0.1, 1.62, 0), rot=(0, 0, 180), pinggul=(6, 0, 0), kepala=(-4, 0, 0),
         L=(-60, 0, -10), Rk=tangan_gelas)
    pose(bunda, f0, lok=(0.9, -1.5, 0))
    gerak(abah, f0 + 2, f0 + 14, L=(-92, 0, 6), kepala=(-12, 0, 0))
    gerak(abah, f0 + 18, f0 + 28, L=(-70, 0, -14))
    G.ekspresi(abah, f0, "senang", "senyum")
    G.ekspresi(abah, f0 + 20, "senang", "lebar")
    mode_kaki("abah", f1 + 1, "kursi")
    # 36c sadar
    f0, f1 = S["36c"]
    pose(abah, f0, lok=ABAH_SOFA, rot=(0, 0, 0), pinggul=(-6, 0, 0), kepala=(20, 0, 4), L=(0, 0, 0), Rk=(-88, 0, 18))
    pose(bunda, f0, lok=BUNDA_A, rz=arah_ke(BUNDA_A, SOFA_ABAH), kepala=(-6, 0, 0), Rk=(-135, 0, 0))
    gerak(abah, f0 + 2, f0 + 8, kepala=(-4, 0, 0))
    G.ekspresi(abah, f0 + 2, "kaget", "o")
    # 37 pelan-pelan semua menoleh ke Abah
    f0, f1 = S["37a"]
    pose(arga, f0, lok=ARGA_A, rz=(rz_ab + rz_an) / 2, kepala=(0, 0, 20))
    rz_a_abah = arah_ke(ARGA_A, SOFA_ABAH) % 360
    gerak(arga, f0 + 2, f0 + 24, rz=rz_a_abah, kepala=(-4, 0, 0))
    pose(nayla, f0, rot=(0, 0, nz_a), kepala=(-4, 0, 0))
    gerak(bunda, f0 + 6, f0 + 26, kepala=(-4, 0, 8))
    for t in (arga, nayla, bunda):
        G.ekspresi(t, f0 + 10, "curiga", "diam")
    f0, f1 = S["37b"]
    pose(abah, f0, kepala=(-2, 0, 0), Rk=(-80, 0, 16))
    G.ekspresi(abah, f0, "lirik_kanan", "miring")
    G.ekspresi(abah, f0 + 22, "lirik_kiri", "miring")
    keringat = ex["keringat"]
    G.geser(keringat, f0 + 20, (0.27, -0.2, 0.48))
    G.geser(keringat, f1 + 30, (0.27, -0.2, 0.36))
    # 38 senyum kecut
    f0, f1 = S["38"]
    G.ekspresi(abah, f0, "senang", "lebar")
    G.miring(abah, f0, 0)
    G.miring(abah, f0 + 6, 8)
    G.toleh(abah, f0, f0 + 6, 0, 4, angguk=(-2, 2))


def _jalan(t, fa, fb, dari, ke, langkah=10):
    """Berjalan lurus dari 'dari' ke 'ke' dengan badan naik-turun dan lengan berayun."""
    d = Vector(ke) - Vector(dari)
    rz = math.degrees(math.atan2(d.x, -d.y))
    pose(t, fa, lok=dari, rz=rz)
    n = max(1, (fb - fa) // langkah)
    for k in range(n):
        a = fa + k * langkah
        p = Vector(dari).lerp(Vector(ke), (k + 1) / n)
        sw = 18 if k % 2 else -18
        G.putar(t.bahu["R"], a + langkah // 2, (sw, 0, 0))
        G.kunci(t.pinggul, "location", a, t.pinggul.location.z, 2)
        G.kunci(t.pinggul, "location", a + langkah // 2, t.pinggul.location.z + 0.03, 2)
        G.kunci(t.pinggul, "location", a + langkah, t.pinggul.location.z, 2)
        G.putar(t.pinggul, a + langkah // 2, (0, (3 if k % 2 else -3), 0))
    t.akar.location = ke
    t.akar.keyframe_insert("location", frame=fb)
    t.akar.location = dari
    t.akar.keyframe_insert("location", frame=fa)
    for fc in G._fcurves(t.akar):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if fa <= kp.co.x <= fb:
                    kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- kamera
def _kamera(sc, L, kel):
    abah, bunda, nayla, arga = kel["abah"], kel["bunda"], kel["nayla"], kel["arga"]
    kams = {}

    def kam(kode, lok, sas, lensa=35, lok1=None, sas1=None, lensa1=None, fstop=4.0, fokus=None):
        f0, f1 = S[kode]
        k = R.Kamera(f"kam_{kode}", lok, sas, lensa, fstop=fstop, fokus=fokus)
        k.ke(f0, lok, sas, lensa)
        k.ke(f1, lok1 or lok, sas1 or sas, lensa1 or lensa)
        for fc in G._fcurves(k.ob) + G._fcurves(k.sasaran):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = "EASE_IN_OUT"
        R.potong(sc, f0, k)
        kams[kode] = k
        return k

    def kepala(t, kode, i=0):
        return tuple(_kepala(t, S[kode][0] + i))

    def dpn(t, kode, jarak, naik=0.0, samping=0.0, dz=0.0, i=0):
        return depan(t, S[kode][0] + i, jarak, naik, samping, dz)

    x0 = latar.LEBAR_X[0]
    mx, my, mz = latar.MEJA_KECIL
    kx, ky = latar.KULKAS
    bx, by = latar.BUFET
    jx, jy, jz = -1.8, latar.Y_BELAKANG - 0.03, 2.12

    # catatan: bingkai tegak, jadi lensa terasa lebih panjang; close-up wajah pakai jarak 1,6-1,9 m dari kepala
    kam("1a", (x0 - 6.2, -2.6, 1.1), (x0, 0.2, 1.6), 24, (x0 - 4.6, -1.4, 1.35), (x0, 0.25, 1.5), 28, fstop=8)
    kam("1b", (0.9, -2.3, 2.3), (-1.2, 1.6, 0.7), 18, (0.6, -2.3, 2.25), (-1.5, 1.7, 0.7), 18, fstop=8)
    a = kepala(abah, "2a")
    kam("2a", (a[0] + 0.6, a[1] - 2.6, 1.3), (a[0] + 0.1, a[1], 1.1), 32, (a[0] + 0.45, a[1] - 2.1, 1.35), (a[0] + 0.05, a[1], 1.15), 32)
    gelas = _posisi(bpy.data.objects["gelas_tangan_kopi"], S["2b"][0])
    kam("2b", (gelas.x + 0.45, gelas.y - 0.95, gelas.z + 0.2), (gelas.x, gelas.y, gelas.z + 0.12), 32,
        (gelas.x + 0.35, gelas.y - 0.8, gelas.z + 0.18), None, None, fstop=2.8, fokus=bpy.data.objects["gelas_tangan_kopi"])
    a = kepala(abah, "2c")
    kam("2c", (a[0] - 0.6, a[1] + 0.42, a[2] + 0.75), (bx, by, 1.0), 24, (a[0] - 0.55, a[1] + 0.4, a[2] + 0.7), (bx, by, 1.02), 26, fstop=5)
    kam("3a", (bx + 0.2, by + 1.25, 1.05), (bx, by, 1.0), 40, (bx + 0.1, by + 1.0, 1.0), (bx + 0.1, by, 0.95), 45, fstop=4)
    kam("3b", (jx + 0.05, jy - 0.85, jz - 0.05), (jx, jy, jz), 45, (jx + 0.03, jy - 0.7, jz - 0.03), (jx, jy, jz), 45, fstop=3)
    kam("4", (-3.3, 0.95, 1.35), (-2.85, 2.4, 0.85), 26, (-3.25, 1.05, 1.3), (-2.9, 2.4, 0.8), 26, fstop=5)
    kam("5", (mx - 0.45, my - 0.4, mz + 0.7), (mx + 0.02, my + 0.02, mz + 0.02), 30, (mx - 0.42, my - 0.36, mz + 0.65), None, None, fstop=4)
    kam("6", (mx - 0.42, my - 0.5, mz + 0.5), (mx + 0.1, my - 0.13, mz + 0.04), 34, (mx - 0.36, my - 0.44, mz + 0.45), None, None, fstop=3)
    lok, sas = dpn(abah, "7a", 1.9, 0.0, 0.3)
    kam("7a", lok, sas, 30)
    kam("7b", (-3.42, 1.55, 1.05), (-3.0, 2.42, 0.66), 30, (-3.4, 1.62, 1.02), (-3.0, 2.42, 0.66), 30, fstop=3)
    lok, sas = dpn(abah, "8", 1.75, -0.05, 0.0)
    kam("8", lok, sas, 30)
    a = kepala(abah, "9a")
    kam("9a", (a[0] + 1.1, a[1] - 1.7, a[2] + 0.35), (a[0], a[1], a[2] + 0.3), 30, (a[0] + 1.0, a[1] - 1.5, a[2] + 0.35), (a[0], a[1], a[2] + 0.3), 30, fstop=3)
    g = kepala(arga, "9b")
    kam("9b", (a[0] + 0.6, a[1] - 0.15, a[2] + 0.75), (g[0], g[1] + 0.3, 0.2), 26, (a[0] + 0.62, a[1] - 0.25, a[2] + 0.65), (g[0], g[1] + 0.2, 0.2), 28, fstop=4)
    g = kepala(arga, "10a", 12)
    kam("10a", (g[0] + 0.5, g[1] - 2.0, 1.0), (g[0], g[1], 0.6), 30, (g[0] + 0.45, g[1] - 1.8, 0.95), None, None)
    g = kepala(arga, "10b", 4)
    kam("10b", (-1.95, 2.05, 1.05), g, 22, (-1.92, 2.0, 1.02), None, None)
    n = kepala(nayla, "11a")
    kam("11a", (n[0] - 1.0, n[1] - 2.4, 1.6), (n[0] - 0.1, n[1], 1.0), 32, (n[0] - 0.85, n[1] - 2.1, 1.55), None, None)
    lok, sas = dpn(nayla, "11b", 1.7, 0.05, -0.2, i=20)
    kam("11b", lok, sas, 30)
    g = kepala(arga, "12a", 16)
    kam("12a", (g[0] - 0.75, g[1] - 0.85, g[2] + 0.55), (KURSI_NAYLA[0], KURSI_NAYLA[1], 1.1), 28, (g[0] - 0.7, g[1] - 0.8, g[2] + 0.5), None, None, fstop=5)
    lok, sas = dpn(arga, "12b", 1.6, 0.1, 0.25)
    kam("12b", lok, sas, 30)
    lok, sas = dpn(nayla, "13a", 1.7, 0.05, -0.25)
    kam("13a", lok, sas, 30)
    kam("13b", (-1.2, -0.3, 0.5), (-1.42, 0.28, 0.05), 30, (-1.22, -0.22, 0.46), None, None, fstop=3)
    kam("14a", (0.2, -1.6, 1.7), (0.1, 1.7, 0.8), 22, (0.15, -1.35, 1.65), None, None, fstop=6)
    lok, sas = dpn(arga, "14b", 1.3, 0.05, 0.0)
    kam("14b", lok, sas, 32)
    lok, sas = dpn(nayla, "14c", 1.4, 0.05, 0.0)
    kam("14c", lok, sas, 32)
    lok, sas = dpn(arga, "14d", 1.15, 0.05, 0.1)
    kam("14d", lok, sas, 32)
    kam("15a", (0.2, 0.0, 1.2), (0.47, 3.2, 1.1), 30, (0.25, 0.2, 1.15), (0.46, 2.4, 1.05), 30, fstop=5)
    sendok = _posisi(bpy.data.objects["sendok_sayur_mangkuk"], S["15b"][0] + 20)
    kam("15b", (sendok.x + 0.55, sendok.y - 1.15, sendok.z + 0.15), (sendok.x - 0.1, sendok.y, sendok.z + 0.15), 30, (sendok.x + 0.45, sendok.y - 1.0, sendok.z + 0.12), None, None, fstop=3,
        fokus=bpy.data.objects["sendok_sayur_mangkuk"])
    g = kepala(arga, "16")
    kam("16", (0.8, -0.6, 1.1), (-0.0, 1.6, 0.9), 26, (0.75, -0.45, 1.08), None, None, fstop=5)
    b = kepala(bunda, "17a")
    kam("17a", (b[0] - 0.5, b[1] - 2.0, 0.7), (b[0], b[1], b[2] + 0.1), 28, (b[0] - 0.45, b[1] - 1.8, 0.72), None, None)
    lok, sas = dpn(bunda, "17b", 1.75, 0.05, -0.15)
    kam("17b", lok, sas, 30)
    kam("18", (1.6, -2.1, 2.5), (-0.6, 1.4, 0.6), 20, (1.5, -2.0, 2.45), None, None, fstop=8)
    kam("19", (jx - 0.02, jy - 0.55, jz), (jx, jy, jz), 55, (jx - 0.02, jy - 0.45, jz), None, None, fstop=3)
    a = kepala(abah, "20a")
    kam("20a", (a[0] + 0.9, a[1] - 2.8, 0.55), (a[0], a[1] - 0.2, 1.15), 26, (a[0] + 0.8, a[1] - 2.6, 0.55), (a[0] + 0.05, a[1] - 0.45, 1.4), 26)
    a = kepala(abah, "20b")
    kam("20b", (a[0] - 0.45, a[1] - 2.3, 0.75), (a[0], a[1], a[2] + 0.2), 26, (a[0] - 0.4, a[1] - 2.0, 0.78), None, None)
    kam("21", (-1.0, 0.25, 1.35), (-1.8, 2.3, 0.95), 26, (-1.05, 0.35, 1.32), None, None, fstop=5)
    kam("22a", (-0.15, -0.2, 0.55), (-1.0, 1.3, 0.35), 28, (-0.25, 0.0, 0.5), (-1.25, 1.6, 0.35), 28, fstop=4)
    kam("22b", (-1.42, 2.88, 0.08), (-1.45, 1.9, 0.3), 20, (-1.4, 2.85, 0.08), None, None, fstop=4)
    sx, sy = latar.SOFA_X, latar.SOFA_Y
    kel_p = Vector((sx + 0.35, sy - 0.25, 0.02))
    kam("23a", (kel_p.x + 0.12, kel_p.y + 0.4, 0.12), tuple(kel_p), 32, (kel_p.x + 0.08, kel_p.y + 0.34, 0.11), None, None, fstop=2.8)
    kau = Vector((sx - 0.1, sy - 0.2, 0.02))
    kam("23b", (kau.x + 0.16, kau.y + 0.42, 0.13), tuple(kau), 32, (kau.x + 0.13, kau.y + 0.37, 0.12), None, None, fstop=2.8)
    kr = Vector((sx - 0.62, sy - 0.22, 0.01))
    kam("23c", (kr.x - 0.08, kr.y + 0.4, 0.13), tuple(kr), 32, (kr.x - 0.06, kr.y + 0.34, 0.12), None, None, fstop=2.8)
    kam("24a", (-0.6, -0.35, 1.45), (-2.3, -1.95, 0.75), 24, (-0.7, -0.45, 1.4), None, None)
    kam("24b", (-3.1, -0.35, 1.45), (-1.0, -1.95, 0.75), 24, (-3.0, -0.45, 1.4), None, None)
    tx_, ty_ = L["tas"]
    kam("24c", (-1.6, 1.0, 1.5), (tx_, ty_ - 0.2, 0.7), 22, (-1.55, 1.05, 1.48), None, None)
    gx, gy = latar.KERANJANG
    kam("25", (3.4, -2.1, 1.7), (gx - 0.4, gy, 0.75), 22, (3.35, -2.0, 1.68), None, None)
    kam("26", (1.9, -2.2, 2.6), (-1.0, 1.0, 0.4), 18, (1.8, -2.15, 2.55), (-1.1, 1.0, 0.4), 18, fstop=8)
    jy0, jy1, jz0, jz1 = latar.JENDELA
    kam("27a", (x0 - 2.8, 1.6, 1.5), (x0 - 6.6, -0.2, 1.5), 26, (x0 - 3.0, 1.5, 1.5), None, None, fstop=6)
    kam("27b", (x0 - 0.7, (jy0 + jy1) / 2 + 0.36, 1.45), (-1.4, 0.4, 1.1), 26, (x0 - 0.6, (jy0 + jy1) / 2 + 0.38, 1.45), None, None, fstop=6)
    k27 = kam("27c", (x0 + 0.4, (jy0 + jy1) / 2 - 0.12, 1.5), (x0 - 6.6, -0.4, 1.5), 40, None, None, None, fstop=8)
    rnd = random.Random(27)
    f0, f1 = S["27c"]
    for f in range(f0, f1 + 1, 2):
        kuat = 0.03 if f < f0 + 16 else 0.012
        k27.ke(f, (x0 + 0.4 + rnd.uniform(-kuat, kuat), (jy0 + jy1) / 2 - 0.12 + rnd.uniform(-kuat, kuat), 1.5 + rnd.uniform(-kuat, kuat)))
    a = kepala(abah, "28")
    kam("28", (a[0] + 0.4, a[1] - 2.5, 1.4), (a[0], a[1], a[2] + 0.2), 28, (a[0] + 0.35, a[1] - 2.2, 1.4), None, None)
    kam("29a", (-0.6, -0.9, 1.3), (-0.6, 0.9, 0.95), 24, (-0.6, -0.8, 1.28), None, None)
    kam("29b", (0.1, -0.25, 1.35), kepala(arga, "29b"), 28, (0.06, -0.2, 1.34), None, None, fstop=3)
    b = kepala(bunda, "30a")
    kam("30a", (3.25, 2.15, 1.6), (b[0], b[1], b[2]), 24, (3.22, 2.12, 1.58), None, None)
    kam("30b", (1.5, 0.75, 1.6), (2.95, 2.3, 1.35), 24, (1.55, 0.85, 1.58), None, None, fstop=5)
    b = kepala(bunda, "31")
    kam("31", (kx - 0.12, ky - 0.05, 1.45), (b[0], b[1], b[2] + 0.25), 16, (kx - 0.12, ky - 0.08, 1.45), None, None, fstop=4)
    kam("32a", (kx - 0.1, ky - 0.55, 1.5), (kx - 0.12, ky + 0.02, 1.3), 30, (kx - 0.08, ky - 0.48, 1.48), None, None, fstop=3.5)
    kam("32b", (kx - 0.05, ky - 0.5, 1.48), (kx - 0.12, ky + 0.0, 1.29), 30, (kx + 0.08, ky - 0.45, 1.46), (kx + 0.17, ky - 0.02, 1.28), 34, fstop=3.5)
    rb = bpy.data.objects["remot_beku"]
    kam("32c", (kx + 0.22, ky - 0.36, 1.46), (kx + 0.17, ky - 0.02, 1.28), 38, (kx + 0.21, ky - 0.32, 1.44), None, None, fstop=3.5, fokus=rb)
    kam("33a", (1.4, 2.4, 1.55), (2.85, 1.9, 1.45), 26, (1.45, 2.35, 1.6), (2.85, 1.9, 1.6), 26)
    rbd = bpy.data.objects["remot_bunda"]
    p = _posisi(rbd, S["33b"][0] + 24)
    kam("33b", (1.5, 2.8, 1.35), tuple(p), 26, (1.55, 2.7, 1.35), None, None, fokus=rbd)
    lok, sas = dpn(arga, "34", 1.6, 0.1, 0.0)
    kam("34", lok, sas, 28)
    n = kepala(nayla, "35")
    kam("35", (-0.85, 0.1, 1.3), (n[0], n[1], n[2] + 0.25), 30, (-0.75, 0.1, 1.3), None, None)
    gl = bpy.data.objects["gelas_tangan_kopi"]
    p = _posisi(gl, S["36a"][0] + 26)
    a = kepala(abah, "36a", 26)
    kam("36a", (p.x + 0.7, p.y - 1.25, p.z + 0.3), (p.x * 0.5 + a[0] * 0.5, p.y * 0.5 + a[1] * 0.5, p.z * 0.5 + (a[2] + 0.3) * 0.5), 30,
        (p.x + 0.6, p.y - 1.1, p.z + 0.3), None, None, fstop=3, fokus=gl)
    a = kepala(abah, "36b")
    kam("36b", (kx - 0.05, ky + 0.12, 1.45), (a[0], a[1], a[2] + 0.1), 16, (kx - 0.05, ky + 0.1, 1.45), None, None, fstop=6)
    lok, sas = dpn(abah, "36c", 1.9, 0.0, 0.0, i=8)
    kam("36c", lok, sas, 30, (lok[0] + (sas[0] - lok[0]) * 0.2, lok[1] + (sas[1] - lok[1]) * 0.2, lok[2]), None, None)
    a = kepala(abah, "37a")
    kam("37a", (a[0] - 0.35, a[1] + 0.38, a[2] + 1.15), (0.8, 0.7, 0.9), 22, (a[0] - 0.33, a[1] + 0.36, a[2] + 1.1), None, None, fstop=5)
    lok, sas = dpn(abah, "37b", 2.9, 0.0, -0.1)
    lok2, _ = dpn(abah, "37b", 1.8, 0.0, -0.05)
    kam("37b", lok, sas, 30, lok2, None, None)
    lok, sas = dpn(abah, "38", 1.7, 0.0, -0.1)
    kam("38", lok, sas, 30, (lok[0] * 0.95 + sas[0] * 0.05, lok[1] * 0.95 + sas[1] * 0.05, lok[2]), None, None)
    _SIMPAN["kamera"] = kams


def kamera_sampul(sc):
    """Kamera dan pose khusus sampul (bukan potongan adegan), framing dekat: wajah Abah yang panik
    berkeringat memenuhi layar, Bunda di belakangnya mengangkat remot beku dengan wajah curiga,
    lampu gantung ruang tamu terlihat di atas, latar buram."""
    kel = _SIMPAN["kel"]
    abah, bunda, nayla, arga = kel["abah"], kel["bunda"], kel["nayla"], kel["arga"]
    f = FRAME_SAMPUL
    ax, ay = -2.15, 2.0
    pose(abah, f, lok=(ax, ay, 0), rz=-12, pinggul=(-4, 0, 0), kepala=(-6, 0, 10),
         L=(-35, 0, 10), Rk=(-35, 0, -10))
    G.ekspresi(abah, f, "kaget", "o")
    pose(bunda, f, lok=(ax + 0.72, ay + 0.4, 0), rz=-28, pinggul=(0, 0, 0), kepala=(-4, 0, 14),
         L=(-20, 0, 0), Rk=(-130, 0, 30))
    G.ekspresi(bunda, f, "curiga", "diam")
    # anak-anak di belakang, kecil dan buram, ikut melirik
    pose(arga, f, lok=(ax - 0.85, ay + 1.5, 0), rz=-20, badan=(0, 0, 0), kepala=(-4, 0, -20), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(arga, f, "lirik_kanan", "cemberut")
    pose(nayla, f, lok=(ax + 1.5, ay + 1.6, 0), rz=-40, pinggul=(0, 0, 0), badan=(0, 0, 0), kepala=(-4, 0, -10), L=(0, 0, 0), Rk=(0, 0, 0))
    G.ekspresi(nayla, f, "lirik_kiri", "cemberut")
    for t in (abah, bunda, nayla, arga):
        G.terapkan(t)
    sc.frame_set(f)
    bpy.context.view_layer.update()
    # remot beku diangkat tegak di tangan Bunda, sisi tombol menghadap kamera
    rbd = bpy.data.objects["remot_bunda"]
    pos = rbd.matrix_world.translation.copy()
    rbd.animation_data_clear()
    rbd.parent = None
    rbd.location = (pos.x - 0.05, pos.y - 0.16, pos.z + 0.17)
    rbd.rotation_euler = (_r(-6), 0, _r(-18))
    rbd.scale = (1.4, 1.4, 1.4)
    h = _kepala(abah, f)
    k = R.Kamera("kam_sampul", (h.x + 0.3, h.y - 2.45, h.z - 0.3), (h.x + 0.3, h.y, h.z - 0.3), 28, fstop=2.2,
                 fokus=abah.kepala)
    sc.camera = k.ob
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    sc.frame_set(f)
    return k
