"""Adegan "Aku Terjebak di Game Buatan Abah" bagian 1 dengan keluarga kotak (cabang claude/keluarga-kotak).

Semua latar, prop dan pakaian di file ini dibuat baru untuk video ini: ruang tamu malam, ruang tamu versi game
(lantai petak, langit ungu, balok terbang, lava), kaset, TV, papan melayang, bendera checkpoint, papan kayu.
Keluarga memakai piyama baru (resep di bawah, file tokoh/kotak tidak diubah).

bangun(folder, mutu) membangun seluruh film (shot dari waktu.py) dalam satu adegan Blender:
- posisi, pose, gerak napas/kepala, mulut ikut VO dan kedip per frame (gerak_kotak),
- wajah per frame disimpan sebagai urutan gambar di folder/wajah_<tokoh>/ (_URUTAN, dipakai siapkan_blend.py),
- kamera, lampu, layar TV, papan, lava dan hati per shot memakai keyframe.
"""
import math
import os
import sys
from pathlib import Path

import bpy
import mathutils
import numpy as np
from PIL import Image

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "tokoh" / "kotak"))
import tokoh_kotak as TK          # noqa: E402
import gerak_kotak as GK          # noqa: E402
import wajah as WJ                # noqa: E402

from . import waktu as W          # noqa: E402

R = math.radians
P = TK.polos
TX = str(Path(__file__).resolve().parent / "tex") + "/"
S = W.S
FPS = W.FPS
_URUTAN = []
REF = {}          # rujukan untuk sampul.py (tokoh, kamera, hati)


# ------------------------------------------------------------------ bahan bantu
def emis(name, col, kuat):
    m = P(name, col, 0.4)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = kuat
    return m


