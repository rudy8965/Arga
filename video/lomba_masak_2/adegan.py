"""Video "Aku Didaftarkan Lomba Masak Malam Tahun Baru, Padahal Masak Mi Saja Gosong" Bagian 2/3.

Tiga hari sebelum lomba Arga latihan masak (telur ceplok gosong, nasi goreng keasinan) sambil menyelidiki koin lima
ratusan dari celengan ayamnya. Bunda bilang celengan ada di gudang, Kak Nayla yang membereskan gudang. Malam hari
Arga menyelinap ke gudang: celengan kosong, buku kelas dua sobek satu halaman, amplop "DIBUKA 7 TAHUN LAGI" sudah
terbuka dan kosong. Kak Nayla muncul di pintu: "Kamu nyari ini, Ga?" Bersambung.

Storyboard per baris: /mnt/project-files/arga/lomba-masak/storyboard-lomba-masak-bagian2.md (disetujui Xb 26 Des).
Tokoh lama dari tokoh/keluarga_cerah dengan tokoh/wajah_ekspresif (tidak diubah), pakaian baru di pakaian.py.
Latar dan benda di folder ini semuanya baru. Gaya setara Kacaurus: arga/cahaya_terang di akhir bangun.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

from arga import render as R, bahan as M, bentuk as B
from arga import ekspresi_wajah as EW, cahaya_lembut as CL, cahaya_terang as CT, prop_tulisan as PT
from arga import mulut_sinkron as MS
from arga.gerak import _fcurves
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE

from . import waktu as W
from . import latar as LT
from . import pakaian as PK
from . import vo_gabung as VG

r = math.radians
FPS = W.FPS
S = W.S
AKHIR = W.AKHIR
JAUH = (0.0, -200.0, -50.0)

EW.EMOSI["bicara"] = ("buka", "biasa", "diam", 0.1)
EW.EMOSI["bicara_senang"] = ("senang", "naik", "senyum", 0.35)
EW.EMOSI["bicara_ramah"] = ("buka", "naik", "senyum", 0.25)
EW.EMOSI["bicara_kaku"] = ("buka", "naik", "gelombang", 0.3)
EW.EMOSI["bicara_misterius"] = ("sipit", "naik", "miring", 0.2)
EW.EMOSI.setdefault("kaku", ("buka", "naik", "gelombang", 0.45))
EW.EMOSI.setdefault("nyengir", ("senang", "naik", "tawa", 0.4))
EW.EMOSI.setdefault("bengong", ("kaget", "naik", "diam", 0.5))
EW.EMOSI.setdefault("mantap", ("senang", "naik", "senyum", 0.3))
EW.EMOSI.setdefault("asin", ("sipit", "marah", "gelombang", -0.3))
EW.EMOSI.setdefault("tersedak", ("kaget", "sedih", "kaget", 0.2))
EW.EMOSI.setdefault("tegang", ("buka", "sedih", "diam", 0.3))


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


class Blok:
    """Posisi, arah, pose lengan dan kepala tokoh per shot; kepala bergerak hidup pelan di dalam shot."""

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
        rnd0 = random.Random(t.nama + "kepala2")
        fase = rnd0.uniform(0, 6.28)
        for kode in urut:
            f0, f1 = S[kode]
            dasar = self.data.get(kode, (0, 0, 0, 0, (0, 0, 0)))[4]
            for f in sorted(set(list(range(f0, f1 + 1, 6)) + [f1])):
                s_ = f / FPS
                t.kepala.rotation_euler = (r(dasar[0] + 3.0 * math.sin(s_ * 1.1 + fase)),
                                           r(dasar[1] + 2.0 * math.sin(s_ * 0.7 + fase * 1.3)),
                                           r(dasar[2] + 6.0 * math.sin(s_ * 0.45 + fase)))
                t.kepala.keyframe_insert("rotation_euler", frame=f)
        rnd = random.Random(t.nama)
        fase = rnd.uniform(0, 6.28)
        for f in range(1, AKHIR + 1, 10):
            t.badan.scale = (1.0, 1.0, 1.0 + 0.012 * math.sin(f / FPS * 1.7 + fase))
            t.badan.keyframe_insert("scale", frame=f)


def tangan(t, sisi="R"):
    return bpy.data.objects[f"{t.nama}_tangan_{sisi}"]


def pegang(ob, t, sisi, lokasi, rotasi, rentang_):
    ob.parent = tangan(t, sisi)
    ob.matrix_parent_inverse.identity()
    ob.location = lokasi
    ob.rotation_euler = tuple(r(v) for v in rotasi)
    kunci_tampak(ob, rentang_)
    return ob


# ------------------------------------------------------------------ benda baru
def _hp(kol, folder, nama="hp_arga2"):
    ob = B.kotak(nama, (0.08, 0.012, 0.16), (0, 0, 0), 0.01, bahan=M.polos(f"{nama}_badan", "#2a2a30", kilap=0.3), koleksi=kol)
    p = LT.tulisan_anak(folder, f"{nama}_layar", ["FORMULIR", "NAMA: ARGA"], 600, 1100)
    B.bidang(f"{nama}_layar", 0.072, 0.15, (0, -0.0075, 0), (0, 0, 0), bahan=M.gambar(f"{nama}_layar", p, emisi=1.2), induk=ob, koleksi=kol)
    return ob


def _spatula(kol):
    ob = B.kotak("spatula2", (0.025, 0.025, 0.3), (0, 0, 0), 0.008, bahan=M.polos("gagang_spatula2", "#5a3a22"), koleksi=kol)
    B.kotak("kepala_spatula2", (0.08, 0.01, 0.1), (0, 0, -0.19), 0.005, bahan=M.polos("spatula2", "#c9ccd1", kilap=0.6), induk=ob, koleksi=kol)
    return ob


def _garpu(kol):
    return B.kotak("garpu_abah2", (0.02, 0.02, 0.2), (0, 0, 0), 0.005, bahan=M.polos("garpu2", "#c9ccd1", kilap=0.6), koleksi=kol)


def _toples_tangan(kol, folder):
    ob = B.silinder("toples_garam_tangan", 0.06, 0.14, (0, 0, 0), bahan=M.kaca("toples_tangan", "#eef6fa"), koleksi=kol, seg=14)
    B.silinder("garam_tangan_isi", 0.05, 0.1, (0, 0, -0.01), bahan=M.polos("garam_isi2", "#ffffff", kasar=0.9), induk=ob, koleksi=kol, seg=12)
    PT.kertas("label_garam_tangan", "GARAM", folder / "prop", kol, lokasi=(0, -0.062, 0.0), induk=ob, lebar=0.1, tinggi=0.05,
              garis_buku=False, warna_kertas="#fff8d8", tinta="#c0262a")
    return ob


def _sendok(kol, nama="sendok_aduk2"):
    return B.kotak(nama, (0.03, 0.03, 0.32), (0, 0, 0), 0.01, bahan=M.polos(f"{nama}_m", "#c9ccd1", kilap=0.6), koleksi=kol)


def _piring_tangan(kol, nama):
    return B.silinder(nama, 0.12, 0.015, (0, 0, 0), bahan=M.polos(f"{nama}_m", "#ffffff", kilap=0.3), koleksi=kol, seg=24)


def _senter(kol):
    ob = B.silinder("senter2", 0.03, 0.18, (0, 0, 0), bahan=M.polos("senter2", "#2f6ad8", kilap=0.3), koleksi=kol, seg=14)
    B.silinder("kaca_senter2", 0.034, 0.02, (0, 0, 0.1), bahan=M.cahaya("kaca_senter2", "#fff6dc", 3), induk=ob, koleksi=kol, seg=14)
    d = bpy.data.lights.new("sinar_senter2", "SPOT")
    d.energy, d.spot_size, d.spot_blend, d.shadow_soft_size = 45, r(38), 0.4, 0.02
    d.color = (1.0, 0.96, 0.86)
    lp = bpy.data.objects.new("sinar_senter2", d)
    kol.objects.link(lp)
    lp.parent = ob
    lp.location = (0, 0, 0.12)
    lp.rotation_euler = (r(180), 0, 0)
    return ob


def _buku(kol, folder):
    ob = B.kotak("buku_kelas2", (0.3, 0.02, 0.4), (0, 0, 0), 0.005, bahan=M.polos("sampul_buku_kelas2", "#a8743a", kasar=0.8), koleksi=kol)
    PT.kertas("label_buku_kelas2", "KELAS 2\nARGA", folder / "prop", kol, lokasi=(0, -0.012, 0.05), induk=ob, lebar=0.2, tinggi=0.14,
              garis_buku=False, warna_kertas="#f6f0e0", tinta="#1f2a5a")
    return ob


def _buku_terbuka(kol, folder, lokasi):
    kiri = LT.tulisan_anak(folder, "halaman_kiri2", ["SENIN", "AKU SUKA", "MASAK MI"], 800, 1100, bintang=True)
    ob = B.kotak("buku_buka2", (0.62, 0.42, 0.012), lokasi, 0.004, bahan=M.polos("sampul_buka2", "#a8743a"), koleksi=kol)
    hal = B.lantai("halaman_buka_kiri2", 0.29, 0.4, (-0.155, 0, 0.008), bahan=M.gambar("hal_kiri2", kiri, kasar=0.8), koleksi=kol)
    hal.parent = ob
    # halaman kanan sobek di tengah: tinggal sisa kertas bergerigi di dekat lipatan
    sisa = M.polos("sisa_sobek2", "#f4efe2", kasar=0.9)
    rnd = random.Random(17)
    for i in range(9):
        y = -0.18 + i * 0.045
        s_ = B.kotak(f"sisa_sobek2_{i}", (0.02 + rnd.uniform(0, 0.025), 0.045, 0.002), (0.02, y, 0.009), 0.0, bahan=sisa, koleksi=kol)
        s_.parent = ob
    B.kotak("lipatan_buku2", (0.006, 0.4, 0.004), (0, 0, 0.01), 0.0, bahan=M.polos("lipatan2", "#8a6a4a"), koleksi=kol).parent = ob
    return ob


def _amplop(kol, folder, nama="amplop2", buka=True):
    p = LT.tulisan_anak(folder, f"{nama}_depan", ["UNTUK ARGA", "DIBUKA", "7 TAHUN LAGI"], 1100, 800, bintang=True, garis=False, tinta=(30, 30, 40))
    from PIL import Image
    im = Image.open(p).convert("RGB")
    warna = Image.new("RGB", im.size, (196, 150, 92))
    Image.blend(im, warna, 0.62).save(p)
    ob = B.kotak(nama, (0.3, 0.012, 0.21), (0, 0, 0), 0.004, bahan=M.polos(f"{nama}_sisi", "#b88a52", kasar=0.9), koleksi=kol)
    B.bidang(f"{nama}_muka", 0.295, 0.205, (0, -0.0065, 0), (0, 0, 0), bahan=M.gambar(f"{nama}_muka", p, kasar=0.85), induk=ob, koleksi=kol)
    if buka:
        tutup = B.kotak(f"{nama}_tutup", (0.3, 0.004, 0.12), (0, 0.004, 0.16), 0.002, bahan=M.polos(f"{nama}_dalam", "#9a7040", kasar=0.9), induk=ob, koleksi=kol)
        tutup.rotation_euler = (r(-25), 0, 0)
    return ob


def _kertas_kusam(kol, folder):
    p = LT.tulisan_anak(folder, "surat_kusam2", ["UNTUK ARGA", "YANG SUDAH", "BESAR"], 900, 1200, bintang=True)
    from PIL import Image
    im = Image.open(p).convert("RGB")
    Image.blend(im, Image.new("RGB", im.size, (210, 190, 140)), 0.3).save(p)
    ob = B.kotak("surat_kusam2", (0.22, 0.004, 0.3), (0, 0, 0), 0.002, bahan=M.polos("surat_kusam2_sisi", "#d8c49a"), koleksi=kol)
    B.bidang("surat_kusam2_muka", 0.218, 0.298, (0, -0.0025, 0), (0, 0, 0), bahan=M.gambar("surat_kusam2_muka", p, kasar=0.85), induk=ob, koleksi=kol)
    return ob


# ------------------------------------------------------------------ bangun
TURUN = {"4": -0.6, "8": -0.9}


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
    R.dunia(sc, "#e8c8a0", 0.7)
    lat = folder / "latar"
    lat.mkdir(parents=True, exist_ok=True)
    kp = folder / "prop"
    kp.mkdir(parents=True, exist_ok=True)

    KM = LT.kamar(kol, kol_tg, lat)
    D = LT.dapur(kol, kol_tg, lat)
    KL = LT.meja_kilas(kol, kol_tg, lat)
    H = LT.halaman(kol, kol_tg, lat)
    G = LT.gudang(kol, kol_tg, lat)

    # sore (shot 1-12): matahari rendah oranye; malam (13-22): matahari mati, langit biru tua
    sun = bpy.data.lights.new("matahari_sore2", "SUN")
    sun.color, sun.angle = (1.0, 0.82, 0.62), r(3)
    so = bpy.data.objects.new("matahari_sore2", sun)
    kol_tg.objects.link(so)
    so.rotation_euler = (r(70), r(10), r(-60))
    bg = sc.world.node_tree.nodes["Background"]
    for f, malam in ((1, False), (S["13"][0], True)):
        sun.energy = 0.0 if malam else 2.2
        sun.keyframe_insert("energy", frame=f)
        bg.inputs[0].default_value = (0.05, 0.08, 0.2, 1) if malam else (0.95, 0.78, 0.6, 1)
        bg.inputs[1].default_value = 0.12 if malam else 0.7
        bg.inputs[0].keyframe_insert("default_value", frame=f)
        bg.inputs[1].keyframe_insert("default_value", frame=f)
    _konstan(sun)
    _konstan(sc.world.node_tree)

    # ---------------------------------------------------------------- tokoh
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    PK.pakai(kel, folder, kol)
    for t in kel.values():
        WE.pasang(t, folder)
    arga, bunda, abah, nayla = kel["arga"], kel["bunda"], kel["abah"], kel["nayla"]
    for t in kel.values():
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    cel = PK.celemek_arga(arga, kol)
    kunci_tampak(cel, [(S["2"][0], S["12"][1])])

    kx0, dx, hx, gx = LT.KAMAR_X, LT.DAPUR_X, LT.HALAMAN_X, LT.GUDANG_X
    kpx, kpy = D["kompor_xy"]
    gkx, gky = G["kardus_xy"]
    # ---- Arga
    ba = Blok(arga, KC.SKALA["arga"])
    ba.di("1", kx0 - 0.2, 0.8, 20, kepala=(18, 0, 0), bahu_R=(-70, 0, 10), bahu_L=(-20, 0, 0))
    ba.di("2", kpx - 0.1, kpy - 0.75, 0, kepala=(4, 0, 0), bahu_R=(-40, 0, 30), bahu_L=(-40, 0, -30))
    ba.di("3", kpx + 0.15, kpy - 0.6, 160, kepala=(10, 0, 0), bahu_R=(-75, 0, 0))
    ba.di("4", kpx + 0.15, kpy - 0.6, 175, kepala=(22, 0, 0), bahu_R=(-80, 0, 0))
    ba.di("5", kpx + 0.15, kpy - 0.6, 170, kepala=(14, 0, 0), bahu_R=(-95, 0, -10))
    ba.di("6", kpx + 0.15, kpy - 0.6, 150, kepala=(0, 0, -20), bahu_R=(-40, 0, 0))
    ba.di("7", kpx + 0.15, kpy - 0.6, 100, kepala=(-6, 0, 10), bahu_R=(-80, 0, 0))
    ba.di("9", kpx + 0.15, kpy - 0.6, -120, kepala=(0, 0, 0))
    ba.di("10", kpx + 0.15, kpy - 0.6, -120, kepala=(0, 0, 0))
    ba.di("11", kpx - 0.6, kpy - 1.5, -60, kepala=(0, 0, 8), bahu_R=(-40, 0, 40), bahu_L=(-40, 0, -40))
    ba.di("12", kpx - 0.6, kpy - 1.5, -60, kepala=(0, 0, 8), bahu_R=(-40, 0, 40), bahu_L=(-40, 0, -40))
    ba.di("13", hx + 0.5, 1.6, 180, kepala=(0, 0, 25), bahu_R=(-60, 0, 0), condong=8)
    ba.di("14", gkx, gky + 0.75, 0, kepala=(22, 0, 0), bahu_R=(-70, 0, 0))
    ba.di("15", gkx, gky + 0.75, 0, kepala=(14, 0, 0), bahu_R=(-75, 0, 0), bahu_L=(-80, 0, 0))
    ba.di("16", gkx, gky + 0.75, 0, kepala=(25, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-75, 0, 0))
    ba.di("17", gkx, gky + 0.75, 0, kepala=(25, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-75, 0, 0))
    ba.di("18", gkx, gky + 0.75, 0, kepala=(12, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-80, 0, 0))
    ba.di("19", gkx, gky + 0.75, 0, kepala=(12, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-80, 0, 0))
    ba.di("20", gkx, gky + 0.75, 0, kepala=(10, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-80, 0, 0))
    ba.di("21", gkx, gky + 0.75, 0, kepala=(8, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-80, 0, 0))
    ba.di("22", gkx, gky + 0.75, 10, kepala=(0, 0, 0), bahu_R=(-40, 0, 0), bahu_L=(-60, 0, 0))
    # ---- Abah (pencicip di meja makan)
    bb = Blok(abah, KC.SKALA["abah"])
    for k in ("3", "4", "5", "6"):
        bb.di(k, dx - 1.25, -0.45, 10, kepala=(0, 0, -15), bahu_R=(-75, 0, 0))
    bb.data["4"] = (dx - 1.25, -0.45, 0, 10, (8, 0, -10), (-100, 0, 0), (0, 0, 0), 0)
    bb.data["6"] = (dx - 1.25, -0.45, 0, 10, (-6, 0, -12), (-110, 0, 0), (0, 0, 0), 4)
    # ---- Kak Nayla
    bn = Blok(nayla, KC.SKALA["nayla"])
    bn.di("5", dx + 2.1, 0.0, -70, kepala=(0, 0, -20), bahu_R=(-75, 0, 0), bahu_L=(-120, 0, 20))
    bn.di("9", dx + 2.1, 0.0, -70, kepala=(0, 0, -10), bahu_R=(-70, 0, 0))
    bn.di("10", dx + 2.1, 0.0, -60, kepala=(0, 0, 5), bahu_R=(-70, 0, 0))
    bn.di("11", dx + 1.4, 0.95, 180, kepala=(22, 0, 0), bahu_R=(-70, 0, 0), bahu_L=(-70, 0, 0), condong=8)
    bn.di("12", dx + 1.4, 0.95, -25, kepala=(10, 0, 20), bahu_R=(-70, 0, 0), bahu_L=(-70, 0, 0))
    bn.di("22", gx - 0.15, -2.45, 180, kepala=(0, 0, 0), bahu_R=(-75, 0, 0))
    # ---- Bunda
    bd = Blok(bunda, KC.SKALA["bunda"])
    bd.di("9", dx + 1.0, 0.75, 20, kepala=(0, 0, -15), bahu_R=(-70, 0, 0), bahu_L=(-70, 0, 0))
    bd.di("10", dx + 1.0, 0.75, 50, kepala=(0, 0, -30), bahu_R=(-70, 0, 0), bahu_L=(-70, 0, 0))
    bd.di("11", dx + 0.6, 1.05, 160, kepala=(10, 0, 0), bahu_R=(-70, 0, 0))
    for b in (ba, bb, bn, bd):
        b.tanam()

    # ---------------------------------------------------------------- benda di tangan dan di meja
    pegang(_hp(kol, kp), arga, "R", (0.0, -0.06, -0.05), (80, 0, 0), rentang("1"))
    pegang(_spatula(kol), arga, "R", (0.0, -0.05, -0.05), (70, 0, 0), rentang("3", "4"))
    pegang(_toples_tangan(kol, kp), arga, "R", (0.0, -0.07, -0.08), (-10, 0, 0), rentang("5"))
    pegang(_sendok(kol), arga, "R", (0.0, -0.05, -0.05), (60, 0, 0), rentang("6", "7"))
    pegang(_garpu(kol), abah, "R", (0.0, -0.04, -0.05), (60, 0, 0), rentang("3", "4", "5", "6"))
    hp_n = B.kotak("hp_nayla2", (0.08, 0.012, 0.16), (0, 0, 0), 0.01, bahan=M.polos("hp_nayla2", "#e85a8a", kilap=0.3), koleksi=kol)
    pegang(hp_n, nayla, "L", (0.0, -0.06, -0.06), (80, 0, 0), rentang("5"))
    pegang(_piring_tangan(kol, "piring_bunda2"), bunda, "R", (0.0, -0.08, -0.06), (80, 0, 0), rentang("9", "10"))
    pegang(_piring_tangan(kol, "piring_nayla2"), nayla, "R", (0.0, -0.08, -0.06), (40, 0, 0), rentang("11", "12"))
    senter = pegang(_senter(kol), arga, "R", (0.0, -0.06, -0.04), (95, 0, 0), rentang("13", "14", "16", "17", "20", "21", "22"))
    cel_t = LT.celengan("celengan_tangan", kol, (0, 0, 0), 1.0)
    pegang(cel_t, arga, "L", (0.06, -0.12, 0.02), (180, 0, 20), rentang("15"))
    cel_k = LT.celengan("celengan_kardus", kol, (gkx - 0.12, gky, 0.18), 1.0)
    cel_k.rotation_euler = (0, 0, r(30))
    kunci_tampak(cel_k, [(S["14"][0], S["14"][1]), (S["16"][0], S["17"][1])])
    buku = _buku(kol, kp)
    buku.location = (gkx + 0.1, gky + 0.05, 0.05)
    buku.rotation_euler = (r(-90), 0, r(8))
    kunci_tampak(buku, rentang("14", "15", "16"))
    bbuka = _buku_terbuka(kol, kp, (gkx, gky - 0.05, 0.47))
    bbuka.rotation_euler = (r(12), 0, r(4))
    kunci_tampak(bbuka, rentang("17"))
    amp = _amplop(kol, kp)
    kunci_tampak(amp, rentang("18", "19", "20", "21", "22"))
    surat = _kertas_kusam(kol, kp)
    kunci_tampak(surat, rentang("22"))
    sc.frame_set(W.tengah("19"))
    bpy.context.view_layer.update()
    h19 = arga.kepala.matrix_world @ Vector((0, 0, 0))
    amp.location = h19 + Vector((0.02, -0.5, -0.28))
    amp.rotation_euler = (r(-8), 0, r(3))
    sc.frame_set(W.tengah("22"))
    bpy.context.view_layer.update()
    h22 = nayla.kepala.matrix_world @ Vector((0, 0, 0))
    surat.location = h22 + Vector((0.28, 0.38, -0.42))
    surat.rotation_euler = (r(8), 0, r(180 - 10))
    # telur gosong di wajan (shot 4), nasi goreng (5-7), piring Abah berisi telur (4)
    telur = B.bola("telur_gosong2", 0.09, (kpx + 0.2, kpy, 1.13), (1.2, 1.0, 0.18), bahan=M.polos("telur_gosong2", "#3a2a1c", kasar=0.9), koleksi=kol, seg=18)
    B.bola("kuning_gosong2", 0.035, (0.0, 0.0, 0.2), (1, 1, 0.6), bahan=M.polos("kuning_gosong2", "#a8661a", kasar=0.7), induk=telur, koleksi=kol, seg=12)
    kunci_tampak(telur, rentang("3", "4"))
    nasi = B.bola("nasi_goreng2", 0.15, (kpx + 0.2, kpy, 1.12), (1.0, 1.0, 0.28), bahan=M.polos("nasi_goreng2", "#c8843a", kasar=0.95), koleksi=kol, seg=18)
    kunci_tampak(nasi, rentang("5", "6", "7"))
    nasi_p = B.bola("nasi_piring2", 0.09, (dx - 1.05, -0.05, 0.81), (1, 1, 0.4), bahan=M.polos("nasi_goreng2b", "#c8843a", kasar=0.95), koleksi=kol, seg=14)
    kunci_tampak(nasi_p, rentang("6"))

    # ---------------------------------------------------------------- ekspresi dan mulut
    bpy.context.view_layer.update()
    E = {}
    for i, t in enumerate([arga, bunda, abah, nayla]):
        E[t.nama] = EW.Ekspresi(t, 1, AKHIR, acak=i + 7)
    emosi = {
        "arga": [("1", "bingung"), ("2", "mantap"), ("3", "senang"), ("4", "khawatir"), ("5", "mantap"), ("6", "kaku"),
                 ("7", "bingung"), ("9", "netral"), ("10", "curiga"), ("11", "curiga"), ("12", "curiga"), ("13", "tegang"),
                 ("14", "kaget"), ("15", "khawatir"), ("16", "bingung"), ("17", "bingung"), ("18", "kaget"), ("19", "tegang"),
                 ("20", "tegang"), ("21", "kaget"), ("22", "kaget")],
        "abah": [("3", "bicara_senang"), ("4", "tersedak"), ("5", "senang"), ("6", "asin")],
        "nayla": [("5", "bicara_ramah"), ("9", "netral"), ("10", "bengong"), ("11", "kaku"), ("12", "bicara_kaku"), ("22", "bicara_misterius")],
        "bunda": [("9", "bicara_ramah"), ("10", "ramah"), ("11", "ramah")],
    }
    for n, daftar in emosi.items():
        for kode, em in daftar:
            E[n].emosi(S[kode][0], em, durasi=2)
    if W.UCAPAN:
        suara = MS.Suara(str(VG.buat()))
        for siapa, t0, t1, teks in W.UCAPAN:
            if siapa in E:
                E[siapa].bicara(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))
    for e in E.values():
        e.kedip_otomatis()
        e.tanam()

    # ---------------------------------------------------------------- latar bergerak (angin pelan)
    goyang = KM["goyang"] + H["goyang"] + H["jemuran"]
    for i, ob in enumerate(goyang):
        dasar = ob.rotation_euler.copy()
        for f in range(1, AKHIR + 1, 12):
            s = f / FPS
            ob.rotation_euler = (dasar.x + r(2.0 * math.sin(s * 0.9 + i)), dasar.y + r(1.2 * math.sin(s * 0.7 + i * 1.7)), dasar.z)
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(D["api"]):
        base = ob.scale.copy()
        rnd = random.Random(i)
        for f in range(1, AKHIR + 1, 2):
            ob.scale = (base.x, base.y, base.z * (0.8 + 0.4 * rnd.random()))
            ob.keyframe_insert("scale", frame=f)
    for i, ob in enumerate(D["uap"]):
        z0 = ob.location.z
        for f in range(1, AKHIR + 1, 6):
            ob.location.z = z0 + ((f / FPS * 0.15 + i * 0.1) % 0.4)
            ob.keyframe_insert("location", index=2, frame=f)
    ay = G["ayun"]
    for f in range(1, AKHIR + 1, 6):
        s = f / FPS
        ay.rotation_euler = (r(4 * math.sin(s * 1.3)), r(3 * math.sin(s * 0.9 + 1)), 0)
        ay.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(G["debu"]):
        p0 = ob.location.copy()
        for f in range(1, AKHIR + 1, 15):
            s = f / FPS
            ob.location = (p0.x + 0.05 * math.sin(s * 0.4 + i), p0.y + 0.04 * math.cos(s * 0.3 + i), p0.z + 0.06 * math.sin(s * 0.25 + i * 2))
            ob.keyframe_insert("location", frame=f)
    ek = H["ekor_kucing"]
    for f in range(1, AKHIR + 1, 8):
        ek.rotation_euler = (0, r(25 * math.sin(f / FPS * 2.0)), 0)
        ek.keyframe_insert("rotation_euler", frame=f)
    # kilas balik shot 8: koin jatuh ke celah celengan
    koin, tng = KL["koin"], KL["tangan"]
    f0, f1 = S["8"]
    for f, z in ((f0, 1.14), (f0 + 40, 1.14), (f0 + 52, 1.02)):
        koin.location.z = z
        koin.keyframe_insert("location", index=2, frame=f)
    for f, z in ((f0, 1.22), (f0 + 40, 1.22), (f0 + 60, 1.32)):
        tng.location.z = z
        tng.keyframe_insert("location", index=2, frame=f)

    # ---------------------------------------------------------------- kamera per shot
    def cam(kode, lok, sas, lensa, fokus=None, dorong=None):
        k = R.Kamera(f"kam2_{kode}", lok, sas, lensa, fstop=2.2, fokus=fokus)
        f0, f1 = S[kode]
        if dorong is None:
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

    def dekat(kode, t, geser=(0.45, -2.0, 0.02), lensa=32, sas=(0, 0, -0.05), fokus=None):
        h = hc(t, kode)
        return cam(kode, tuple(h + Vector(geser)), tuple(h + Vector(sas)), lensa, fokus=fokus or t.kepala)

    def titik(ob, kode, lokal=(0, 0, 0)):
        sc.frame_set(W.tengah(kode))
        return ob.matrix_world @ Vector(lokal)

    cam("1", (kx0 + 1.6, -2.6, 1.6), (kx0 - 0.3, 1.0, 1.2), 28, fokus=arga.kepala)
    cam("2", (kpx + 0.9, kpy - 3.0, 1.45), (kpx - 0.1, kpy - 0.5, 1.15), 30, fokus=arga.kepala)
    dekat("3", abah, (0.9, -1.9, 0.0), lensa=30)
    w = titik(D["wajan"], "4")
    cam("4", tuple(w + Vector((0.7, -0.15, 0.5))), tuple(w), 40, fokus=D["wajan"])
    cam("5", (dx + 0.4, -2.6, 1.6), (dx + 1.4, 0.4, 1.3), 30, fokus=nayla.kepala)
    dekat("6", abah, (0.6, -1.9, 0.05), lensa=32)
    dekat("7", arga, (1.8, -0.4, 0.05), lensa=34)
    kl = KL["celengan"].location
    cam("8", (kl.x + 0.55, kl.y - 0.9, kl.z + 0.35), tuple(kl + Vector((0, 0, 0.08))), 42, fokus=KL["celengan"])
    dekat("9", bunda, (-0.7, -2.0, 0.0), lensa=32)
    cam("10", (dx - 0.2, -2.3, 1.55), (dx + 1.6, 0.4, 1.25), 30, fokus=bunda.kepala)
    cam("11", (dx - 1.2, -2.4, 1.7), (dx + 0.9, 0.9, 1.1), 26, fokus=nayla.kepala)
    dekat("12", nayla, (-0.5, -1.9, 0.0), lensa=32)
    cam("13", (hx + 1.6, 3.6, 1.35), (hx + 0.2, 0.6, 1.1), 26, fokus=arga.kepala)
    cam("14", (gkx + 0.5, gky - 1.6, 1.25), (gkx, gky + 0.3, 0.5), 30, fokus=G["label_kardus"])
    dekat("15", arga, (0.35, -1.9, -0.15), lensa=32, sas=(0, 0, -0.25))
    cam("16", (gkx + 0.1, gky - 0.3, 1.15), (gkx + 0.1, gky + 0.05, 0.05), 38, fokus=buku)
    bp = bbuka.location
    cam("17", (bp.x + 0.05, bp.y - 0.4, bp.z + 0.55), tuple(bp), 40, fokus=bbuka)
    dekat("18", arga, (0.6, -1.8, 0.0), lensa=32)
    ap = amp.location.copy()
    cam("19", tuple(ap + Vector((0.0, -0.6, 0.05))), tuple(ap), 36, fokus=amp)
    cam("20", tuple(ap + Vector((0.18, -0.5, 0.12))), tuple(ap), 40, fokus=amp)
    dekat("21", arga, (-0.4, -1.6, 0.0), lensa=34)
    ha22 = hc(arga, "22")
    cam("22", (gx + 0.35, gky + 0.3, 1.4), (gx - 0.15, -2.45, 1.15), 34, fokus=nayla.kepala)
    kh = R.Kamera("kam2_akhir", (0, -300, 1), (0, -310, 1), 30)
    R.potong(sc, S["akhir"][0], kh)

    CT.terapkan(sc)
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
