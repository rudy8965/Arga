"""Video "Mukaku Jadi Stiker WA" Bagian 3, penutup (Arga, gaya 3D mainan balok, 1080x1920, 30 fps).

Tiga menit sebelum lomba stiker RT ditutup, skor Abah (Raja Stiker 1975) dan Bunda (Ratu Dapur 1978) sama 3.500.
Kedua paket naik seribu kali dalam satu menit: satu nomor tak dikenal berfoto ayam jago membalas semua pesan di grup
keluarga besar dengan stiker mereka. Kak Nayla menelepon: "Halo, ini Nenek." Nenek tinggal sendirian di kampung,
matanya tak kuat membaca huruf kecil dan jarinya gemetar kalau mengetik. Abah jujur: stiker itu dibuat untuk Nenek,
dan Bunda menambahkan supaya Nenek bisa melihat muka mereka setiap hari. Lomba ditutup dengan dua juara; beras
diantar ke Nenek. Sabtu pagi mereka ke kampung, Arga memeluk Nenek paling dulu, Abah memotret berlima dan
menjadikannya stiker pertama paket baru; Nenek memakainya di grup: "Pulang, Bos." Tamat.

Storyboard per kalimat ada di storyboard.md. Waktu tiap shot dan kata dari waktu.py (transkrip VO Xb).
Latar, benda, tokoh Nenek, stiker, layar HP dan kamera di folder ini semuanya baru. Dipakai: tokoh/keluarga_cerah,
tokoh/wajah_hidup, arga/gerak_halus, jalan_halus, siku_halus, gerak_lanjut, mulut_sinkron, ekspresi_wajah,
cahaya_lembut, kamera_hidup, gerak_perbaikan (DudukTinggi, PelukSamping).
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
from . import nenek as NK

FPS = W.FPS
F = W.F
S = W.S
AKHIR = W.AKHIR
VO = Path(__file__).resolve().parent / "vo.mp3"

EW.EMOSI.setdefault("sipit_senyum", ("sipit", "naik", "senyum", 0.2))
EW.EMOSI.setdefault("haru", ("sedih", "biasa", "senyum", 0.3))
EW.EMOSI.setdefault("tegang", ("kaget", "marah", "diam", 0.0))
EW.EMOSI.setdefault("malu", ("senang", "biasa", "senyum", 0.35))

# ---------------------------------------------------------------- letak tokoh
# ruang tengah (tokoh tanpa putaran menghadap -y)
ARGA_K1, NAYLA_K1 = (-0.4, 0.28), (0.4, 0.28)            # 3-11: duduk di karpet membelakangi sofa
ARGA_K2, NAYLA_K2 = (-0.62, 0.4), (0.02, 0.52)          # 12-13a: Nayla menelepon, Arga di sampingnya
ARGA_K3, NAYLA_K3 = (-0.45, -0.2), (0.42, -0.25)        # 16-22: duduk di karpet menghadap sofa
# kampung
NENEK_PINTU = (LT.NX + 0.05, -0.8)                      # 24a: di teras depan pintu
NENEK_GERBANG = (LT.NX + 0.15, -5.2)                   # 24b-25b: di halaman dekat gerbang
ARGA_PELUK = (LT.NX - 0.42, -5.25)
NENEK_FOTO = (LT.NX + 0.0, -2.95)                       # 26a: swafoto di depan teras
ARGA_FOTO, NAYLA_FOTO = (LT.NX - 0.55, -3.05), (LT.NX + 0.55, -3.05)
BUNDA_FOTO, ABAH_FOTO = (LT.NX + 1.0, -3.45), (LT.NX - 1.05, -3.6)
NENEK_KURSI = (LT.KURSI_TERAS[0], LT.KURSI_TERAS[1] - 0.02)
ARGA_TERAS, NAYLA_TERAS = (LT.NX - 1.0, -1.45), (LT.NX - 0.45, -0.95)
ABAH_TERAS, BUNDA_TERAS = (LT.NX - 3.05, -1.4), (LT.NX - 3.4, -0.95)
# mobil: jalan sawah (23a melaju, 23b berhenti untuk shot dalam mobil), lalu parkir di depan gerbang (25a-)
MOBIL_23A = ((LT.SX - 9.0, 0.0), (LT.SX - 2.5, 0.0))
MOBIL_23B = (LT.SX + 12.0, 0.0)
MOBIL_PARKIR = (LT.NX + 0.95, -8.7)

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




class Pemeran:
    """Satu tokoh dengan alat geraknya: duduk sofa/kursi (d), duduk lantai (dl), duduk di jok mobil (dm)."""

    def __init__(self, t, acak, tinggi_kursi=0.42, f0=1, f1=None, langkah=0.4):
        self.t = t
        self.g = GH.Gerak(t, f0, f1 or AKHIR, acak=acak)
        self.s = SH.Siku(self.g)
        self.j = JH.Jalan(self.g, langkah=langkah, panjang=0.3)
        self.d = GP.DudukTinggi(self.g, self.j, tinggi_kursi=tinggi_kursi, duduk_awal=False, ayun_kaki=3)
        self.dl = None
        self.dm = None

    def lantai(self):
        if self.dl is None:
            self.dl = DudukLantai(self.g, self.j, tinggi_kursi=0.1, duduk_awal=False, paha=-88, condong=10, ayun_kaki=0)
        return self.dl

    def jok(self):
        if self.dm is None:
            self.dm = GP.DudukTinggi(self.g, self.j, tinggi_kursi=0.69, duduk_awal=False, ayun_kaki=0)
        return self.dm

    def jalan(self, f, *titik):
        for p in titik:
            f = self.j.jalan(f, p)
        return f

    def pindah(self, f, ke, hadap):
        _pindah(self.j, self.g, f, ke, hadap)

    def lain(self):
        return [self.j, self.d] + [x for x in (self.dl, self.dm) if x]

    def tanam(self):
        self.s.tanam(self.lain())


def kunci_z(t, daftar):
    """Tinggi akar tokoh (lantai teras 0,27 m, tanah 0) per frame, berganti seketika di potongan shot."""
    ak = t.akar
    for f, z in daftar:
        ak.location.z = z
        ak.keyframe_insert("location", index=2, frame=f)
    from arga.gerak import _fcurves
    for fc in _fcurves(ak):
        if fc.data_path == "location" and fc.array_index == 2:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def kunci_nilai(ob, jalur, daftar, index=None, konstan=True):
    for f, v in daftar:
        if index is None:
            setattr(ob, jalur, v)
            ob.keyframe_insert(jalur, frame=f)
        else:
            getattr(ob, jalur)[index] = v
            ob.keyframe_insert(jalur, index=index, frame=f)
    if konstan and ob.animation_data and ob.animation_data.action:
        from arga.gerak import _fcurves
        for fc in _fcurves(ob):
            if fc.data_path == jalur:
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


def di_telinga(t, sisi="R"):
    """HP menempel di telinga: di sisi kepala, layar menghadap kepala."""
    kw, kd, kh = t.ukuran_kepala
    s = 1 if sisi == "R" else -1

    def fn(f):
        m = t.kepala.matrix_world
        lok = m @ Vector((s * (kw / 2 + 0.03), -0.02, kh * 0.5))
        rot = (m.to_quaternion() @ Euler((math.radians(-10), 0, math.radians(-90 * s))).to_quaternion()).to_euler()
        return lok, rot
    return fn


def kepala_sisi(t, sisi="R", dz=0.5):
    kw, kd, kh = t.ukuran_kepala
    s = 1 if sisi == "R" else -1
    return GL.titik(t, "kepala", (s * (kw / 2 + 0.06), -0.04, kh * dz))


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
    R.dunia(sc, "#ffe0c8", 0.15)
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
    for hp in ("abah", "arga", "nayla", "bunda", "nenek"):
        p = folder / f"layar_diam_{hp}.png"
        LY.layar_diam(hp).save(p)
        diam[hp] = p
    _catat("layar HP")

    L = LT.ruang_tengah(kol, kol_tg, tx)
    N = LT.rumah_nenek(kol, kol_tg, tx)
    J = LT.jalan_sawah(kol, kol_tg, tx)
    mob = BD.mobil("mobil3", kol, kol_tg, tx, (MOBIL_23A[0][0], 0, 0), 0)
    _catat("latar")

    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    nk = NK.buat(folder, kol, kol_tg, tx)
    kel["nenek"] = nk
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    kursi = L["sofa_titik"]
    # Arga dan Kak Nayla baru masuk gambar di shot 3 (1a-2b hanya Abah dan Bunda): awalnya di luar ruangan
    awal = {"arga": (-9.0, -8.0, 0), "nayla": (-7.5, -8.0, 0),
            "abah": (kursi[0][0], kursi[0][1], -35), "bunda": (kursi[2][0], kursi[2][1], 35),
            "nenek": (NENEK_KURSI[0], NENEK_KURSI[1], 0)}
    for n, t in kel.items():
        x, y, r = awal[n]
        t.taruh(x, y, LT.TERAS_Z if n == "nenek" else 0, math.radians(r), NK.SKALA if n == "nenek" else KC.SKALA[n])
        WH.pasang(t, folder, NK.WAJAH if n == "nenek" else None)
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    NK.pasang_keriput(nk, folder)
    P = {}
    for i, (n, t) in enumerate(kel.items()):
        P[n] = Pemeran(t, i * 3 + 2, LT.KURSI_TERAS_Z if n == "nenek" else LT.SOFA_DUDUK_Z)
        P[n].j._posisi = awal[n][:2]
        P[n].j._hadap = awal[n][2]
    pa, pb, pr, pn, pk = P["abah"], P["bunda"], P["arga"], P["nayla"], P["nenek"]

    # ---------------------------------------------------------- HP
    hp = {}
    hp["abah"] = BD.hp("hp_abah", kol, kol_tg, warna="#262a30", retak=True)
    hp["arga"] = BD.hp("hp_arga", kol, kol_tg, warna="#2c4a78")
    hp["nayla"] = BD.hp("hp_nayla", kol, kol_tg, warna="#6a4aa8")
    hp["bunda"] = BD.hp("hp_bunda", kol, kol_tg, sarung_tx=tx["sarung_hp"])
    hp["nenek"] = BD.hp("hp_nenek", kol, kol_tg, warna="#d8d0bc", lebar=0.12, tinggi=0.24, tebal=0.02, lama=True)
    for nama in hp:
        pasang_layar(nama, hp[nama][1], folder, kol_tg, diam[nama], emisi=0.9 if nama == "abah" else 1.0)

    suara = MS.Suara(str(VO))
    UC = {}
    for siapa, t0, t1, teks in W.UCAPAN:
        UC.setdefault(siapa, []).append(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))

    _gerak_abah(pa, abah, kel, L)
    _gerak_bunda(pb, bunda, kel, L)
    _gerak_arga(pr, arga, kel, L)
    _gerak_nayla(pn, nayla, kel, L)
    _gerak_nenek(pk, nk, kel, N)
    _catat("jadwal keluarga")

    bpy.context.view_layer.update()
    E = {n: EW.Ekspresi(t, 1, AKHIR, acak=i + 5) for i, (n, t) in enumerate(kel.items())}
    _ekspresi(E)
    for n, daftar in UC.items():
        for u in daftar:
            E[n].bicara(u)
    for e in E.values():
        e.kedip_otomatis()
    # 25b: Arga memeluk Nenek dari samping (menggantikan Siku.tanam keduanya)
    peluk = GP.PelukSamping((pr.g, pr.s), (pk.g, pk.s))
    peluk.peluk(S["25b"][0] + 2, lama=S["25b"][1] - S["25b"][0] - 18, datang=12, pergi=10, siapa=("a", "b"), tepuk=2)
    for p in (pa, pb, pn):
        p.tanam()
    peluk.tanam(pr.lain(), pk.lain())
    _catat("keluarga ditanam")
    for e in E.values():
        e.tanam()
    kunci_z(nk, [(1, LT.TERAS_Z), (S["24b"][0] - 2, 0.0), (S["27"][0] - 6, LT.TERAS_Z)])
    for n in ("abah", "bunda", "arga", "nayla"):
        kunci_z(kel[n], [(1, 0.0), (S["27"][0] - 6, LT.TERAS_Z)])

    # ---------------------------------------------------------- mobil: melaju, berhenti, parkir; pintu belakang kiri
    _mobil(mob, kel)

    # ---------------------------------------------------------- HP mengikuti tangan
    la = LetakHP(hp["abah"][0])
    la.genggam(1, S["22a"][0] + 6, abah, "R")
    la.genggam(S["26a"][0] - 4, S["26b"][1], abah, "R")
    la.tanam()
    lb = LetakHP(hp["bunda"][0])
    lb.genggam(1, S["19"][1] + 10, bunda, "R", arah=lambda f: Vector(KH.wajah(arga)(f)) if f >= S["19"][0] else Vector(KH.wajah(bunda)(f)))
    # setelah 19 HP Bunda diletakkan di dudukan sofa sebelah kanannya (tidak lagi menutupi wajah)
    lb.diam(S["19"][1] + 12, AKHIR, (0.52, 1.3, LT.SOFA_DUDUK_Z + 0.012), (math.radians(-90), 0.0, math.radians(25)))
    lb.tanam()
    lr = LetakHP(hp["arga"][0])
    lr.genggam(S["3"][0] - 6, S["11b"][1], arga, "R")
    lr.genggam(S["16a"][0] - 4, S["20b"][1], arga, "R")
    lr.tanam()
    ln = LetakHP(hp["nayla"][0])
    ln.genggam(S["3"][0] - 6, S["11b"][1], nayla, "R")
    ln.fungsi(S["12"][0], S["12"][1], di_telinga(nayla, "R"))
    ln.genggam(S["13a"][0], S["13a"][1] + 30, nayla, "R")
    ln.tanam()
    lk = LetakHP(hp["nenek"][0])
    lk.fungsi(1, S["13b"][1], di_telinga(nk, "L"))
    lk.genggam(S["13b"][1] + 1, S["15b"][1], nk, "R", naik=0.2)
    lk.genggam(S["24a"][0] - 4, S["25a"][1], nk, "R", naik=0.12)
    lk.genggam(S["27"][0] - 4, AKHIR, nk, "R", naik=0.18)
    lk.tanam()
    _SIMPAN["hp"] = hp
    _catat("HP")

    _latar_bergerak(L, N, J, mob, kel, hp)
    _cahaya_waktu(sc, L, N, J, mob, kol_tg)
    _catat("latar bergerak dan cahaya")
    for t in kel.values():
        t.kepala["ukuran_kepala"] = list(t.ukuran_kepala)
        t.kepala["titik_mata"] = list(getattr(t, "titik_mata", (0, 0, 0)))
        t.kepala["titik_mulut"] = list(t.titik_mulut)
    if os.environ.get("ARGA_SIMPAN_BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["ARGA_SIMPAN_BLEND"])
    _kamera(sc, kel, hp, L, N, mob)
    _catat("kamera")
    sc.frame_set(1)
    return sc


# ================================================================== mobil
def _mobil(mob, kel):
    ak = mob["akar"]
    f23a, f23a1 = S["23a"]
    f23b = S["23b"][0]
    f25 = S["25a"][0]
    (x0, y0), (x1, y1) = MOBIL_23A
    kunci = [(1, (x0, y0)), (f23a, (x0, y0))]
    for f in range(f23a, f23a1 + 1, 2):
        x = (f - f23a) / max(1, f23a1 - f23a)
        kunci.append((f, (x0 + (x1 - x0) * x, y0)))
    kunci += [(f23b, MOBIL_23B), (f25, MOBIL_PARKIR)]
    for f, (x, y) in kunci:
        ak.location = (x, y, 0)
        ak.keyframe_insert("location", frame=f)
    from arga.gerak import _fcurves
    for fc in _fcurves(ak):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR" if f23a <= k.co[0] < f23a1 else "CONSTANT"
    # roda berputar saat melaju; badan mobil sedikit berguncang di jalan berbatu (23a-23b)
    for r in mob["roda"]:
        for f, a in ((f23a, 0.0), (f23b + 60, -2.2 * (f23b + 60 - f23a) / FPS * 3.0)):
            r.rotation_euler = (0, a, 0)
            r.keyframe_insert("rotation_euler", frame=f)
        BD._lurus(r)
    # pintu belakang kiri terbuka saat Arga turun (25a), tetap terbuka
    e = mob["engsel"]
    for f, a in ((1, 0.0), (f25 + 2, 0.0), (f25 + 12, 72.0)):
        e.rotation_euler = (0, 0, math.radians(a))
        e.keyframe_insert("rotation_euler", frame=f)
    # setir berbelok sedikit
    st = mob["setir"]
    r0 = st.rotation_euler.copy()
    for f in range(S["23b"][0], S["23b"][1] + 1, 6):
        st.rotation_euler = (r0[0], r0[1], math.radians(6 * math.sin(f / FPS * 2.4)))
        st.keyframe_insert("rotation_euler", frame=f)


def _jok(mob_pos, nama):
    """Titik jok mobil (dunia) untuk mobil berhenti di mob_pos menghadap +x."""
    lx, ly = {"depan_kiri": (0.27, 0.47), "depan_kanan": (0.27, -0.47), "belakang_kiri": (-0.93, 0.47),
              "belakang_kanan": (-0.93, -0.47)}[nama]
    return (mob_pos[0] + lx, mob_pos[1] + ly)


def _naik_mobil(p, nama_jok, sudah_berdiri=False):
    """Dari ruang tengah langsung duduk di jok mobil (23b), lalu ikut mobil ke depan rumah Nenek (25a)."""
    f = S["23a"][0]
    if sudah_berdiri:
        pass
    elif p.dl is not None:
        p.dl.berdiri(f - 8, durasi=2)
    else:
        p.d.berdiri(f - 8, durasi=2)
    f = S["23b"][0]
    p.pindah(f - 4, _jok(MOBIL_23B, nama_jok), 90)
    p.jok().duduk(f - 3, durasi=1)
    p.pindah(S["25a"][0] - 2, _jok(MOBIL_PARKIR, nama_jok), 90)


def _ke_foto(p, ke, hadap, dari_jok=True):
    f = S["26a"][0]
    if dari_jok:
        p.dm.berdiri(f - 8, durasi=2)
    p.pindah(f - 6, ke, hadap)


def _ke_teras(p, ke, hadap):
    p.pindah(S["27"][0] - 6, ke, hadap)


# ================================================================== gerak tiap tokoh
def _gerak_abah(pa, abah, kel, L):
    g, s = pa.g, pa.s
    kursi = L["sofa_titik"]
    pa.d.duduk(1, durasi=1)
    # 1b-4a: HP di depan dada, kepala maju mendekati layar, mata tak berkedip
    s.raih(1, "R", depan_dada(abah, 0.04, -0.46, 0.44), datang=1, tahan=S["4a"][1], pergi=None)
    g.toleh(1, 0, tunduk=14, durasi=1)
    g.condong(S["1b"][0] + 4, maju=12, durasi=16)
    g.toleh(S["1b"][0] + 4, 0, tunduk=22, durasi=16)
    # 4b: menoleh ke Bunda (di kanan tokoh) dan menuding dengan curiga
    f4 = S["4b"][0]
    g.toleh(f4 - 2, -62, tunduk=0, durasi=6)
    s.raih(f4 + 4, "L", lambda f: Vector(KH.wajah(kel["bunda"])(f)) * 0.35 + abah.badan.matrix_world @ Vector((0.1, -0.5, 0.7)) * 0.65,
           datang=8, tahan=S["4b"][1] - f4 - 6, pergi=6)
    g.condong(f4 + 2, maju=4, samping=-6, durasi=8)
    # 5-11: kembali menghadap depan, menatap HP
    f5 = S["5"][0]
    pa.pindah(f5 - 3, kursi[0], 0)
    g.toleh(f5 - 2, 0, tunduk=18, durasi=2)
    g.condong(f5 - 2, maju=6, samping=0, durasi=2)
    s.raih(f5 - 2, "R", depan_dada(abah, 0.04, -0.46, 0.44), datang=2, tahan=S["11b"][1] - f5, pergi=None)
    # 12: mencondongkan badan ke Nayla yang menelepon
    f12 = S["12"][0]
    g.condong(f12 - 4, maju=18, durasi=4)
    g.toleh(f12 - 4, -14, tunduk=10, durasi=4)
    # 16a: menunduk pelan, bahu turun, HP di pangkuan
    f16 = S["16a"][0]
    g.condong(f16 - 6, maju=4, durasi=4)
    s.raih(f16 - 6, "R", depan_dada(abah, 0.05, -0.36, 0.18), datang=4, tahan=S["20b"][1] - f16, pergi=None)
    g.toleh(f16 - 2, 0, tunduk=8, durasi=4)
    g.toleh(f16 + 4, 0, tunduk=30, durasi=22)
    # 16b: mengangkat wajah ke arah anak-anak, menghela napas
    f16b = S["16b"][0]
    g.toleh(f16b + 2, 8, tunduk=6, durasi=18)
    g.condong(f16b + 2, maju=-4, durasi=14)
    # 17: bicara sambil tersenyum malu
    g.bicara_kepala(F(57.14), F(60.4), kuat=0.9)
    g.toleh(S["17"][0] + 40, 4, tunduk=2, durasi=20)
    # 18-19: Bunda menyentuh lengannya, Abah menoleh ke Bunda sebentar lalu ke anak-anak
    g.toleh(S["18"][0] + 20, -24, tunduk=4, durasi=12)
    g.toleh(S["19"][0] + 10, 6, tunduk=2, durasi=14)
    # 21a-21b: HP diangkat lagi ke depan dada (lomba ditutup, pengumuman juara)
    s.raih(S["21a"][0] - 4, "R", depan_dada(abah, 0.04, -0.46, 0.44), datang=4, tahan=S["21b"][1] - S["21a"][0] + 2, pergi=6)
    # 21c: tos pelan dengan Bunda
    f21c = S["21c"][0]
    tos = lambda f: (abah.badan.matrix_world.translation + kel["bunda"].badan.matrix_world.translation) / 2 + Vector((0, -0.25, 0.95))   # noqa: E731
    s.raih(f21c - 2, "L", tos, datang=8, tahan=10, pergi=8)
    g.toleh(f21c - 2, -30, tunduk=-6, durasi=6)
    # 22a: berdiri cepat; 22b: menunjuk ke arah pintu depan (barat)
    f22 = S["22a"][0]
    g.toleh(f22 - 2, 0, tunduk=-4, durasi=4)
    pa.d.berdiri(f22 + 2, durasi=10)
    f22b = S["22b"][0]
    s.raih(f22b + 2, "R", GL.titik(abah, "badan", (0.75, -0.55, 0.85)), datang=8, tahan=S["22b"][1] - f22b - 8, pergi=None)
    g.toleh(f22b, 34, tunduk=-6, durasi=8)
    g.bicara_kepala(F(76.48), F(77.96), kuat=1.3)
    g.toleh(S["22b"][1] - 16, 0, tunduk=0, durasi=10)
    # 23b: menyetir
    _naik_mobil(pa, "depan_kiri", sudah_berdiri=True)
    f23 = S["23b"][0]
    setir = lambda f: Vector((MOBIL_23B[0] + 0.72, MOBIL_23B[1] + 0.45, 1.12))   # noqa: E731
    s.raih(f23 - 3, "L", lambda f: setir(f) + Vector((0, 0.13, 0.05)), datang=2, tahan=S["23b"][1] - f23, pergi=None)
    s.raih(f23 - 3, "R", lambda f: setir(f) + Vector((0, -0.13, 0.05)), datang=2, tahan=S["23b"][1] - f23, pergi=None)
    for k in range(0, S["23b"][1] - f23, 10):
        g.miring(f23 + k, 4 if (k // 10) % 2 else -4, durasi=9)
    # 26a: swafoto: lengan kanan lurus mengangkat HP tinggi di depan
    _ke_foto(pa, ABAH_FOTO, arah_ke(0.6, 1.0) + 180)
    f26 = S["26a"][0]
    s.raih(f26 - 4, "R", GL.titik(abah, "badan", (0.35, -0.85, 1.25)), datang=4, tahan=S["26b"][1] - f26, pergi=None)
    g.toleh(f26, 0, tunduk=-14, durasi=6)
    g.condong(f26, maju=-4, samping=4, durasi=6)
    # 27: berdiri di teras di sisi kursi Nenek
    _ke_teras(pa, ABAH_TERAS, 40)
    g.toleh(S["27"][0], -20, tunduk=8, durasi=8)


def _gerak_bunda(pb, bunda, kel, L):
    g, s = pb.g, pb.s
    kursi = L["sofa_titik"]
    pb.d.duduk(1, durasi=1)
    s.raih(1, "R", depan_dada(bunda, 0.04, -0.46, 0.44), datang=1, tahan=S["11b"][1], pergi=None)
    g.toleh(1, 0, tunduk=14, durasi=1)
    g.condong(S["1b"][0] + 4, maju=12, durasi=16)
    g.toleh(S["1b"][0] + 4, 0, tunduk=22, durasi=16)
    f4 = S["4b"][0]
    g.toleh(f4 - 2, 62, tunduk=0, durasi=6)
    s.raih(f4 + 6, "L", lambda f: Vector(KH.wajah(kel["abah"])(f)) * 0.35 + bunda.badan.matrix_world @ Vector((-0.1, -0.5, 0.7)) * 0.65,
           datang=8, tahan=S["4b"][1] - f4 - 8, pergi=6)
    g.condong(f4 + 2, maju=4, samping=6, durasi=8)
    f5 = S["5"][0]
    pb.pindah(f5 - 3, kursi[2], 0)
    g.toleh(f5 - 2, 0, tunduk=18, durasi=2)
    g.condong(f5 - 2, maju=6, samping=0, durasi=2)
    # 12: pindah ke dudukan tengah, mencondongkan badan ke Nayla
    f12 = S["12"][0]
    pb.pindah(f12 - 3, kursi[1], 0)
    g.condong(f12 - 2, maju=18, durasi=2)
    g.toleh(f12 - 2, 10, tunduk=12, durasi=2)
    # 16-19: di sebelah Abah; 18 menyentuh lengan Abah, bicara lembut; 19 menunjukkan foto Nenek di HP
    f16 = S["16a"][0]
    g.condong(f16 - 6, maju=2, durasi=4)
    g.toleh(f16 - 6, 18, tunduk=10, durasi=4)
    s.raih(f16 - 6, "R", depan_dada(bunda, 0.05, -0.36, 0.2), datang=4, tahan=S["19"][0] - f16, pergi=None)
    f18 = S["18"][0]
    s.raih(f18 + 2, "L", GL.titik(kel["abah"], "bahu_R", (0.04, -0.04, -0.18)), datang=10, tahan=S["18"][1] - f18 - 8, pergi=10)
    g.toleh(f18, 26, tunduk=2, durasi=10)
    g.miring(f18 + 10, 8, durasi=14)
    g.bicara_kepala(F(60.58), F(62.82), kuat=0.8)
    f19 = S["19"][0]
    g.toleh(f19, -4, tunduk=4, durasi=10)
    g.miring(f19, 0, durasi=10)
    s.raih(f19, "R", GL.titik(bunda, "badan", (0.24, -0.6, 0.36)), datang=10, tahan=S["19"][1] - f19, pergi=10)
    g.bicara_kepala(F(63.9), F(66.48), kuat=0.8)
    # 21c: tos pelan
    f21c = S["21c"][0]
    tos = lambda f: (kel["abah"].badan.matrix_world.translation + bunda.badan.matrix_world.translation) / 2 + Vector((0, -0.25, 0.95))   # noqa: E731
    s.raih(f21c - 2, "R", tos, datang=8, tahan=10, pergi=8)
    g.toleh(f21c - 2, 28, tunduk=-6, durasi=6)
    # 22b: menoleh ke arah tunjukan Abah, mengangguk
    g.toleh(S["22b"][0] + 6, 30, tunduk=0, durasi=10)
    g.angguk(S["22b"][0] + 26, 10)
    # 23b: duduk di sebelah Abah
    _naik_mobil(pb, "depan_kanan")
    g.toleh(S["23b"][0], -18, tunduk=2, durasi=10)
    _ke_foto(pb, BUNDA_FOTO, -20)
    g.toleh(S["26a"][0], -6, tunduk=-8, durasi=6)
    g.miring(S["26a"][0] + 2, -8, durasi=8)
    _ke_teras(pb, BUNDA_TERAS, 50)
    g.toleh(S["27"][0], -26, tunduk=10, durasi=8)


def _gerak_arga(pr, arga, kel, L):
    g, s = pr.g, pr.s
    dl = pr.lantai()
    dl.duduk(1, durasi=1)
    g.toleh(1, 0, tunduk=24, durasi=1)
    pr.pindah(S["3"][0] - 8, ARGA_K1, 0)
    s.raih(S["3"][0] - 6, "R", depan_dada(arga, 0.06, -0.46, 0.34), datang=2, tahan=S["11b"][1] - S["3"][0] - 14, pergi=8)
    # 3: mendongak dari HP, kepala miring heran
    f3 = S["3"][0]
    g.toleh(f3 + 6, 4, tunduk=-2, durasi=10)
    g.miring(f3 + 10, -12, durasi=12)
    # 5-11: menatap HP sendiri lalu ikut melirik HP Nayla
    f5 = S["5"][0]
    g.miring(f5, 0, durasi=8)
    g.toleh(f5, -8, tunduk=22, durasi=8)
    g.toleh(S["8"][0], -22, tunduk=18, durasi=10)
    # 11b: Arga asli menutup muka (sampai awal 12)
    f11 = S["11b"][1]
    s.raih(f11 - 20, "L", GL.titik(arga, "kepala", (-0.12, -0.38, 0.28)), datang=8, tahan=30, pergi=10)
    s.raih(f11 - 18, "R", GL.titik(arga, "kepala", (0.12, -0.38, 0.28)), datang=8, tahan=28, pergi=10)
    # 12: merapat ke Nayla, kepala condong ke HP
    f12 = S["12"][0]
    pr.pindah(f12 - 3, ARGA_K2, 15)
    g.toleh(f12 - 2, -24, tunduk=4, durasi=2)
    g.condong(f12 - 2, maju=6, samping=-8, durasi=2)
    # 16-22: menghadap sofa
    f16 = S["16a"][0]
    pr.pindah(f16 - 6, ARGA_K3, 180)
    g.condong(f16 - 5, maju=2, samping=0, durasi=2)
    g.toleh(f16 - 5, 6, tunduk=-8, durasi=2)
    s.raih(f16 - 4, "R", depan_dada(arga, 0.06, -0.48, 0.32), datang=2, tahan=S["20b"][1] - f16, pergi=None)
    # 20a-20b: menatap layar lalu tersenyum kecil, menunduk sedikit
    f20 = S["20a"][0]
    g.toleh(f20 - 4, 0, tunduk=22, durasi=6)
    g.toleh(S["20b"][0] + 20, 0, tunduk=12, durasi=16)
    g.angguk(S["20b"][0] + 36, 8)
    g.toleh(S["21a"][0], 4, tunduk=-6, durasi=8)
    g.angguk(S["22b"][0] + 28, 10)
    # 23b: duduk di belakang Abah
    _naik_mobil(pr, "belakang_kiri")
    f23 = S["23b"][0]
    for k in range(0, S["23b"][1] - f23, 12):
        g.miring(f23 + k, 3 if (k // 12) % 2 else -3, durasi=10)
    # 25a: turun dari mobil, berjalan ke Nenek; 25b memeluk dari samping (PelukSamping)
    f25 = S["25a"][0]
    pr.dm.berdiri(f25 + 8, durasi=10)
    pr.jalan(f25 + 16, (MOBIL_PARKIR[0] - 0.93, MOBIL_PARKIR[1] + 1.35), (ARGA_PELUK[0], ARGA_PELUK[1] - 0.6))
    g.toleh(f25 + 10, 0, tunduk=-4, durasi=8)
    f25b = S["25b"][0]
    pr.pindah(f25b - 1, ARGA_PELUK, 0)
    # 26a: swafoto; 27: di teras
    _ke_foto(pr, ARGA_FOTO, -10, dari_jok=False)
    g.toleh(S["26a"][0], 4, tunduk=-10, durasi=6)
    _ke_teras(pr, ARGA_TERAS, -30)
    g.toleh(S["27"][0], 20, tunduk=14, durasi=8)


def _gerak_nayla(pn, nayla, kel, L):
    g, s = pn.g, pn.s
    dl = pn.lantai()
    dl.duduk(1, durasi=1)
    g.toleh(1, 0, tunduk=24, durasi=1)
    f3 = S["3"][0]
    pn.pindah(f3 - 8, NAYLA_K1, 0)
    s.raih(f3 - 6, "R", depan_dada(nayla, 0.06, -0.46, 0.36), datang=2, tahan=S["11b"][1] - f3 + 2, pergi=6)
    g.toleh(f3 + 8, -4, tunduk=-2, durasi=10)
    g.miring(f3 + 12, 12, durasi=12)
    # 5-11: memegang HP di depan, mata mengikuti stiker
    f5 = S["5"][0]
    g.miring(f5, 0, durasi=8)
    g.toleh(f5, 0, tunduk=20, durasi=8)
    for k, kode in enumerate(("7a", "8", "9b", "10", "11b")):
        g.toleh(S[kode][0], 6 if k % 2 else -4, tunduk=20, durasi=10)
    # 12: duduk tegak, HP di telinga
    f12 = S["12"][0]
    pn.pindah(f12 - 3, NAYLA_K2, 0)
    g.condong(f12 - 2, maju=-4, durasi=2)
    g.toleh(f12 - 2, 0, tunduk=2, durasi=2)
    s.raih(f12 - 2, "R", kepala_sisi(nayla, "R", 0.42), datang=2, tahan=S["12"][1] - f12 + 2, pergi=6)
    # 13a: HP diturunkan ke depan (pengeras suara)
    f13 = S["13a"][0]
    s.raih(f13 + 2, "R", depan_dada(nayla, 0.04, -0.46, 0.46), datang=4, tahan=S["13a"][1] - f13 + 30, pergi=10)
    g.toleh(f13 + 2, 0, tunduk=18, durasi=6)
    # 16-22
    f16 = S["16a"][0]
    pn.pindah(f16 - 6, NAYLA_K3, 180)
    g.condong(f16 - 5, maju=0, durasi=2)
    g.toleh(f16 - 5, -6, tunduk=-8, durasi=2)
    g.toleh(S["18"][0] + 6, 8, tunduk=-4, durasi=10)
    g.angguk(S["22b"][0] + 24, 10)
    # 23b: belakang kanan, menunjuk ke luar jendela
    _naik_mobil(pn, "belakang_kanan")
    f23 = S["23b"][0]
    s.raih(f23 + 6, "R", GL.titik(nayla, "badan", (0.6, -0.35, 0.95)), datang=8, tahan=24, pergi=8)
    g.toleh(f23 + 4, -40, tunduk=-4, durasi=8)
    # 26a: menarik Bunda masuk bingkai foto
    _ke_foto(pn, NAYLA_FOTO, 10)
    f26 = S["26a"][0]
    s.raih(f26 - 2, "R", GL.titik(kel["bunda"], "bahu_L", (0.0, 0.0, -0.15)), datang=8, tahan=S["26b"][1] - f26, pergi=None)
    g.miring(f26 + 2, 8, durasi=8)
    g.toleh(f26, -4, tunduk=-10, durasi=6)
    _ke_teras(pn, NAYLA_TERAS, -45)
    g.toleh(S["27"][0], 24, tunduk=12, durasi=8)


def _gerak_nenek(pk, nk, kel, N):
    g, s = pk.g, pk.s
    pk.d.duduk(1, durasi=1)
    g.condong(1, maju=8, durasi=1)          # badan sedikit bungkuk
    # 13b: HP di telinga kiri, senyum lebar
    s.raih(1, "L", kepala_sisi(nk, "L", 0.46), datang=1, tahan=S["13b"][1], pergi=8)
    g.toleh(1, -6, tunduk=-2, durasi=1)
    g.bicara_kepala(F(46.64), F(48.22), kuat=1.0)
    # 15a: HP didekatkan ke wajah, kepala maju mundur menyipit
    f15 = S["15a"][0]
    s.raih(f15 - 6, "R", GL.titik(nk, "kepala", (0.02, -0.5, 0.24)), datang=4, tahan=S["15b"][1] - f15, pergi=None)
    for k in range(3):
        g.condong(f15 + k * 20, maju=14 if k % 2 == 0 else 4, durasi=16)
    g.toleh(f15, 0, tunduk=6, durasi=6)
    # 24a: berdiri di teras depan pintu, berjinjit melihat ke jalan
    f24 = S["24a"][0]
    pk.d.berdiri(f24 - 8, durasi=2)
    pk.pindah(f24 - 6, NENEK_PINTU, 0)
    g.condong(f24 - 5, maju=-2, durasi=2)
    g.toleh(f24, -10, tunduk=-10, durasi=10)
    g.toleh(f24 + 30, 8, tunduk=-10, durasi=12)
    s.raih(f24 - 4, "R", depan_dada(nk, 0.06, -0.4, 0.36), datang=2, tahan=S["25a"][1] - f24, pergi=None)
    # 24b-25b: di halaman dekat gerbang; 25b dipeluk Arga, tertawa
    f24b = S["24b"][0]
    pk.pindah(f24b - 2, NENEK_GERBANG, 0)
    g.condong(f24b - 1, maju=6, durasi=2)
    g.toleh(f24b, 0, tunduk=4, durasi=6)
    g.toleh(S["25a"][0], 0, tunduk=-4, durasi=6)
    # 26a: swafoto berlima
    pk.pindah(S["26a"][0] - 6, NENEK_FOTO, 0)
    g.toleh(S["26a"][0], 0, tunduk=-12, durasi=6)
    g.miring(S["26a"][0] + 2, 6, durasi=8)
    # 27: duduk di kursi teras, mengetuk layar dengan satu jari, mantap
    f27 = S["27"][0]
    pk.pindah(f27 - 6, NENEK_KURSI, 0)
    pk.d.duduk(f27 - 5, durasi=2)
    g.miring(f27 - 4, 0, durasi=2)
    s.raih(f27 - 4, "R", depan_dada(nk, 0.06, -0.42, 0.4), datang=2, tahan=AKHIR - f27, pergi=None)
    s.raih(f27 + 10, "L", GL.titik(nk, "badan", (0.02, -0.52, 0.46)), datang=10, tahan=8, pergi=10)
    g.toleh(f27, 0, tunduk=18, durasi=6)
    g.toleh(S["28"][0], 4, tunduk=2, durasi=14)


def _ekspresi(E):
    ea, eb, er, en, ek = E["abah"], E["bunda"], E["arga"], E["nayla"], E["nenek"]
    for e in (ea, eb):
        e.emosi(1, "tegang")
        e.alis(1, -0.4)
    for e in (er, en):
        e.emosi(1, "netral")
    for e in (er, en):
        e.emosi(S["3"][0] + 4, "bingung")
    ea.emosi(S["4b"][0], "curiga")
    eb.emosi(S["4b"][0], "curiga")
    en.emosi(S["5"][0], "curiga")
    er.emosi(S["6"][0], "curiga")
    en.emosi(S["7b"][0], "kaget")
    er.emosi(S["7b"][0], "kaget")
    er.emosi(S["11b"][0] + 20, "malu")
    en.emosi(S["11b"][0], "tawa")
    for e in (ea, eb, er, en):
        e.emosi(S["12"][0], "tegang")
    for e in (ea, eb, er, en):
        e.emosi(S["13b"][0], "kaget")
    ek.emosi(1, "senang")
    ek.emosi(S["13b"][0], "tawa")
    ek.emosi(S["14"][0], "ramah")
    ek.emosi(S["15a"][0], "sipit_senyum")
    ek.emosi(S["15b"][1], "ramah")
    ea.emosi(S["16a"][0], "sedih")
    ea.emosi(S["16b"][0] + 8, "haru")
    ea.emosi(S["17"][0], "malu")
    er.emosi(S["16a"][0], "khawatir")
    en.emosi(S["16a"][0], "khawatir")
    eb.emosi(S["16a"][0], "haru")
    eb.emosi(S["18"][0], "ramah")
    eb.emosi(S["19"][0], "haru")
    er.emosi(S["19"][0], "haru")
    en.emosi(S["19"][0], "haru")
    er.emosi(S["20b"][0], "haru")
    er.emosi(S["20b"][0] + 24, "malu")
    for e in (ea, eb):
        e.emosi(S["21c"][0], "tawa")
    for e in (er, en):
        e.emosi(S["21b"][0], "senang")
    ea.emosi(S["22a"][0], "senang")
    for e in (ea, eb, er, en):
        e.emosi(S["23b"][0], "senang")
    ek.emosi(S["24a"][0], "ramah")
    ek.emosi(S["25a"][0], "senang")
    ek.emosi(S["25b"][0], "tawa")
    er.emosi(S["25a"][0], "senang")
    er.emosi(S["25b"][0], "tawa")
    for e in (ea, eb, er, en, ek):
        e.emosi(S["26a"][0], "tawa")
    ek.emosi(S["27"][0], "senang")
    for e in (ea, eb, er, en):
        e.emosi(S["27"][0], "senang")
    ek.emosi(S["28"][0], "tawa")


# ================================================================== latar bergerak dan cahaya per waktu
def _goyang(ob, f0, f1, kuat=(0.02, 0.02), kec=(1.0, 0.8), fase=0.0, langkah=5, sumbu=(0, 1)):
    r0 = tuple(ob.rotation_euler)
    for f in range(f0, f1 + 1, langkah):
        d = f / FPS
        r = list(r0)
        r[sumbu[0]] = r0[sumbu[0]] + kuat[0] * math.sin(d * kec[0] + fase)
        r[sumbu[1]] = r0[sumbu[1]] + kuat[1] * math.sin(d * kec[1] + fase * 1.7)
        ob.rotation_euler = r
        ob.keyframe_insert("rotation_euler", frame=f)


def _latar_bergerak(L, N, J, mob, kel, hp):
    for i, ob in enumerate(L["tirai"]):
        _goyang(ob, 1, AKHIR, (0.02, 0.012), (0.8, 0.6), i)
    for i, ob in enumerate(L["daun"]):
        _goyang(ob, 1, AKHIR, (0.015, 0.015), (1.1, 0.9), i, langkah=6)
    BD.renang(L["ikan"][0], L["ikan"][1], 1, AKHIR)
    BD.gerak_jarum(L["jarum"], 1, AKHIR)
    # kampung: angin santai, daun pisang dan jambu bergoyang pelan, jemuran berayun, padi bergelombang
    for i, ob in enumerate(N["daun"]):
        _goyang(ob, 1, AKHIR, (0.04, 0.03), (0.9, 0.7), i * 0.8, langkah=6)
    for i, ob in enumerate(N["gumpal"]):
        _goyang(ob, 1, AKHIR, (0.012, 0.012), (0.8, 1.0), i, langkah=8)
    for i, ob in enumerate(N["kelapa"] + J["kelapa"]):
        _goyang(ob, 1, AKHIR, (0.03, 0.02), (0.7, 0.5), i * 0.6, langkah=8)
    for i, ob in enumerate(N["jemuran"]):
        _goyang(ob, 1, AKHIR, (0.08, 0.0), (1.1, 1.0), i * 0.8, sumbu=(0, 2))
    for i, ob in enumerate(J["padi"]):
        _goyang(ob, S["23a"][0] - 2, S["23b"][1] + 2, (0.015, 0.01), (1.3, 1.0), i, langkah=4)
    for i, (akar, kepala) in enumerate(N["ayam"]):
        BD.geleng_ayam(kepala, 1, AKHIR, acak=i)
    # ujung kerudung Nenek dan manik-manik HP Nenek berayun pelan
    for i, ob in enumerate(getattr(kel["nenek"], "kerudung_ujung", [])):
        _goyang(ob, 1, AKHIR, (0.04, 0.02), (1.2, 0.9), i)
    for i, ob in enumerate(BD.manik(hp["nenek"][0])):
        _goyang(ob, 1, AKHIR, (0.15, 0.1), (3.0, 2.2), 0.0, langkah=3)


def _cahaya_waktu(sc, L, N, J, mob, kol_tg):
    """Ruang tengah malam (1-22), teras Nenek malam (13b-15b), pagi (23a-28)."""
    malam_luar = (S["13b"][0], S["15b"][1])
    pagi = S["23a"][0]
    wl = sc.world.node_tree.nodes["Background"]
    kunci = [(1, "#ffe0c8", 0.15), (malam_luar[0], "#26324e", 0.25), (malam_luar[1] + 1, "#ffe0c8", 0.15), (pagi, "#a8cdf0", 0.8)]
    for f, w, k in kunci:
        wl.inputs["Color"].default_value = M.warna(w)
        wl.inputs["Strength"].default_value = k
        wl.inputs["Color"].keyframe_insert("default_value", frame=f)
        wl.inputs["Strength"].keyframe_insert("default_value", frame=f)
    from arga.gerak import _fcurves
    for fc in _fcurves(sc.world.node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    bulan = LT.matahari(kol_tg, arah=(0.3, 0.55, -0.75), kuat=0.3, warna="#9ab0e0", nama="cahaya_bulan3")
    kunci_nilai(bulan.data, "energy", [(1, 0.0), (malam_luar[0], 0.3), (malam_luar[1] + 1, 0.0)])
    mt = LT.matahari(kol_tg)
    kunci_nilai(mt.data, "energy", [(1, 0.0), (pagi, 3.2)])
    # bohlam teras menyala hanya malam
    kunci_nilai(N["bohlam"].data, "energy", [(1, 110.0), (pagi, 0.0)])
    em = [n for n in N["bohlam_b"].node_tree.nodes if n.type == "EMISSION"][0]
    for f, v in ((1, 14.0), (pagi, 0.6)):
        em.inputs["Strength"].default_value = v
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    for fc in _fcurves(N["bohlam_b"].node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    # langit malam / pagi di rumah Nenek
    kunci_tampak(N["langit_malam"], [(1, pagi - 1)])
    kunci_tampak(N["langit_pagi"], [(pagi, AKHIR)])
    # cahaya pantul hangat dari lantai teras dan dinding (malam, 13b-15b) supaya wajah Nenek terbaca
    isi = R.lampu_bidang("teras_isi3", (LT.NX - 1.6, -2.6, 1.3), (LT.KURSI_TERAS[0], LT.KURSI_TERAS[1], 1.0), "#ffd8a0", watt=0, ukuran=1.4,
                         koleksi=kol_tg)
    isi.visible_camera = False
    kunci_nilai(isi.data, "energy", [(1, 45.0), (pagi, 0.0)])
    # lampu isi di dalam mobil saat shot dalam mobil (23b)
    lt = R.lampu_titik("mobil3_isi", (0, 0, 0), "#fff2e0", watt=0, jari=0.4, koleksi=kol_tg)
    lt.parent = mob["akar"]
    lt.location = (0.6, 0.0, 1.75)
    lt.visible_camera = False
    kunci_nilai(lt.data, "energy", [(1, 0.0), (S["23b"][0], 70.0), (S["23b"][1] + 1, 0.0)])


# ================================================================== kamera per shot
def _kamera(sc, kel, hp, L, N, mob):
    abah, bunda, arga, nayla, nk = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"], kel["nenek"]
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

    # ---- 1: jam dinding 20.57; Abah dan Bunda di ujung sofa, toples cupang buram di depan
    jx, jz = LT.JAM
    pj = Vector((jx, LT.RT["y1"] - 0.08, jz))
    shot("1a", (-0.85, 1.35, 2.2), pj, lensa=45, fstop=2.4, ke=(-0.9, 1.45, 2.18), fokus=tuple(pj))
    wa, wb = W_(abah, "1b"), W_(bunda, "1b")
    tg = (wa + wb) / 2
    shot("1b", (0.0, -1.3, 1.25), tg + Vector((0, 0, -0.18)), lensa=24, fstop=2.4, ke=(0.0, -1.18, 1.24), fokus=tuple(tg))
    # ---- 2: papan peringkat, skor 3.500
    layar_hp("2a", "abah", jarak=0.3, ke_jarak=0.26, lensa=30, sudut=(-12, 10))
    layar_hp("2b", "abah", jarak=0.12, ke_jarak=0.1, lensa=30, sudut=(6, 0), bidik=px(360, 600))
    # ---- 3: Arga dan Nayla di karpet mendongak
    wa, wn = W_(arga, "3", 0.7), W_(nayla, "3", 0.7)
    tg = (wa + wn) / 2
    shot("3", tg + Vector((0.0, -1.25, 0.02)), tg + Vector((0, 0, -0.06)), lensa=28, fstop=2.0, ke=tg + Vector((0, -1.15, 0.02)), fokus=tuple(tg))
    # ---- 4: penghitung naik; Abah dan Bunda saling menuding
    layar_hp("4a", "abah", jarak=0.26, ke_jarak=0.22, lensa=30, sudut=(8, 6))
    # 4b: dari samping kiri depan Abah, setinggi wajah: Abah menoleh curiga ke arah Bunda dengan HP di tangan
    def kpl(t, kode, frac=0.6):
        f0, f1 = S[kode]
        sc.frame_set(int(f0 + (f1 - f0) * frac))
        return t.kepala.matrix_world.translation.copy()
    ka_, kb_ = kpl(abah, "4b"), kpl(bunda, "4b")
    tg = (ka_ + kb_) / 2 + Vector((0, 0, 0.2))
    shot("4b", (ka_.x - 1.35, ka_.y - 0.7, ka_.z + 0.45), tg, lensa=26, fstop=2.4, ke=(ka_.x - 1.28, ka_.y - 0.66, ka_.z + 0.45),
         fokus=wajah(abah))
    # ---- 5: stiker terkirim beruntun, tarik mundur memperlihatkan Nayla
    layar_hp("5", "nayla", jarak=0.24, ke_jarak=0.3, lensa=30, sudut=(-6, 4))
    # ---- 6: Arga dan Nayla dari depan bawah, HP menyala di tangan, lampu di atas mereka
    t6 = (kpl(arga, "6") + kpl(nayla, "6")) / 2
    shot("6", t6 + Vector((0.05, -1.45, -0.35)), t6 + Vector((0, 0, 0.1)), lensa=22, fstop=2.8, ke=t6 + Vector((0.05, -1.36, -0.34)),
         fokus=tuple(t6 + Vector((0, -0.3, 0.2))))
    # ---- 7-11: layar HP Nayla
    layar_hp("7a", "nayla", jarak=0.26, lensa=30, sudut=(6, 4))
    layar_hp("7b", "nayla", jarak=0.16, ke_jarak=0.11, lensa=30, bidik=px(360, 480), sudut=(-4, 2))
    layar_hp("8", "nayla", jarak=0.26, lensa=30, sudut=(-8, 6), bidik=(0.0, 0.03), bidik_ke=(0.0, -0.03))
    layar_hp("9a", "nayla", jarak=0.17, lensa=30, sudut=(6, 2), bidik=px(260, 640))
    layar_hp("9b", "nayla", jarak=0.16, ke_jarak=0.13, lensa=30, sudut=(-4, 2), bidik=px(320, 1000))
    layar_hp("10", "nayla", jarak=0.2, lensa=30, sudut=(4, 4), bidik=px(320, 800))
    layar_hp("11a", "nayla", jarak=0.17, lensa=30, sudut=(-6, 2), bidik=px(260, 640))
    layar_hp("11b", "nayla", jarak=0.16, ke_jarak=0.13, lensa=30, sudut=(6, 2), bidik=px(320, 1000))
    # ---- 12: empat tokoh merapat di sekitar Nayla
    wn = W_(nayla, "12")
    shot("12", (wn.x + 0.2, wn.y - 2.2, wn.z + 1.2), wn + Vector((-0.15, 0.55, 0.2)), lensa=22, fstop=2.8,
         ke=(wn.x + 0.18, wn.y - 2.05, wn.z + 1.17), fokus=wajah(nayla))
    layar_hp("13a", "nayla", jarak=0.24, ke_jarak=0.2, lensa=30, sudut=(0, 8))
    # ---- 13b-15: Nenek di teras malam
    p, w = depan(nk, "13b", 0.8, sudut=-32)
    shot("13b", p, w + Vector((0, 0, -0.08)), lensa=32, fstop=2.0, fokus=wajah(nk))
    shot("14", (LT.NX + 0.6, -12.5, 1.55), (LT.NX - 0.8, -1.0, 1.7), lensa=22, fstop=5.6, ke=(LT.NX + 0.55, -12.2, 1.55))
    w = W_(nk, "15a", 0.5)
    shot("15a", w + Vector((0.6, -1.0, -0.02)), w + Vector((0.05, 0, -0.06)), lensa=32, fstop=1.8, fokus=wajah(nk),
         ke=w + Vector((0.55, -0.92, -0.02)), dorong=[(S["15a"][0] + 6, 40, 40)])
    layar_hp("15b", "nenek", jarak=0.13, ke_jarak=0.11, lensa=30, sudut=(-6, 8), bidik=px(360, 1150))
    # ---- 16-22: Abah jujur
    wa = W_(abah, "16a", 0.6)
    shot("16a", (wa.x - 0.95, wa.y - 0.55, wa.z + 0.02), wa + Vector((0, 0, -0.08)), lensa=34, fstop=1.8, ke=(wa.x - 0.88, wa.y - 0.5, wa.z + 0.02),
         fokus=wajah(abah))
    wr = W_(arga, "16b")
    wa = W_(abah, "16b", 0.7)
    shot("16b", (wr.x - 0.5, wr.y + 0.05, wr.z + 0.32), wa + Vector((0, 0, -0.12)), lensa=30, fstop=2.0, fokus=wajah(abah))
    p, w = depan(abah, "17", 0.72, sudut=8)
    shot("17", p, w, lensa=34, fstop=1.8, fokus=wajah(abah), dorong=[(S["17"][0] + 20, 42, 60)])
    wa, wb = W_(abah, "18"), W_(bunda, "18")
    tg = (wa + wb) / 2
    shot("18", (tg.x - 0.2, tg.y - 1.25, tg.z + 0.35), tg + Vector((0, 0, -0.14)), lensa=26, fstop=2.2, ke=(tg.x - 0.19, tg.y - 1.17, tg.z + 0.34),
         fokus=tuple(tg))
    wb = W_(bunda, "19", 0.15)
    sc.frame_set(S["19"][1] - 10)
    phb = hp["bunda"][0].matrix_world.translation.copy()
    shot("19", (0.0, 0.0, wb.z - 0.02), wb + Vector((0, 0, -0.04)), lensa=32, fstop=2.0, sasaran_ke=phb,
         fokus_pindah=[(S["19"][0] + 40, tuple(phb), 20)], fokus=wajah(bunda))
    layar_hp("20a", "arga", jarak=0.24, lensa=30, sudut=(4, 6), bidik=(0.0, 0.0), bidik_ke=px(360, 560))
    p, w = depan(arga, "20b", 0.65, sudut=10)
    shot("20b", p, w, lensa=34, fstop=1.6, fokus=wajah(arga), dorong=[(S["20b"][0] + 10, 42, 40)])
    layar_hp("21a", "abah", jarak=0.24, lensa=30, sudut=(-4, 4), kejut=[(S["21a"][0] + 4, 0.006, 8)])
    layar_hp("21b", "abah", jarak=0.26, ke_jarak=0.2, lensa=30, sudut=(6, 4))
    wa, wb = W_(abah, "21c"), W_(bunda, "21c")
    tg = (wa + wb) / 2
    shot("21c", (tg.x + 0.15, tg.y - 1.5, tg.z + 0.25), tg + Vector((0, 0, -0.08)), lensa=30, fstop=2.4, fokus=tuple(tg))
    wa = W_(abah, "22a", 0.8)
    shot("22a", (wa.x - 0.6, wa.y - 2.0, 0.3), wa + Vector((0, 0, 0.15)), lensa=20, fstop=2.8, ke=(wa.x - 0.58, wa.y - 1.92, 0.3), fokus=wajah(abah))
    wa = W_(abah, "22b")
    wr, wn = W_(arga, "22b"), W_(nayla, "22b")
    tg = (wr + wn) / 2
    shot("22b", (tg.x - 0.25, tg.y - 0.75, tg.z + 0.8), wa + Vector((0, 0, -0.2)), lensa=28, fstop=2.0, fokus=wajah(abah))
    # ---- 23: mobil melaju di antara sawah; di dalam mobil
    (x0, y0), (x1, y1) = MOBIL_23A
    shot("23a", (LT.SX - 3.0, -11.5, 4.2), (x0, y0, 0.9), lensa=26, fstop=8.0, ke=(LT.SX - 2.6, -11.3, 4.1), sasaran_ke=(x1, y1, 0.9), goyang=0.002)
    mx, my = MOBIL_23B
    # dari depan kap, menembus kaca depan bening: Abah menyetir, Bunda di sebelah, anak-anak di belakang
    shot("23b", (mx + 2.7, my + 0.25, 1.9), (mx + 0.1, my, 1.55), lensa=24, fstop=4.0, ke=(mx + 2.6, my + 0.22, 1.88), fokus=(mx + 0.25, my, 1.6),
         goyang=0.006)
    # ---- 24: Nenek menunggu di depan rumah
    wk = W_(nk, "24a")
    shot("24a", (LT.NX + 0.3, -11.8, 1.45), (wk.x, wk.y, 0.55), lensa=26, fstop=4.0, ke=(LT.NX + 0.28, -11.4, 1.45), fokus=wajah(nk))
    sc.frame_set((S["24b"][0] + S["24b"][1]) // 2)
    phn = hp["nenek"][0].matrix_world.translation.copy()
    qn = hp["nenek"][0].matrix_world.to_quaternion()
    # dari arah layar HP (layar menghadap -Y lokal) agar HP lama dan gantungan manik terlihat utuh, tangan Nenek menggenggam
    shot("24b", phn + qn @ Vector((0.1, -0.46, 0.05)), phn + Vector((0, 0, -0.03)), lensa=40, fstop=2.0, ke=phn + qn @ Vector((0.09, -0.4, 0.05)),
         fokus=tuple(phn))
    # ---- 25: Arga turun dari mobil, memeluk Nenek
    wk = W_(nk, "25a")
    shot("25a", (LT.NX - 0.6, -4.4, 1.05), (MOBIL_PARKIR[0] - 1.0, MOBIL_PARKIR[1] + 1.05, 0.85), lensa=30, fstop=2.4,
         fokus=(MOBIL_PARKIR[0] - 0.9, MOBIL_PARKIR[1] + 1.1, 1.1))
    wr, wk = W_(arga, "25b", 0.6), W_(nk, "25b", 0.6)
    tg = (wr + wk) / 2
    shot("25b", (tg.x - 0.35, tg.y - 1.6, tg.z + 0.12), tg + Vector((0, 0, -0.08)), lensa=30, fstop=1.8, ke=(tg.x - 0.32, tg.y - 1.5, tg.z + 0.11),
         fokus=tuple(tg))
    # ---- 26: swafoto berlima dari arah kamera HP Abah; foto jadi stiker
    sc.frame_set((S["26a"][0] + S["26a"][1]) // 2)
    pha = hp["abah"][0].matrix_world.translation.copy()
    tg = (W_(nk, "26a") + W_(arga, "26a") + W_(nayla, "26a")) / 3
    arah = (pha - tg).normalized()
    shot("26a", tg + Vector((-0.45, -2.0, 0.55)), tg + Vector((0, 0, -0.1)), lensa=22, fstop=4.0, fokus=tuple(tg), goyang=0.006)
    layar_hp("26b", "abah", jarak=0.26, ke_jarak=0.21, lensa=30, sudut=(6, 10))
    # ---- 27-28: Nenek memakai stiker di grup
    p, w = depan(nk, "27", 0.85, sudut=-14)
    shot("27", p, w + Vector((0, 0, -0.12)), lensa=30, fstop=2.0, fokus=wajah(nk))
    layar_hp("28", "nenek", jarak=0.2, ke_jarak=0.17, lensa=30, sudut=(-4, 6), bidik=px(360, 640))

    for nama_hp, t in (("abah", abah), ("nayla", nayla), ("arga", arga), ("nenek", nk)):
        sembunyi(t.kepala, [W.S[k] for k in LY.SHOT_HP[nama_hp] if k not in ("15a", "27")])
    for kh, f0, f1 in hidup:
        kh.tanam(f0, f1)
    KH.pasang_potongan(sc, rencana)
    _SIMPAN["rencana"] = [(f, k.ob.name) for f, k in rencana]