def gambar(name, file, kuat=1.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(TX + file, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = kuat
    b.inputs["Roughness"].default_value = 0.6
    return m


def bidang(name, uk, pos, m, rot=(R(90), 0, 0), induk=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (uk[0], uk[1], 1)
    o.data.materials.append(m)
    if induk:
        o.parent = induk
    return o


def catat():
    return set(o.name for o in bpy.data.objects)


def baru_sejak(s0):
    return [o for o in bpy.data.objects if o.name not in s0]


def semua_anak(o):
    out = [o]
    for c in o.children:
        out += semua_anak(c)
    return out


def tampil_di(objs, f, v):
    for o in objs:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=f)
        o.hide_viewport = not v
        o.keyframe_insert("hide_viewport", frame=f)


def kunci(obj, path, f, nilai, idx=None):
    if idx is None:
        setattr(obj, path, nilai)
        obj.keyframe_insert(path, frame=f)
    else:
        getattr(obj, path)[idx] = nilai
        obj.keyframe_insert(path, index=idx, frame=f)


def konstan(idblock):
    ad = getattr(idblock, "animation_data", None)
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def linear(idblock):
    ad = getattr(idblock, "animation_data", None)
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def _fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    hasil = []
    for lyr in getattr(action, "layers", []):
        for st in lyr.strips:
            for cb in st.channelbags:
                hasil += list(cb.fcurves)
    return hasil


# ------------------------------------------------------------------ resep piyama (baru, video ini saja)
def resep_arga():
    c = TK.arga()
    pj = TK.tekstur("piyama_arga", TX + "piyama_arga.png", 1.4)
    pip = P("pip_arga", (0.92, 0.94, 0.98), 0.6)
    kancing = P("kancing_a", (0.95, 0.95, 0.95), 0.3)

    def detail(at, zb):
        for sx in (-1, 1):
            TK.kotak("kerah", (0.22, 0.05, 0.12), (sx * 0.11, -TK.D / 2 - 0.01, zb + TK.H / 2 - 0.05), pip, 0.015, at, rot=(0, sx * R(-26), 0))
        for k in range(4):
            TK.kotak("kancing", (0.04, 0.02, 0.04), (0, -TK.D / 2 - 0.008, zb + 0.28 - k * 0.2), kancing, 0.008, at)
        TK.kotak("saku", (0.18, 0.02, 0.16), (-0.24, -TK.D / 2 - 0.006, zb + 0.16), pj, 0.01, at)
    c.update(baju=pj, lengan=pj, manset=pip, celana=pj, sepatu=P("sandal_a", (0.15, 0.2, 0.35), 0.6), sol=None, detail=detail)
    return c


def resep_nayla():
    c = TK.nayla()
    pj = TK.tekstur("piyama_nayla", TX + "piyama_nayla.png", 1.4)
    pip = P("pip_nayla", (0.98, 0.96, 0.98), 0.6)

    def detail(at, zb):
        for sx in (-1, 1):
            TK.kotak("kerah", (0.2, 0.05, 0.12), (sx * 0.1, -TK.D / 2 - 0.01, zb + TK.H / 2 - 0.05), pip, 0.015, at, rot=(0, sx * R(-28), 0))
        TK.kotak("pita", (0.16, 0.03, 0.07), (0, -TK.D / 2 - 0.012, zb + TK.H / 2 - 0.12), P("pita", (0.95, 0.55, 0.7), 0.4), 0.02, at)
        for k in range(3):
            TK.kotak("kancing", (0.04, 0.02, 0.04), (0, -TK.D / 2 - 0.008, zb + 0.2 - k * 0.2), pip, 0.008, at)
    c.update(baju=pj, lengan=pj, manset=pip, celana=pj, lipatan=pip, sepatu=P("sandal_bulu", (0.98, 0.72, 0.82), 0.95), sol=None, detail=detail)
    return c


def resep_bunda():
    c = TK.bunda()
    ds = TK.tekstur("daster", TX + "daster_bunda.png", 1.3)
    bergo = TK.kain("bergo", (0.3, 0.55, 0.32), 0.9, 0.2, 150)

    def detail(at, zb):
        TK.kotak("kerudung_dada", (TK.W * 0.86, TK.D + 0.08, 0.44), (0, 0.0, zb + TK.H / 2 - 0.15), bergo, 0.16, at, seg=8)
    c.update(baju=ds, lengan=ds, rok=ds, motif_rok=None, panjang_rok=1.0, sepatu=P("sandal_b", (0.35, 0.2, 0.15), 0.6), detail=detail,
             rambut=lambda kp, zk: TK.kerudung_bulat(kp, zk, bergo, inner=(0.4, 0.5, 0.36)))
    return c


def resep_abah():
    c = TK.abah()
    kaus = TK.kain("kaus_oblong", (0.93, 0.92, 0.88), 0.85, 0.3, 260)
    sarung = TK.tekstur("sarung", TX + "sarung_abah.png", 1.2)
    uban = P("uban_pendek", (0.32, 0.31, 0.3), 0.6)

    def detail(at, zb):
        TK.kotak("leher_kaus", (0.34, 0.03, 0.05), (0, -TK.D / 2 - 0.006, zb + TK.H / 2 - 0.04), P("kerah_kaus", (0.85, 0.84, 0.8), 0.8), 0.015, at)
        TK.kotak("lipatan_sarung", (TK.W + 0.08, TK.D + 0.08, 0.1), (0, 0, zb - TK.H / 2 + 0.05), sarung, 0.03, at)

    def rambut(kp, zk):
        TK.silinder("rambut_pendek", (TK.HW + 0.04, TK.HD + 0.04, 0.12), (0, 0.02, zk + TK.HH / 2 + 0.0), uban, kp, 0.05)
        for sx in (-1, 1):
            TK.kotak("jambang", (0.04, TK.HD * 0.55, TK.HH * 0.35), (sx * (TK.HW / 2 + 0.01), 0.06, zk + TK.HH * 0.18), uban, 0.015, kp)
    c.update(baju=kaus, lengan=kaus, kulit_lengan=0.42, manset=kaus, rok=sarung, motif_rok=None, panjang_rok=1.0,
             sepatu=P("sandal_jepit", (0.12, 0.12, 0.14), 0.6), detail=detail, rambut=rambut)
    return c


# ------------------------------------------------------------------ pose per shot
# lengan: ((maju, samping, siku) kiri, (...) kanan) dalam derajat, kepala: (angguk, toleh, miring), badan: (condong, putar)
def pose(loc, putar=0, lengan=((0, 0, 0), (0, 0, 0)), kepala=(0, 0, 0), badan=(0, 0), kaki=(0, 0), eks="netral", mulut=None, hati=3):
    return dict(loc=loc, putar=putar, lengan=lengan, kepala=kepala, badan=badan, kaki=kaki, eks=eks, mulut=mulut, hati=hati)


A, N, B, AB = "arga", "nayla", "bunda", "abah"
NYATA_SHOT = {"1": False, "2": True, "3": True, "4": True, "5": True, "6": True, "7": True}

POSE = {
    "1": {B: pose((-3.2, 2.3, 0.5), 10, ((20, 30, 10), (20, 30, 10)), eks="kaget", mulut="o"),
          AB: pose((-1.7, 0.55, 0.6), -5, ((0, 40, 0), (0, 40, 0)), eks="kaget", mulut="buka"),
          A: pose((0.6, 0.25, 1.05), -10, ((10, 25, 30), (10, 25, 30)), eks="kaget", mulut="a"),
          N: pose((2.0, 0.8, 0.9), -15, ((0, 35, 0), (120, 10, 20)), eks="kaget", mulut="buka")},
    "2": {},
    "3": {A: pose((-0.9, 1.6, 0), 0, ((10, 0, 10), (70, 0, 30)), (-10, 20, 0)),
          N: pose((0.4, 1.3, 0), -30, ((5, 0, 5), (70, 0, 10)), (-5, 25, 0), eks="marah")},
    "4": {A: pose((-0.9, 1.6, 0), -15, ((10, 0, 10), (70, 0, 60)), (0, -15, 6), eks="senang")},
    "5": {A: pose((-0.4, 0.6, 0), 175, ((10, 0, 10), (10, 0, 10)), (-5, 0, 0), eks="kaget")},
    "6": {AB: pose((4.6, 2.85, 0), 0, ((10, 0, 10), (80, 30, 60)), (-5, 0, 0), eks="marah")},
    "7": {A: pose((0.6, 1.2, 0.15), 180, ((90, 10, 0), (90, 10, 0)), (-10, 0, 0), (-12, 0), eks="kaget"),
          N: pose((1.9, 0.6, 0.1), 160, ((80, 25, 0), (100, 10, 0)), badan=(-15, 0), eks="kaget"),
          B: pose((-0.8, 0.3, 0.1), 200, ((70, 20, 0), (80, 20, 0)), badan=(-15, 0), eks="kaget"),
          AB: pose((3.4, 1.4, 0.1), 150, ((100, 10, 0), (60, 20, 0)), badan=(-18, 0), eks="kaget")},
    "8": {A: pose((0.2, 0.0, 0), 10, ((5, 15, 5), (5, 15, 5)), (10, -20, 0), eks="kaget"),
          N: pose((1.5, -0.4, 0), -20, ((5, 10, 5), (5, 10, 5)), (15, 20, 0), eks="kaget", mulut="o"),
          B: pose((-1.2, -0.3, 0), 15, ((40, 0, 40), (40, 0, 40)), (15, 0, 0), eks="kaget"),
          AB: pose((-2.6, 0.2, 0), 25, ((0, 20, 0), (0, 20, 0)), (-15, 10, 0), eks="kaget", mulut="buka")},
    "9": {B: pose((-1.2, -0.3, 0), 20, ((70, -14, 25), (70, -14, 25)), (25, 0, 0), eks="kaget")},
    "10": {AB: pose((-2.4, 0.6, 0), 15, ((5, 15, 5), (5, 15, 5)), (-30, 0, 0), eks="kaget"),
           B: pose((-0.9, 0.2, 0), 5, ((5, 15, 5), (5, 15, 5)), (-30, 0, 0), eks="kaget"),
           A: pose((0.6, 0.3, 0), -5, ((5, 15, 5), (5, 15, 5)), (-30, 0, 0), eks="kaget"),
           N: pose((2.0, 0.7, 0), -15, ((5, 15, 5), (5, 15, 5)), (-30, 0, 0), eks="kaget")},
    "11": {AB: pose((-2.0, -1.6, 0), 190, kepala=(-28, 0, 0), eks="kaget"),
           B: pose((-0.7, -2.0, 0), 180, kepala=(-28, 0, 0), eks="kaget"),
           A: pose((0.7, -2.0, 0), 175, kepala=(-28, 0, 0), eks="kaget"),
           N: pose((2.0, -1.6, 0), 168, kepala=(-28, 0, 0), eks="kaget")},
    "12": {AB: pose((-1.0, 0.0, 0), 15, ((10, 0, 10), (30, 0, 50)), (-15, 0, 0))},
    "13": {A: pose((-0.5, 0.0, 0), 60, ((10, 15, 10), (10, 15, 10)), (0, 25, 0), eks="sedih", mulut="o"),
           N: pose((0.7, 0.0, 0), -60, ((40, 10, 50), (40, 10, 50)), (0, -25, 0), eks="sedih", mulut="buka")},
    "14": {B: pose((-3.0, 2.3, 0.5), 10, ((10, 40, 10), (10, 40, 10)), eks="kaget"),
           AB: pose((-1.6, 0.6, 0.6), 0, ((5, 40, 5), (5, 40, 5)), eks="kaget", mulut="o"),
           A: pose((-4.9, -0.8, 0.15), -10, eks="kaget"),
           N: pose((-4.2, -0.4, 0.15), 10, eks="kaget")},
    "15": {N: pose((-4.6, -0.6, 0.15), 30, ((10, 20, 10), (100, 20, 5)), (0, -25, 0), eks="marah")},
    "16": {A: pose((-1.6, 0.6, 0.6), -90, ((-40, 20, 10), (120, 10, 20)), badan=(-10, 0), eks="kaget", mulut="o"),
           B: pose((-3.2, 2.3, 0.5), -90, ((5, 30, 5), (5, 30, 5)), eks="senang")},
    "17": {AB: pose((-3.2, 2.2, 0.5), 25, ((-45, 8, 15), (-45, 8, 15)), (-8, 0, 0), eks="senang")},
    "18": {AB: pose((-4.6, -0.6, 0.15), 15, ((10, 20, 10), (10, 20, 10)), (5, 0, 0), eks="sedih", hati=2)},
    "19": {AB: pose((-4.6, -0.6, 0.15), 15, ((10, 20, 10), (130, 0, 120)), (-5, -10, 8), eks="senang", hati=2)},
    "20": {B: pose((4.6, 3.05, 0.0), -10, ((10, 60, 10), (10, 60, 10)), eks="senang", mulut="buka")},
    "21": {},
    "22": {A: pose((4.3, 1.7, 0.0), 55, ((40, 0, 20), (10, 10, 10)), (0, -15, 0), eks="kaget"),
           AB: pose((5.6, 1.6, 0.0), -55, ((5, 10, 5), (5, 10, 5)), (15, 10, 0), eks="sedih", hati=2)},
    "akhir": {A: pose((4.3, 1.7, 0.0), 55, ((40, 0, 20), (10, 10, 10)), (0, -15, 0), eks="kaget"),
              AB: pose((5.6, 1.6, 0.0), -55, ((5, 10, 5), (5, 10, 5)), (15, 10, 0), eks="sedih", hati=2)},
}

# kamera per shot: (posisi, sasaran, lensa, dorong) ; dorong = bagian jarak yang ditempuh kamera maju selama shot
KAMERA = {
    "1": ((0.2, -7.2, 2.6), (0.0, 1.2, 1.6), 28, 0.08),
    "2": ((-1.12, 1.55, 1.55), (-1.2, 2.35, 0.93), 40, 0.12),
    "3": ((-0.3, -3.6, 1.9), (-0.3, 1.4, 1.7), 40, 0.05),
    "4": ((-0.6, -1.7, 2.15), (-0.9, 1.6, 2.05), 50, 0.05),
    "5": ((0.9, -0.6, 2.4), (0.8, 3.0, 1.2), 32, 0.12),
    "6": ((3.4, -2.6, 2.0), (4.6, 2.8, 1.6), 40, 0.06),
    "7": ((1.2, -5.8, 3.3), (0.8, 1.6, 1.4), 26, 0.18),
    "8": ((0.2, -8.2, 7.0), (-0.3, 0.8, 0.6), 26, 0.06),
    "9": ((0.6, -2.3, 2.4), (-1.25, -0.4, 1.7), 34, 0.05),
    "10": ((-0.2, -4.8, 0.6), (-0.1, 1.0, 2.9), 20, 0.04),
    "11": ((0.2, -8.2, 1.5), (0.4, 1.5, 3.7), 26, 0.06),
    "12": ((-0.6, -2.6, 2.3), (-1.0, 0.0, 2.0), 40, 0.06),
    "13": ((0.1, -4.4, 2.5), (0.1, 0.8, 3.0), 28, 0.08),
    "14": ((0.4, -6.5, 9.5), (-0.6, 1.0, 0.8), 22, 0.05),
    "15": ((-3.8, -3.8, 2.2), (-4.4, -0.4, 1.9), 35, 0.06),
    "16": ((-0.3, -6.3, 2.2), (-0.2, 0.6, 1.8), 30, 0.04),
    "17": ((-1.4, -2.2, 2.4), (-3.2, 2.2, 1.8), 30, 0.05),
    "18": ((-3.6, -4.4, 2.6), (-4.4, -0.5, 1.9), 35, 0.06),
    "19": ((-3.9, -4.6, 2.5), (-4.45, -0.6, 2.0), 30, 0.08),
    "20": ((3.6, -1.0, 2.1), (4.6, 3.0, 1.5), 32, 0.08),
    "21": ((5.8, 1.15, 1.65), (5.8, 3.0, 1.6), 42, 0.15),
    "22": ((4.4, -2.0, 2.5), (5.1, 2.0, 2.0), 32, -0.10),
    "akhir": ((4.4, -2.0, 2.5), (5.1, 2.0, 2.0), 32, -0.04),
}

# papan melayang per shot, TV per shot, lava per shot
PAPAN_SHOT = {"11": "7level", "13": "selamanya", "14": "level1"}
TV_SHOT = {"5": "tv_pemain.png", "6": "tv_pemain.png", "7": "tv_cahaya.png"}
LAVA_SHOT = {"1"} | {str(k) for k in range(14, 23)} | {"akhir"}


class GerakZ(GK.Gerak):
    """Gerak dengan tinggi kaki (z) untuk berdiri di atas perabot dan melompat."""
    def __init__(self, r, f0, f1):
        super().__init__(r, f0, f1)
        self.z = np.zeros(len(self.x))

    def tulis(self):
        super().tulis()
        for j in range(len(self.x)):
            f = self.f0 + j
            self.r.root.location = (self.x[j], self.y[j], self.z[j])
            self.r.root.keyframe_insert("location", frame=f)


def _isi_pose(g, j0, j1, p):
    sl = slice(j0, j1 + 1)
    g.x[sl], g.y[sl], g.z[sl] = p["loc"]
    g.putar[sl] = R(p["putar"])
    for s in (0, 1):
        maju, samping, siku = p["lengan"][s]
        g.bahu_x[s, sl] = R(-maju)
        g.bahu_y[s, sl] = R(samping)
        g.siku[s, sl] = R(-siku)
        g.kaki[s, sl] = R(-p["kaki"][s])
    g.kep_x[sl] = R(p["kepala"][0])
    g.kep_z[sl] = R(p["kepala"][1])
    g.kep_y[sl] = R(p["kepala"][2])
    g.badan_x[sl] = R(p["badan"][0])
    g.badan_z[sl] = R(p["badan"][1])


def _f_vo(kode):
    return int(round(W.mulai_vo(kode) * FPS)) + 1


# ------------------------------------------------------------------ bangun
def bangun(folder, mutu="video"):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _URUTAN.clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, W.AKHIR

    NYATA, GAME = [], []

    # ------------------------------------------------ ruang tamu malam
    LANTAI = bpy.data.materials.new("lantai_ubin")
    LANTAI.use_nodes = True
    nt = LANTAI.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 0.9
    ck.inputs["Color1"].default_value = (0.78, 0.7, 0.58, 1)
    ck.inputs["Color2"].default_value = (0.66, 0.56, 0.44, 1)
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.3
    s0 = catat()
    TK.kotak("lantai", (40, 40, 0.1), (0, 0, -0.05), LANTAI, 0)
    DIND = TK.kain("dinding", (0.62, 0.74, 0.7), 0.9, 0.15)

    def dinding_berlubang(nama, m, tinggi):
        TK.kotak(nama, (23.95, 0.2, tinggi), (3.95 - 23.95 / 2, 3.3, tinggi / 2), m, 0)
        TK.kotak(nama, (14.75, 0.2, tinggi), (5.25 + 14.75 / 2, 3.3, tinggi / 2), m, 0)
        TK.kotak(nama, (1.3, 0.2, tinggi - 2.9), (4.6, 3.3, 2.9 + (tinggi - 2.9) / 2), m, 0)
    dinding_berlubang("dinding", DIND, 14)
    NYATA += baru_sejak(s0)

    KAYU = P("kayu", (0.4, 0.23, 0.12), 0.45)
    KAYU2 = P("kayu2", (0.55, 0.34, 0.18), 0.5)
    TK.kotak("plint", (40, 0.1, 0.2), (0, 3.16, 0.1), KAYU, 0.01)
    SOFA = TK.kain("sofa_biru", (0.18, 0.3, 0.52), 0.85, 0.3)
    TK.kotak("sofa_duduk", (2.4, 1.0, 0.5), (-3.2, 2.4, 0.25), SOFA, 0.08)
    TK.kotak("sofa_sandar", (2.4, 0.35, 0.95), (-3.2, 2.95, 0.9), SOFA, 0.08)
    for sx in (-1, 1):
        TK.kotak("sofa_lengan", (0.3, 1.05, 0.75), (-3.2 + sx * 1.3, 2.45, 0.45), SOFA, 0.08)
    for i, c in enumerate(((0.95, 0.62, 0.3), (0.9, 0.85, 0.7))):
        TK.kotak("bantal", (0.5, 0.18, 0.45), (-3.8 + i * 1.2, 2.65, 0.75), P(f"bantal{i}", c, 0.9), 0.08, rot=(R(-12), 0, R(8 - i * 16)))
    for i, (fx, fz, w, h, c) in enumerate(((-3.7, 2.9, 0.7, 0.55, (0.85, 0.7, 0.55)), (-2.7, 3.1, 0.6, 0.8, (0.5, 0.7, 0.85)))):
        TK.kotak(f"bingkai{i}", (w, 0.06, h), (fx, 3.18, fz), KAYU, 0.015)
        TK.kotak(f"foto{i}", (w - 0.12, 0.07, h - 0.12), (fx, 3.17, fz), P(f"foto{i}", c, 0.5), 0.005)
    # lampu berdiri: sumber cahaya yang terlihat
    TK.silinder("tiang", (0.06, 0.06, 1.9), (-4.7, 2.7, 0.95), P("logam", (0.2, 0.18, 0.15), 0.3, metal=0.8), None, 0.005)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.38, radius2=0.24, depth=0.45, location=(-4.7, 2.7, 2.05))
    bpy.context.object.data.materials.append(emis("tudung", (1, 0.78, 0.45), 6))
    bpy.ops.object.light_add(type="POINT", location=(-4.7, 2.6, 1.9))
    LAMPU = bpy.context.object
    LAMPU.data.energy = 300
    LAMPU.data.color = (1, 0.72, 0.42)
    LAMPU.data.shadow_soft_size = 0.3
    # meja kerja Abah + laci
    TK.kotak("meja_abah", (1.2, 0.7, 0.08), (-1.2, 2.85, 1.0), KAYU2, 0.02)
    TK.kotak("badan_meja", (1.2, 0.66, 0.5), (-1.2, 2.87, 0.71), KAYU2, 0.02)
    TK.kotak("laci", (0.9, 0.6, 0.22), (-1.2, 2.45, 0.78), KAYU, 0.015)
    for dx in (-0.5, 0.5):
        TK.kotak("kaki_mk", (0.08, 0.6, 0.46), (-1.2 + dx, 2.87, 0.23), KAYU, 0.01)
    TK.kotak("buku", (0.32, 0.24, 0.1), (-1.5, 2.85, 1.09), P("buku", (0.7, 0.2, 0.2), 0.6), 0.01)
    # TV, lemari, konsol
    TK.kotak("lemari_tv", (1.9, 0.6, 0.6), (0.8, 2.95, 0.3), KAYU, 0.03)
    TK.kotak("tv_bingkai", (1.7, 0.12, 1.0), (0.8, 3.05, 1.2), P("tv", (0.03, 0.03, 0.035), 0.3), 0.03)
    LAYAR = {"mati": bidang("layar_mati", (1.56, 0.88), (0.8, 2.985, 1.2), P("layar_mati", (0.02, 0.025, 0.03), 0.15))}
    for nama, kuat in (("tv_pemain.png", 2.5), ("tv_cahaya.png", 9)):
        LAYAR[nama] = bidang("layar_" + nama, (1.56, 0.88), (0.8, 2.984, 1.2), gambar("lyr_" + nama, nama, kuat))
    TK.kotak("konsol", (0.5, 0.36, 0.12), (1.45, 2.85, 0.66), P("konsol", (0.55, 0.55, 0.58), 0.4), 0.02)
    TK.kotak("kaset_tv", (0.22, 0.04, 0.16), (1.45, 2.8, 0.76), P("kaset_abu2", (0.25, 0.25, 0.28), 0.5), 0.005)
    TK.kotak("lampu_konsol", (0.05, 0.02, 0.03), (1.65, 2.66, 0.66), emis("led", (1, 0.15, 0.1), 8), 0.005)
    # jendela malam + gorden (bergoyang pelan)
    TK.kotak("jendela", (1.3, 0.08, 1.6), (2.9, 3.18, 2.0), emis("malam", (0.12, 0.18, 0.4), 1.2), 0.01)
    TK.kotak("kusen", (1.4, 0.1, 0.08), (2.9, 3.15, 2.0), KAYU, 0.01)
    TK.kotak("kusen2", (0.08, 0.1, 1.7), (2.9, 3.15, 2.0), KAYU, 0.01)
    TK.kotak("bulan", (0.2, 0.05, 0.2), (3.3, 3.13, 2.5), emis("bulan", (1, 0.95, 0.8), 4), 0.06)
    GORDEN = []
    for gx in (2.1, 3.7):
        e = TK.kosong("gantungan_gorden", (gx, 3.08, 3.0))
        TK.kotak("gorden", (0.42, 0.14, 2.2), (0, 0, -1.1), TK.kain("gorden", (0.92, 0.82, 0.6), 0.9, 0.4), 0.06, e)
        GORDEN.append(e)
    # pintu dapur / pintu keluar level
    TK.kotak("kusen_pintu_k", (0.12, 0.2, 2.9), (3.95, 3.2, 1.45), KAYU, 0.01)
    TK.kotak("kusen_pintu_n", (0.12, 0.2, 2.9), (5.25, 3.2, 1.45), KAYU, 0.01)
    TK.kotak("kusen_atas", (1.42, 0.2, 0.12), (4.6, 3.2, 2.9), KAYU, 0.01)
    s0 = catat()
    TK.kotak("dapur_terang", (1.2, 0.05, 2.85), (4.6, 3.45, 1.43), emis("dapur", (1, 0.8, 0.5), 2.5), 0.0)
    NYATA += baru_sejak(s0)
    s0 = catat()
    TK.kotak("pintu_cahaya", (1.2, 0.05, 2.85), (4.6, 3.45, 1.43), emis("pintu_game", (0.9, 1, 0.95), 9), 0.0)
    GAME += baru_sejak(s0)
    # meja tamu
    TK.kotak("meja_tamu", (1.3, 0.8, 0.1), (-1.6, 0.6, 0.55), KAYU2, 0.02)
    for dx in (-0.55, 0.55):
        for dy in (-0.3, 0.3):
            TK.kotak("kaki_mt", (0.07, 0.07, 0.5), (-1.6 + dx, 0.6 + dy, 0.25), KAYU, 0.01)
    TK.kotak("toples", (0.2, 0.2, 0.26), (-1.85, 0.6, 0.73), P("toples", (0.95, 0.65, 0.25), 0.15), 0.04)
    TK.kotak("remot", (0.1, 0.3, 0.04), (-1.3, 0.7, 0.62), P("remot", (0.1, 0.1, 0.1), 0.4), 0.01, rot=(0, 0, R(20)))
    RAK = P("rak", (0.82, 0.62, 0.38), 0.5)

    def rak(x, y, z):
        TK.kotak("rak", (1.0, 0.45, 0.08), (x, y, z), RAK, 0.01)
        TK.kotak("rak2", (1.0, 0.45, 0.08), (x, y, z + 0.4), RAK, 0.01)
        for dx in (-0.46, 0.46):
            TK.kotak("rak_sisi", (0.06, 0.45, 0.5), (x + dx, y, z + 0.2), RAK, 0.01)
        for k, c in enumerate(((0.9, 0.9, 0.88), (0.2, 0.2, 0.25), (0.7, 0.3, 0.2))):
            TK.kotak("sandal", (0.22, 0.35, 0.08), (x - 0.3 + k * 0.3, y, z + 0.09), P(f"sdl{k}", c, 0.6), 0.02)
    s0 = catat()
    rak(3.6, 0.6, 0.05)
    NYATA += baru_sejak(s0)
    s0 = catat()
    rak(0.6, 0.3, 1.0)
    RAK_GAME = baru_sejak(s0)
    GAME += RAK_GAME
    POT = P("pot", (0.75, 0.42, 0.28), 0.6)
    DAUN = P("daun", (0.2, 0.5, 0.22), 0.6)
    TANAMAN = []

    def tanaman(x, y, sk):
        TK.kotak("pot", (0.5 * sk, 0.5 * sk, 0.55 * sk), (x, y, 0.275 * sk), POT, 0.05)
        e = TK.kosong("rumpun", (x, y, 0.5 * sk))
        for i in range(9):
            a = i * 0.7
            TK.helai(e, (math.cos(a) * 0.08, math.sin(a) * 0.08, 0), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0), 0.7 * sk, 0.12 * sk, DAUN, pipih=0.25, runcing=0.8)
        TANAMAN.append(e)
    tanaman(6.9, 2.6, 1.4)
    tanaman(-5.6, 1.0, 1.2)
    s0 = catat()
    TK.kotak("karpet", (3.6, 2.4, 0.02), (-1.4, 0.4, 0.01), P("karpet", (0.75, 0.3, 0.25), 0.9), 0.01)
    NYATA += baru_sejak(s0)

    # ------------------------------------------------ dunia game
    s0 = catat()
    PETAK = bpy.data.materials.new("petak_game")
    PETAK.use_nodes = True
    nt = PETAK.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.2
    ck.inputs["Color1"].default_value = (0.25, 0.75, 0.45, 1)
    ck.inputs["Color2"].default_value = (0.18, 0.6, 0.36, 1)
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    TK.kotak("lantai_game", (40, 40, 0.1), (0, 0, -0.05), PETAK, 0)
    DG = bpy.data.materials.new("dinding_game")
    DG.use_nodes = True
    nt = DG.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.8
    br.inputs["Color1"].default_value = (0.42, 0.3, 0.62, 1)
    br.inputs["Color2"].default_value = (0.36, 0.25, 0.55, 1)
    br.inputs["Mortar"].default_value = (0.2, 0.12, 0.3, 1)
    br.squash = 1
    br.offset = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    dinding_berlubang("dinding_game", DG, 3.6)
    BALOK = []
    for i, (x, y, z, s, c) in enumerate(((-5, 5, 5, 0.8, (0.95, 0.5, 0.2)), (-1.5, 6, 6.2, 0.6, (0.3, 0.8, 0.95)), (2.5, 5.5, 5.4, 0.9, (0.95, 0.85, 0.3)),
                                         (6, 6, 6.5, 0.7, (0.6, 0.4, 0.9)), (4, 4.5, 4.4, 0.5, (0.4, 0.9, 0.5)), (-4, 4.5, 4.0, 0.5, (0.9, 0.4, 0.6)))):
        BALOK.append(TK.kotak(f"balok_terbang{i}", (s, s, s), (x, y, z), P(f"bt{i}", c, 0.5), 0.04, rot=(R(15 * i), R(20), R(10 * i))))
    GAME += baru_sejak(s0)
    # lava (naik dari bawah lantai di shot 14)
    s0 = catat()
    LAVA = bpy.data.materials.new("lava")
    LAVA.use_nodes = True
    nt = LAVA.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 0.8
    nz.inputs["Detail"].default_value = 4
    nz.inputs["W"].default_value = 0.0
    nz.inputs["W"].keyframe_insert("default_value", frame=1)
    nz.inputs["W"].default_value = W.AKHIR / FPS * 0.25
    nz.inputs["W"].keyframe_insert("default_value", frame=W.AKHIR)
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.4
    cr.color_ramp.elements[0].color = (0.25, 0.02, 0.0, 1)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = (1.0, 0.38, 0.03, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.3
    linear(LAVA.node_tree)
    LAVA_LANTAI = TK.kotak("lava", (40, 40, 0.1), (0, 0, 0.0), LAVA, 0)
    GELEMBUNG = []
    for i, (x, y) in enumerate(((-0.4, -0.8), (2.2, -1.5), (-3.8, -1.2), (3.4, 1.4), (0.8, -3))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18 + 0.05 * (i % 3), location=(x, y, 0.06))
        o = bpy.context.object
        o.scale = (1, 1, 0.5)
        o.data.materials.append(emis("gelembung", (1, 0.45, 0.08), 1.5))
        GELEMBUNG.append(o)
    bpy.ops.object.light_add(type="AREA", location=(0, -1, 0.3), rotation=(R(180), 0, 0))
    L = bpy.context.object
    L.data.energy = 300
    L.data.size = 12
    L.data.color = (1, 0.45, 0.15)
    for i, (x, y, z) in enumerate(((2.0, 0.8, 0.9), (3.0, 1.6, 0.7), (4.0, 2.4, 0.5))):
        TK.kotak(f"pijakan{i}", (0.7, 0.7, 0.2), (x, y, z), P(f"pjk{i}", (0.55, 0.5, 0.6), 0.6), 0.03)
    LAVA_OBJ = baru_sejak(s0)
    # bendera checkpoint, papan kayu
    s0 = catat()
    TK.silinder("tiang_bendera", (0.07, 0.07, 2.4), (-4.6, -0.6, 1.2), P("tiang_b", (0.85, 0.85, 0.88), 0.3, metal=0.6), None, 0.005)
    BENDERA = TK.kosong("engsel_bendera", (-4.6, -0.6, 2.1))
    TK.kotak("bendera", (0.8, 0.05, 0.5), (0.42, 0, 0), emis("bendera_hijau", (0.2, 0.9, 0.3), 1.5), 0.01, BENDERA)
    TK.kotak("alas_bendera", (1.4, 1.4, 0.15), (-4.6, -0.6, 0.07), P("alas_b", (0.55, 0.55, 0.62), 0.6), 0.03)
    TK.kotak("papan_kayu", (0.95, 0.06, 0.65), (5.8, 3.0, 1.6), KAYU, 0.01)
    bidang("papan_muka", (0.9, 0.6), (5.8, 2.965, 1.6), gambar("papan_kayu", "papan_kayu.png", 0.5))
    TK.silinder("tiang_papan", (0.06, 0.06, 1.3), (5.8, 3.05, 0.65), KAYU, None, 0.005)
    GAME += baru_sejak(s0)
    PAPAN = {}
    for nama, file, pos, uk in (("7level", "papan_7level.png", (0.4, 2.6, 5.0), (4.2, 1.84)),
                                ("selamanya", "papan_selamanya.png", (0.1, 2.6, 4.7), (3.2, 1.4)),
                                ("level1", "papan_level1.png", (0.6, 2.4, 4.2), (3.6, 1.6))):
        PAPAN[nama] = bidang("papan_" + nama, uk, pos, gambar("m_" + nama, file, 1.3))
    s0 = catat()
    EMAS = P("emas", (1, 0.75, 0.3), 0.25, metal=0.9)
    JP = TK.kosong("jam_pasir", (2.9, 1.8, 3.85))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.4, radius2=0.03, depth=0.6, location=(0, 0, -0.3))
    o = bpy.context.object
    o.data.materials.append(P("kaca_pasir", (0.9, 0.95, 1), 0.05))
    o.parent = JP
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.03, radius2=0.4, depth=0.6, location=(0, 0, 0.3))
    o = bpy.context.object
    o.data.materials.append(emis("pasir", (1, 0.8, 0.4), 2))
    o.parent = JP
    TK.kotak("jp_atas", (0.95, 0.95, 0.08), (0, 0, 0.65), EMAS, 0.02, JP)
    TK.kotak("jp_bawah", (0.95, 0.95, 0.08), (0, 0, -0.65), EMAS, 0.02, JP)
    JAMPASIR = baru_sejak(s0)

    # kaset: di laci (shot 2) dan di tangan Arga (shot 3-4)
    def buat_kaset(nama):
        e = TK.kosong(nama, (0, 0, 0))
        TK.kotak("kaset_badan", (0.36, 0.07, 0.24), (0, 0, 0), P("kaset_abu", (0.25, 0.25, 0.28), 0.5), 0.015, e)
        bidang("kaset_label", (0.3, 0.19), (0, -0.037, 0.0), gambar("kaset_lbl", "label_kaset.png", 0.4), induk=e)
        return e
    KASET_LACI = buat_kaset("kaset_laci")
    KASET_LACI.location = (-1.2, 2.35, 0.93)
    KASET_LACI.rotation_euler = (R(-80), 0, R(8))

    # ------------------------------------------------ tokoh berpiyama
    for n, f in (("arga", resep_arga), ("nayla", resep_nayla), ("bunda", resep_bunda), ("abah", resep_abah)):
        TK.RESEP[n] = f
    T = {n: TK.buat(n) for n in (A, N, B, AB)}
    KASET_TANGAN = buat_kaset("kaset_tangan")
    KASET_TANGAN.parent = T[A].siku[1]
    KASET_TANGAN.location = (0, -0.05, -0.5)
    for kode, putar_x in (("3", 100), ("4", 130)):           # menegakkan label melawan sudut lengan
        kunci(KASET_TANGAN, "rotation_euler", S[kode][0], R(putar_x), 0)
    konstan(KASET_TANGAN)

    HATI_M = emis("hati", (0.9, 0.05, 0.1), 1.2)
    HATI = {}

    def hati(induk, x):
        e = TK.kosong("hati", (x, 0, 0), induk)
        TK.kotak("h1", (0.16, 0.06, 0.16), (-0.06, 0, 0.04), HATI_M, 0.03, e, rot=(0, R(45), 0))
        TK.kotak("h2", (0.16, 0.06, 0.16), (0.06, 0, 0.04), HATI_M, 0.03, e, rot=(0, R(-45), 0))
        TK.kotak("h3", (0.17, 0.06, 0.17), (0, 0, -0.04), HATI_M, 0.03, e, rot=(0, R(45), 0))
        return e
    for n, r in T.items():
        base = TK.kosong("hati_base", (0, 0, 3.15), r.root)
        HATI[n] = [hati(base, x) for x in (-0.32, 0, 0.32)]

    # ------------------------------------------------ cahaya, dunia, kamera
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    BG = w.node_tree.nodes["Background"]
    bpy.ops.object.light_add(type="AREA", location=(1.5, -5.5, 5), rotation=(R(55), 0, R(12)))
    ISI = bpy.context.object
    ISI.data.size = 6
    bpy.ops.object.light_add(type="AREA", location=(0.8, 1.2, 1.2), rotation=(R(-90), 0, 0))
    TVL = bpy.context.object
    TVL.data.size = 1.6
    TVL.data.color = (0.4, 0.65, 1)
    bpy.ops.object.camera_add()
    CAM = bpy.context.object
    sc.camera = CAM
    CAM.data.sensor_fit = "VERTICAL"
    CAM.data.sensor_height = 36

    # ------------------------------------------------ keyframe per shot
    kode_urut = [k for k, _, _ in W.SHOT]
    semua_tokoh = {n: semua_anak(T[n].root) for n in T}
    ADA = {n: [] for n in T}           # (f0, f1) saat tokoh tampil
    for kode in kode_urut:
        f0, f1 = S[kode]
        nyata = NYATA_SHOT.get(kode, False)
        tampil_di(NYATA, f0, nyata)
        tampil_di(GAME, f0, not nyata)
        tampil_di(LAVA_OBJ, f0, (not nyata) and kode in LAVA_SHOT)
        for nama, o in PAPAN.items():
            tampil_di([o], f0, PAPAN_SHOT.get(kode) == nama)
        tampil_di(JAMPASIR, f0, kode == "11")
        tv = TV_SHOT.get(kode)
        for nama, o in LAYAR.items():
            tampil_di([o], f0, (tv == nama) if tv else nama == "mati")
        tampil_di(semua_anak(KASET_LACI), f0, kode == "2")
        tampil_di(semua_anak(KASET_TANGAN), f0, kode in ("3", "4"))
        # cahaya dan langit
        if nyata:
            kunci(BG.inputs[0], "default_value", f0, (0.05, 0.06, 0.12, 1))
            kunci(BG.inputs[1], "default_value", f0, 0.3)
            kunci(ISI.data, "energy", f0, 140)
            kunci(ISI.data, "color", f0, (0.75, 0.82, 1))
            kunci(LAMPU.data, "energy", f0, 300)
        else:
            kunci(BG.inputs[0], "default_value", f0, (0.35, 0.22, 0.6, 1))
            kunci(BG.inputs[1], "default_value", f0, 0.7)
            kunci(ISI.data, "energy", f0, 380)
            kunci(ISI.data, "color", f0, (1, 0.92, 0.85))
            kunci(LAMPU.data, "energy", f0, 120)
        kunci(TVL.data, "energy", f0, 0 if not tv else (60 if tv == "tv_pemain.png" else 900))
        # tokoh tampil/tidak
        for n in T:
            ada = n in POSE[kode]
            tampil_di(semua_tokoh[n], f0, ada)
            if ada:
                ADA[n].append((f0, f1))
        # hati per tokoh: hanya di dunia game
        for n in T:
            p = POSE[kode].get(n)
            for k, h in enumerate(HATI[n]):
                tampil_di(semua_anak(h), f0, bool(p) and (not nyata) and k < p["hati"])
        # kamera: dorong pelan dari posisi awal ke arah sasaran
        pos, sas, lensa, dorong = KAMERA[kode]
        pos, sas = mathutils.Vector(pos), mathutils.Vector(sas)
        for f, t in ((f0, 0.0), (f1, 1.0)):
            p = pos + (sas - pos) * dorong * t
            CAM.location = p
            CAM.rotation_euler = (sas - p).to_track_quat("-Z", "Y").to_euler()
            CAM.keyframe_insert("location", frame=f)
            CAM.keyframe_insert("rotation_euler", frame=f)
            CAM.data.lens = lensa
            CAM.data.keyframe_insert("lens", frame=f)
    # TV menyala di tengah shot 5 (setelah "kupasang")
    f0 = S["5"][0]
    tampil_di([LAYAR["mati"]], f0, True)
    tampil_di([LAYAR["tv_pemain.png"]], f0, False)
    kunci(TVL.data, "energy", f0, 0)
    fn = int(round((W.mulai_vo("5") + 1.6) * FPS))
    tampil_di([LAYAR["mati"]], fn, False)
    tampil_di([LAYAR["tv_pemain.png"]], fn, True)
    kunci(TVL.data, "energy", fn, 60)
    # lava naik di shot 14
    f0 = S["14"][0]
    kunci(LAVA_LANTAI, "location", f0 - 1, -0.22, 2)
    kunci(LAVA_LANTAI, "location", f0 + 30, 0.0, 2)
    kunci(LAVA_LANTAI, "location", 1, 0.0, 2)
    kunci(LAVA_LANTAI, "location", S["2"][0] - 1, 0.0, 2)
    kunci(LAVA_LANTAI, "location", S["2"][0], -0.22, 2)
    # hati Abah ketiga pecah di awal shot 18
    f0 = S["18"][0]
    h3 = HATI[AB][2]
    tampil_di(semua_anak(h3), f0, True)
    kunci(h3, "scale", f0, (1, 1, 1))
    kunci(h3, "scale", f0 + 10, (1.6, 1.6, 1.6))
    kunci(h3, "scale", f0 + 16, (0.01, 0.01, 0.01))
    tampil_di(semua_anak(h3), f0 + 17, False)
    kunci(h3, "scale", f0 + 17, (1, 1, 1))
    # Abah muncul lagi di bendera: membesar dari kecil
    kunci(T[AB].root, "scale", f0 - 1, (1, 1, 1))
    kunci(T[AB].root, "scale", f0 + 14, (0.15, 0.15, 0.15))
    kunci(T[AB].root, "scale", f0 + 26, (1.08, 1.08, 1.08))
    kunci(T[AB].root, "scale", f0 + 32, (1, 1, 1))

    for ob in [CAM]:
        linear(ob)
        linear(ob.data)
    for blok in (ISI.data, LAMPU.data, TVL.data, w.node_tree):
        konstan(blok)

    # ------------------------------------------------ latar bergerak
    for i, e in enumerate(GORDEN):
        for f in range(1, W.AKHIR + 1, 20):
            kunci(e, "rotation_euler", f, R(2.5) * math.sin(f / 37.0 + i * 1.3), 0)
            kunci(e, "rotation_euler", f, R(1.2) * math.sin(f / 51.0 + i), 1)
    for i, e in enumerate(TANAMAN):
        for f in range(1, W.AKHIR + 1, 24):
            kunci(e, "rotation_euler", f, R(2.0) * math.sin(f / 43.0 + i * 2), 1)
    for i, o in enumerate(BALOK):
        r0 = tuple(o.rotation_euler)
        z0 = o.location.z
        for f in range(1, W.AKHIR + 1, 30):
            o.rotation_euler = (r0[0] + f * 0.004, r0[1] + f * 0.003 * (1 if i % 2 else -1), r0[2] + f * 0.005)
            o.keyframe_insert("rotation_euler", frame=f)
            kunci(o, "location", f, z0 + 0.15 * math.sin(f / 40.0 + i), 2)
    for i, o in enumerate(GELEMBUNG):
        for f in range(1, W.AKHIR + 1, 12):
            s = 0.6 + 0.5 * abs(math.sin(f / 18.0 + i * 1.7))
            kunci(o, "scale", f, (s, s, 0.5 * s))
    for f in range(1, W.AKHIR + 1, 15):
        kunci(BENDERA, "rotation_euler", f, R(12) * math.sin(f / 9.0), 2)
    for nama, o in PAPAN.items():
        z0 = o.location.z
        for f in range(1, W.AKHIR + 1, 20):
            kunci(o, "location", f, z0 + 0.08 * math.sin(f / 25.0), 2)
    for f in range(1, W.AKHIR + 1, 20):
        kunci(JP, "rotation_euler", f, f * 0.01, 2)

    # ------------------------------------------------ gerak tokoh dan wajah
    G = {n: GerakZ(T[n], 1, W.AKHIR) for n in T}
    J = {n: GK.Jadwal(1, W.AKHIR, "netral", seed=i + 3) for i, n in enumerate(T)}
    MULUT_TETAP = {n: [None] * W.AKHIR for n in T}
    for kode in kode_urut:
        f0, f1 = S[kode]
        for n, p in POSE[kode].items():
            _isi_pose(G[n], f0 - 1, f1 - 1, p)
            for f in range(f0, f1 + 1):
                J[n].eks[f - 1] = p["eks"]
                MULUT_TETAP[n][f - 1] = p["mulut"]
    # lompatan Arga di shot 16: dari meja tamu ke rak sepatu melayang
    f0, f1 = S["16"]
    g = G[A]
    a, b_ = f0 + 25, f0 + 70
    for f in range(f0, f1 + 1):
        j = f - 1
        t = min(1.0, max(0.0, (f - a) / (b_ - a)))
        th = GK.halus(t)
        g.x[j] = -1.6 + (0.6 - -1.6) * th
        g.y[j] = 0.6 + (0.3 - 0.6) * th
        g.z[j] = 0.6 + (1.05 - 0.6) * th + 1.1 * math.sin(math.pi * t)
        lompat = math.sin(math.pi * t)
        g.kaki[0, j] = R(-35) * lompat
        g.kaki[1, j] = R(25) * lompat
        if f < a:
            g.z[j] = 0.6 - 0.08 * math.sin(math.pi * (f - f0) / max(1, a - f0))   # ancang-ancang
    # Abah masuk dari dapur di shot 6 (melangkah dua langkah)
    f0, f1 = S["6"]
    G[AB].jalan(f0, f0 + 28, (4.6, 3.4), (4.6, 2.85), langkah=20, ayun=24)
    G[AB].putar[f0 - 1:f1] = R(0)
    for kode in kode_urut[kode_urut.index("6") + 1:]:          # jalan() mengubah posisi sampai akhir film
        if AB in POSE[kode]:
            _isi_pose(G[AB], S[kode][0] - 1, S[kode][1] - 1, POSE[kode][AB])
    # Arga memasang kaset di shot 5: tangan maju lalu kembali
    f0, f1 = S["5"]
    G[A].lengan(1, f0 + 5, f0 + 25, bahu_x=-60, siku=-30, tahan=f0 + 40)
    G[A].lengan(1, f0 + 40, f0 + 55, bahu_x=-10, siku=-10, tahan=f1)
    # semua tokoh: napas dan kepala bergerak terus
    for i, n in enumerate(T):
        G[n].hidup(seed=i + 11, kuat=1.0)
    # bicara: mulut ikut VO, angguk dan gestur di suku kata keras
    for kode, siapa, teks in W.SHOT:
        if siapa in T and kode in W.KATA:
            fv = _f_vo(kode)
            puncak, n_ = J[siapa].bicara(str(W.FOLDER_VO / W.KATA[kode]["file"]), fv, teks)
            for pk in puncak:
                G[siapa].angguk(pk, 6, 9)
            if not (siapa == A and kode in ("3", "4")):
                G[siapa].gestur(0, puncak, 12)
    for n in T:
        G[n].tulis()

    # wajah per frame jadi urutan gambar (diperkecil supaya ringan)
    kecil = folder / "wajah_cache"
    kecil.mkdir(parents=True, exist_ok=True)
    kosong_png = folder / "wajah_kosong.png"
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(kosong_png)
    cache = {}

    def gambar_wajah(n, eks, kedip, mulut):
        kunci_ = (n, eks, kedip, mulut)
        if kunci_ not in cache:
            src = WJ.buat(n, eks, kedip, mulut)
            dst = kecil / Path(src).name
            if not dst.exists():
                im = Image.open(src)
                im.resize((int(im.width * 0.6), int(im.height * 0.6)), Image.LANCZOS).save(dst, optimize=True)
            cache[kunci_] = dst
        return cache[kunci_]

    for n in T:
        urut = folder / f"wajah_{n}"
        urut.mkdir(parents=True, exist_ok=True)
        tampak = np.zeros(W.AKHIR + 1, dtype=bool)
        for a_, b2 in ADA[n]:
            tampak[a_:b2 + 1] = True
        for f in range(1, W.AKHIR + 1):
            tujuan = urut / f"{f:04d}.png"
            if tujuan.exists():
                tujuan.unlink()
            if tampak[f]:
                j = f - 1
                mulut = J[n].mulut[j] or MULUT_TETAP[n][j]
                src = gambar_wajah(n, J[n].eks[j], J[n].kedip[j], mulut)
            else:
                src = kosong_png
            os.link(src, tujuan)
        img = bpy.data.images.load(str(urut / "0001.png"))
        img.name = f"wajah_seq_{n}"
        T[n].muka.image = img
        _URUTAN.append((img, str(urut), 1, W.AKHIR))

    # ------------------------------------------------ render
    TK.atur_render(1080, 1920, {"cepat": 50, "video": 100, "pratinjau": 100, "akhir": 100}[mutu],
                   {"cepat": 8, "video": 16, "pratinjau": 16, "akhir": 16}[mutu])
    sc.render.image_settings.file_format = "PNG"
    REF.update(T=T, CAM=CAM, HATI=HATI, ISI=ISI)
    sc.frame_set(1)
    return sc
