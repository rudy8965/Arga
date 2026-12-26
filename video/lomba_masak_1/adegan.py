"""Video "Aku Didaftarkan Lomba Masak Malam Tahun Baru, Padahal Masak Mi Saja Gosong" Bagian 1/3.

Nama Arga tertempel di papan pos ronda sebagai peserta nomor 7 lomba masak. Biaya daftar dibayar 30 koin lima
ratusan. Tersangka: Kak Nayla, Abah, Bunda (kompor Bunda tinggal satu tungku). Formulir ternyata bertulisan tangan
anak kecil, huruf R terbalik dan bintang di pojok: tulisan Arga sendiri. Bersambung.

Storyboard per baris ada di storyboard.md. Waktu shot dari waktu.py (sementara dari jumlah kata, nanti dari VO).
Latar (latar.py), tokoh baru (tokoh_baru.py), benda dan kamera di folder ini semuanya baru. Keluarga Arga dari
tokoh/keluarga_cerah dengan tokoh/wajah_ekspresif; gaya setara Kacaurus: arga/cahaya_terang di akhir bangun.

Versi ini: posisi, pose, ekspresi dan kamera per shot (untuk still dan pratinjau). Gerak jalan dan mulut sinkron
VO ditambahkan setelah VO per tokoh jadi.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

from arga import render as R, bahan as M, bentuk as B
from arga import ekspresi_wajah as EW, cahaya_lembut as CL, cahaya_terang as CT, prop_tulisan as PT
from arga import mulut_sinkron as MS
from arga.gerak import _fcurves
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE, wajah_hidup as WH, figuran as FG

from . import waktu as W
from . import latar as LT
from . import tokoh_baru as TB
from . import pakaian as PK
from . import vo_gabung as VG

r = math.radians
FPS = W.FPS
S = W.S
AKHIR = W.AKHIR
JAUH = (0.0, -200.0, -50.0)

# emosi saat bicara: mulut diatur mulut_sinkron selama kalimat terdengar, di luar itu mulut emosi ini
EW.EMOSI["bicara"] = ("buka", "biasa", "diam", 0.1)
EW.EMOSI["bicara_senang"] = ("senang", "naik", "senyum", 0.35)
EW.EMOSI["bicara_kaget"] = ("kaget", "naik", "kaget", 0.9)
EW.EMOSI["bicara_panik"] = ("kaget", "sedih", "gelombang", 0.6)
EW.EMOSI["bicara_curiga"] = ("curiga", "curiga", "miring", 0.0)
EW.EMOSI["bicara_ramah"] = ("buka", "naik", "senyum", 0.25)
EW.EMOSI.setdefault("kaku", ("buka", "naik", "gelombang", 0.45))
EW.EMOSI.setdefault("nyengir", ("senang", "naik", "tawa", 0.4))
EW.EMOSI.setdefault("tutup_hidung", ("sipit", "marah", "gelombang", -0.2))
EW.EMOSI.setdefault("bengong", ("kaget", "naik", "diam", 0.5))
EW.EMOSI.setdefault("sabar", ("sipit", "biasa", "senyum", 0.1))


def _konstan(ob):
    for fc in _fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def kunci_tampak(ob, rentang):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        for f0, f1 in rentang:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f0)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f1 + 1)
        _konstan(o)


def rentang(*kode):
    return [S[k] for k in kode]


# ------------------------------------------------------------------ blocking per shot
class Blok:
    """Posisi, arah, pose lengan dan kepala tokoh per shot (konstan sepanjang shot, berganti di potongan)."""

    def __init__(self, t, skala):
        self.t, self.skala = t, skala
        self.data = {}

    def di(self, kode, x, y, arah=0.0, z=0.0, kepala=(0, 0, 0), bahu_R=(0, 0, 0), bahu_L=(0, 0, 0), condong=0.0):
        self.data[kode] = (x, y, z, arah, kepala, bahu_R, bahu_L, condong)
        return self

    def tanam(self):
        t = self.t
        t.akar.scale = (self.skala,) * 3
        urut = [k for k, _, _ in W.SHOT]
        for kode in urut:
            f0, f1 = S[kode]
            if kode in self.data:
                x, y, z, arah, kepala, bR, bL, condong = self.data[kode]
                t.akar.location = (x, y, z)
                t.akar.rotation_euler = (0, 0, r(arah))
                t.kepala.rotation_euler = tuple(r(v) for v in kepala)
                t.bahu["R"].rotation_euler = tuple(r(v) for v in bR)
                t.bahu["L"].rotation_euler = tuple(r(v) for v in bL)
                t.badan.rotation_euler = (r(condong), 0, 0)
            else:
                t.akar.location = JAUH
            for ob, jalur in ((t.akar, "location"), (t.akar, "rotation_euler"),
                              (t.bahu["R"], "rotation_euler"), (t.bahu["L"], "rotation_euler"), (t.badan, "rotation_euler")):
                ob.keyframe_insert(jalur, frame=f0)
        for ob in (t.akar, t.bahu["R"], t.bahu["L"], t.badan):
            _konstan(ob)
        # kepala: arah dasar per shot + gerak hidup pelan (menoleh, mengangguk, miring) di dalam shot
        rnd0 = random.Random(t.nama + "kepala")
        fase = rnd0.uniform(0, 6.28)
        for kode in urut:
            f0, f1 = S[kode]
            dasar = self.data.get(kode, (0, 0, 0, 0, (0, 0, 0)))[4]
            titik = sorted(set(list(range(f0, f1 + 1, 6)) + [f1]))
            for f in titik:
                s_ = f / FPS
                t.kepala.rotation_euler = (r(dasar[0] + 3.0 * math.sin(s_ * 1.1 + fase)),
                                           r(dasar[1] + 2.0 * math.sin(s_ * 0.7 + fase * 1.3)),
                                           r(dasar[2] + 6.0 * math.sin(s_ * 0.45 + fase)))
                t.kepala.keyframe_insert("rotation_euler", frame=f)
            # potongan shot: arah baru langsung di frame pertama, tanpa meluncur dari shot sebelumnya
        for fc in _fcurves(t.kepala):
            if fc.data_path == "rotation_euler":
                for k in fc.keyframe_points:
                    k.interpolation = "BEZIER"
        # napas: badan mengembang pelan sepanjang video
        rnd = random.Random(t.nama)
        fase = rnd.uniform(0, 6.28)
        for f in range(1, AKHIR + 1, 10):
            t.badan.scale = (1.0, 1.0, 1.0 + 0.012 * math.sin(f / FPS * 1.7 + fase))
            t.badan.keyframe_insert("scale", frame=f)


def tangan(t, sisi="R"):
    return bpy.data.objects[f"{t.nama}_tangan_{sisi}"]


# ------------------------------------------------------------------ benda di tangan
def _plastik_sabun(kol):
    ob = B.kotak("plastik_sabun", (0.16, 0.08, 0.2), (0, 0, 0), 0.03, bahan=M.kaca("plastik", "#f4f8ff"), koleksi=kol)
    B.kotak("sabun_isi", (0.12, 0.05, 0.12), (0, 0, -0.03), 0.02, bahan=M.polos("sabun", "#3f8fd8", kilap=0.3), induk=ob, koleksi=kol)
    return ob


def _panci_gosong(kol):
    ob = B.silinder("panci_gosong_tangan", 0.13, 0.1, (0, 0, 0), bahan=M.polos("panci_gosong", "#2a2420", kasar=0.6), koleksi=kol, seg=24)
    B.silinder("mi_gosong", 0.12, 0.012, (0, 0, 0.045), bahan=M.polos("mi_gosong", "#181210", kasar=0.95), induk=ob, koleksi=kol, seg=24)
    B.kotak("gagang_panci", (0.2, 0.03, 0.025), (0.2, 0, 0.03), 0.01, bahan=M.polos("gagang_panci", "#1a1a1a"), induk=ob, koleksi=kol)
    asap = M.polos("asap_gosong", "#6f6a66", kasar=1.0)
    for i in range(4):
        B.bola(f"asap_gosong_{i}", 0.05 + i * 0.03, (0.02 * (i % 2), 0, 0.12 + i * 0.1), bahan=asap, induk=ob, koleksi=kol, seg=10)
    return ob


def _map_biru(kol):
    return B.kotak("map_biru", (0.26, 0.02, 0.34), (0, 0, 0), 0.01, bahan=M.polos("map_biru", "#3a7fd0", kasar=0.3, kilap=0.3), koleksi=kol)


def _koin_plastik(kol, folder):
    ob = B.kotak("plastik_koin", (0.16, 0.03, 0.2), (0, 0, 0), 0.02, bahan=M.kaca("plastik_koin", "#f4f8ff"), koleksi=kol)
    emas = M.polos("koin", "#d8b45a", kasar=0.3, kilap=0.7)
    rnd = random.Random(30)
    for i in range(30):
        k = B.silinder(f"koin_{i}", 0.022, 0.004, (rnd.uniform(-0.06, 0.06), rnd.uniform(-0.008, 0.008), rnd.uniform(-0.09, 0.02)),
                       bahan=emas, induk=ob, koleksi=kol, seg=14)
        k.rotation_euler = (r(90 + rnd.uniform(-30, 30)), r(rnd.uniform(0, 90)), 0)
    PT.kertas("label_koin", "Rp15.000", folder / "prop", kol, lokasi=(0, -0.018, 0.07), rotasi=(0, 0, 0), induk=ob,
              lebar=0.12, tinggi=0.045, garis_buku=False, warna_kertas="#fff8d8", tinta="#c0262a")
    return ob


def _hp(kol, nama="hp_nayla", warna="#6a4aa8"):
    ob = B.kotak(nama, (0.08, 0.012, 0.16), (0, 0, 0), 0.01, bahan=M.polos(f"{nama}_badan", warna, kilap=0.3), koleksi=kol)
    B.kotak(f"{nama}_layar", (0.072, 0.002, 0.15), (0, -0.007, 0), 0.004, bahan=M.cahaya(f"{nama}_layar", "#bfe0ff", 1.5), induk=ob, koleksi=kol)
    return ob


def _selang(kol):
    ob = B.silinder("selang_mulut", 0.025, 0.18, (0, 0, 0), bahan=M.polos("selang", "#2f9f4a", kasar=0.5), koleksi=kol, seg=12)
    air = M.kaca("air_selang", "#cfeaff")
    for i in range(8):
        B.bola(f"air_{i}", 0.018, (0.0, -0.12 - i * 0.07, 0.1 - i * i * 0.006), bahan=air, induk=ob, koleksi=kol, seg=8)
    return ob


def _korek(kol):
    ob = B.kotak("korek", (0.03, 0.02, 0.09), (0, 0, 0), 0.008, bahan=M.polos("korek", "#e23b3b", kilap=0.3), koleksi=kol)
    return ob


def _sendok(kol):
    ob = B.kotak("sendok_sayur", (0.03, 0.03, 0.34), (0, 0, 0), 0.01, bahan=M.polos("sendok", "#c9ccd1", kilap=0.6), koleksi=kol)
    return ob


def _ulekan(kol):
    ob = B.silinder("ulekan", 0.03, 0.2, (0, 0, 0), jari_atas=0.04, bahan=M.polos("ulekan", "#8a6a4a", kasar=0.8), koleksi=kol, seg=12)
    return ob


def _formulir(kol, folder, nama="formulir"):
    p = LT.tulisan_anak(folder, "formulir_tulisan", ["FORMULIR LOMBA", "NAMA: ARGA", "MASAK: NASI GORENG"])
    m = M.gambar(nama, p, kasar=0.8)
    ob = B.bidang(nama, 0.3, 0.225, (0, 0, 0), (0, 0, 0), bahan=m, koleksi=kol)
    return ob


def pegang(ob, t, sisi, lokasi, rotasi, rentang_):
    ob.parent = tangan(t, sisi)
    ob.matrix_parent_inverse.identity()
    ob.location = lokasi
    ob.rotation_euler = tuple(r(v) for v in rotasi)
    kunci_tampak(ob, rentang_)
    return ob


# ------------------------------------------------------------------ bangun
TURUN = {"3": -0.45, "14": -1.0, "15": -1.0, "16": -1.0, "21": -1.5}


def bangun(folder, mutu="video"):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = {"cepat": 10, "video": 16, "pratinjau": 16, "akhir": 16}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#c4dcf2", 0.9)
    lat = folder / "latar"

    P = LT.pos_ronda(kol, kol_tg, lat)
    T = LT.teras(kol, kol_tg, lat)
    D = LT.dapur(kol, kol_tg, lat)
    K = LT.meja_kilas(kol, kol_tg, lat)

    # matahari pagi (dimatikan di kilas balik malam shot 3)
    sun = bpy.data.lights.new("matahari_pagi", "SUN")
    sun.energy, sun.color, sun.angle = 3.4, (1.0, 0.93, 0.82), r(2.5)
    so = bpy.data.objects.new("matahari_pagi", sun)
    kol_tg.objects.link(so)
    so.rotation_euler = (r(52), r(8), r(-38))
    bg = sc.world.node_tree.nodes["Background"]
    jendela_em = D["jendela"].active_material.node_tree.nodes["Emission"]
    for f, malam in ((1, False), (S["3"][0], True), (S["3"][1] + 1, False)):
        sun.energy = 0.0 if malam else 3.4
        sun.keyframe_insert("energy", frame=f)
        bg.inputs[1].default_value = 0.05 if malam else 0.9
        bg.inputs[1].keyframe_insert("default_value", frame=f)
        jendela_em.inputs["Strength"].default_value = 0.4 if malam else 3.0
        jendela_em.inputs["Color"].default_value = (0.1, 0.16, 0.4, 1) if malam else (0.92, 0.96, 1.0, 1)
        jendela_em.inputs["Strength"].keyframe_insert("default_value", frame=f)
        jendela_em.inputs["Color"].keyframe_insert("default_value", frame=f)
        D["lampu_jendela"].data.energy = 0.0 if malam else 120
        D["lampu_jendela"].data.keyframe_insert("energy", frame=f)
    jb = D["jendela_belakang"].active_material.node_tree.nodes["Emission"]
    for f, malam in ((1, False), (S["3"][0], True), (S["3"][1] + 1, False)):
        jb.inputs["Color"].default_value = (0.03, 0.05, 0.16, 1) if malam else (0.78, 0.9, 1.0, 1)
        jb.inputs["Strength"].default_value = 1.0 if malam else 2.5
        jb.inputs["Color"].keyframe_insert("default_value", frame=f)
        jb.inputs["Strength"].keyframe_insert("default_value", frame=f)
    kunci_tampak(D["bulan"], rentang("3"))
    for idb in (sun, sc.world, D["jendela"].active_material, D["lampu_jendela"].data, D["jendela_belakang"].active_material):
        _konstan(idb)
        if getattr(idb, "node_tree", None):
            _konstan(idb.node_tree)

    # ---------------------------------------------------------------- tokoh
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    PK.pakai(kel, folder)
    for t in kel.values():
        WE.pasang(t, folder)
    baru = TB.buat(folder, kol, kol_tg)
    for n in ("pak_rt", "bu_wati"):
        WH.pasang(baru[n], folder / "wajah_hidup_baru", TB.gaya_wajah(n, folder))
    arga, bunda, abah, nayla = kel["arga"], kel["bunda"], kel["abah"], kel["nayla"]
    rt, wati = baru["pak_rt"], baru["bu_wati"]

    # warga figuran di pos ronda (bergerak hidup sepanjang video)
    cx, cy = P["catur_xy"]
    for n, xy, arah in (("pak_catur_a", (cx - 0.72, cy), -80), ("pak_catur_b", (cx + 0.72, cy + 0.05), 80),
                        ("bu_jemur", (3.6, 3.9), -20)):
        t = baru[n]
        FG.taruh_hidup(t, xy, arah, AKHIR, kuat=1.0)
        t.akar.scale = (TB.SKALA[n],) * 3
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    bocah = baru["bocah_sepeda"]
    FG.taruh_hidup(bocah, (-2.0, 5.4), -95, AKHIR)
    bocah.akar.scale = (TB.SKALA["bocah_sepeda"],) * 3
    sepeda = TB.sepeda("sepeda_bocah", kol, (-2.0, 5.4, 0), r(0))
    # bocah dan sepeda melintas pelan di jalan depan pos
    for f, x in ((1, -6.0), (AKHIR, 6.0)):
        bocah.akar.location.x = x
        bocah.akar.keyframe_insert("location", index=0, frame=f)
        sepeda.location.x = x + 0.05
        sepeda.keyframe_insert("location", index=0, frame=f)
    for ob in (bocah.akar, sepeda):
        for fc in _fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    bocah.pinggul.location.z += 0.22

    for t in list(kel.values()) + [rt, wati]:
        CL.bayang_kontak(t, kol_tg, kuat=0.5)

    PX, PY = P["papan_xy"]
    KX, KY = P["kotak_xy"]
    tx = LT.TERAS_X
    dx = LT.DAPUR_X
    # ---- Arga
    ba = Blok(arga, KC.SKALA["arga"])
    ba.di("1", 0.95, 0.95, 75, kepala=(0, 0, 10), bahu_L=(-30, 0, 0))
    ba.di("2", 1.0, 0.75, 165, kepala=(6, 0, 10), bahu_R=(-95, 0, 12), bahu_L=(-30, 0, 0))
    ba.di("3", dx + 0.1, 0.85, 0, kepala=(-8, 0, -6), bahu_R=(-62, 0, 18), bahu_L=(-62, 0, -18))
    ba.di("4", 1.05, 0.8, -30, kepala=(0, 0, -10))
    ba.di("5", 1.05, 0.8, -25, kepala=(0, 0, -10), bahu_R=(-150, 0, -20), bahu_L=(-150, 0, 20))
    ba.di("6", -0.45, 1.2, -124, kepala=(0, 0, 0))
    ba.di("7", -1.9, 0.6, 70, kepala=(-6, 0, 0))
    ba.di("8", 1.2, 0.6, 60, kepala=(0, 0, -10), bahu_L=(-30, 0, 0))
    ba.di("9", 1.2, 0.6, 55, kepala=(4, 6, -18), bahu_R=(-20, 0, 8))
    ba.di("10", tx - 0.3, 0.2, 117, kepala=(0, 0, -5), bahu_R=(-40, 0, 40), bahu_L=(-40, 0, -40))
    ba.di("11", tx - 0.3, 0.2, 117, kepala=(0, 0, -5), bahu_R=(-40, 0, 40), bahu_L=(-40, 0, -40))
    ba.di("12", tx + 1.6, 0.0, -130, kepala=(0, 0, 0))
    ba.di("14", dx - 1.1, -0.5, -150, kepala=(0, 0, 10))
    ba.di("16", dx - 0.9, -0.2, -150, kepala=(0, 0, 0))
    ba.di("17", 0.4, 1.0, 180, kepala=(0, 0, 0), bahu_R=(-55, 0, 0))
    ba.di("18", 0.4, 1.0, 180, kepala=(0, 0, 0), bahu_R=(-60, 0, 0))
    ba.di("19", 0.4, 1.0, 10, kepala=(28, 0, 0), bahu_R=(-62, 0, 18), bahu_L=(0, 0, 0))
    ba.di("20", 0.4, 1.0, 10, kepala=(28, 0, 0), bahu_R=(-62, 0, 18), bahu_L=(0, 0, 0))
    ba.di("22", 0.4, 1.0, 15, kepala=(-4, 0, 0), bahu_R=(-62, 0, 18), bahu_L=(-50, 0, -14))
    ba.di("23", 0.4, 1.0, 40, kepala=(10, 0, -30), bahu_R=(-55, 0, 18))
    # ---- Pak RT
    br = Blok(rt, TB.SKALA["pak_rt"])
    br.di("4", 0.15, 0.55, 30, kepala=(-6, 0, 12), bahu_R=(-150, 0, -15), bahu_L=(-40, 0, 0))
    br.di("5", 0.15, 0.55, 35, kepala=(0, 0, 10), bahu_L=(-40, 0, 0))
    br.di("6", KX + 0.3, KY - 0.6, -155, kepala=(0, 0, -20), bahu_R=(-110, 0, 0), bahu_L=(-40, 0, 0))
    br.di("7", -0.85, 1.4, 40, kepala=(4, 0, 0), bahu_R=(-105, 0, 15))
    br.di("8", -0.6, 1.6, -20, kepala=(0, 0, -30), bahu_L=(-40, 0, 0))
    br.di("9", -0.6, 1.6, -20, kepala=(0, 0, -35), bahu_L=(-40, 0, 0))
    br.di("17", 0.3, 2.05, 0, kepala=(0, 0, 0), bahu_L=(-40, 0, 0))
    br.di("18", 0.3, 1.95, 0, kepala=(4, 0, 0), bahu_R=(-75, 0, 0))
    br.di("19", 0.0, 2.25, 15, kepala=(0, 0, 20))
    br.di("20", 0.0, 2.25, 15, kepala=(0, 0, 20))
    br.di("22", -0.1, 2.35, 25, kepala=(0, 0, 25), bahu_L=(-30, 0, 0))
    br.di("23", -0.1, 2.35, 25, kepala=(0, 0, 25))
    # ---- Bu Wati
    bw = Blok(wati, TB.SKALA["bu_wati"])
    bw.di("8", 2.15, 0.35, -75, kepala=(0, 0, 5), bahu_R=(-100, 0, 10))
    bw.di("9", 2.15, 0.35, -75, kepala=(0, 6, 8), bahu_R=(-40, 0, 10), bahu_L=(-70, 0, -30))
    bw.di("1", 3.1, 3.4, -40, kepala=(0, 0, 0))
    bw.di("4", 3.1, 3.4, -40, kepala=(0, 0, 0))
    # ---- Kak Nayla
    bn = Blok(nayla, KC.SKALA["nayla"])
    bn.di("3", dx + 1.6, -0.45, -70, kepala=(0, 0, 0), bahu_R=(-125, 0, 30))
    bn.di("10", tx + 0.95, 0.85, 20, kepala=(-12, 0, 0), bahu_R=(-75, 0, -10), bahu_L=(-60, 0, 10))
    bn.di("11", tx + 0.95, 0.85, 20, kepala=(0, 0, 5), bahu_R=(-110, 0, -10), bahu_L=(-30, 0, 0))
    # ---- Abah
    bb = Blok(abah, KC.SKALA["abah"])
    bb.di("12", tx + 3.1, -0.9, 20, kepala=(0, 0, -25), bahu_R=(-70, 0, -15))
    bb.di("13", tx + 3.1, -0.9, 0, kepala=(0, 0, -10), bahu_R=(-70, 0, -15), bahu_L=(-55, 0, 30))
    bb.di("10", tx + 3.4, -1.3, 90, kepala=(0, 0, -15), bahu_R=(-70, 0, -15))
    # ---- Bunda
    bd = Blok(bunda, KC.SKALA["bunda"])
    bd.di("14", dx + 0.1, 0.95, 180, kepala=(20, 0, 0), bahu_R=(-70, 0, -10), condong=12)
    bd.di("15", dx - 0.35, 0.95, 165, kepala=(25, 0, 0), bahu_R=(-75, 0, -12), condong=14)
    bd.di("16", dx + 0.15, 0.9, -47, kepala=(0, 0, 0), bahu_R=(-70, 0, -10))
    for b in (ba, br, bw, bn, bb, bd):
        b.tanam()

    # ---------------------------------------------------------------- benda di tangan
    kp = folder / "prop"
    pegang(_plastik_sabun(kol), arga, "L", (0, 0, -0.12), (0, 0, 0), rentang("1", "2"))
    pegang(_panci_gosong(kol), arga, "R", (-0.2, -0.12, 0.0), (90, 0, 0), rentang("3"))
    pegang(_map_biru(kol), rt, "L", (0.0, -0.06, -0.02), (60, 0, 0), rentang("4", "5", "6", "8", "9", "17"))
    pegang(_koin_plastik(kol, folder), rt, "R", (0.0, -0.06, -0.12), (100, 0, 0), rentang("6", "7"))
    pegang(_ulekan(kol), wati, "R", (0, -0.03, -0.06), (100, 0, 0), rentang("8", "9"))
    pegang(_hp(kol), nayla, "R", (0.0, -0.06, -0.06), (80, 0, 0), rentang("10", "11"))
    pegang(_selang(kol), abah, "R", (0.0, -0.08, -0.05), (95, 0, 0), rentang("12", "13"))
    pegang(_korek(kol), bunda, "R", (0.0, -0.05, -0.05), (80, 0, 0), rentang("14", "15"))
    pegang(_sendok(kol), bunda, "R", (0.0, -0.05, -0.08), (40, 0, 0), rentang("16"))
    f_rt = _formulir(kol, kp, "formulir_rt")
    pegang(f_rt, rt, "R", (0.0, -0.1, -0.04), (65, 0, 0), rentang("18"))
    f_arga = _formulir(kol, kp, "formulir_arga")
    pegang(f_arga, arga, "R", (-0.12, -0.12, -0.02), (60, 0, 188), rentang("19", "20", "22", "23"))
    # putar 180 derajat di bidang kertas (sumbu Y lokal = arah hadap) supaya tulisan tegak dari mata Arga
    from mathutils import Matrix
    f_arga.matrix_basis = f_arga.matrix_basis @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0.0, 0, 0.02))

    # ---------------------------------------------------------------- kilas balik buku SD (shot 21)
    kx0 = LT.KILAS_X
    pbuku = LT.tulisan_anak(kp, "buku_sd_kiri", ["PR MATEMATIKA", "2 + 3 = 5", "4 + 4 = 8"], 900, 1200)
    pbuku2 = LT.tulisan_anak(kp, "buku_sd_kanan", ["CITA-CITAKU", "AKU MAU JADI", "KOKI"], 900, 1200)
    for i, (p, dxb, rz) in enumerate(((pbuku, -0.17, 4), (pbuku2, 0.17, -4))):
        ob = B.bidang(f"buku_sd_{i}", 0.33, 0.44, (kx0 + dxb, 0.35, 0.812), (r(90), 0, r(rz + 180)), bahan=M.gambar(f"buku_sd_{i}", p, kasar=0.8), koleksi=kol_tg)
        ob.scale.x = -1
    B.kotak("sampul_buku_sd", (0.7, 0.46, 0.01), (kx0, 0.35, 0.8), 0.005, bahan=M.polos("sampul_sd", "#3f7fd0"), koleksi=kol)
    tangan_kecil = B.bola("tangan_anak", 0.05, (kx0 + 0.25, 0.22, 0.85), (1.1, 0.9, 0.8), bahan=M.polos("kulit_anak", "#eda24e", sss=0.04), koleksi=kol)
    B.silinder("krayon", 0.012, 0.12, (kx0 + 0.21, 0.27, 0.86), bahan=M.polos("krayon", "#f2c12e"), koleksi=kol, seg=10).rotation_euler = (r(60), 0, r(30))
    pensil = B.silinder("pensil_sd", 0.008, 0.18, (kx0 - 0.42, 0.45, 0.81), bahan=M.polos("pensil", "#f2b630"), koleksi=kol, seg=8)
    pensil.rotation_euler = (0, r(90), r(20))

    # ---------------------------------------------------------------- ekspresi
    bpy.context.view_layer.update()
    E = {}
    for i, t in enumerate([arga, bunda, abah, nayla, rt, wati]):
        E[t.nama] = EW.Ekspresi(t, 1, AKHIR, acak=i + 3)
    emosi = {
        "arga": [("1", "netral"), ("2", "bingung"), ("3", "khawatir"), ("4", "bengong"), ("5", "bicara_panik"),
                 ("6", "bingung"), ("7", "kaget"), ("8", "ramah"), ("9", "kaku"), ("10", "curiga"), ("11", "kesal"),
                 ("12", "curiga"), ("14", "curiga"), ("16", "khawatir"), ("17", "netral"), ("18", "bingung"),
                 ("19", "bingung"), ("20", "curiga"), ("22", "bicara_kaget"), ("23", "khawatir")],
        "pak_rt": [("4", "bicara_senang"), ("5", "ramah"), ("6", "bicara_ramah"), ("7", "senang"), ("8", "tawa"),
                   ("9", "tawa"), ("17", "ramah"), ("18", "bicara_senang"), ("19", "ramah"), ("22", "bingung")],
        "bu_wati": [("1", "ramah"), ("8", "bicara_senang"), ("9", "tawa")],
        "nayla": [("3", "tutup_hidung"), ("10", "bingung"), ("11", "nyengir")],
        "abah": [("10", "senang"), ("12", "kaget"), ("13", "tawa")],
        "bunda": [("14", "sabar"), ("15", "sabar"), ("16", "bicara_ramah")],
    }
    for n, daftar in emosi.items():
        for kode, em in daftar:
            E[n].emosi(S[kode][0], em, durasi=2)
    # mulut sinkron dengan VO tiap tokoh yang bicara di layar
    suara = MS.Suara(str(VG.buat()))
    for siapa, t0, t1, teks in W.UCAPAN:
        if siapa in E:
            E[siapa].bicara(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))
    for e in E.values():
        e.kedip_otomatis()
        e.tanam()

    # ---------------------------------------------------------------- latar bergerak
    for i, ob in enumerate(P["goyang"] + T["goyang"]):
        dasar = ob.rotation_euler.copy()
        for f in range(1, AKHIR + 1, 12):
            s = f / FPS
            ob.rotation_euler = (dasar.x + r(1.6 * math.sin(s * 0.9 + i)), dasar.y + r(1.2 * math.sin(s * 0.7 + i * 1.7)), dasar.z)
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(P["bendera"]):
        for f in range(1, AKHIR + 1, 8):
            s = f / FPS
            ob.rotation_euler = (r(10 * math.sin(s * 1.3 + i * 0.7)), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(D["api"]):
        base = ob.scale.copy()
        rnd = random.Random(i)
        for f in range(1, AKHIR + 1, 2):
            k = 0.8 + 0.4 * rnd.random()
            ob.scale = (base.x, base.y, base.z * k)
            ob.keyframe_insert("scale", frame=f)
    kunci_tampak_api = [ob for ob in D["api"]]
    for ob in kunci_tampak_api:
        kunci_tampak(ob, [(S["15"][0] + 20, AKHIR)])
    for i, ob in enumerate(D["uap"]):
        z0 = ob.location.z
        for f in range(1, AKHIR + 1, 6):
            ob.location.z = z0 + ((f / FPS * 0.15 + i * 0.1) % 0.4)
            ob.keyframe_insert("location", index=2, frame=f)
    kucing = P["kucing"]
    for f in range(1, AKHIR + 1, 15):
        kucing.rotation_euler = (0, 0, r(8 * math.sin(f / FPS * 0.8)))
        kucing.keyframe_insert("rotation_euler", frame=f)

    # ---------------------------------------------------------------- kamera per shot
    def kep(t, dz=0.0):
        sc.frame_set(1)
        return None

    def cam(kode, lok, sas, lensa, fokus=None, dorong=None):
        k = R.Kamera(f"kam_{kode}", lok, sas, lensa, fstop=2.0, fokus=fokus)
        f0, f1 = S[kode]
        if dorong is None:
            # dorong pelan sepanjang shot supaya gambar tidak diam
            dorong = tuple(Vector(lok) + (Vector(sas) - Vector(lok)) * 0.05)
        if dorong:
            k.ke(f0, lokasi=lok)
            k.ke(f1, lokasi=dorong)
            for fc in _fcurves(k.ob):
                for kp_ in fc.keyframe_points:
                    kp_.interpolation = "LINEAR"
        R.potong(sc, f0, k)
        return k

    def hc(t, kode):
        sc.frame_set(W.tengah(kode))
        kw, kd, kh_ = t.ukuran_kepala
        return t.kepala.matrix_world @ Vector((0, 0, kh_ / 2 + 0.02))

    def dekat(kode, t, geser=(0.45, -2.0, 0.02), lensa=32, sas=(0, 0, -0.05)):
        h = hc(t, kode)
        cam(kode, tuple(h + Vector(geser)), tuple(h + Vector(sas)), lensa, fokus=t.kepala)

    def titik(ob, kode, lokal=(0, 0, 0)):
        sc.frame_set(W.tengah(kode))
        return ob.matrix_world @ Vector(lokal)

    cam("1", (3.6, -3.9, 1.6), (0.9, 1.6, 1.55), 28, fokus=arga.kepala, dorong=(3.3, -3.4, 1.6))
    cam("2", (1.95, 0.15, 1.6), (PX - 0.25, PY - 0.07, 1.52), 55, fokus=P["daftar"])
    cam("3", (dx + 0.85, -3.1, 1.5), (dx + 0.85, 0.3, 1.3), 28, fokus=arga.kepala)
    cam("4", (0.6, -2.7, 1.25), (0.6, 1.2, 1.85), 26, fokus=rt.kepala)
    dekat("5", arga, (0.5, -2.1, 0.02))
    cam("6", (-2.9, -0.7, 1.65), (-1.2, 1.8, 1.3), 28, fokus=rt.kepala)
    kn = titik(bpy.data.objects["plastik_koin"], "7")
    cam("7", tuple(kn + Vector((0.95, -0.9, 0.15))), tuple(kn), 45, fokus=bpy.data.objects["plastik_koin"])
    dekat("8", wati, (-1.9, -1.1, 0.05), lensa=30)
    dekat("9", arga, (0.7, -2.0, 0.02))
    cam("10", (tx - 1.6, -3.4, 1.6), (tx + 0.4, 0.9, 1.2), 28, fokus=nayla.kepala)
    dekat("11", nayla, (0.4, -2.0, 0.0))
    cam("12", (tx + 2.0, -3.6, 1.6), (tx + 3.1, -0.9, 1.3), 30, fokus=abah.kepala)
    dekat("13", abah, (-0.5, -2.1, 0.0))
    cam("14", (dx - 1.5, -2.8, 1.7), (dx + 0.1, 1.2, 1.15), 28, fokus=bunda.kepala)
    cam("15", (dx + 1.5, 0.6, 1.85), (dx + 0.3, 1.55, 1.04), 42, fokus=D["api"][0])
    dekat("16", bunda, (-0.6, -2.0, 0.0))
    cam("17", (3.1, 0.1, 1.55), (0.3, 1.6, 1.25), 30, fokus=arga.kepala)
    cam("18", (2.3, 0.5, 1.6), (0.35, 1.5, 1.35), 30, fokus=bpy.data.objects["formulir_rt"])
    fp = titik(f_arga, "19")
    ha = hc(arga, "19")
    sc.frame_set(W.tengah("19"))
    nf = (f_arga.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    k19 = cam("19", tuple(fp + nf * 0.56 + Vector((0, 0, 0.1))), tuple(fp), 30, fokus=f_arga)
    k19.ob.data.clip_start = 0.44     # sudut pandang mata Arga: kepalanya sendiri dipotong
    bp = titik(f_arga, "20", (0.108, 0, -0.072))
    k20 = cam("20", tuple(bp + nf * 0.5 + Vector((0, 0, 0.05))), tuple(bp), 55, fokus=f_arga)
    k20.ob.data.clip_start = 0.4
    cam("21", (kx0 + 0.05, -0.15, 1.45), (kx0, 0.35, 0.8), 34, fokus=bpy.data.objects["buku_sd_1"])
    dekat("22", arga, (0.25, -1.75, 0.05), lensa=34)
    cam("23", (0.5, -3.0, 2.2), (0.4, 1.4, 1.1), 30, fokus=arga.kepala, dorong=(0.6, -5.8, 3.4))
    kh = R.Kamera("kam_akhir", (0, -300, 1), (0, -310, 1), 30)
    R.potong(sc, S["akhir"][0], kh)

    CT.terapkan(sc)
    # pencahayaan per shot: kilas balik malam (shot 3) sedikit lebih redup; dapur Bunda (14-16) dan kertas tugas
    # di meja (21) diturunkan supaya dinding putih dan kertas tidak terlalu terang
    vs = sc.view_settings
    dasar = vs.exposure
    vs.keyframe_insert("exposure", frame=1)
    for kode, geser in TURUN.items():
        vs.exposure = dasar + geser
        vs.keyframe_insert("exposure", frame=S[kode][0])
        vs.exposure = dasar
        vs.keyframe_insert("exposure", frame=S[kode][1] + 1)
    _konstan(sc)
    return sc
