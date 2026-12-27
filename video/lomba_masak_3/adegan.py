"""Video "Aku Didaftarkan Lomba Masak Malam Tahun Baru, Padahal Masak Mi Saja Gosong" Bagian 3/3 (tamat).

Di gudang Kak Nayla menyerahkan surat yang ditulis Arga kelas dua untuk dirinya tujuh tahun lagi: ikut lomba masak,
menang, kompornya buat Bunda. Malam tahun baru di lapangan RT Arga memasak nasi goreng (bawahnya tetap gosong),
Bu Wati juara satu. Arga pulang membawa piringnya; Bunda di teras memakannya sampai habis: "Enak." Tengah malam
kembang api pecah, Arga menulis surat baru untuk dirinya satu tahun lagi. Tamat.

Storyboard per baris: /mnt/project-files/arga/lomba-masak/storyboard-lomba-masak-bagian3.md (Xb: "Lanjut bagian 3").
Tokoh lama dari tokoh/keluarga_cerah dengan tokoh/wajah_ekspresif (tidak diubah), pakaian baru di pakaian.py.
Pak RT dan Bu Wati dari bagian 1 (tokoh_baru) supaya serial nyambung. Gaya setara Kacaurus: arga/cahaya_terang.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

from arga import render as R, bahan as M, bentuk as B
from arga import ekspresi_wajah as EW, cahaya_lembut as CL, cahaya_terang as CT, prop_tulisan as PT
from arga import mulut_sinkron as MS
from arga.gerak import _fcurves
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE, wajah_hidup as WH, figuran as FG
from video.lomba_masak_1 import tokoh_baru as TB
from video.lomba_masak_2 import pakaian as PK2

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
EW.EMOSI["bicara_haru"] = ("sedih", "naik", "senyum", 0.2)
EW.EMOSI["bicara_malu"] = ("sedih", "sedih", "diam", 0.1)
EW.EMOSI["bicara_teriak"] = ("senang", "naik", "tawa", 0.6)
EW.EMOSI.setdefault("haru", ("sedih", "sedih", "senyum", 0.25))
EW.EMOSI.setdefault("malu", ("sedih", "sedih", "diam", 0.15))
EW.EMOSI.setdefault("nyengir", ("senang", "naik", "tawa", 0.4))
EW.EMOSI.setdefault("fokus", ("sipit", "biasa", "miring", 0.1))
EW.EMOSI.setdefault("mantap", ("senang", "naik", "senyum", 0.3))
EW.EMOSI.setdefault("tegang", ("buka", "sedih", "diam", 0.3))


def _konstan(ob):
    for fc in _fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def kunci_tampak(ob, rentang_):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        for f0, f1 in rentang_:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f0)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f1 + 1)
        _konstan(o)


def rentang(*kode):
    return [S[k] for k in kode]


def gerak_dalam(ob, jalur, kode, fungsi, langkah=3, mulai=0.0, akhir=1.0):
    """Gerak di dalam satu shot: nilai = fungsi(u) untuk u 0..1 (u dihitung dari bagian shot mulai..akhir).
    Keyframe LINEAR; keyframe terakhir CONSTANT supaya shot berikutnya tidak terseret."""
    f0, f1 = S[kode]
    a = int(f0 + (f1 - f0) * mulai)
    b = int(f0 + (f1 - f0) * akhir)
    daftar = sorted(set(list(range(a, b + 1, langkah)) + [b]))
    for f in daftar:
        u = (f - a) / max(1, b - a)
        setattr(ob, jalur, fungsi(u))
        ob.keyframe_insert(jalur, frame=f)
    for fc in _fcurves(ob):
        if fc.data_path != jalur:
            continue
        for k in fc.keyframe_points:
            if a <= k.co.x < b:
                k.interpolation = "LINEAR"
            elif k.co.x == b:
                k.interpolation = "CONSTANT"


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
        rnd0 = random.Random(t.nama + "kepala3")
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


def taruh_per_shot(ob, posisi):
    """posisi: {kode: (lokasi, rotasi derajat)}; di luar shot itu benda disembunyikan."""
    for kode, (lok, rot) in posisi.items():
        ob.location = lok
        ob.rotation_euler = tuple(r(v) for v in rot)
        ob.keyframe_insert("location", frame=S[kode][0])
        ob.keyframe_insert("rotation_euler", frame=S[kode][0])
    _konstan(ob)
    kunci_tampak(ob, [S[k] for k in posisi])


# ------------------------------------------------------------------ sendi kaki (jalan dan duduk)
def sendi_kaki(t):
    """Sendi pinggul dan lutut buatan (empty baru) untuk tokoh bercelana; paha, betis, sepatu dipindah ke sendi.
    File tokoh tidak diubah. Hasil: {sisi: (pinggul, lutut)}."""
    bpy.context.view_layer.update()
    tk = t.spek.get("tinggi_kaki", 0.32)
    bw = t.ukuran_badan[0]
    hasil = {}
    for s in (-1, 1):
        hp = B.kosong(f"{t.nama}_sendi_pinggul_{s}", (s * bw * 0.22, 0, -0.02), t.pinggul, t.kol)
        lt = B.kosong(f"{t.nama}_sendi_lutut_{s}", (0, 0, -tk * 0.6), hp, t.kol)
        bpy.context.view_layer.update()
        for nama, induk in ((f"{t.nama}_paha_{s}", hp), (f"{t.nama}_betis_{s}", lt), (f"{t.nama}_sepatu_{s}", lt)):
            ob = bpy.data.objects.get(nama)
            if ob is None:
                continue
            mw = ob.matrix_world.copy()
            ob.parent = induk
            ob.matrix_parent_inverse = induk.matrix_world.inverted()
            ob.matrix_world = mw
        hasil[s] = (hp, lt)
    return hasil


def kaki_per_shot(sendi, pose, semua_kode):
    """pose: {kode: (sudut_pinggul, sudut_lutut)} derajat; shot lain kaki lurus. Keyframe CONSTANT per awal shot."""
    for kode in semua_kode:
        f0 = S[kode][0]
        pg, lt = pose.get(kode, (0.0, 0.0))
        for s, (hp, lk) in sendi.items():
            hp.rotation_euler = (r(pg), 0, 0)
            lk.rotation_euler = (r(lt), 0, 0)
            hp.keyframe_insert("rotation_euler", frame=f0)
            lk.keyframe_insert("rotation_euler", frame=f0)
    for s, (hp, lk) in sendi.items():
        _konstan(hp)
        _konstan(lk)


def jalan_kaki(t, sendi, kode, mulai=0.0, akhir=1.0, langkah=1.7, ayun=24):
    """Kaki berayun bergantian di dalam satu shot (sudut paha, tekuk lutut, badan naik turun sedikit)."""
    for s, (hp, lk) in sendi.items():
        fase = 0 if s < 0 else math.pi
        dur = (S[kode][1] - S[kode][0]) * (akhir - mulai) / FPS

        def f_hp(u, fase=fase):
            return (r(ayun * math.sin(u * dur * langkah * 2 * math.pi + fase)), 0, 0)

        def f_lk(u, fase=fase):
            return (r(max(0.0, 30 * math.sin(u * dur * langkah * 2 * math.pi + fase + 1.2))), 0, 0)
        gerak_dalam(hp, "rotation_euler", kode, f_hp, langkah=2, mulai=mulai, akhir=akhir)
        gerak_dalam(lk, "rotation_euler", kode, f_lk, langkah=2, mulai=mulai, akhir=akhir)


def gerak_jalan(t, kode, dari, ke, arah, mulai=0.0, akhir=1.0):
    """Akar tokoh bergerak lurus dari 'dari' ke 'ke' (x, y) di dalam shot, sedikit naik turun."""
    z = t.akar.location.z
    dur = (S[kode][1] - S[kode][0]) * (akhir - mulai) / FPS

    def f(u):
        uu = u * u * (3 - 2 * u)
        return (dari[0] + (ke[0] - dari[0]) * uu, dari[1] + (ke[1] - dari[1]) * uu, z + 0.025 * abs(math.sin(u * dur * 1.7 * 2 * math.pi)))
    gerak_dalam(t.akar, "location", kode, f, langkah=2, mulai=mulai, akhir=akhir)
    gerak_dalam(t.akar, "rotation_euler", kode, lambda u: (0, 0, r(arah)), langkah=60, mulai=mulai, akhir=akhir)


def duduk_bersarung(t, kol):
    """Bunda bergamis: sarung dan sepatu asli disembunyikan, diganti pangkuan dan kaki menekuk (objek baru)."""
    tk = t.spek.get("tinggi_kaki", 0.32)
    bw, bd, bh = t.ukuran_badan
    bahan = bpy.data.objects[f"{t.nama}_sarung"].active_material
    for nama in (f"{t.nama}_sarung", f"{t.nama}_sepatu_-1", f"{t.nama}_sepatu_1"):
        ob = bpy.data.objects[nama]
        ob.hide_render = ob.hide_viewport = True
    B.kotak_uv(f"{t.nama}_pangkuan3", (bw * 0.96, bd + 0.3, 0.16), (0, -0.15, -0.04), bahan, t.pinggul, kol, tumpul=0.06)
    B.kotak_uv(f"{t.nama}_tulang_kering3", (bw * 0.92, 0.18, tk + 0.04), (0, -0.4, -tk / 2 - 0.08), bahan, t.pinggul, kol, tumpul=0.05)
    sp = M.polos(f"{t.nama}_sandal3", "#c89a5a", kasar=0.6)
    for s in (-1, 1):
        B.kotak(f"{t.nama}_sandal3_{s}", (bw * 0.34, bd * 0.9, 0.08), (s * bw * 0.22, -0.48, -tk - 0.08), 0.03, bahan=sp, induk=t.pinggul, koleksi=kol)


def kursi_plastik(nama, lokasi, tinggi, kol, warna="#2a8a5a", putar=0.0):
    m = M.polos(nama, warna, kilap=0.2)
    akar = B.kosong(nama, lokasi, koleksi=kol)
    akar.rotation_euler = (0, 0, r(putar))
    B.kotak(f"{nama}_duduk", (0.5, 0.48, 0.05), (0, 0, tinggi), 0.03, bahan=m, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_sandar", (0.5, 0.05, 0.5), (0, 0.24, tinggi + 0.28), 0.04, bahan=m, induk=akar, koleksi=kol).rotation_euler = (r(-8), 0, 0)
    for sx in (-0.22, 0.22):
        for sy in (-0.2, 0.2):
            B.kotak(f"{nama}_kaki_{sx}_{sy}", (0.05, 0.05, tinggi), (sx, sy, tinggi / 2), 0.01, bahan=m, induk=akar, koleksi=kol)
    return akar


# ------------------------------------------------------------------ benda baru
def _surat_lama(kol, folder):
    p = LT.tulisan_anak(folder, "surat_lama3", ["ARGA YANG SUDAH BESAR,", "KOMPOR BUNDA SERING MATI.", "IKUT LOMBA MASAK,",
                                                "MENANG, KOMPORNYA", "BUAT BUNDA. JANJI!"], 2400, 1500, bintang=True)
    im = Image.open(p).convert("RGB")
    Image.blend(im, Image.new("RGB", im.size, (214, 192, 140)), 0.28).save(p)
    ob = B.kotak("surat_lama3", (0.4, 0.004, 0.25), (0, 0, 0), 0.002, bahan=M.polos("surat_lama3_sisi", "#d8c49a"), koleksi=kol)
    B.bidang("surat_lama3_muka", 0.398, 0.248, (0, -0.0025, 0), (0, 0, 0), bahan=M.gambar("surat_lama3_muka", p, kasar=0.85), induk=ob, koleksi=kol)
    return ob


def _toa(kol):
    ob = B.silinder("toa3", 0.05, 0.26, (0, 0, 0), jari_atas=0.13, bahan=M.polos("toa3", "#f4f4f0", kilap=0.3), koleksi=kol, seg=16)
    B.silinder("toa3_cincin", 0.135, 0.03, (0, 0, 0.13), bahan=M.polos("toa3_merah", "#d83a3a"), induk=ob, koleksi=kol, seg=16)
    B.kotak("toa3_gagang", (0.04, 0.04, 0.12), (0, 0.06, -0.06), 0.01, bahan=M.polos("toa3_gagang", "#2a2a2e"), induk=ob, koleksi=kol)
    return ob


def _spatula(kol, nama="spatula3"):
    ob = B.kotak(nama, (0.025, 0.025, 0.3), (0, 0, 0), 0.008, bahan=M.polos("gagang_spatula3", "#5a3a22"), koleksi=kol)
    B.kotak(f"{nama}_kepala", (0.08, 0.01, 0.1), (0, 0, -0.19), 0.005, bahan=M.polos("spatula3", "#c9ccd1", kilap=0.6), induk=ob, koleksi=kol)
    return ob


def _piring_nasi(kol, nama, isi=True):
    ob = B.silinder(nama, 0.13, 0.018, (0, 0, 0), bahan=M.polos(f"{nama}_m", "#ffffff", kilap=0.3), koleksi=kol, seg=24)
    if isi:
        n = B.bola(f"{nama}_nasi", 0.09, (0, 0, 0.03), (1, 1, 0.38), bahan=M.polos("nasi_goreng3", "#c8843a", kasar=0.95), induk=ob, koleksi=kol, seg=16)
        rnd = random.Random(nama)
        for i in range(6):
            a = rnd.uniform(0, 6.28)
            B.kotak(f"{nama}_kerak_{i}", (0.03, 0.025, 0.008), (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.05), 0.003,
                    bahan=M.polos("kerak3", "#2a1a10", kasar=0.9), induk=ob, koleksi=kol)
        B.bola(f"{nama}_telur", 0.035, (0.03, -0.02, 0.06), (1.2, 1, 0.3), bahan=M.polos("telur3", "#fff4d8"), induk=ob, koleksi=kol, seg=10)
        B.kotak(f"{nama}_timun", (0.04, 0.02, 0.008), (-0.08, 0.05, 0.022), 0.003, bahan=M.polos("timun3", "#5ab04a"), induk=ob, koleksi=kol)
    return ob


def _sendok(kol, nama):
    ob = B.kotak(nama, (0.02, 0.02, 0.18), (0, 0, 0), 0.006, bahan=M.polos(f"{nama}_m", "#c9ccd1", kilap=0.6), koleksi=kol)
    B.bola(f"{nama}_kepala", 0.025, (0, 0, -0.1), (1, 0.5, 1.4), bahan=M.polos(f"{nama}_m", "#c9ccd1", kilap=0.6), induk=ob, koleksi=kol, seg=10)
    return ob


def _amplop_juri(kol, folder):
    ob = B.kotak("amplop_juri3", (0.24, 0.008, 0.16), (0, 0, 0), 0.003, bahan=M.polos("amplop_juri3", "#f4f0e6"), koleksi=kol)
    B.kotak("amplop_juri3_pita", (0.24, 0.01, 0.03), (0, 0, 0), 0.0, bahan=M.polos("amplop_juri3_pita", "#d83a3a"), induk=ob, koleksi=kol)
    return ob


def _ulekan(kol):
    ob = B.silinder("ulekan3", 0.035, 0.2, (0, 0, 0), jari_atas=0.025, bahan=M.polos("ulekan3", "#6a6a6e", kasar=0.9), koleksi=kol, seg=12)
    return ob


def _hp(kol, nama, warna):
    ob = B.kotak(nama, (0.08, 0.012, 0.16), (0, 0, 0), 0.01, bahan=M.polos(f"{nama}_m", warna, kilap=0.3), koleksi=kol)
    B.bidang(f"{nama}_layar", 0.07, 0.14, (0, 0.0075, 0), (0, 0, r(180)), bahan=M.cahaya(f"{nama}_layar", "#c8e0ff", 1.5), induk=ob, koleksi=kol)
    B.bola(f"{nama}_rekam", 0.008, (0.025, -0.008, 0.06), bahan=M.cahaya("titik_rekam3", "#ff2020", 10), induk=ob, koleksi=kol, seg=6)
    return ob


def _bintang_gambar(folder):
    p = Path(folder) / "bintang_krayon3.png"
    S_ = 512
    im = Image.new("RGBA", (S_, S_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = 230 if i % 2 == 0 else 100
        pts.append((256 + math.cos(a) * rr, 256 + math.sin(a) * rr))
    d.polygon(pts, fill=(250, 206, 40, 255), outline=(220, 160, 20, 255))
    im.save(p)
    return p


# ------------------------------------------------------------------ bangun
TURUN = {}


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
    R.dunia(sc, "#16203a", 0.25)
    lat = folder / "latar"
    lat.mkdir(parents=True, exist_ok=True)
    kp = folder / "prop"
    kp.mkdir(parents=True, exist_ok=True)

    G = LT.gudang(kol, kol_tg, lat)
    KL = LT.kelas(kol, kol_tg, lat)
    LP = LT.lapangan(kol, kol_tg, lat)
    GG = LT.gang(kol, kol_tg, lat)
    TR = LT.teras(kol, kol_tg, lat)
    KM = LT.kamar(kol, kol_tg, lat)

    # kilas balik kelas (shot 3, 6) siang: dunia hangat; selain itu malam
    bg = sc.world.node_tree.nodes["Background"]
    malam = ((0.05, 0.08, 0.2, 1), 0.25)
    siang = ((0.95, 0.8, 0.6, 1), 0.9)
    for kode in [k for k, _, _ in W.SHOT]:
        warna, kuat = siang if kode in ("3", "6") else malam
        bg.inputs[0].default_value = warna
        bg.inputs[1].default_value = kuat
        bg.inputs[0].keyframe_insert("default_value", frame=S[kode][0])
        bg.inputs[1].keyframe_insert("default_value", frame=S[kode][0])
    _konstan(sc.world.node_tree)

    # ---------------------------------------------------------------- tokoh
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    PK2.pakai({n: kel[n] for n in ("arga", "nayla")}, folder, kol)   # baju bagian 2 untuk gudang (shot 1-7)
    baru = TB.buat(folder, kol, kol_tg)
    rt, wati = baru["pak_rt"], baru["bu_wati"]
    BM = PK.bahan_malam(folder)
    f_ganti = S["8"][0]
    for n in ("arga", "nayla"):
        PK.pakai_malam(kel[n], BM[n], f_ganti)
    for n in ("bunda", "abah"):
        PK.pakai_malam(kel[n], BM[n])
    PK.pakai_malam(rt, BM["pak_rt"])
    PK.pakai_malam(wati, BM["bu_wati"])
    PK.kerudung_bunda(kel["bunda"])
    for t in kel.values():
        WE.pasang(t, folder)
    for n in ("pak_rt", "bu_wati"):
        WH.pasang(baru[n], folder / "wajah_hidup_baru", TB.gaya_wajah(n, folder))
    arga, bunda, abah, nayla = kel["arga"], kel["bunda"], kel["abah"], kel["nayla"]
    for t in list(kel.values()) + [rt, wati]:
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    peci = PK.peci_abah(abah, kol)
    bando = PK.bando_nayla(nayla, kol)
    kunci_tampak(bando, [(S["8"][0], AKHIR)])
    cel = PK.celemek_nomor(arga, kol, folder)
    kunci_tampak(cel, rentang("9", "10", "11", "12", "13", "14"))
    sendi_a = sendi_kaki(arga)
    sendi_n = sendi_kaki(nayla)
    duduk_bersarung(bunda, kol)
    for o in bunda.akar.children_recursive:
        if o.name in (f"{bunda.nama}_celemek", f"{bunda.nama}_celemek_bawah"):
            o.hide_render = o.hide_viewport = True

    # warga figuran di lapangan RT (hidup sepanjang video)
    x0 = LT.LAPANGAN_X
    fg = FG.buat(folder, kol, kol_tg, ("pak_jual", "bu_tetangga", "bocah", "mas_ojek", "nek_warung"))
    tempat = {"pak_jual": ((x0 - 0.9, 2.25), 10, 1.3), "nek_warung": ((x0 + 2.7, 2.25), -10, 1.22),
              "bu_tetangga": ((x0 - 4.4, 0.2), 120, 1.26), "bocah": ((x0 + 3.6, -0.3), -150, 1.0), "mas_ojek": ((x0 + 4.4, 0.8), -110, 1.28)}
    for n, (xy, arah, sk) in tempat.items():
        FG.taruh_hidup(fg[n], xy, arah, AKHIR, kuat=1.0)
        fg[n].akar.scale = (sk,) * 3
        CL.bayang_kontak(fg[n], kol_tg, kuat=0.5)
    for n, xy, arah in (("pak_catur_a", (x0 - 2.6, -0.6), 170), ("pak_catur_b", (x0 + 1.9, -0.8), -170),
                        ("bocah_sepeda", (x0 - 1.4, -0.7), 160), ("bu_jemur", (x0 + 3.1, 3.6), 150)):
        t = baru[n]
        WH.pasang(t, folder / "wajah_hidup_baru", TB.gaya_wajah(n, folder))
        FG.taruh_hidup(t, xy, arah, AKHIR, kuat=1.0)
        t.akar.scale = (TB.SKALA[n],) * 3
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    lidi = []
    for i, t in enumerate((fg["bocah"], baru["bocah_sepeda"])):
        ob, perc = LT.kembang_lidi(f"lidi3_{i}", kol_tg)
        ob.parent = tangan(t, "R")
        ob.matrix_parent_inverse.identity()
        ob.location = (0, -0.05, 0.12)
        ob.rotation_euler = (r(-30), 0, 0)
        lidi.append(perc)
        t.bahu["R"].rotation_euler = (r(-120), 0, 0)

    gx = LT.GUDANG_X
    gkx, gky = G["kardus_xy"]
    mx7, my7 = LP["meja_xy"][7]
    mx5, my5 = LP["meja_xy"][5]
    hx, tx, kx0 = LT.GANG_X, LT.TERAS_X, LT.KAMAR_X
    mbx, mby = KM["meja_xy"]
    py = 6.5
    # kursi teras untuk Bunda (tinggi menurut pinggul Bunda)
    bpy.context.view_layer.update()
    z_pinggul = bunda.pinggul.location.z * KC.SKALA["bunda"]
    kursi_bd = kursi_plastik("kursi_bunda3", (tx - 0.9, 1.22, 0), z_pinggul - 0.12, kol)
    # ---- Arga
    ba = Blok(arga, KC.SKALA["arga"])
    ba.di("1", gx + 0.35, 0.05, 0, kepala=(0, 0, 0), bahu_R=(-20, 0, 0))
    ba.di("2", gx + 0.35, 0.05, -15, kepala=(4, 0, 10), bahu_R=(-55, 0, 10))
    ba.di("4", gx + 0.35, 0.05, -15, kepala=(8, 0, 10))
    ba.di("5", gx + 0.35, 0.05, -10, kepala=(10, 0, 0), bahu_L=(-80, 0, 0), bahu_R=(-60, 0, 0))
    ba.di("7", gx + 0.35, 0.05, 15, kepala=(12, 0, -25), bahu_L=(-30, 0, 0))
    ba.di("8", mx7 + 0.1, my7 + 0.6, 0, kepala=(0, 0, 0), bahu_R=(-60, 0, 0))
    ba.di("9", mx7 + 0.1, my7 + 0.6, 0, kepala=(-8, 0, 15))
    ba.di("10", mx7 + 0.1, my7 + 0.6, 0, kepala=(22, 0, 0), bahu_R=(-70, 0, 15), bahu_L=(-30, 0, 0), condong=6)
    ba.di("11", mx7 + 0.1, my7 + 0.6, 0, kepala=(10, 0, 30), bahu_R=(-70, 0, 15), condong=4)
    ba.di("13", mx7 + 0.1, my7 + 0.6, 180, kepala=(-6, 0, 0))
    ba.di("14", mx7 + 0.1, my7 + 0.6, 0, kepala=(6, 0, 0), bahu_R=(-75, 0, 25), bahu_L=(-75, 0, -25))
    ba.di("15", hx, 7.0, 0, kepala=(16, 0, 0), bahu_R=(-62, 0, 18), bahu_L=(-62, 0, -18))
    ba.di("16", tx + 1.2, -0.9, -30, kepala=(10, 0, 0), bahu_R=(-62, 0, 18), bahu_L=(-62, 0, -18))
    ba.di("17", tx + 0.1, 0.75, -110, kepala=(18, 0, 0), bahu_R=(-75, 0, 10), bahu_L=(-75, 0, -10))
    ba.di("18", tx + 0.1, 0.75, -110, kepala=(8, 0, 0), bahu_L=(-20, 0, 0))
    ba.di("19", tx + 0.1, 0.75, -110, kepala=(4, 0, 0))
    ba.di("20", tx - 0.05, 1.2, -90, kepala=(10, 0, 0), condong=8)
    ba.di("21", tx - 0.2, 0.5, 170, kepala=(-28, 0, 0))
    ba.di("22", mbx, mby - 0.62, 180, z=0.0, kepala=(18, 0, 0), bahu_R=(-62, 0, 8), bahu_L=(-50, 0, -8), condong=8)
    ba.di("23", mbx, mby - 0.62, 180, z=0.0, kepala=(25, 0, 0), bahu_R=(-62, 0, 8), condong=10)
    ba.di("24", mbx, mby - 0.62, 180, z=0.0, kepala=(5, 0, -20), bahu_L=(-60, 0, -10))
    # ---- Kak Nayla
    bn = Blok(nayla, KC.SKALA["nayla"])
    bn.di("1", gx - 0.15, -2.0, 180, kepala=(-4, 0, 0), bahu_R=(-140, 0, 10))
    bn.di("2", gx - 0.05, -0.75, 170, kepala=(0, 0, 8), bahu_R=(-80, 0, 10))
    bn.di("4", gx - 0.05, -0.75, 170, kepala=(14, 0, 0), bahu_R=(-75, 0, 0), bahu_L=(-75, 0, 0))
    bn.di("5", gx - 0.05, -0.75, 170, kepala=(10, 0, 5), bahu_R=(-75, 0, 0), bahu_L=(-75, 0, 0))
    bn.di("7", gx - 0.2, -0.4, 130, kepala=(0, 0, 0), bahu_R=(-150, 0, 20))
    bn.di("8", x0 - 3.9, -0.6, 60)
    bn.di("11", x0 - 4.4, 1.4, 80, kepala=(0, 0, -10), bahu_L=(-95, 0, 10))
    bn.di("13", x0 - 3.9, -0.6, 160, kepala=(-6, 0, 0), bahu_L=(-95, 0, 10))
    # ---- Abah
    bb = Blok(abah, KC.SKALA["abah"])
    bb.di("8", x0 - 3.3, -0.4, 40)
    bb.di("11", x0 - 4.6, 2.3, 80, kepala=(-8, 0, -15), bahu_R=(-150, 0, 40), bahu_L=(-70, 0, 0))
    bb.di("13", x0 - 3.3, -0.4, 160, kepala=(-6, 0, 0), bahu_R=(-140, 0, 0), bahu_L=(-140, 0, 0))
    # ---- Bunda (duduk di kursi teras)
    bd = Blok(bunda, KC.SKALA["bunda"])
    bpos = (tx - 0.9, 1.2)
    bd.di("16", *bpos, 0, kepala=(0, 0, -20), bahu_R=(-30, 0, 0), bahu_L=(-30, 0, 0))
    bd.di("17", *bpos, 0, kepala=(0, 0, -45), bahu_R=(-30, 0, 0), bahu_L=(-30, 0, 0))
    bd.di("18", *bpos, 0, kepala=(14, 0, -10), bahu_R=(-90, 0, 10), bahu_L=(-45, 0, -10))
    bd.di("19", *bpos, 0, kepala=(0, 0, -35), bahu_L=(-45, 0, -10))
    bd.di("20", *bpos, 0, kepala=(6, 0, -40), bahu_R=(-140, 0, 35), bahu_L=(-45, 0, -10))
    bd.di("21", *bpos, 0, kepala=(-28, 0, 0), bahu_L=(-45, 0, -10))
    # ---- Pak RT dan Bu Wati
    br = Blok(rt, TB.SKALA["pak_rt"])
    br.di("8", x0 - 0.4, py - 0.3, 0, z=0.6, bahu_R=(-110, 0, 20))
    br.di("9", x0 - 0.4, py - 0.3, 0, z=0.6, kepala=(-6, 0, 0), bahu_R=(-110, 0, 25), bahu_L=(-95, 0, -40))
    br.di("10", x0 - 0.4, py - 0.3, 0, z=0.6, bahu_R=(-110, 0, 20))
    br.di("12", x0 - 0.4, py - 0.3, 0, z=0.6)
    br.di("13", x0 - 0.6, py - 0.3, 20, z=0.6, kepala=(-4, 0, 0), bahu_R=(-90, 0, 10), bahu_L=(-90, 0, -10))
    br.di("14", x0 - 0.6, py - 0.3, 40, z=0.6, bahu_R=(-40, 0, 0))
    bw_ = Blok(wati, TB.SKALA["bu_wati"])
    for k in ("8", "10", "12"):
        bw_.di(k, mx5 + 0.1, my5 + 0.6, 0, kepala=(18, 0, 0), bahu_R=(-70, 0, 10), condong=5)
    bw_.di("13", x0 + 0.5, py - 0.4, -15, z=0.6, kepala=(-10, 0, 0), bahu_R=(-165, 0, 10), bahu_L=(-40, 0, 0))
    bw_.di("14", x0 + 0.9, py - 0.4, -30, z=0.6, kepala=(-6, 0, 0), bahu_R=(-150, 0, 10), bahu_L=(-80, 0, 0))
    for b in (ba, bn, bb, bd, br, bw_):
        b.tanam()

    # kaki: Arga duduk di kamar (22-24), kaki lurus di shot lain
    kaki_per_shot(sendi_a, {k: (-85, 85) for k in ("22", "23", "24")}, [k for k, _, _ in W.SHOT])
    kaki_per_shot(sendi_n, {}, [k for k, _, _ in W.SHOT])
    bpy.context.view_layer.update()
    # tinggi duduk Arga: pinggul tepat di atas kursi belajar (dudukan z 0.465)
    z_pg = arga.pinggul.location.z * KC.SKALA["arga"]
    dz = 0.47 + 0.05 - z_pg
    for k in ("22", "23", "24"):
        arga.akar.location = (mbx, mby - 0.68, dz)
        arga.akar.keyframe_insert("location", frame=S[k][0])
    _konstan(arga.akar)
    # Arga berjalan pulang di gang (shot 15) dan Nayla keluar gudang setelah menepuk kepala (shot 7)
    gerak_jalan(arga, "15", (hx, 7.0), (hx, 3.4), 0)
    jalan_kaki(arga, sendi_a, "15")
    gerak_jalan(nayla, "7", (gx - 0.2, -0.4), (gx - 0.15, -2.6), 180 + 180, mulai=0.5)
    jalan_kaki(nayla, sendi_n, "7", mulai=0.5)
    gerak_dalam(nayla.bahu["R"], "rotation_euler", "7", lambda u: (r(-150 + (u > 0.5) * 140), 0, r(20 - 10 * math.sin(u * 30))), langkah=2)
    # Arga mendekat ke Bunda di teras (shot 16)
    gerak_jalan(arga, "16", (tx + 1.2, -0.9), (tx + 0.3, 0.45), -40)
    jalan_kaki(arga, sendi_a, "16")
    # gerak tangan di dalam shot
    gerak_dalam(arga.bahu["R"], "rotation_euler", "10", lambda u: (r(-70 + 8 * math.sin(u * 40)), 0, r(15 + 12 * math.cos(u * 40))), langkah=2)
    for sisi, s in (("R", 1), ("L", -1)):
        gerak_dalam(arga.bahu[sisi], "rotation_euler", "14", lambda u, s=s: (r(-75), 0, r(s * (14 + 12 * abs(math.sin(u * 22))))), langkah=2)
    gerak_dalam(bunda.bahu["R"], "rotation_euler", "18", lambda u: (r(-75 - 45 * max(0, math.sin(u * 14))), 0, r(15)), langkah=2)
    gerak_dalam(bunda.bahu["R"], "rotation_euler", "20", lambda u: (r(-140), 0, r(35 + 6 * math.sin(u * 16))), langkah=2)
    gerak_dalam(arga.bahu["R"], "rotation_euler", "22", lambda u: (r(-62 + 4 * math.sin(u * 50)), 0, r(8 + 5 * math.cos(u * 37))), langkah=2)
    gerak_dalam(arga.bahu["R"], "rotation_euler", "23", lambda u: (r(-62 + 4 * math.sin(u * 30)), 0, r(8 + 6 * math.cos(u * 30))), langkah=2)
    gerak_dalam(wati.akar, "location", "13", lambda u: (x0 + 0.5, py - 0.4, 0.6 + 0.16 * abs(math.sin(u * 14))), langkah=2)
    gerak_dalam(abah.bahu["L"], "rotation_euler", "13", lambda u: (r(-140 + 10 * math.sin(u * 20)), 0, 0), langkah=2)

    # ---------------------------------------------------------------- benda
    surat = _surat_lama(kol, kp)
    bpy.context.view_layer.update()

    def kepala_di(t, kode):
        sc.frame_set(W.tengah(kode))
        bpy.context.view_layer.update()
        return t.kepala.matrix_world @ Vector((0, 0, t.ukuran_kepala[2] / 2))

    hn1 = kepala_di(nayla, "1")
    hn2 = kepala_di(nayla, "2")
    hn4 = kepala_di(nayla, "4")
    taruh_per_shot(surat, {
        "1": (tuple(hn1 + Vector((0.32, 0.28, 0.32))), (0, 0, 180)),
        "2": (tuple(hn2 + Vector((0.25, 0.45, -0.38))), (10, 0, 160)),
        "4": (tuple(hn4 + Vector((0.12, 0.5, -0.32))), (12, 0, 30)),
        "5": (tuple(hn4 + Vector((0.12, 0.5, -0.32))), (12, 0, 30)),
    })
    sp4 = Vector(surat.location)
    sc.frame_set(W.tengah("4"))
    sp4 = surat.matrix_world.translation.copy()
    kulit_n = M.polos("jari_nayla3", "#efa85c", sss=0.04)
    for s in (-1, 1):
        j = B.bola(f"jari_nayla3_{s}", 0.03, tuple(sp4 + Vector((s * 0.17, -0.01, -0.11))), (1, 0.8, 1.3), bahan=kulit_n, koleksi=kol, seg=10)
        kunci_tampak(j, rentang("4"))
    pegang(LT.celengan("celengan_tangan3", kol, (0, 0, 0), 1.0), arga, "L", (0.06, -0.12, 0.02), (180, 0, 20), rentang("5"))
    pegang(_toa(kol), rt, "R", (0.0, -0.1, 0.02), (-80, 0, 0), rentang("8", "9", "10", "12"))
    pegang(_amplop_juri(kol, kp), rt, "L", (0.0, -0.08, -0.04), (80, 0, 0), rentang("13"))
    pegang(_ulekan(kol), wati, "R", (0.0, -0.04, 0.06), (0, 0, 0), rentang("13", "14"))
    pegang(_spatula(kol), arga, "R", (0.0, -0.05, -0.05), (70, 0, 0), rentang("10", "11"))
    pegang(_spatula(kol, "spatula_wati3"), wati, "R", (0.0, -0.05, -0.05), (70, 0, 0), rentang("8", "10", "12"))
    pegang(_hp(kol, "hp_nayla3", "#e85a8a"), nayla, "L", (0.0, -0.06, -0.06), (80, 0, 0), rentang("11", "13"))
    pegang(_piring_nasi(kol, "piring_arga3"), arga, "R", (-0.12, -0.12, -0.04), (90, 0, 0), rentang("15", "16", "17"))
    pegang(_sendok(kol, "sendok_bunda3"), bunda, "R", (0.0, -0.05, -0.02), (60, 0, 0), rentang("18"))
    # piring di pangkuan Bunda (18-21): penuh di 18, habis mulai 19
    sc.frame_set(W.tengah("18"))
    bpy.context.view_layer.update()
    pang = bpy.data.objects[f"{bunda.nama}_pangkuan3"].matrix_world.translation.copy()
    pl = _piring_nasi(kol, "piring_pangkuan3")
    pl.location = pang + Vector((0, -0.12, 0.13))
    kunci_tampak(pl, rentang("18"))
    pk = _piring_nasi(kol, "piring_kosong3", isi=False)
    pk.location = pang + Vector((0, -0.12, 0.13))
    kunci_tampak(pk, rentang("19", "20", "21"))
    for i in range(3):
        B.kotak(f"sisa_nasi3_{i}", (0.015, 0.015, 0.006), (0.03 * i - 0.03, 0.02 * (i % 2), 0.012), 0.002, bahan=M.polos("nasi_goreng3b", "#c8843a"), induk=pk, koleksi=kol)
    # nasi goreng di wajan 7 dan kerak yang diangkat spatula (shot 10-12)
    wj = LP["wajan"][7].location
    nasi = B.bola("nasi_wajan3", 0.17, (wj.x, wj.y, wj.z + 0.03), (1, 1, 0.26), bahan=M.polos("nasi_goreng3", "#c8843a", kasar=0.95), koleksi=kol, seg=18)
    kunci_tampak(nasi, rentang("8", "10", "11", "12", "13", "14"))
    sp12 = _spatula(kol, "spatula_makro3")
    kerak = B.kotak("kerak_angkat3", (0.11, 0.025, 0.1), (0, -0.016, 0.0), 0.006, bahan=M.polos("kerak3", "#2a1a10", kasar=0.9),
                    induk=bpy.data.objects["spatula_makro3_kepala"], koleksi=kol)
    B.kotak("kerak_angkat3_nasi", (0.08, 0.02, 0.07), (0, -0.018, 0.005), 0.006, bahan=M.polos("nasi_goreng3c", "#c8843a", kasar=0.95), induk=kerak, koleksi=kol)
    gerak_dalam(sp12, "location", "12", lambda u: (wj.x + 0.02, wj.y - 0.05 + 0.17, wj.z + 0.04 + 0.12 * min(1, u * 1.6) + 0.05), langkah=2)
    sp12.rotation_euler = (r(-62), 0, 0)
    kunci_tampak(kerak, rentang("12"))
    kunci_tampak(sp12, rentang("12"))
    for i, ob in enumerate(LP["api"]):
        base = ob.scale.copy()
        rnd = random.Random(i + 40)
        for f in range(1, AKHIR + 1, 2):
            ob.scale = (base.x, base.y, base.z * (0.7 + 0.6 * rnd.random()))
            ob.keyframe_insert("scale", frame=f)
    # kompor hadiah dibawa ke Bu Wati (shot 14)
    kh_ = LP["kompor_hadiah"]
    k0 = kh_.location.copy()
    gerak_dalam(kh_, "location", "14", lambda u: (k0.x - 0.4 * u, k0.y - 0.3 * u, k0.z), langkah=3)
    # kertas baru, bintang krayon dan lipatan (kamar 22-24)
    kertas = PT.kertas("kertas_baru3", "UNTUK ARGA\n1 TAHUN LAGI\nKOMPORNYA BELUM.\nTAHUN DEPAN\nLATIHAN LEBIH LAMA.", kp, kol,
                       lokasi=(mbx - 0.12, mby - 0.12, 0.79), rotasi=(r(-90), 0, r(180)), lebar=0.3, tinggi=0.4)
    kunci_tampak(kertas, rentang("22", "23", "24"))
    bt = B.bidang("bintang_baru3", 0.07, 0.07, (mbx - 0.12 - 0.1, mby - 0.12 + 0.15, 0.796), (r(-90), 0, r(180)),
                  bahan=M.gambar("bintang_krayon3", _bintang_gambar(kp), alpha=True), koleksi=kol_tg)
    kunci_tampak(bt, rentang("23", "24"))
    gerak_dalam(bt, "scale", "23", lambda u: (min(1, u * 1.4) + 0.001,) * 3, langkah=2)
    krayon = KM["krayon"]
    kr0 = krayon.location.copy()
    gerak_dalam(krayon, "location", "23", lambda u: (bt.location.x + 0.03 * math.cos(u * 25), bt.location.y + 0.03 * math.sin(u * 25), 0.81), langkah=2, akhir=0.75)
    gerak_dalam(krayon, "rotation_euler", "23", lambda u: (r(-30), r(10), 0), langkah=40, akhir=0.75)
    # shot 24: kertas dilipat lalu masuk ke celengan
    ce = KM["celengan"].location
    kt0 = kertas.location.copy()
    gerak_dalam(kertas, "scale", "24", lambda u: (1.0, max(0.25, 1 - u * 2.4), 1.0) if u < 0.4 else (max(0.3, 1 - (u - 0.3) * 2.5), 0.25, 1.0), langkah=2, akhir=0.6)
    gerak_dalam(kertas, "location", "24", lambda u: (kt0.x + (ce.x - kt0.x) * max(0, (u - 0.35) / 0.65), kt0.y + (ce.y - kt0.y) * max(0, (u - 0.35) / 0.65),
                                                     kt0.z + 0.25 * math.sin(min(1, max(0, (u - 0.35) / 0.65)) * math.pi) + (ce.z + 0.1 - kt0.z) * max(0, (u - 0.35) / 0.65)),
                langkah=2, akhir=0.6)
    gerak_dalam(kertas, "rotation_euler", "24", lambda u: (r(-90 + 90 * max(0, (u - 0.35) / 0.65)), 0, r(180)), langkah=2, akhir=0.6)
    kunci_tampak(kertas, [(S["22"][0], S["24"][0] + int((S["24"][1] - S["24"][0]) * 0.6))])

    # ---------------------------------------------------------------- ekspresi dan mulut
    bpy.context.view_layer.update()
    E = {}
    for i, t in enumerate([arga, bunda, abah, nayla, rt, wati]):
        E[t.nama] = EW.Ekspresi(t, 1, AKHIR, acak=i + 11)
    emosi = {
        "arga": [("1", "kaget"), ("2", "bingung"), ("4", "netral"), ("5", "haru"), ("7", "senang"), ("8", "tegang"),
                 ("9", "tegang"), ("10", "fokus"), ("11", "nyengir"), ("12", "khawatir"), ("13", "tegang"), ("14", "haru"),
                 ("15", "sedih"), ("16", "malu"), ("17", "bicara_malu"), ("18", "khawatir"), ("19", "kaget"), ("20", "tawa"),
                 ("21", "senang"), ("22", "mantap"), ("23", "senang"), ("24", "senang")],
        "nayla": [("1", "senang"), ("2", "bicara_ramah"), ("4", "bicara"), ("5", "bicara_ramah"), ("7", "nyengir"),
                  ("8", "senang"), ("11", "tawa"), ("13", "senang")],
        "abah": [("8", "senang"), ("11", "bicara_teriak"), ("13", "tawa")],
        "bunda": [("16", "ramah"), ("17", "ramah"), ("18", "netral"), ("19", "bicara_haru"), ("20", "haru"), ("21", "senang")],
        "pak_rt": [("8", "senang"), ("9", "bicara_teriak"), ("10", "senang"), ("13", "bicara_senang"), ("14", "tawa")],
        "bu_wati": [("8", "fokus"), ("10", "fokus"), ("13", "tawa"), ("14", "tawa")],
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

    # ---------------------------------------------------------------- latar bergerak (angin pelan, lampu, kembang api)
    goyang = LP["goyang"] + GG["goyang"] + TR["goyang"] + KM["goyang"]
    for i, ob in enumerate(goyang):
        dasar = ob.rotation_euler.copy()
        for f in range(1, AKHIR + 1, 12):
            s = f / FPS
            ob.rotation_euler = (dasar.x + r(2.0 * math.sin(s * 0.9 + i)), dasar.y + r(1.2 * math.sin(s * 0.7 + i * 1.7)), dasar.z)
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(LP["umbul"]):
        dasar = ob.rotation_euler.copy()
        for f in range(1, AKHIR + 1, 8):
            s = f / FPS
            ob.rotation_euler = (dasar.x, dasar.y + r(4 * math.sin(s * 1.3 + i)), dasar.z + r(10 * math.sin(s * 0.9 + i * 2)))
            ob.keyframe_insert("rotation_euler", frame=f)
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
    for i, ob in enumerate(LP["lampu"]):
        base = ob.scale.copy()
        for f in range(1, AKHIR + 1, 15):
            k = 1.0 if ((f // 15 + i) % 3) else 0.75
            ob.scale = base * k
            ob.keyframe_insert("scale", frame=f)
    for perc in lidi:
        for f in range(1, AKHIR + 1, 2):
            perc.scale = (random.uniform(0.6, 1.4),) * 3
            perc.keyframe_insert("scale", frame=f)
    # kelas: tangan kecil menulis (shot 3), menyobek halaman (shot 6)
    lg = KL["lengan"]
    l0 = lg.location.copy()
    gerak_dalam(lg, "location", "3", lambda u: (l0.x + 0.02 * math.sin(u * 60), l0.y + 0.01 * math.cos(u * 45), l0.z), langkah=2)
    sob = KL["sobek"]
    s0 = sob.location.copy()
    gerak_dalam(sob, "rotation_euler", "6", lambda u: (r(-30 * max(0, (u - 0.3) / 0.7)), r(8 * max(0, (u - 0.3) / 0.7)), 0), langkah=2)
    gerak_dalam(sob, "location", "6", lambda u: (s0.x + 0.03 * max(0, (u - 0.3) / 0.7), s0.y - 0.02, s0.z + 0.07 * max(0, (u - 0.3) / 0.7)), langkah=2)
    gerak_dalam(lg, "location", "6", lambda u: (s0.x + 0.2 + 0.03 * max(0, (u - 0.3) / 0.7), s0.y - 0.42, 0.74 + 0.07 * max(0, (u - 0.3) / 0.7)), langkah=2)
    # kembang api: teras mulai tengah malam (shot 21), kamar (22-24)
    def ledak(akar, f_mulai, f_akhir, periode, geser):
        t_ = f_mulai + geser
        while t_ < f_akhir:
            for df, sk in ((0, 0.001), (6, 0.75), (16, 1.0), (40, 1.05), (52, 0.001)):
                akar.scale = (sk,) * 3
                akar.keyframe_insert("scale", frame=min(f_akhir, t_ + df))
            t_ += periode
        akar.scale = (0.001,) * 3
        akar.keyframe_insert("scale", frame=f_akhir)
    for i, ak in enumerate(TR["kembang"]):
        ledak(ak, S["21"][0], S["21"][1], 70 + 9 * i, i * 14)
    for i, ak in enumerate(KM["kembang"]):
        ledak(ak, S["22"][0], AKHIR, 64 + 10 * i, i * 16)

    # ---------------------------------------------------------------- kamera per shot
    def cam(kode, lok, sas, lensa, fokus=None, dorong=None):
        k = R.Kamera(f"kam3_{kode}", lok, sas, lensa, fstop=2.2, fokus=fokus)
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
        bpy.context.view_layer.update()
        kw, kd, kh_ = t.ukuran_kepala
        return t.kepala.matrix_world @ Vector((0, 0, kh_ / 2 + 0.02))

    def dekat(kode, t, geser=(0.45, -2.0, 0.02), lensa=32, sas=(0, 0, -0.05), fokus=None):
        h = hc(t, kode)
        return cam(kode, tuple(h + Vector(geser)), tuple(h + Vector(sas)), lensa, fokus=fokus or t.kepala)

    hn = hc(nayla, "1")
    cam("1", (gx + 1.45, 0.55, 1.45), tuple(hn + Vector((0.1, 0, -0.25))), 30, fokus=nayla.kepala)
    dekat("2", nayla, (-0.75, 1.9, 0.05), lensa=30, sas=(0, 0, -0.2))
    k3 = cam("3", (LT.KELAS_X + 1.1, -1.7, 1.55), (LT.KELAS_X + 0.2, 0.2, 0.75), 30, fokus=KL["buku"],
             dorong=(LT.KELAS_X + 0.55, -0.55, 1.15))
    sc.frame_set(W.tengah("4"))
    s4 = surat.matrix_world.translation.copy()
    cam("4", tuple(s4 + Vector((0.42, -0.3, 0.08))), tuple(s4), 40, fokus=surat)
    dekat("5", arga, (0.85, -1.6, -0.12), lensa=32, sas=(0, 0, -0.25))
    so = KL["sobek"].location
    cam("6", (so.x + 0.02, so.y - 0.12, 1.42), (so.x, so.y + 0.02, 0.7), 40, fokus=KL["sobek"])
    cam("7", (gx + 1.8, -1.6, 1.35), (gx + 0.05, -0.3, 1.1), 30, fokus=arga.kepala)
    cam("8", (x0 + 0.6, -6.0, 5.2), (x0, 3.5, 1.0), 24, fokus=arga.kepala, dorong=(x0 + 0.6, -5.6, 3.2))
    hr = hc(rt, "9")
    cam("9", tuple(hr + Vector((0.5, -2.3, -0.9))), tuple(hr + Vector((0, 0, -0.1))), 30, fokus=rt.kepala)
    ha = hc(arga, "10")
    cam("10", (ha.x + 0.5, ha.y - 2.3, ha.z + 0.15), (ha.x, ha.y, ha.z - 0.35), 32, fokus=arga.kepala)
    hb = hc(abah, "11")
    cam("11", (x0 - 2.35, 0.75, 1.5), (x0 - 4.5, 1.85, 1.15), 26, fokus=abah.kepala)
    cam("12", (wj.x + 0.35, wj.y - 0.42, wj.z + 0.42), (wj.x + 0.02, wj.y, wj.z + 0.04), 40, fokus=LP["wajan"][7])
    cam("13", (x0 + 0.1, 0.9, 1.9), (x0 - 0.3, py - 0.3, 1.45), 26, fokus=wati.kepala)
    dekat("14", arga, (0.35, -1.7, 0.0), lensa=34)
    cam("15", (hx + 0.4, 0.4, 1.3), (hx, 5.0, 1.1), 32, fokus=arga.kepala, dorong=(hx + 0.4, 0.0, 1.3))
    hbd = hc(bunda, "16")
    cam("16", (hbd.x + 0.8, hbd.y - 2.2, hbd.z + 0.1), (hbd.x + 0.2, hbd.y, hbd.z - 0.35), 30, fokus=bunda.kepala)
    ha17 = hc(arga, "17")
    cam("17", (ha17.x - 1.55, ha17.y - 1.0, ha17.z + 0.05), tuple(ha17 + Vector((0, 0, -0.25))), 32, fokus=arga.kepala)
    cam("18", (tx - 0.15, -1.3, 1.4), (tx - 0.4, 0.95, 0.95), 28, fokus=bunda.kepala)
    dekat("19", bunda, (0.4, -2.1, 0.1), lensa=32, sas=(0, 0, -0.2))
    cam("20", (tx - 1.45, -1.2, 1.3), (tx - 0.5, 1.15, 1.1), 26, fokus=bunda.kepala)
    cam("21", (tx + 0.8, -6.2, 0.9), (tx, 6.0, 6.5), 22, fokus=arga.kepala)
    cam("22", (mbx + 1.9, mby - 1.0, 1.5), (mbx - 0.1, mby - 0.3, 1.0), 28, fokus=arga.kepala)
    cam("23", (kertas.location.x - 0.02, kertas.location.y + 0.36, 1.22), (kertas.location.x, kertas.location.y - 0.02, 0.79), 32, fokus=kertas)
    ce_ = KM["celengan"].location
    cam("24", (ce_.x - 0.75, ce_.y - 0.6, 1.2), tuple(ce_ + Vector((0, 0, 0.12))), 32, fokus=KM["celengan"],
        dorong=(ce_.x - 0.6, ce_.y - 2.7, 1.6))
    kh = R.Kamera("kam3_akhir", (0, -300, 1), (0, -310, 1), 30)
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
