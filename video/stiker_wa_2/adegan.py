"""Video "Mukaku Jadi Stiker WA" Bagian 2 (Arga, gaya 3D mainan balok, 1080x1920, 30 fps).

Lanjut dari akhir bagian 1: Cekrek, flash HP Abah menyala di muka Arga dan Kak Nayla, jadilah stiker ke-48
"Kaget, Bos.". Abah tidak mau menghapus: ia ikut lomba stiker terlaris grup Warga RT 04 (hadiah sekarung beras dan
gelar Raja Stiker Kampung) dan memimpin 3.000 kali. Di peringkat dua ada "Ratu Dapur 1978": dibuat kemarin, sudah
2.900 kali, semua stikernya muka Abah (tidur di kursi teras, joget depan kipas, menangis nonton sinetron). Semua foto
diambil dari pintu dapur, di pojok satu foto ada ujung centong kayu. Mereka bertiga menoleh ke dapur: Bunda
mengaduk sayur sambil bersenandung, mengaku belum bisa menyimpan stiker, lalu HP-nya berbunyi: "Paket Ratu Dapur
1978 kini peringkat satu." HP Abah jatuh. Bunda mematikan kompor, menoleh sambil tersenyum: "Tapi kalau membuatnya,
Bunda jago." Bersambung.

Storyboard per kalimat ada di storyboard.md. Waktu tiap shot dan kata dari waktu.py (transkrip VO Xb).
Latar, benda, stiker, layar HP dan kamera di folder ini semuanya baru. Dipakai: tokoh/keluarga_cerah,
tokoh/wajah_hidup, arga/gerak_halus, jalan_halus, siku_halus, gerak_lanjut, mulut_sinkron, ekspresi_wajah,
cahaya_lembut, kamera_hidup, gerak_perbaikan.
"""
import math
import os
import shutil
from pathlib import Path

import bpy
from mathutils import Vector, Euler

from arga import render as R, bahan as M
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH, gerak_lanjut as GL
from arga import mulut_sinkron as MS, ekspresi_wajah as EW, cahaya_lembut as CL, kamera_hidup as KH
from arga import gerak_perbaikan as GP, duduk_halus as DH
from tokoh import keluarga_cerah as KC, wajah_hidup as WH

from . import waktu as W
from . import latar as LT
from . import benda as BD
from . import tekstur as TX
from . import layar as LY

FPS = W.FPS
F = W.F
S = W.S
AKHIR = W.AKHIR
VO = Path(__file__).resolve().parent / "vo.mp3"

# letak tokoh
PINTU_A = (1.1, 1.3)             # di ambang pintu dapur (sisi ruang tengah), menghadap Abah (-x)
PINTU_N = (1.1, 0.28)
NAYLA_TENGAH = (-1.05, 0.42)     # 3: maju ke tengah ruang tengah
NAYLA_SAMPING = (-2.0, -0.95)    # 5-15: berdiri di ujung selatan sofa
ARGA_LAMPU = (-2.25, 1.62)       # 8-15: berdiri di samping lampu lantai
ABAH_BERDIRI = (-2.0, 0.05)      # 15b
KARPET_A = (-1.45, 0.75)         # 16-19: duduk di bantal lantai di karpet, menghadap pintu dapur (+x)
KARPET_N = (-1.45, 0.2)
INTIP_A = (1.62, 0.82)           # 21-22: Arga di ambang pintu, Nayla dan Abah mengintip di belakangnya
INTIP_N = (1.18, 0.5)
INTIP_H = (1.18, 1.12)
DALAM_A = (1.92, 0.8)            # 23-28: bertiga sudah masuk dapur
DALAM_N = (1.7, 0.42)
DALAM_H = (1.72, 1.18)
MUNDUR_A = (1.66, 0.8)
MUNDUR_N = (1.5, 0.45)
MUNDUR_H = (1.5, 1.14)
BUNDA_KOMPOR = (3.75, 1.05)      # menghadap +y (ke kompor)
BUNDA_MAJU = (3.18, 0.58)         # 27: dua langkah mendekat, di sudut meja kayu
HP_JATUH = (2.06, 0.98)

_SIMPAN = {}
_T0 = [0.0]


def _catat(teks):
    import time
    if not _T0[0]:
        _T0[0] = time.time()
    print(f"[bangun] {time.time() - _T0[0]:7.1f} dtk  {teks}", flush=True)


def mulus(x):
    return GH.mulus(x)


def arah_ke(dx, dy):
    """Sudut putar tokoh (derajat) supaya wajahnya menghadap arah (dx, dy). Tokoh tanpa putaran menghadap -y."""
    return math.degrees(math.atan2(dx, -dy))


def kunci_tampak(ob, rentang, kecuali=None):
    obs = [o for o in [ob] + list(ob.children_recursive) if not (kecuali and kecuali(o))]
    for o in obs:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        for f0, f1 in rentang:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f0)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f1 + 1)
        if o.animation_data and o.animation_data.action:
            from arga.gerak import _fcurves
            for fc in _fcurves(o):
                if fc.data_path == "hide_render":
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"


def _pindah(j, g, f, ke, hadap):
    """Pindah seketika di frame f+1 (saat potongan shot, tidak terlihat). Langkah yang masih berjalan dipotong."""
    for i, (a, b, dr, kk, prof, bob) in enumerate(j.seg):
        if b >= f and a < f:
            n = max(1, f - 1 - a)
            x = prof[n] / prof[-1] if prof[-1] else 1.0
            ke_baru = (dr[0] + (kk[0] - dr[0]) * x, dr[1] + (kk[1] - dr[1]) * x)
            j.seg[i] = (a, a + n, dr, ke_baru, prof[:n + 1], bob[:n + 1])
    jr = g._j("akar", "rot", 2)
    jr.seg = [sg for sg in jr.seg if sg[0] < f]
    dari = j._posisi
    jarak = math.dist(dari, ke) / j.t.akar.scale[0]
    j.seg.append((f, f + 1, dari, ke, [0.0, jarak], [0.0, 0.0]))
    j._posisi = ke
    tuju = JH._sudut_terdekat(j._hadap, hadap)
    j._hadap = tuju
    g._j("akar", "rot", 2).ke(f + 1, 1, tuju)


class DudukLantai(GP.DudukTinggi):
    """Duduk di bantal lantai: pinggul turun hampir ke lantai, paha ke depan, betis lurus di lantai (lutut hampir lurus)."""

    def tanam(self):
        t, g = self.t, self.g
        drop = self.tk - self.z_duduk
        paha_ob = {k: [c for c in sendi.children if "_paha_" in c.name] for k, (sendi, lutut) in self.kaki.items()}
        for f in range(g.f0, g.f1 + 1):
            s, c = self._nilai(f)
            for i, v in ((2, -drop * s), (1, self.mundur * s)):
                t.pinggul.location[i] = JH._nilai(t.pinggul, "location", i, f) + v
                t.pinggul.keyframe_insert("location", index=i, frame=f)
            for ob, v in ((t.badan, self.condong * c + 3.0 * s), (t.leher, -0.55 * self.condong * c - 1.5 * s)):
                ob.rotation_euler[0] = JH._nilai(ob, "rotation_euler", 0, f) + math.radians(v)
                ob.keyframe_insert("rotation_euler", index=0, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                sendi.rotation_euler[0] = JH._nilai(sendi, "rotation_euler", 0, f) + math.radians(self.paha * s)
                lutut.rotation_euler[0] = JH._nilai(lutut, "rotation_euler", 0, f) + math.radians(14.0 * s)
                sendi.keyframe_insert("rotation_euler", index=0, frame=f)
                lutut.keyframe_insert("rotation_euler", index=0, frame=f)
                for ob in paha_ob[kode]:
                    ob.scale[1] = 1.0 - (1.0 - DH.PIPIH) * s
                    ob.keyframe_insert("scale", index=1, frame=f)
        for ob in [t.pinggul, t.badan, t.leher] + [o for p in self.kaki.values() for o in p] + \
                [o for v in paha_ob.values() for o in v]:
            GP._linear(ob)
        return self


class Pemeran:
    def __init__(self, t, acak, tinggi_kursi=0.36, f0=1, f1=None, langkah=0.4):
        self.t = t
        self.g = GH.Gerak(t, f0, f1 or AKHIR, acak=acak)
        self.s = SH.Siku(self.g)
        self.j = JH.Jalan(self.g, langkah=langkah, panjang=0.3)
        self.d = GP.DudukTinggi(self.g, self.j, tinggi_kursi=tinggi_kursi, duduk_awal=False, ayun_kaki=3)
        self.dl = None

    def lantai(self):
        self.dl = DudukLantai(self.g, self.j, tinggi_kursi=0.1, duduk_awal=False, paha=-88, condong=10, ayun_kaki=0)
        return self.dl

    def jalan(self, f, *titik):
        for p in titik:
            f = self.j.jalan(f, p)
        return f

    def pindah(self, f, ke, hadap):
        _pindah(self.j, self.g, f, ke, hadap)

    def tanam(self):
        self.s.tanam([self.j, self.d] + ([self.dl] if self.dl else []))


def mulut(t):
    def f_(f):
        return t.kepala.matrix_world @ Vector(t.titik_mulut)
    return f_


def depan_dada(t, x=0.06, y=-0.44, z=0.5):
    v = Vector((x, y, z))

    def f_(f):
        return t.badan.matrix_world @ v
    return f_


# ================================================================== HP: letak per frame
class LetakHP:
    def __init__(self, hp):
        self.hp = hp
        self.acara = []

    def genggam(self, f0, f1, t, sisi="R", naik=0.24, miring=0.0, arah=None):
        self.acara.append((f0, f1, "genggam", (t, sisi, naik, miring, arah)))

    def diam(self, f0, f1, lokasi, rotasi):
        self.acara.append((f0, f1, "diam", (lokasi, rotasi)))

    def fungsi(self, f0, f1, fn):
        """fn(f) -> (lokasi, rotasi) untuk gerak khusus (HP jatuh)."""
        self.acara.append((f0, f1, "fungsi", fn))

    def tanam(self, langkah=2):
        sc = bpy.context.scene
        hp = self.hp
        hp.animation_data_clear()
        frame = set()
        for f0, f1, _, _ in self.acara:
            frame.update(range(f0, f1 + 1, langkah))
            frame.update((f0, f1))
        for f in sorted(frame):
            ac = next((a for a in self.acara if a[0] <= f <= a[1]), None)
            if ac is None:
                continue
            sc.frame_set(f)
            jenis, data = ac[2], ac[3]
            if jenis == "genggam":
                t, sisi, naik, miring, arah = data
                tg = bpy.data.objects[f"{t.nama}_tangan_{sisi}"].matrix_world.translation
                mata = KH.wajah(t)(f) if arah is None else Vector(arah(f) if callable(arah) else arah)
                q = (mata - tg).normalized().to_track_quat("-Y", "Z")
                rot = q.to_euler()
                rot.rotate_axis("Y", math.radians(miring))
                lok = tg + q @ Vector((0, -0.03, naik))
                if lok.z < tg.z:
                    lok.z = tg.z
            elif jenis == "diam":
                lok, rot = Vector(data[0]), Euler(data[1])
            else:
                lok, rot = data(f)
                lok, rot = Vector(lok), Euler(rot)
            hp.location = lok
            hp.rotation_euler = rot
            hp.keyframe_insert("location", frame=f)
            hp.keyframe_insert("rotation_euler", frame=f)
        GH._linear(hp)
        kunci_tampak(hp, [(a[0], a[1]) for a in self.acara], kecuali=lambda o: "_hidup_" in o.name or "cahaya_layar" in o.name)


def sembunyi(ob, rentang):
    """Objek tidak terlihat kamera di dalam rentang frame (bayangannya tetap): kepala pemegang HP saat close-up layar."""
    from arga.gerak import _fcurves
    for o in [ob] + list(ob.children_recursive):
        o.visible_camera = True
        o.keyframe_insert("visible_camera", frame=1)
        for f0, f1 in rentang:
            o.visible_camera = False
            o.keyframe_insert("visible_camera", frame=f0)
            o.visible_camera = True
            o.keyframe_insert("visible_camera", frame=f1 + 1)
        for fc in _fcurves(o):
            if fc.data_path == "visible_camera":
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


_URUTAN = []


def _ganti_layar(sc, *_):
    f = sc.frame_current
    for img, folder, f0, f1 in _URUTAN:
        if f0 - 1 <= f <= f1 + 1:
            p = str(Path(folder) / f"{min(f1, max(f0, f)):04d}.png")
            if img.filepath != p:
                img.filepath = p


def _bahan_urutan(nama, folder_seq, f0, f1, emisi=1.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(Path(folder_seq) / f"{f0:04d}.png"), check_existing=False)
    img.name = nama
    tex.image = img
    tex.interpolation = "Linear"
    _URUTAN.append((img, str(folder_seq), f0, f1))
    if _ganti_layar not in bpy.app.handlers.frame_change_pre:
        bpy.app.handlers.frame_change_pre.append(_ganti_layar)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emisi
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def pasang_layar(nama, layar, folder, kol_tg, gambar_diam, emisi=1.0, kuat_cahaya=0.2):
    seq = Path(folder) / f"layar_{nama}"
    for kode in LY.SHOT_HP.get(nama, []):
        f0, f1 = W.S[kode]
        hidup = layar.copy()
        hidup.data = layar.data.copy()
        hidup.name = f"{layar.name}_hidup_{kode}"
        kol_tg.objects.link(hidup)
        hidup.parent = layar.parent
        hidup.location = layar.location + Vector((0, -0.0004, 0))
        hidup.data.materials.clear()
        hidup.data.materials.append(_bahan_urutan(f"{nama}_layar_{kode}", seq, f0, f1, emisi))
        kunci_tampak(hidup, [(f0, f1)])
    layar.data.materials.clear()
    layar.data.materials.append(M.gambar(f"{nama}_layar_diam", gambar_diam, 0.3, emisi=emisi))
    lt = R.lampu_bidang(f"{nama}_cahaya_layar", (0, 0, 0), (0, -1, 0), "#e6f2ff", watt=kuat_cahaya, ukuran=0.12, koleksi=kol_tg)
    lt.parent = layar.parent
    lt.location = (0, -0.05, 0)
    lt.rotation_euler = (math.radians(90), 0, 0)
    lt.visible_camera = False
    lt.data.use_shadow = False
    if LY.SHOT_HP.get(nama):
        kunci_tampak(lt, [W.S[k] for k in LY.SHOT_HP[nama]])


# ================================================================== bangun
def bangun(folder, mutu="video"):
    folder = Path(folder)
    sc = R.kosongkan()
    _URUTAN.clear()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = {"cepat": 10, "video": 16, "pratinjau": 16, "akhir": 16}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe0c8", 0.2)
    tx = TX.semua(folder / "tekstur")
    _catat("mulai")

    dari, sampai = int(os.environ.get("ARGA_DARI", 1)), int(os.environ.get("ARGA_SAMPAI", AKHIR))
    hanya = os.environ.get("ARGA_FRAME")
    if hanya:
        for f in [int(x) for x in hanya.split(",")]:
            for hp in LY.SHOT_HP:
                if LY.gambar_frame(hp, f) is not None:
                    LY.buat_semua(folder, hp, f, f)
    else:
        LY.buat_semua(folder, None, dari, sampai)
    for hp in LY.SHOT_HP:
        for kode in LY.SHOT_HP[hp]:
            f0, f1 = W.S[kode]
            for f in (f0, f1):
                LY.buat_semua(folder, hp, f, f)
            seb = folder / f"layar_{hp}" / f"{f0 - 1:04d}.png"
            if not seb.exists():
                shutil.copy(folder / f"layar_{hp}" / f"{f0:04d}.png", seb)
    diam = {}
    for hp in ("abah", "arga", "nayla", "bunda"):
        p = folder / f"layar_diam_{hp}.png"
        LY.layar_diam(hp).save(p)
        diam[hp] = p
    _catat("layar HP")

    L = LT.rumah(kol, kol_tg, tx)
    _catat("latar")

    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    sx, sy = L["sofa_titik"][1]
    awal = {"arga": (PINTU_A[0], PINTU_A[1], -90), "nayla": (PINTU_N[0], PINTU_N[1], -90),
            "bunda": (BUNDA_KOMPOR[0], BUNDA_KOMPOR[1], 180), "abah": (sx + 0.06, sy, 90)}
    for n, t in kel.items():
        x, y, r = awal[n]
        t.taruh(x, y, 0, math.radians(r), KC.SKALA[n])
        WH.pasang(t, folder)
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    P = {n: Pemeran(t, i * 3 + 2, LT.SOFA_DUDUK_Z - 0.04) for i, (n, t) in enumerate(kel.items())}
    pa, pb, pr, pn = P["abah"], P["bunda"], P["arga"], P["nayla"]
    for n in ("arga", "nayla", "bunda", "abah"):
        P[n].j._posisi = awal[n][:2]
        P[n].j._hadap = awal[n][2]

    # ---------------------------------------------------------- HP
    hp = {}
    hp["abah"] = BD.hp("hp_abah", kol, kol_tg, warna="#262a30", retak=True, flash=True)
    hp["arga"] = BD.hp("hp_arga", kol, kol_tg, warna="#2c4a78")
    hp["nayla"] = BD.hp("hp_nayla", kol, kol_tg, warna="#e8789a")
    hp["bunda"] = BD.hp("hp_bunda", kol, kol_tg, sarung_tx=tx["sarung_bunga"])
    for nama in ("abah", "arga", "nayla", "bunda"):
        pasang_layar(nama, hp[nama][1], folder, kol_tg, diam[nama], emisi=0.9 if nama == "abah" else 1.0)

    suara = MS.Suara(str(VO))
    UC = {}
    for siapa, t0, t1, teks in W.UCAPAN:
        UC.setdefault(siapa, []).append(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))

    _gerak_arga(pr, arga, L)
    _gerak_nayla(pn, nayla, L)
    _gerak_abah(pa, abah, L)
    _gerak_bunda(pb, bunda, L)
    _catat("jadwal keluarga")

    bpy.context.view_layer.update()
    E = {n: EW.Ekspresi(t, 1, AKHIR, acak=i + 5) for i, (n, t) in enumerate(kel.items())}
    _ekspresi(E)
    for n, daftar in UC.items():
        for u in daftar:
            E[n].bicara(u)
    for e in E.values():
        e.kedip_otomatis()
    for p in (pa, pb, pr, pn):
        p.tanam()
    _catat("keluarga ditanam")
    for e in E.values():
        e.tanam()

    # ---------------------------------------------------------- HP mengikuti tangan
    f_jatuh = S["25"][0] + 8
    lh = LetakHP(hp["abah"][0])
    lh.genggam(1, f_jatuh, abah, "R")
    titik_jatuh = {}

    def jatuh(f):
        sc_ = bpy.context.scene
        if "awal" not in titik_jatuh:
            lama = sc_.frame_current
            sc_.frame_set(f_jatuh)
            titik_jatuh["awal"] = hp["abah"][0].matrix_world.translation.copy()
            titik_jatuh["rot"] = hp["abah"][0].matrix_world.to_euler()
            sc_.frame_set(lama)
        p0 = titik_jatuh["awal"]
        r0 = titik_jatuh["rot"]
        ujung = Vector((HP_JATUH[0], HP_JATUH[1], 0.012))
        rot_lantai = Euler((math.radians(90), 0, math.radians(30)))
        x = (f - f_jatuh) / 11.0
        if x <= 1.0:
            p = p0.lerp(ujung, x)
            p.z = p0.z + (ujung.z - p0.z) * x * x
            r = Euler([r0[i] + (rot_lantai[i] - r0[i]) * x for i in range(3)])
            return p, r
        x2 = (f - f_jatuh - 11) / 7.0       # memantul sekali lalu diam
        if x2 <= 1.0:
            p = ujung + Vector((0.03 * x2, -0.02 * x2, 0.07 * math.sin(math.pi * x2)))
            r = Euler((rot_lantai[0] + 0.25 * math.sin(math.pi * x2), 0, rot_lantai[2] + 0.2 * x2))
            return p, r
        return ujung + Vector((0.03, -0.02, 0)), Euler((rot_lantai[0], 0, rot_lantai[2] + 0.2))
    lh.fungsi(f_jatuh + 1, AKHIR, jatuh)
    lh.tanam()
    la = LetakHP(hp["arga"][0])
    la.genggam(S["16"][0] - 4, S["19"][1], arga, "R")
    la.tanam()
    ln = LetakHP(hp["nayla"][0])
    ln.genggam(S["16"][0] - 4, S["19"][1], nayla, "R")
    ln.tanam()
    hbx, hby = LT.HP_BUNDA
    lb = LetakHP(hp["bunda"][0])
    f_ambil = S["28"][0] + 10
    lb.diam(1, f_ambil, (hbx, hby, LT.MEJA_KAYU_Z + 0.008), (math.radians(-90), 0, math.radians(200)))
    lb.genggam(f_ambil + 1, AKHIR, bunda, "L", arah=lambda f: Vector((MUNDUR_A[0], MUNDUR_A[1], 1.2)))
    lb.tanam()
    _SIMPAN["hp"] = hp
    _flash(hp["abah"], kol_tg)
    _muka_merah(abah)
    _getar_hp(hp["bunda"][0])
    _benda_pegang(kel, L)
    _catat("benda dipegang")

    _latar_bergerak(L)
    _catat("latar bergerak")
    for t in kel.values():
        t.kepala["ukuran_kepala"] = list(t.ukuran_kepala)
        t.kepala["titik_mata"] = list(getattr(t, "titik_mata", (0, 0, 0)))
        t.kepala["titik_mulut"] = list(t.titik_mulut)
    if os.environ.get("ARGA_SIMPAN_BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["ARGA_SIMPAN_BLEND"])
    _kamera(sc, kel, hp, L)
    _catat("kamera")
    sc.frame_set(1)
    return sc


# ================================================================== kilat flash dan getar HP
def _flash(hp_abah, kol_tg):
    """Lampu flash HP Abah menyala dua kali: 'Cekrek' dan 'menyala tepat di muka kami'."""
    akar, _, b_flash = hp_abah
    lt = R.lampu_titik("flash_cahaya", (0, 0, 0), "#f4f8ff", watt=0, jari=0.02, koleksi=kol_tg)
    lt.parent = akar
    lt.location = (-0.017, 0.04, 0.1)
    lt.visible_camera = False
    em = [n for n in b_flash.node_tree.nodes if n.type == "EMISSION"][0]
    kunci = [(1, 0.0)]
    for d in (W.kata(1, 0)[0] + 0.05, W.kata(1, 4)[0]):
        f = F(d)
        kunci += [(f - 1, 0.0), (f, 1.0), (f + 2, 0.7), (f + 6, 0.0)]
    for f, v in kunci:
        lt.data.energy = 260 * v
        lt.data.keyframe_insert("energy", frame=f)
        em.inputs["Strength"].default_value = 0.4 + 60 * v
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    _SIMPAN["flash"] = [F(W.kata(1, 0)[0] + 0.05), F(W.kata(1, 4)[0])]


def _muka_merah(t):
    """15a-15b: kulit Abah memerah bertahap (marah), lalu kembali normal di shot berikutnya."""
    m = t.bahan_kulit
    n = [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"][0]
    asli = tuple(n.inputs["Base Color"].default_value)
    merah = (0.85, 0.16, 0.1, 1.0)
    f0, f1 = S["15a"][0] + 4, S["15a"][0] + 30
    for f, x in ((1, 0.0), (f0, 0.0), (f1, 0.75), (S["15b"][1], 0.8), (S["15b"][1] + 1, 0.0)):
        n.inputs["Base Color"].default_value = tuple(asli[i] + (merah[i] - asli[i]) * x for i in range(4))
        n.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        from arga.gerak import _fcurves
        for fc in _fcurves(m.node_tree):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def _getar_hp(akar):
    """HP Bunda bergetar di meja saat berbunyi (23b): bergeser kecil-kecil ke kiri kanan."""
    f0 = S["23b"][0] + 4
    for i in range(0, 40, 2):
        f = f0 + i
        if not akar.animation_data:
            continue
        akar.location.x = LT.HP_BUNDA[0] + (0.004 if (i // 2) % 2 else -0.004) + i * 0.0004
        akar.keyframe_insert("location", index=0, frame=f)


# ================================================================== gerak tiap tokoh
def _gerak_arga(pr, arga, L):
    g, s = pr.g, pr.s
    # 1-2: di ambang pintu dapur, silau kena flash: menyipit, mundur setengah langkah
    f1 = S["1b"][0]
    g.toleh(1, -6, tunduk=0, durasi=2)
    g.condong(f1 + 4, maju=-8, durasi=6)
    s.raih(f1 + 2, "L", GL.titik(arga, "kepala", (0.12, -0.36, 0.22)), datang=6, tahan=24, pergi=10)
    g.condong(f1 + 40, maju=0, durasi=14)
    # 8-15: berdiri di samping lampu lantai, wajah datar menatap Abah
    f8 = S["8"][0]
    pr.pindah(f8 - 3, ARGA_LAMPU, arah_ke(-0.33, -1.6))
    g.toleh(f8 - 2, 0, tunduk=6, durasi=2)
    g.condong(f8 + 10, maju=-3, durasi=10)          # bahu turun, menghela napas
    g.angguk(f8 + 30, -6, durasi=10)
    g.toleh(S["15a"][0], -10, tunduk=0, durasi=8)
    # 16-19: duduk di bantal lantai di karpet, menatap HP, lalu mendongak ke dapur
    f16 = S["16"][0]
    pr.pindah(f16 - 6, KARPET_A, 90)
    dl = pr.lantai()
    dl.duduk(f16 - 5, durasi=2)
    s.raih(f16 - 4, "R", depan_dada(arga, 0.06, -0.48, 0.42), datang=2, tahan=S["19"][1] - f16, pergi=10)
    g.toleh(f16 - 3, -8, tunduk=22, durasi=2)
    g.toleh(S["17a"][0] + 20, -4, tunduk=26, durasi=8)
    f19 = S["19"][0]
    g.toleh(f19 + 6, -6, tunduk=4, durasi=24)        # pelan-pelan mendongak ke pintu dapur
    # 21-22: di ambang pintu dapur, bertanya
    f21 = S["21"][0]
    dl.berdiri(f21 - 5, durasi=2)
    pr.pindah(f21 - 4, INTIP_A, 90)
    g.toleh(f21 - 3, 0, tunduk=0, durasi=2)
    g.bicara_kepala(F(73.4), F(76.9), kuat=1.0)
    s.raih(F(73.4), "R", GL.titik(arga, "badan", (0.12, -0.36, 0.42)), datang=8, tahan=40, pergi=10)
    # 23-28: masuk dapur, membeku, lalu mundur saat Bunda mendekat
    f23 = S["23a"][0]
    pr.pindah(f23 - 3, DALAM_A, 90)
    g.toleh(f23 - 2, 30, tunduk=8, durasi=2)        # menoleh ke HP Bunda di meja (ke kanan tokoh = -y)
    g.toleh(S["23a"][0] + 2, -32, tunduk=10, durasi=8)
    g.toleh(S["25"][0] + 10, 20, tunduk=8, durasi=8)   # melirik HP Abah yang jatuh
    g.toleh(S["26b"][0], 0, tunduk=0, durasi=10)
    f27 = S["27"][0]
    pr.j.jalan(f27 + 6, MUNDUR_A, hadap_dulu=False)
    g.condong(f27 + 20, maju=-6, durasi=10)


def _gerak_nayla(pn, nayla, L):
    g, s = pn.g, pn.s
    f1 = S["1b"][0]
    g.toleh(1, 6, tunduk=0, durasi=2)
    # 1b: tangan menutupi mata, mundur setengah langkah
    s.raih(f1 + 1, "R", GL.titik(nayla, "kepala", (-0.05, -0.42, 0.42)), datang=5, tahan=30, pergi=10)
    g.condong(f1 + 3, maju=-10, durasi=6)
    g.condong(f1 + 40, maju=0, durasi=14)
    # 3: maju ke tengah ruang tengah, menunjuk Abah, berteriak
    f3 = S["3"][0]
    pn.pindah(f3 - 3, (NAYLA_TENGAH[0] + 0.45, NAYLA_TENGAH[1]), -90)
    pn.jalan(f3 + 1, NAYLA_TENGAH)
    s.raih(f3 + 14, "R", lambda f: nayla.badan.matrix_world @ Vector((-0.05, -0.62, 0.62)), datang=8,
           tahan=S["3"][1] - f3 - 10, pergi=10)
    g.bicara_kepala(F(10.3), F(11.7), kuat=1.8)
    g.condong(F(10.3), maju=10, durasi=6)
    g.condong(F(11.8), maju=2, durasi=10)
    # 5-15: berdiri di ujung selatan sofa, mengintip layar HP Abah
    f5 = S["5"][0]
    pn.pindah(f5 - 3, NAYLA_SAMPING, arah_ke(-0.5, 0.95))
    g.toleh(f5 - 2, 0, tunduk=18, durasi=2)
    g.condong(f5, maju=10, durasi=2)
    g.toleh(S["9a"][0], -6, tunduk=24, durasi=8)
    g.toleh(S["10c"][0], 10, tunduk=10, durasi=6)
    g.condong(S["15a"][0], maju=-6, durasi=8)
    # 16-19: duduk di bantal lantai, memeriksa foto, lalu menoleh ke dapur
    f16 = S["16"][0]
    pn.pindah(f16 - 6, KARPET_N, 90)
    dl = pn.lantai()
    dl.duduk(f16 - 5, durasi=2)
    s.raih(f16 - 4, "R", depan_dada(nayla, 0.06, -0.48, 0.42), datang=2, tahan=S["19"][1] - f16, pergi=10)
    g.toleh(f16 - 3, 8, tunduk=22, durasi=2)
    g.toleh(S["17a"][0], 20, tunduk=20, durasi=8)    # melirik HP Arga
    g.toleh(S["19"][0] + 14, 12, tunduk=2, durasi=24)
    # 21: mengintip dari balik bahu Arga
    f21 = S["21"][0]
    dl.berdiri(f21 - 5, durasi=2)
    pn.pindah(f21 - 4, INTIP_N, 90)
    g.toleh(f21 - 3, -12, tunduk=0, durasi=2)
    g.condong(f21, maju=6, samping=-8, durasi=4)
    # 23-28
    f23 = S["23a"][0]
    pn.pindah(f23 - 3, DALAM_N, 90)
    g.condong(f23 - 2, maju=0, samping=0, durasi=2)
    g.toleh(f23 - 2, -20, tunduk=8, durasi=2)
    g.toleh(S["25"][0] + 8, 26, tunduk=12, durasi=8)
    g.toleh(S["26b"][0], 0, tunduk=0, durasi=10)
    f27 = S["27"][0]
    pn.j.jalan(f27 + 4, MUNDUR_N, hadap_dulu=False)
    s.raih(f27 + 10, "R", GL.titik(nayla, "badan", (-0.32, -0.1, 0.4)), datang=8, tahan=60, pergi=None)   # memegang lengan Arga


def _gerak_abah(pa, abah, L):
    g, s = pa.g, pa.s
    sx, sy = L["sofa_titik"][1]
    pa.d.duduk(1, durasi=1)
    # 1a: HP diangkat setinggi mata ke arah pintu, jepret
    s.raih(1, "R", GL.titik(abah, "badan", (0.0, -0.62, 0.95)), datang=1, tahan=S["2a"][0] - 8, pergi=8)
    g.toleh(1, 0, tunduk=0, durasi=1)
    g.condong(1, maju=6, durasi=1)
    # 2-14: HP di depan dada, layar ke mata; 4a menggeleng, 4b telunjuk naik
    s.raih(S["2a"][0] - 6, "R", depan_dada(abah, 0.04, -0.48, 0.46), datang=6, tahan=S["15a"][1] - S["2a"][0] + 6, pergi=None)
    g.toleh(S["2a"][0] - 4, 0, tunduk=16, durasi=6)
    g.condong(S["2a"][0] - 4, maju=2, durasi=6)
    f4 = S["4a"][0]
    g.toleh(f4, 0, tunduk=0, durasi=4)
    for i in range(4):
        g.toleh(f4 + 4 + i * 8, 14 if i % 2 == 0 else -14, tunduk=0, durasi=7)
    g.toleh(f4 + 36, 0, tunduk=-4, durasi=6)
    f4b = S["4b"][0]
    s.raih(f4b + 2, "L", GL.titik(abah, "badan", (-0.2, -0.38, 0.95)), datang=8, tahan=S["4b"][1] - f4b - 10, pergi=10)
    g.bicara_kepala(F(15.36), F(17.74), kuat=1.3)
    for i in range(3):
        g.miring(f4b + 6 + i * 16, 6 if i % 2 == 0 else -6, durasi=12)
    g.toleh(S["5"][0], 0, tunduk=16, durasi=6)
    # 7: membusungkan dada, merapikan kerah
    f7 = S["7"][0]
    g.condong(f7 + 6, maju=-10, durasi=10)
    s.raih(f7 + 10, "L", GL.titik(abah, "badan", (-0.12, -0.3, 0.62)), datang=8, tahan=30, pergi=10)
    g.toleh(f7 + 6, 0, tunduk=-6, durasi=10)
    g.condong(S["8"][0] + 10, maju=2, durasi=10)
    g.toleh(S["9a"][0], 0, tunduk=16, durasi=6)
    # 10c: senyum hilang, condong ke layar
    g.condong(S["10c"][0], maju=8, durasi=4)
    g.toleh(S["11"][0], 0, tunduk=20, durasi=6)
    # 15a-15b: muka merah, berdiri dari sofa, melangkah, menoleh kiri kanan
    f15 = S["15a"][0]
    g.toleh(f15, 0, tunduk=2, durasi=4)
    g.condong(f15, maju=4, durasi=4)
    f15b = S["15b"][0]
    pa.d.berdiri(f15b - 4, durasi=8)
    pa.jalan(f15b + 6, ABAH_BERDIRI)
    s.raih(f15b + 10, "L", GL.titik(abah, "badan", (-0.3, -0.42, 0.75)), datang=8, tahan=24, pergi=10)
    g.bicara_kepala(F(52.86), F(54.74), kuat=1.6)
    g.toleh(f15b + 14, 22, tunduk=0, durasi=10)
    g.toleh(f15b + 30, -22, tunduk=0, durasi=10)
    g.toleh(f15b + 48, 0, tunduk=-4, durasi=8)
    # 16-19: kembali duduk di sofa, mencondongkan badan ke HP anak-anak, lalu menoleh ke dapur
    f16 = S["16"][0]
    pa.pindah(f16 - 6, (sx + 0.06, sy), 90)
    pa.d.duduk(f16 - 5, durasi=2)
    g.toleh(f16 - 4, 0, tunduk=14, durasi=2)
    g.condong(f16 - 4, maju=12, durasi=2)
    g.toleh(S["19"][0] + 20, 0, tunduk=-2, durasi=24)
    # 21: mengintip di belakang Arga
    f21 = S["21"][0]
    pa.d.berdiri(f21 - 6, durasi=2)
    pa.pindah(f21 - 4, INTIP_H, 90)
    g.toleh(f21 - 3, 12, tunduk=0, durasi=2)
    g.condong(f21, maju=6, samping=8, durasi=4)
    # 23-28: di dapur; 25: HP jatuh dari tangan, Abah membeku
    f23 = S["23a"][0]
    pa.pindah(f23 - 3, DALAM_H, 90)
    g.condong(f23 - 2, maju=0, samping=0, durasi=2)
    g.toleh(f23 - 2, -24, tunduk=10, durasi=2)
    s.raih(S["25"][0] - 20, "R", depan_dada(abah, 0.1, -0.42, 0.38), datang=10, tahan=26, pergi=None)
    g.lengan(S["25"][0] + 10, "R", (-4, 0, 6), durasi=6)
    g.toleh(S["26b"][0], 0, tunduk=0, durasi=10)
    f27 = S["27"][0]
    pa.j.jalan(f27 + 8, MUNDUR_H, hadap_dulu=False)


def _gerak_bunda(pb, bunda, L):
    g, s = pb.g, pb.s
    w = Vector(L["wajan_pusat"]) + Vector((0, 0, 0.1))

    def aduk(fr):
        a = fr / FPS * 2 * math.pi * 0.6
        return w + Vector((0.06 * math.cos(a), 0.05 * math.sin(a), 0.02))
    f_kompor = S["26a"][0]
    s.raih(1, "R", aduk, datang=1, tahan=f_kompor - 2, pergi=8)
    g.toleh(1, 6, tunduk=16, durasi=1)
    # bersenandung: kepala bergoyang pelan sepanjang ia di kompor, lebih jelas di 20b
    for i in range(0, f_kompor - 20, 26):
        g.miring(1 + i, 5 if (i // 26) % 2 else -5, durasi=22)
    f20b = S["20b"][0]
    g.toleh(f20b, 0, tunduk=4, durasi=8)
    g.bicara_kepala(f20b, S["20b"][1], kuat=0.6)
    # 22a: tetap mengaduk, bahu terangkat santai; 22b: menoleh sedikit dengan wajah polos
    f22 = S["22a"][0]
    g.bicara_kepala(F(77.82), F(80.6), kuat=0.9)
    g.condong(f22 + 2, maju=-4, durasi=6)
    g.toleh(S["22b"][0], 34, tunduk=4, durasi=10)     # positif = ke kiri tokoh = ke arah pintu
    g.toleh(S["22b"][1] - 6, 6, tunduk=16, durasi=12)
    # 26a: mematikan kompor dengan tangan kiri
    kenop = L["kenop"]
    s.raih(f_kompor - 6, "L", lambda f: kenop.matrix_world.translation + Vector((0, -0.04, 0.02)), datang=8, tahan=14, pergi=8)
    g.toleh(f_kompor - 6, 0, tunduk=24, durasi=8)
    # 26b: berbalik pelan ke arah mereka, tersenyum
    f26 = S["26b"][0]
    tuju = arah_ke(DALAM_A[0] - BUNDA_KOMPOR[0], DALAM_A[1] - BUNDA_KOMPOR[1])
    pb.j._hadap = JH._sudut_terdekat(pb.j._hadap, tuju)
    g.hadap(f26 + 2, pb.j._hadap, 22)
    g.toleh(f26 + 2, 0, tunduk=2, durasi=20)
    # centong di tangan kanan, terangkat sedikit
    s.raih(f26 + 6, "R", GL.titik(bunda, "badan", (0.24, -0.34, 0.5)), datang=10, tahan=AKHIR - f26 - 6, pergi=None)
    # 27: dua langkah mendekat
    f27 = S["27"][0]
    pb.j.jalan(f27 + 2, BUNDA_MAJU, hadap_dulu=False)
    g.bicara_kepala(F(95.34), F(97.5), kuat=1.0)
    # 28: mengambil HP dari meja dengan tangan kiri, mengangkatnya, centong di tangan kanan terangkat
    f28 = S["28"][0]
    hx, hy = LT.HP_BUNDA
    s.raih(f28, "L", lambda f: Vector((hx, hy, LT.MEJA_KAYU_Z + 0.04)), datang=10, tahan=1, pergi=None)
    s.raih(f28 + 12, "L", GL.titik(bunda, "badan", (-0.3, -0.5, 0.85)), datang=14, tahan=AKHIR - f28, pergi=None)
    s.raih(f28 + 30, "R", GL.titik(bunda, "badan", (0.3, -0.42, 0.95)), datang=14, tahan=AKHIR - f28, pergi=None)
    g.bicara_kepala(F(97.84), F(100.26), kuat=1.1)
    g.toleh(f28 + 2, 0, tunduk=-4, durasi=10)
    g.miring(F(99.5), 8, durasi=10)


def _ekspresi(E):
    ea, eb, er, en = E["abah"], E["bunda"], E["arga"], E["nayla"]
    for e in (er, en):
        e.emosi(1, "kaget")
    er.emosi(S["1b"][0] + 2, "kesal")
    en.emosi(S["1b"][0] + 2, "kesal")
    en.emosi(S["3"][0], "marah")
    en.alis(S["3"][0] + 6, -0.6)
    er.emosi(S["3"][0], "kesal")
    ea.emosi(1, "tawa")
    ea.emosi(S["2a"][0], "senang")
    ea.emosi(S["4a"][0], "ramah")
    ea.emosi(S["4b"][0], "senang")
    ea.alis(S["4b"][0] + 6, 0.9)
    ea.alis(S["4b"][0] + 30, 0.2)
    ea.emosi(S["7"][0], "senang")
    er.emosi(S["8"][0], "kesal")
    er.lirik(S["8"][0] + 10, 0.0, 0.5, durasi=8)
    en.emosi(S["5"][0], "curiga")
    en.emosi(S["9b"][0], "kaget")
    ea.emosi(S["9b"][0], "khawatir")
    ea.emosi(S["10c"][0], "kaget")
    ea.emosi(S["12a"][0], "kaget")
    en.emosi(S["12a"][0], "tawa")
    er.emosi(S["12a"][0], "tawa")
    ea.emosi(S["15a"][0], "marah")
    ea.alis(S["15a"][0], -0.8)
    en.emosi(S["15a"][0], "kaget")
    er.emosi(S["16"][0], "curiga")
    en.emosi(S["16"][0], "curiga")
    ea.emosi(S["16"][0], "curiga")
    er.emosi(S["18b"][0] + 6, "kaget")
    en.emosi(S["18b"][0] + 4, "kaget")
    ea.emosi(S["18b"][0] + 8, "kaget")
    for e in (er, en, ea):
        e.emosi(S["19"][0] + 20, "curiga")
    er.lirik(S["19"][0] + 4, 0.0, 0.3, durasi=12)
    eb.emosi(1, "senang")
    eb.emosi(S["20b"][0], "senang")
    eb.emosi(S["22a"][0], "ramah")
    eb.emosi(S["22b"][0], "netral")
    eb.alis(S["22b"][0] + 4, 0.6)
    er.emosi(S["21"][0], "curiga")
    en.emosi(S["21"][0], "curiga")
    ea.emosi(S["21"][0], "curiga")
    for e in (er, en, ea):
        e.emosi(S["23b"][0] + 6, "kaget")
    ea.emosi(S["25"][0], "kaget")
    eb.emosi(S["26a"][0], "netral")
    eb.emosi(S["26b"][0] + 14, "senang")
    for e in (er, en, ea):
        e.emosi(S["27"][0], "khawatir")
    eb.emosi(S["27"][0], "senang")
    eb.emosi(S["28"][0] + 50, "curiga")      # senyum licik
    eb.alis(F(99.5), 0.9)
    eb.alis(F(100.1), 0.1)
    eb.kedip(F(100.0))


# ================================================================== benda di tangan
def _benda_pegang(kel, L):
    sc = bpy.context.scene
    bunda = kel["bunda"]
    tg = bpy.data.objects["bunda_tangan_R"]
    ct = BD.centong("centong_bunda", bpy.data.collections["benda"])
    ct.scale = (1.35, 1.35, 1.35)
    f26 = S["26b"][0] + 6
    for f in list(range(1, AKHIR + 1, 2)) + [AKHIR]:
        sc.frame_set(f)
        p = tg.matrix_world.translation
        if f < f26:
            ct.location = p + Vector((0.0, 0.0, 0.12))
            ct.rotation_euler = (math.radians(-14), math.radians(8), 0)
        else:
            x = min(1.0, (f - f26) / 12)
            ct.location = p + Vector((0.0, 0.0, 0.12 - 0.02 * x))
            ct.rotation_euler = (math.radians(-14 + 4 * x), math.radians(8), 0)
        ct.keyframe_insert("location", frame=f)
        ct.keyframe_insert("rotation_euler", frame=f)
    GH._linear(ct)


# ================================================================== latar bergerak
def _latar_bergerak(L):
    for i, ob in enumerate(L["tirai"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.025 * math.sin(d * 0.8 + i), r0[1] + 0.015 * math.sin(d * 0.6 + i * 2), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(L["daun"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.02 * math.sin(d * 1.1 + i), r0[1] + 0.02 * math.sin(d * 0.9 + 2 * i), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(L["jemuran"]):
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            ob.rotation_euler = (0.08 * math.sin(d * 1.2 + i * 0.8), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)
    for ik, sp in L["ikan"]:
        BD.renang(ik, sp, 1, AKHIR)
    f_padam = S["26a"][0] + 14
    BD.gerak_uap(L["uap"], L["wajan_pusat"], 1, AKHIR, padam=f_padam)
    BD.gerak_jarum(L["jarum"], 1, AKHIR)
    # kipas angin berdiri berputar pelan dan kepalanya menoleh kiri-kanan
    poros = L["kipas"]
    for f in (1, AKHIR):
        poros.rotation_euler = (0, (f / FPS) * 1.4 * 2 * math.pi, 0)
        poros.keyframe_insert("rotation_euler", frame=f)
    BD._lurus(poros)
    ak = L["kipas_akar"]
    r0 = ak.rotation_euler[2]
    for f in range(1, AKHIR + 1, 10):
        ak.rotation_euler[2] = r0 + math.radians(20 * math.sin(f / FPS * 0.5))
        ak.keyframe_insert("rotation_euler", index=2, frame=f)
    # api kompor padam saat Bunda memutar kenop (26a)
    kenop = L["kenop"]
    r = kenop.rotation_euler.copy()
    for f, a in ((1, 0.0), (f_padam - 8, 0.0), (f_padam, 80.0)):
        kenop.rotation_euler = (r[0], math.radians(a), r[2])
        kenop.keyframe_insert("rotation_euler", frame=f)
    for k, ob in enumerate(L["api"]):
        s0 = ob.scale.copy()
        for f, v in ((1, 1.0), (f_padam - 3, 1.0), (f_padam + 2 + k % 3, 0.0)):
            ob.scale = (s0[0] * max(v, 0.001), s0[1] * max(v, 0.001), s0[2] * max(v, 0.001))
            ob.keyframe_insert("scale", frame=f)
        kunci_tampak(ob, [(1, f_padam + 4)])


# ================================================================== kamera per shot
def _kena(sc, dari, ke):
    dg = bpy.context.evaluated_depsgraph_get()
    arah = Vector(ke) - Vector(dari)
    jarak = arah.length
    hasil, lok, _, _, ob, _ = sc.ray_cast(dg, Vector(dari), arah.normalized(), distance=jarak + 0.05)
    if not hasil:
        return None, jarak
    return ob, (lok - Vector(dari)).length


def _milik(ob, nama):
    o = ob
    while o is not None:
        if o.name.startswith(nama + "_") or o.name == nama:
            return True
        o = o.parent
    return False


def _bersih(sc, cam, titik, nama, lebar=0.3):
    baik = total = 0
    w = Vector(titik)
    maju = (w - Vector(cam)).normalized()
    kanan = maju.cross(Vector((0, 0, 1))).normalized()
    atas = kanan.cross(maju).normalized()
    for dx in (-lebar, 0.0, lebar):
        for dz in (-0.22, 0.0, 0.18):
            p = w + kanan * dx + atas * dz
            ob, d = _kena(sc, cam, p)
            total += 1
            if ob is None or _milik(ob, nama) or d > (p - Vector(cam)).length - 0.12:
                baik += 1
            elif dx == 0.0 and dz == 0.0:
                return 0.0
    return baik / total


def _kamera(sc, kel, hp, L):
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    hidup = []
    rencana = []
    LENSA = {}
    wajah = KH.wajah

    def titik_wajah(t, f):
        sc.frame_set(f)
        return Vector(KH.wajah(t)(f))

    def shot(kode, dari, sasaran, lensa=35, fstop=2.0, ke=None, sasaran_ke=None, fokus=None, dorong=None, kejut=None,
             fokus_pindah=None, goyang=0.004):
        f0, f1 = S[kode]
        dari, sasaran = Vector(dari), Vector(sasaran)
        lensa = LENSA.pop(kode, lensa)
        if ke is None:
            ke = dari + (sasaran - dari) * 0.05
        k = R.Kamera("k_" + kode, tuple(dari), tuple(sasaran), lensa=lensa, fstop=fstop)
        GH.KameraHalus(k, acak=len(rencana), goyang=goyang).shot(f0, f1, tuple(dari), tuple(ke), tuple(sasaran),
                                                                tuple(sasaran_ke) if sasaran_ke is not None else None)
        kh = KH.KameraHidup(k, acak=len(rencana))
        kh.fokus(f0, fokus if fokus is not None else tuple(sasaran_ke if sasaran_ke is not None else sasaran), durasi=1)
        for fr, sas, dur in fokus_pindah or []:
            kh.fokus(fr, sas, durasi=dur)
        for fr, ln, dur in dorong or []:
            kh.dorong(fr, ln, durasi=dur)
        for fr, kuat, dur in kejut or []:
            kh.kejut(fr, kuat, dur)
        hidup.append((kh, f0, f1))
        rencana.append((f0, k))
        return k

    def W_(t, kode, frac=0.5):
        f0, f1 = S[kode]
        return titik_wajah(t, int(f0 + (f1 - f0) * frac))

    def depan(t, kode, jarak, sudut=0.0, dz=0.0, frac=0.5, lensa=30.0):
        f0, f1 = S[kode]
        f = int(f0 + (f1 - f0) * frac)
        sc.frame_set(f)
        w = Vector(KH.wajah(t)(f))
        arah0 = (t.kepala.matrix_world.to_3x3() @ Vector((0, -1, 0)))
        arah0.z = 0
        arah0.normalize()
        lebar = 0.62 * jarak + 0.35
        terbaik = None
        for ds in (0, 15, -15, 30, -30, 45, -45, 60, -60):
            for kj in (1.0, 0.8, 0.64):
                ln = max(17.0, lensa * kj)
                d = lebar * ln / 20.25
                arah = arah0.copy()
                arah.rotate(Euler((0, 0, math.radians(sudut + ds))))
                cam = w + arah * d + Vector((0, 0, dz * d / 1.5))
                skor = 0.0
                for fr in (f0 + 2, f, f1 - 2):
                    sc.frame_set(fr)
                    skor += _bersih(sc, cam, KH.wajah(t)(fr), t.nama, lebar=0.3)
                skor = skor / 3 - abs(ds) / 500 - (1 - kj) / 8
                if terbaik is None or skor > terbaik[0]:
                    terbaik = (skor, cam, ln)
                if skor > 0.97 - abs(ds) / 500 - (1 - kj) / 8:
                    break
            if terbaik[0] > 0.9:
                break
        sc.frame_set(f)
        LENSA[kode] = terbaik[2]
        print(f"[kamera] {kode}: skor {terbaik[0]:.2f} lensa {terbaik[2]:.0f}", flush=True)
        return terbaik[1], w

    def layar_hp(kode, nama_hp, jarak=0.3, lensa=30, geser=(0.0, 0.0), sudut=(0.0, 0.0), ke_jarak=None, fstop=8.0,
                 bidik=(0.0, 0.0), bidik_ke=None, kejut=None):
        """Close-up layar HP: kamera di depan layar, sasaran mengikuti HP tiap frame. bidik = (x, z) titik di layar
        (ruang HP, meter); bidik_ke = titik bidik di akhir shot (kamera bergeser pelan di layar)."""
        f0, f1 = S[kode]
        ob = hp[nama_hp][0]
        fm = (f0 + f1) // 2
        sc.frame_set(fm)
        mw = ob.matrix_world.copy()
        rot = Euler((math.radians(sudut[1]), 0, math.radians(sudut[0])))
        n2 = mw.to_3x3() @ (rot.to_matrix() @ Vector((0, -1, 0)))
        b0, b1 = Vector((bidik[0], 0, bidik[1])), Vector(((bidik_ke or bidik)[0], 0, (bidik_ke or bidik)[1]))
        k = R.Kamera("k_" + kode, tuple(mw @ b0 + n2.normalized() * jarak), tuple(mw @ b0), lensa=lensa, fstop=fstop)
        for f in range(f0, f1 + 1, 2):
            sc.frame_set(f)
            m = ob.matrix_world
            x = mulus((f - f0) / max(1, f1 - f0))
            b = b0.lerp(b1, x)
            n = (m.to_3x3() @ (rot.to_matrix() @ Vector((0, -1, 0)))).normalized()
            jr = jarak + ((ke_jarak if ke_jarak else jarak) - jarak) * x
            p = m @ b
            cam = p + n * jr + m.to_3x3() @ Vector((geser[0], 0, geser[1]))
            k.ke(f, cam, p)
        GH._linear(k.ob)
        GH._linear(k.sasaran)
        kh = KH.KameraHidup(k, acak=len(rencana))
        kh.fokus(f0, lambda f, ob=ob: ob.matrix_world @ Vector((bidik[0], -0.01, bidik[1])), durasi=1)
        for fr, kuat, dur in kejut or []:
            kh.kejut(fr, kuat, dur)
        hidup.append((kh, f0, f1))
        rencana.append((f0, k))
        return k

    def px(x, y):
        """Piksel layar (720x1520) -> (x, z) ruang HP (meter)."""
        return ((x / LY.UK[0] - 0.5) * 0.13 * 0.92, (0.5 - y / LY.UK[1]) * 0.27 * 0.94)

    # ---- 1: HP retak Abah dari depan (lensa dan flash), lalu Arga dan Nayla di ambang pintu dapur
    sc.frame_set(S["1a"][0] + 20)
    mw = hp["abah"][0].matrix_world.copy()
    belakang = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    pk = mw @ Vector((-0.03, 0.0, 0.06))
    shot("1a", pk + belakang * 0.42 + Vector((0.0, 0.0, 0.03)), pk, lensa=40, fstop=2.2, ke=pk + belakang * 0.34 + Vector((0, 0, 0.03)),
         fokus=tuple(pk), kejut=[(_SIMPAN["flash"][0], 0.01, 8)])
    wa, wn = W_(arga, "1b"), W_(nayla, "1b")
    tengah = (wa + wn) / 2
    shot("1b", (tengah.x - 1.75, tengah.y + 0.05, tengah.z - 0.05), tengah + Vector((0, 0, -0.12)), lensa=26, fstop=2.2,
         ke=(tengah.x - 1.55, tengah.y + 0.05, tengah.z - 0.05), fokus=wajah(nayla), kejut=[(_SIMPAN["flash"][1], 0.012, 10)])
    # ---- 2: layar HP Abah, foto jadi stiker
    layar_hp("2a", "abah", jarak=0.3, ke_jarak=0.26, lensa=30, sudut=(-6, 6))
    layar_hp("2b", "abah", jarak=0.24, ke_jarak=0.2, lensa=30, sudut=(8, 0), bidik=(0.0, -0.01))
    # ---- 3: Nayla di tengah ruang tengah, dari belakang sofa (rendah)
    wn = W_(nayla, "3", 0.6)
    shot("3", (LT.SOFA[0] - 0.2, LT.SOFA[1] - 1.25, 0.95), wn + Vector((0, 0, -0.1)), lensa=24, fstop=2.2,
         ke=(LT.SOFA[0] - 0.15, LT.SOFA[1] - 1.2, 0.94), fokus=wajah(nayla))
    # ---- 4: Abah menggeleng, telunjuk naik
    p, w = depan(abah, "4a", 1.4, sudut=-14, dz=-0.05)
    shot("4a", p, w + Vector((0, 0, -0.2)), lensa=28, fstop=2.4, fokus=wajah(abah))
    p, w = depan(abah, "4b", 0.75, sudut=16)
    shot("4b", p, w + Vector((0, 0, -0.02)), lensa=34, fstop=1.8, fokus=wajah(abah))
    # ---- 5-7: grup RT, poster, peringkat
    layar_hp("5", "abah", jarak=0.24, lensa=30, sudut=(4, 4), bidik=(0.0, 0.03), bidik_ke=(0.0, -0.03))
    layar_hp("6a", "abah", jarak=0.09, ke_jarak=0.075, lensa=30, bidik=px(188, 790), sudut=(-6, 4))
    layar_hp("6b", "abah", jarak=0.09, ke_jarak=0.08, lensa=30, bidik=px(381, 742), sudut=(8, -2))
    k7 = layar_hp("7", "abah", jarak=0.2, ke_jarak=0.62, lensa=30, sudut=(-10, 8), fstop=5.6)
    # ---- 8: Arga di samping lampu lantai, wajah datar
    p, w = depan(arga, "8", 0.95, sudut=45)
    shot("8", p, w + Vector((0, 0, -0.04)), lensa=32, fstop=1.8, fokus=wajah(arga))
    # ---- 9-11: peringkat kedua, info paket, daftar stiker
    layar_hp("9a", "abah", jarak=0.24, lensa=30, sudut=(0, 10), bidik=(0.0, 0.03), bidik_ke=(0.0, 0.0))
    layar_hp("9b", "abah", jarak=0.1, ke_jarak=0.075, lensa=30, bidik=px(380, 420), sudut=(6, 0))
    layar_hp("10a", "abah", jarak=0.16, lensa=30, sudut=(14, -6), bidik=px(360, 380))
    layar_hp("10b", "abah", jarak=0.12, ke_jarak=0.09, lensa=30, bidik=px(360, 580), kejut=[(S["10b"][1] - 8, 0.006, 8)])
    p, w = depan(abah, "10c", 0.7, sudut=-10)
    shot("10c", p, w, lensa=36, fstop=1.6, fokus=wajah(abah))
    layar_hp("11", "abah", jarak=0.18, ke_jarak=0.3, lensa=30, sudut=(0, 4))
    # ---- 12-14: stiker Abah
    layar_hp("12a", "abah", jarak=0.2, ke_jarak=0.17, lensa=30, sudut=(-6, 2), bidik=px(360, 700))
    layar_hp("12b", "abah", jarak=0.1, ke_jarak=0.085, lensa=30, sudut=(6, -4), bidik=px(340, 640))
    layar_hp("13", "abah", jarak=0.2, lensa=30, sudut=(4, 4), bidik=px(360, 700))
    layar_hp("14", "abah", jarak=0.2, ke_jarak=0.16, lensa=30, sudut=(-4, 2), bidik=px(360, 690))
    # ---- 15: Abah memerah, berdiri
    p, w = depan(abah, "15a", 0.85, sudut=-6, dz=-0.35)
    shot("15a", p, w + Vector((0, 0, 0.04)), lensa=32, fstop=1.8, fokus=wajah(abah), dorong=[(S["15a"][0] + 6, 40, 30)])
    wa_ = W_(abah, "15b", 0.6)
    shot("15b", (wa_.x + 2.55, wa_.y - 1.0, 1.15), wa_ + Vector((0, 0, -0.35)), lensa=30, fstop=2.8, ke=(wa_.x + 2.45, wa_.y - 0.96, 1.15),
         fokus=wajah(abah))
    # ---- 16-19: karpet
    wa, wn = W_(arga, "16"), W_(nayla, "16")
    tengah = (wa + wn) / 2
    shot("16", tengah + Vector((1.0, 0.82, 0.08)), tengah + Vector((0, -0.02, -0.2)), lensa=22, fstop=2.4,
         ke=tengah + Vector((0.94, 0.78, 0.07)), fokus=tuple(tengah))
    layar_hp("17a", "arga", jarak=0.17, lensa=30, sudut=(0, 4), bidik=px(360, 640))
    shot("17b", (tengah.x - 0.55, tengah.y + 0.1, 1.78), (LT.KOMPOR[0] - 0.4, LT.KOMPOR[1] - 0.35, 1.0), lensa=26, fstop=2.0,
         ke=(tengah.x - 0.45, tengah.y + 0.1, 1.76), fokus=(LT.DP["x0"] + 0.6, 1.0, 1.0))
    layar_hp("18a", "arga", jarak=0.22, lensa=30, sudut=(-4, 4))
    layar_hp("18b", "arga", jarak=0.12, ke_jarak=0.09, lensa=30, sudut=(6, 2), kejut=[(S["18b"][0] + 8, 0.006, 8)])
    wa = W_(arga, "19")
    shot("19", (1.2, 0.5, 1.2), (-1.9, 0.45, 0.88), lensa=22, fstop=3.2, ke=(1.1, 0.5, 1.19), fokus=wajah(arga),
         dorong=[(S["19"][0] + 20, 28, 50)])
    # ---- 20-22: Bunda di kompor
    wb = W_(bunda, "20a")
    shot("20a", (2.85, 1.62, 1.38), wb + Vector((0.15, 0.2, -0.35)), lensa=26, fstop=2.4, ke=(2.9, 1.6, 1.37), fokus=wajah(bunda))
    wb = W_(bunda, "20b")
    shot("20b", wb + Vector((-0.67, 0.8, 0.05)), wb + Vector((0.04, -0.03, -0.07)), lensa=30, fstop=1.8, ke=wb + Vector((-0.62, 0.75, 0.05)),
         fokus=wajah(bunda))
    wa = W_(arga, "21")
    shot("21", (wa.x + 1.5, wa.y - 0.15, wa.z + 0.05), wa + Vector((0, 0, -0.1)), lensa=28, fstop=2.2, ke=(wa.x + 1.38, wa.y - 0.15, wa.z + 0.05),
         fokus=wajah(arga))
    ka = W_(arga, "22a")
    wb = W_(bunda, "22a")
    shot("22a", ka + Vector((-0.22, -0.12, 0.66)), wb + Vector((0, 0, -0.25)), lensa=30, fstop=2.2, ke=ka + Vector((-0.2, -0.11, 0.64)),
         fokus=wajah(bunda))
    p, w = depan(bunda, "22b", 0.75, sudut=-10)
    shot("22b", p, w, lensa=34, fstop=1.6, fokus=wajah(bunda))
    # ---- 23-24: HP Bunda di meja
    hx, hy = LT.HP_BUNDA
    ph = Vector((hx, hy, LT.MEJA_KAYU_Z + 0.01))
    shot("23a", ph + Vector((-0.38, 0.3, 0.22)), ph, lensa=40, fstop=2.2, ke=ph + Vector((-0.33, 0.26, 0.2)), fokus=tuple(ph))
    layar_hp("23b", "bunda", jarak=0.26, ke_jarak=0.22, lensa=30, sudut=(0, 30), kejut=[(S["23b"][0] + 4, 0.006, 10)])
    layar_hp("24", "bunda", jarak=0.24, ke_jarak=0.19, lensa=30, sudut=(0, 22), bidik=px(360, 760))
    # ---- 25: HP Abah jatuh ke lantai (sudut sangat rendah)
    hj = Vector((HP_JATUH[0], HP_JATUH[1], 0.03))
    shot("25", hj + Vector((0.75, -0.2, 0.06)), hj + Vector((-0.2, 0.08, 0.16)), lensa=24, fstop=2.8, ke=hj + Vector((0.7, -0.19, 0.06)),
         fokus=tuple(hj), kejut=[(S["25"][0] + 19, 0.01, 8)])
    # ---- 26: kompor dimatikan, Bunda berbalik
    kn = L["kenop"].matrix_world.translation.copy()
    shot("26a", kn + Vector((-0.38, -0.12, 0.28)), kn + Vector((0, -0.01, 0)), lensa=30, fstop=2.8, ke=kn + Vector((-0.35, -0.11, 0.26)),
         fokus=tuple(kn))
    wb = W_(bunda, "26b", 0.8)
    shot("26b", (DALAM_A[0] + 0.45, 0.62, wb.z + 0.12), wb + Vector((0, 0, -0.2)), lensa=30, fstop=2.0, fokus=wajah(bunda),
         dorong=[(S["26b"][0] + 10, 40, 50)])
    # ---- 27-28: Bunda mendekat; close-up
    wa = W_(arga, "27", 0.8)
    shot("27", (BUNDA_MAJU[0] + 0.75, BUNDA_MAJU[1] - 1.0, 1.9), (wa.x, wa.y + 0.05, wa.z - 0.35), lensa=24, fstop=2.8,
         ke=(BUNDA_MAJU[0] + 0.68, BUNDA_MAJU[1] - 0.95, 1.88), fokus=wajah(arga))
    wb = W_(bunda, "28", 0.7)
    shot("28", (1.98, 0.62, wb.z + 0.02), wb + Vector((0, 0, -0.18)), lensa=30, fstop=2.0, ke=(2.06, 0.62, wb.z + 0.02), fokus=wajah(bunda))

    for nama_hp, t in (("abah", abah), ("arga", arga)):
        sembunyi(t.kepala, [W.S[k] for k in LY.SHOT_HP[nama_hp]])
    for kh, f0, f1 in hidup:
        kh.tanam(f0, f1)
    KH.pasang_potongan(sc, rencana)
    _SIMPAN["rencana"] = [(f, k.ob.name) for f, k in rencana]
