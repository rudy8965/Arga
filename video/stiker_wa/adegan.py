"""Video "Mukaku Jadi Stiker WA" Bagian 1 (Arga, gaya 3D mainan balok, 1080x1920, 30 fps).

Pagi ini muka Arga jadi stiker chat dan sudah dipakai 3.000 kali: fotonya waktu ketiduran di sofa, mulut mangap,
tulisan "Otw, Bos.". Satu sekolah memakainya, sampai grup satpam. Sofa itu ada di ruang tengah rumah, jadi pelakunya
orang rumah. Kak Nayla, Bunda dan Abah punya alasan masing-masing. Info paket stiker: 47 stiker, isinya satu kampung,
pembuatnya "Raja Stiker 1975". Di ruang tengah, Abah tertawa sendirian di sofa itu, lalu mengangkat HP-nya:
"Senyum dulu, anak-anak." Jepret. Bersambung.

Storyboard per kalimat ada di storyboard.md. Waktu tiap shot dan kata dari waktu.py (transkrip VO Xb).
Latar, benda, stiker, layar HP, murid dan kamera di folder ini semuanya baru. Dipakai: tokoh/keluarga_cerah,
tokoh/wajah_hidup, arga/gerak_halus, jalan_halus, siku_halus, gerak_lanjut, mulut_sinkron, ekspresi_wajah,
cahaya_lembut, kamera_hidup, gerak_perbaikan.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector, Euler

from arga import render as R, bentuk as B, bahan as M
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH, gerak_lanjut as GL
from arga import mulut_sinkron as MS, ekspresi_wajah as EW, cahaya_lembut as CL, kamera_hidup as KH
from arga import gerak_perbaikan as GP, gerak as GA
from tokoh import keluarga_cerah as KC, wajah_hidup as WH

from . import waktu as W
from . import latar as LT
from . import benda as BD
from . import tekstur as TX
from . import layar as LY
from . import murid as MR

FPS = W.FPS
F = W.F
S = W.S
AKHIR = W.AKHIR
VO = Path(__file__).resolve().parent / "vo.mp3"

# letak tokoh
GERBANG = (LT.SX + 0.25, -1.75)          # Arga berdiri di dalam gerbang, menghadap gedung (+y)
POS_JALAN = [(LT.SX + 0.6, -2.45), (LT.SX + 2.25, -2.3)]
KURSI_NAYLA = (2.72, -0.87)            # jarak duduk 1,16 m: kepala 0,8 m (skala 1,22) bisa menoleh 30 derajat tanpa beradu
KURSI_ARGA = (3.88, -0.87)
JENDELA_N = (2.5, -1.62)               # berdiri di kiri dan kanan jendela, kampung terlihat di tengah
JENDELA_A = (4.1, -1.62)
PINTU_A = (2.08, 0.2)
PINTU_N = (2.08, 1.26)
BUNDA_KOMPOR = (4.08, 0.75)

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
    """Objek (dan anaknya) hanya dirender di dalam rentang frame [(f0, f1), ...]. kecuali(o) -> True: anak itu dilewati
    (misalnya layar per shot yang sudah punya jadwal tampil sendiri)."""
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


class Pemeran:
    def __init__(self, t, acak, tinggi_kursi=0.36, f0=1, f1=None, langkah=0.4):
        self.t = t
        self.g = GH.Gerak(t, f0, f1 or AKHIR, acak=acak)
        self.s = SH.Siku(self.g)
        self.j = JH.Jalan(self.g, langkah=langkah, panjang=0.3)
        self.d = GP.DudukTinggi(self.g, self.j, tinggi_kursi=tinggi_kursi, duduk_awal=False, ayun_kaki=3)

    def hadap(self, f, derajat, durasi=None):
        tuju = JH._sudut_terdekat(self.j._hadap, derajat)
        self.j._hadap = tuju
        return self.g.hadap(f, tuju, durasi)

    def jalan(self, f, *titik):
        for p in titik:
            f = self.j.jalan(f, p)
        return f

    def pindah(self, f, ke, hadap):
        _pindah(self.j, self.g, f, ke, hadap)

    def tanam(self):
        self.s.tanam([self.j, self.d])


def mulut(t):
    def f_(f):
        return t.kepala.matrix_world @ Vector(t.titik_mulut)
    return f_


def depan_dada(t, x=0.06, y=-0.44, z=0.5):
    """f -> titik di depan dada tokoh (ruang badan), tempat tangan memegang HP untuk dibaca."""
    v = Vector((x, y, z))

    def f_(f):
        return t.badan.matrix_world @ v
    return f_


# ================================================================== HP: letak per frame
class LetakHP:
    """Menulis letak dan arah HP tiap frame: di genggaman (layar menghadap mata pemegang), di saku dada,
    atau diam di suatu tempat. Dihitung sesudah semua gerak tokoh ditanam."""

    def __init__(self, hp):
        self.hp = hp
        self.acara = []   # (f0, f1, jenis, data)

    def genggam(self, f0, f1, t, sisi="R", naik=0.24, miring=0.0, arah=None):
        self.acara.append((f0, f1, "genggam", (t, sisi, naik, miring, arah)))

    def saku(self, f0, f1, t, geser=(-0.12, -0.17, 0.33)):
        self.acara.append((f0, f1, "saku", (t, geser)))

    def diam(self, f0, f1, lokasi, rotasi):
        self.acara.append((f0, f1, "diam", (lokasi, rotasi)))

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
                atas = Vector((0, 0, 1))
                ke_mata = (mata - tg).normalized()
                # layar (-Y lokal) menghadap mata; atas HP (+Z lokal) mengikuti atas dunia
                q = ke_mata.to_track_quat("-Y", "Z")
                rot = q.to_euler()
                rot.rotate_axis("Y", math.radians(miring))
                lok = tg + q @ Vector((0, -0.03, naik))
                if lok.z < tg.z:
                    lok.z = tg.z
            elif jenis == "saku":
                t, geser = data
                mw = t.badan.matrix_world
                lok = mw @ Vector(geser)
                rot = (mw.to_quaternion() @ Euler((0, 0, 0)).to_quaternion()).to_euler()
            else:
                lok, rot = Vector(data[0]), Euler(data[1])
            hp.location = lok
            hp.rotation_euler = rot
            hp.keyframe_insert("location", frame=f)
            hp.keyframe_insert("rotation_euler", frame=f)
        GH._linear(hp)
        kunci_tampak(hp, [(a[0], a[1]) for a in self.acara], kecuali=lambda o: "_hidup_" in o.name or "cahaya_layar" in o.name)


def sembunyi(ob, rentang):
    """Objek (dan anaknya) tidak terlihat kamera di dalam rentang frame [(f0, f1), ...] (bayangannya tetap ada).
    Dipakai untuk kepala pemegang HP saat close-up layar: kamera berada di antara mata dan layar, jadi kepala
    besar tokoh mainan akan menutupi kamera (kepala itu memang di belakang kamera, tidak ikut terlihat).
    Memakai visible_camera, bukan hide_render, supaya pergantian lapisan wajah (hide_render) tidak terganggu."""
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


_URUTAN = []       # (gambar, folder, f0, f1): gambar layar diganti tiap frame oleh _ganti_layar


def _ganti_layar(sc, *_):
    f = sc.frame_current
    for img, folder, f0, f1 in _URUTAN:
        if f0 - 1 <= f <= f1 + 1:
            p = str(Path(folder) / f"{min(f1, max(f0, f)):04d}.png")
            if img.filepath != p:
                img.filepath = p


def _bahan_urutan(nama, folder_seq, f0, f1, emisi=1.0):
    """Bahan layar dari gambar per frame untuk satu shot: di frame video f (f0..f1) memakai folder_seq/ffff.png.
    Gambarnya diganti lewat handler frame_change_pre (lebih pasti daripada image sequence Blender)."""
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
    """Layar HP: satu bidang 'hidup' per shot (gambar per frame) dan bidang 'diam' (gambar tetap) di frame lainnya.
    Ditambah lampu bidang kecil di depan layar supaya wajah pemegang terkena cahaya layar."""
    seq = Path(folder) / f"layar_{nama}"
    for kode in LY.SHOT_HP[nama]:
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
    R.dunia(sc, "#ffe6cc", 0.22)
    tx = TX.semua(folder / "tekstur")
    _catat("mulai")

    # layar HP per frame (hanya frame shot yang butuh); saat pratinjau cukup frame yang dirender
    dari, sampai = int(os.environ.get("ARGA_DARI", 1)), int(os.environ.get("ARGA_SAMPAI", AKHIR))
    hanya = os.environ.get("ARGA_FRAME")
    if hanya:
        for f in [int(x) for x in hanya.split(",")]:
            for hp in LY.SHOT_HP:
                if LY.gambar_frame(hp, f) is not None:
                    LY.buat_semua(folder, hp, f, f)
    else:
        LY.buat_semua(folder, None, dari, sampai)
    import shutil
    for hp in LY.SHOT_HP:      # gambar pertama dan terakhir tiap shot harus ada (image sequence ditahan di ujungnya)
        for kode in LY.SHOT_HP[hp]:
            f0, f1 = W.S[kode]
            for f in (f0, f1):
                LY.buat_semua(folder, hp, f, f)
            seb = folder / f"layar_{hp}" / f"{f0 - 1:04d}.png"     # dimuat sebelum shot mulai (tidak tampil)
            if not seb.exists():
                shutil.copy(folder / f"layar_{hp}" / f"{f0:04d}.png", seb)
    diam = {}
    for hp, (isi, kode, t) in {"arga": ("arga", "5a", 3.0), "satpam": ("satpam", "7b", 3.0), "bunda": ("bunda", "14b", 0.0),
                               "abah": ("abah", "26b", 0.0)}.items():
        p = folder / f"layar_diam_{hp}.png"
        (LY.layar_kunci() if hp == "abah" else LY.ISI[isi](kode, t)).save(p)
        diam[hp] = p
    _catat("layar HP")

    L = LT.rumah(kol, kol_tg, tx)
    LS = LT.halaman_sekolah(kol, kol_tg, tx)
    LL = LT.lorong(kol, kol_tg, tx)
    LK = LT.kelas(kol, kol_tg, tx)
    _catat("latar")

    # ---------------------------------------------------------- keluarga
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    awal = {"arga": (GERBANG[0], GERBANG[1], 180), "nayla": (KURSI_NAYLA[0], KURSI_NAYLA[1] - 0.2, 180),
            "bunda": (BUNDA_KOMPOR[0], BUNDA_KOMPOR[1], 90), "abah": (LT.ABAH_TERAS[0], LT.ABAH_TERAS[1], 180)}
    for n, t in kel.items():
        x, y, r = awal[n]
        t.taruh(x, y, 0, math.radians(r), KC.SKALA[n])
        WH.pasang(t, folder)
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    P = {n: Pemeran(t, i * 3 + 2, LT.BANGKU_Z if n in ("arga", "nayla") else LT.SOFA_DUDUK_Z - 0.04) for i, (n, t) in enumerate(kel.items())}
    pa, pb, pr, pn = P["abah"], P["bunda"], P["arga"], P["nayla"]

    # ---------------------------------------------------------- HP
    hp = {}
    for nama, warna, retak in (("arga", "#25416b", False), ("nayla", "#e46a8a", False), ("bunda", "#6b5a8a", False),
                               ("abah", "#2a2a2a", True), ("satpam", "#202428", False)):
        hp[nama] = BD.hp("hp_" + nama, kol, kol_tg, sarung=warna, lebar=0.13, tinggi=0.27, tebal=0.014, retak=retak)
    for nama in LY.SHOT_HP:
        pasang_layar(nama, hp[nama][1], folder, kol_tg, diam[nama], emisi=1.0 if nama != "abah" else 0.9)
    hp["nayla"][1].data.materials.clear()
    hp["nayla"][1].data.materials.append(M.gambar("nayla_layar_b", diam["arga"], 0.3, emisi=1.0))

    # seragam sekolah Arga (kemeja putih menutup kaos, hanya di sekolah)
    bw, bd, bh = arga.ukuran_badan
    putih = M.polos("seragam_arga_b", "#f6f4ee", 0.8)
    seragam = [B.kotak("arga_seragam", (bw + 0.03, bd + 0.03, bh * 0.98), (0, 0, bh / 2 + 0.02), 0.07, bahan=putih, induk=arga.badan, koleksi=kol)]
    for kode in ("L", "R"):
        seragam.append(B.kotak(f"arga_seragam_lengan_{kode}", (0.16, 0.16, 0.18), (0, 0, -0.06), 0.05, bahan=putih, induk=arga.bahu[kode], koleksi=kol))
    seragam.append(B.kotak("arga_seragam_saku", (0.12, 0.01, 0.1), (-0.11, -bd / 2 - 0.02, bh * 0.72), 0.01,
                           bahan=M.polos("seragam_saku_b", "#e8e6df", 0.8), induk=arga.badan, koleksi=kol))
    for ob in seragam:
        kunci_tampak(ob, [(1, S["8"][1])])

    suara = MS.Suara(str(VO))
    UC = {}
    for siapa, t0, t1, teks in W.UCAPAN:
        UC.setdefault(siapa, []).append(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))

    _gerak_arga(pr, arga, kel)
    _gerak_nayla(pn, nayla, arga)
    _gerak_bunda(pb, bunda, L)
    _gerak_abah(pa, abah, L)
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

    # ---------------------------------------------------------- murid di lorong dan kelas
    _murid(folder, kol, kol_tg, arga)
    _catat("murid")

    # ---------------------------------------------------------- HP mengikuti tangan
    la = LetakHP(hp["arga"][0])
    la.genggam(1, S["3"][1], arga, "R")
    la.genggam(S["5a"][0], S["6b"][1], arga, "R")
    la.genggam(S["16"][0], S["25"][1], arga, "R")
    la.tanam()
    ln = LetakHP(hp["nayla"][0])
    ln.genggam(S["12b"][0] + 8, S["12b"][1], nayla, "R", arah=KH.wajah(arga))
    ln.tanam()
    lb = LetakHP(hp["bunda"][0])
    lb.genggam(S["14b"][0] - 4, S["14b"][1], bunda, "L")
    lb.tanam()
    lh = LetakHP(hp["abah"][0])
    lh.diam(S["15a"][0] - 4, S["15b"][1], (4.08, LT.RAK_TERAS_Y + 0.03, 0.665), (math.radians(-80), 0, math.radians(180)))   # tergeletak di rak toples
    lh.genggam(S["15c"][0], S["15c"][1], abah, "R")
    lh.genggam(S["25"][0] - 18, AKHIR, abah, "R")
    lh.tanam()
    _SIMPAN["hp"] = hp
    # HP satpam tergeletak di meja pos, layar ke atas miring ke jendela
    px, py = LT.POS
    ls = LetakHP(hp["satpam"][0])
    ls.diam(1, AKHIR, (px - 0.1, py - 0.62, 0.92), (math.radians(-80), 0, math.radians(15)))
    ls.tanam()
    # centong di tangan Bunda (14a, 20b) dan kerupuk di tangan Nayla
    _benda_pegang(kel, L)
    _catat("benda dipegang")

    _latar_bergerak(L, LS, LK)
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


# ================================================================== gerak tiap tokoh
def _gerak_arga(pr, arga, kel):
    g, s = pr.g, pr.s
    # 1a-3: berdiri di gerbang menatap HP, kepala condong ke layar
    s.raih(1, "R", depan_dada(arga), datang=2, tahan=S["3"][1] - 4, pergi=8)
    g.toleh(1, 0, tunduk=16, durasi=2)
    g.toleh(S["1b"][0] + 10, 0, tunduk=24, durasi=8)        # kepala maju ke layar
    g.condong(S["1b"][0] + 10, maju=6, durasi=8)
    g.condong(S["2a"][0], maju=2, durasi=14)
    g.toleh(S["3"][0] + 30, -6, tunduk=18)
    # 4: lorong, berjalan menunduk sambil menutupi muka dengan tangan kiri
    f0, f1 = S["4"]
    pr.pindah(f0 - 3, (LT.LX + 4.2, -0.25), -90)
    g.toleh(f0 - 2, 0, tunduk=18, durasi=2)
    pr.jalan(f0 + 2, (LT.LX + 1.0, -0.25))
    s.raih(f0, "L", GL.titik(arga, "kepala", (0.1, -0.33, 0.28)), datang=4, tahan=f1 - f0, pergi=6)
    g.toleh(f0 + 30, 20, tunduk=14)
    g.toleh(f0 + 55, -15, tunduk=14)
    # 5-6: duduk di bangku kelas memegang HP; 5c: dahi dibenturkan pelan ke meja
    bx, by = LT.BANGKU_ARGA
    pr.pindah(S["5a"][0] - 3, (bx, by), 180)
    pr.d.duduk(S["5a"][0] - 2, durasi=2)
    s.raih(S["5a"][0], "R", depan_dada(arga, 0.08, -0.46, 0.44), datang=2, tahan=S["6b"][1] - S["5a"][0], pergi=8)
    g.toleh(S["5a"][0], 0, tunduk=18, durasi=2)
    f5 = S["5c"][0]
    g.condong(f5, maju=26, durasi=6)
    g.toleh(f5, 0, tunduk=30, durasi=6)
    g.condong(f5 + 10, maju=20, durasi=4)
    g.condong(S["6a"][0], maju=4, durasi=8)
    g.toleh(S["6a"][0], 0, tunduk=18, durasi=8)
    # 7a-7b: berjalan dari gerbang melewati pos satpam, berhenti, menoleh ke HP di meja pos
    f0 = S["7a"][0]
    pr.d.berdiri(f0 - 3, durasi=2)
    pr.pindah(f0 - 3, POS_JALAN[0], 90)
    g.toleh(f0 - 2, 0, tunduk=0, durasi=2)
    fj = pr.jalan(f0 + 2, POS_JALAN[1])
    g.toleh(fj + 2, 58, tunduk=10, durasi=10)
    g.condong(S["7b"][0] + 10, maju=6, durasi=12)
    g.lengan(S["7b"][0] + 14, "L", (-4, 0, -8), durasi=10)
    g.lengan(S["7b"][0] + 14, "R", (-4, 0, 8), durasi=10)
    # 8: di gerbang, tangan mengepal di depan dada, mengangguk mantap
    f0, f1 = S["8"]
    pr.pindah(f0 - 3, GERBANG, 180)
    g.toleh(f0 - 2, 0, tunduk=-4, durasi=2)
    g.condong(f0 - 2, maju=0, durasi=2)
    s.raih(f0 + 4, "R", depan_dada(arga, 0.1, -0.34, 0.42), datang=8, tahan=f1 - f0, pergi=8)
    g.angguk(f0 + 34, 12)
    # 10: berdiri di samping sofa menatap bantal kotak-kotak, mengelus dagu
    f0, f1 = S["10"]
    tuju = arah_ke(-0.5, 0.42)
    pr.pindah(S["9"][1] - 2, (-1.9, -1.02), tuju)
    g.toleh(f0, 0, tunduk=16, durasi=2)
    s.raih(f0 + 8, "R", GL.titik(arga, "kepala", (-0.04, -0.3, 0.05)), datang=10, tahan=f1 - f0, pergi=6)
    g.miring(f0 + 20, 8)
    # 11-13: duduk di bangku dapur di samping Kak Nayla
    pr.pindah(S["11"][0] - 3, KURSI_ARGA, 180)
    pr.d.duduk(S["11"][0] - 2, durasi=2)
    g.toleh(S["12a"][0], 26, tunduk=4)          # positif = ke kiri tokoh (Kak Nayla di kiri Arga)
    g.toleh(S["12b"][0] + 10, 30, tunduk=10)
    g.toleh(S["13"][0], 10, tunduk=10, durasi=4)
    g.angguk(S["13"][0] + 4, 12, durasi=6)
    g.angguk(S["13"][0] + 16, 10, durasi=6)
    # 16-21: HP di tangan, membaca info paket
    s.raih(S["16"][0] - 6, "R", depan_dada(arga, 0.04, -0.46, 0.46), datang=4, tahan=S["25"][1] - S["16"][0], pergi=8)
    g.toleh(S["16"][0], 0, tunduk=20, durasi=6)
    g.toleh(S["22a"][0], 30, tunduk=0, durasi=8)
    # 22b-24b: berdiri di jendela dapur (memandang kampung), lalu menatap HP lagi
    pr.d.berdiri(S["22b"][0] - 3, durasi=2)
    pr.pindah(S["22b"][0] - 3, JENDELA_A, 0)
    g.toleh(S["22b"][0] - 2, 0, tunduk=-4, durasi=2)
    g.toleh(S["23a"][0], 0, tunduk=20, durasi=2)
    pr.pindah(S["24a"][0] - 1, JENDELA_A, -90)             # berbalik menghadap Kak Nayla (dan ruang tengah)
    g.toleh(S["24a"][0] - 1, 0, tunduk=6, durasi=1)
    g.toleh(S["24b"][0] + 50, -12, tunduk=0, durasi=24)    # melirik ke arah ruang tengah
    # 25: di pintu dapur, menoleh pelan ke ruang tengah
    f0 = S["25"][0]
    pr.pindah(f0 - 3, PINTU_A, -90)
    g.toleh(f0 - 2, -55, tunduk=0, durasi=2)
    g.toleh(f0 + 12, 0, durasi=30)
    g.condong(f0 + 40, maju=6, durasi=20)


def _gerak_nayla(pn, nayla, arga):
    g, s = pn.g, pn.s
    pn.pindah(S["11"][0] - 4, KURSI_NAYLA, 180)
    pn.d.duduk(S["11"][0] - 3, durasi=2)
    f0 = S["11"][0]
    # 11: makan kerupuk, berhenti mengunyah dan alis naik
    s.raih(f0, "L", mulut(nayla), datang=2, tahan=26, pergi=10)
    g.bicara_kepala(f0, f0 + 24, kuat=0.6)
    g.toleh(f0 + 30, 0, tunduk=-6)
    # 12a-12b: menoleh ke Arga, menyodorkan HP
    g.toleh(S["12a"][0], -28, tunduk=2)        # negatif = ke kanan tokoh (Arga di kanan Kak Nayla)
    g.bicara_kepala(W.F(35.18), W.F(38.96), kuat=1.2)
    s.raih(S["12a"][0] + 14, "R", GL.titik(nayla, "badan", (-0.02, -0.4, 0.5)), datang=10, tahan=40, pergi=None)
    s.raih(S["12b"][0] + 6, "R", lambda f: nayla.badan.matrix_world.lerp(arga.badan.matrix_world, 0.5) @ Vector((0, -0.42, 0.58)),
           datang=12, tahan=S["12b"][1] - S["12b"][0], pergi=12)
    g.condong(S["12b"][0] + 6, maju=6, samping=-6)
    g.condong(S["13"][0] + 10, maju=0, samping=0)
    # 16-21: mengintip HP Arga dari samping, lalu membeku saat stiker kedua; kerupuk jatuh
    g.condong(S["16"][0], maju=8, samping=0, durasi=10)
    g.toleh(S["16"][0], -26, tunduk=16, durasi=10)
    s.raih(S["16"][0] + 4, "L", mulut(nayla), datang=6, tahan=S["19"][0] - S["16"][0] + 4, pergi=None)
    g.bicara_kepala(S["17"][0], S["18"][0] + 10, kuat=0.9)       # mengunyah sambil terkekeh
    f19 = S["19"][0]
    s.raih(f19 + 14, "L", GL.titik(nayla, "badan", (0.2, -0.32, 0.2)), datang=14, pergi=None)
    g.toleh(f19 + 2, -20, tunduk=4, durasi=4)
    g.toleh(S["22a"][0], -30, tunduk=0, durasi=8)
    # 22b-24b: berdiri di jendela
    pn.d.berdiri(S["22b"][0] - 3, durasi=2)
    pn.pindah(S["22b"][0] - 3, JENDELA_N, 0)
    g.toleh(S["22b"][0] - 2, 0, tunduk=-4, durasi=2)
    g.toleh(S["23a"][0], -26, tunduk=18, durasi=2)
    pn.pindah(S["24a"][0] - 1, JENDELA_N, 90)              # berbalik menghadap Arga
    g.toleh(S["24a"][0] - 1, 0, tunduk=4, durasi=1)
    # 25: di pintu dapur
    f0 = S["25"][0]
    pn.pindah(f0 - 3, PINTU_N, -90)
    g.toleh(f0 - 2, 50, tunduk=0, durasi=2)
    g.toleh(f0 + 16, 0, durasi=30)
    g.condong(f0 + 44, maju=6, durasi=20)


def _gerak_bunda(pb, bunda, L):
    g, s = pb.g, pb.s
    panci = Vector(LT.PANCI) + Vector((0, 0, 0.12))
    # 14a, 20b: mengaduk panci dengan centong, bersenandung (kepala bergoyang)

    def aduk(fr):
        a = fr / FPS * 2 * math.pi * 0.7
        return panci + Vector((0.05 * math.cos(a), 0.05 * math.sin(a), 0))
    s.raih(S["14a"][0] - 4, "R", aduk, datang=4, tahan=S["14a"][1] - S["14a"][0] + 2, pergi=4)
    for i in range(4):
        g.miring(S["14a"][0] + i * 14, 6 if i % 2 else -6, durasi=12)
    g.bicara_kepala(S["14a"][0], S["14a"][1], kuat=0.5)
    # 14b: berbalik memegang HP dekat sekali ke mata, mengetuk layar dengan ujung centong
    f0, f1 = S["14b"]
    pb.pindah(f0 - 3, (BUNDA_KOMPOR[0] - 0.1, BUNDA_KOMPOR[1]), -90)
    s.raih(f0 - 2, "L", GL.titik(bunda, "kepala", (0.05, -0.62, 0.22)), datang=3, tahan=f1 - f0, pergi=6)
    GL.tepuk(s, f0 + 6, "R", GL.titik(bunda, "kepala", (-0.1, -0.56, 0.18)), kali=4, tinggi=0.05, tempo=12, datang=8, tahan=4, pergi=8)
    g.toleh(f0, 0, tunduk=8, durasi=2)
    g.condong(f0 + 10, maju=6)
    # 20b: kembali mengaduk, tidak sadar
    f0, f1 = S["20b"]
    pb.pindah(f0 - 3, BUNDA_KOMPOR, 90)
    g.toleh(f0 - 2, 0, tunduk=10, durasi=2)
    g.condong(f0 - 2, maju=0, durasi=2)
    s.raih(f0 - 2, "R", aduk, datang=2, tahan=f1 - f0 + 2, pergi=4)
    for i in range(4):
        g.miring(f0 + i * 12, 6 if i % 2 else -6, durasi=10)
    g.bicara_kepala(f0, f1, kuat=0.5)


def _gerak_abah(pa, abah, L):
    g, s = pa.g, pa.s
    # 15a: di teras mengetuk toples cupang, kepala miring ke ikan
    tp = L["toples_teras"][1]
    GL.tepuk(s, S["15a"][0] + 4, "R", (tp[0], tp[1], tp[2] + 0.2), kali=3, tinggi=0.04, tempo=10, datang=10, tahan=6, pergi=10)
    g.toleh(S["15a"][0], -10, tunduk=24, durasi=8)
    g.miring(S["15a"][0] + 10, 14)
    g.condong(S["15a"][0] + 4, maju=12, durasi=10)
    # 15c: mengeluarkan HP dan menggulir galeri
    s.raih(S["15c"][0] - 2, "R", depan_dada(abah, 0.04, -0.46, 0.48), datang=3, tahan=S["15c"][1] - S["15c"][0], pergi=8)
    g.toleh(S["15c"][0], 0, tunduk=18, durasi=4)
    g.condong(S["15c"][0], maju=4, durasi=4)
    g.miring(S["15c"][0], 0, durasi=4)
    # 25-28: duduk di sofa "TKP", tertawa sendirian melihat HP, lalu mengangkat HP ke arah pintu dapur
    sx, sy = L["sofa_titik"][1]
    f0 = S["16"][0] + 12           # pindah dari teras ke sofa sebelum 22b (teras terlihat dari jendela dapur)
    pa.pindah(f0, (sx + 0.06, sy), 90)
    pa.d.duduk(f0 + 1, durasi=2)
    s.raih(f0 + 2, "R", depan_dada(abah, 0.02, -0.48, 0.44), datang=2, tahan=S["26c"][1] - f0, pergi=None)
    g.toleh(f0 + 2, 0, tunduk=18, durasi=2)
    f26 = S["26c"][0]
    g.bicara_kepala(f26, S["26c"][1], kuat=2.0)
    g.condong(f26, maju=-8, durasi=8)
    g.condong(f26 + 20, maju=4, durasi=8)
    g.condong(f26 + 38, maju=-6, durasi=8)
    s.raih(f26 + 6, "L", GL.titik(abah, "badan", (0.18, -0.3, 0.12)), datang=6, tahan=40, pergi=10)   # memegang perut
    # 27: HP diangkat setinggi mata ke arah Arga dan Nayla
    f0, f1 = S["27"]
    g.toleh(f0 + 6, 0, tunduk=0, durasi=12)
    g.condong(f0 + 6, maju=6, durasi=14)
    s.raih(f0 + 8, "R", GL.titik(abah, "badan", (0.0, -0.62, 0.95)), datang=int(1.4 * FPS), tahan=AKHIR - f0, pergi=None)
    g.bicara_kepala(W.F(95.0), W.F(96.8), kuat=1.2)
    for i in range(3):
        g.toleh(S["28a"][0] + 4 + i * 10, 0, tunduk=-6 if i % 2 == 0 else 2, durasi=6)   # alis dan kepala naik turun


def _ekspresi(E):
    ea, eb, er, en = E["abah"], E["bunda"], E["arga"], E["nayla"]
    er.emosi(1, "bingung")
    er.emosi(S["1b"][0] + 8, "kaget")
    er.emosi(S["4"][0], "sedih")
    er.emosi(S["5a"][0], "khawatir")
    er.emosi(S["5c"][0], "sedih")
    er.emosi(S["6a"][0], "kesal")
    er.emosi(S["7a"][0] + 20, "kaget")
    er.emosi(S["8"][0], "marah")
    er.emosi(S["10"][0], "curiga")
    er.lirik(S["10"][0] + 4, -0.5, -0.4, durasi=6)
    er.emosi(S["11"][0], "curiga")
    er.emosi(S["12b"][0] + 30, "khawatir")
    er.emosi(S["13"][0], "kesal")
    er.emosi(S["16"][0], "curiga")
    er.emosi(S["17"][0] + 20, "kaget")
    er.emosi(S["18"][0] + 10, "tawa")
    er.emosi(S["19"][0] + 20, "senang")
    er.emosi(S["20a"][0] + 10, "tawa")
    er.emosi(S["22a"][0], "kaget")
    er.emosi(S["23b"][0], "bingung")
    er.emosi(S["24a"][0], "curiga")
    er.lirik(S["24b"][0] + 52, 0.9, 0.0, durasi=10)
    er.emosi(S["25"][0], "kaget")
    er.emosi(S["28b"][0], "kaget")
    en.emosi(1, "senang")
    en.emosi(S["11"][0] + 24, "curiga")
    en.alis(S["11"][0] + 26, 0.8)
    en.emosi(S["12a"][0], "senang")
    en.emosi(S["12b"][0], "curiga")
    en.alis(S["12b"][0] + 20, 0.4)
    en.emosi(S["16"][0], "senang")
    en.emosi(S["17"][0] + 10, "tawa")
    en.emosi(S["19"][0] + 2, "kaget")
    en.emosi(S["19"][0] + 30, "kesal")
    en.emosi(S["20a"][0] + 10, "tawa")
    en.emosi(S["22a"][0], "kaget")
    en.emosi(S["24a"][0], "curiga")
    en.lirik(S["24a2"][0], -0.8, 0.0, durasi=6)
    en.emosi(S["25"][0], "kaget")
    eb.emosi(1, "senang")
    eb.emosi(S["14b"][0], "bingung")
    eb.lirik(S["14b"][0] + 4, 0.0, -0.4, durasi=6)
    eb.emosi(S["20b"][0], "senang")
    ea.emosi(1, "senang")
    ea.lirik(S["15a"][0] + 6, 0.0, -0.8, durasi=8)
    ea.emosi(S["15c"][0], "ramah")
    ea.emosi(S["25"][0] - 20, "senang")
    ea.emosi(S["26c"][0], "tawa")
    ea.emosi(S["27"][0] + 10, "senang")
    ea.alis(S["28a"][0] + 4, 0.8)
    ea.alis(S["28a"][0] + 14, 0.0)
    ea.alis(S["28a"][0] + 24, 0.8)
    ea.alis(S["28a"][0] + 34, 0.2)


# ================================================================== murid
def _murid(folder, kol, kol_tg, arga):
    lx = LT.LX
    f0, f1 = S["4"][0] - 20, S["6b"][1] + 10
    letak = {"dimas": (lx + 1.8, 0.85, 150), "sinta": (lx - 1.6, 0.9, 200), "raka": (lx + 3.0, -0.95, 30),
             "bima": (lx - 3.2, -0.85, -20), "wulan": (lx + 0.3, -0.95, 0)}
    kelas = {"dimas": (LT.KX - 1.6 + 0.2, 0.9 - 0.52), "wulan": (LT.KX + 1.6 - 0.2, -0.4 - 0.52)}
    for i, (n, (x, y, r)) in enumerate(letak.items()):
        t = MR.buat(n, folder, kol, kol_tg)
        t.taruh(x, y, 0, math.radians(r), MR.SKALA[n])
        CL.bayang_kontak(t, kol_tg, kuat=0.45)
        GA.kedip_rutin(t, f0, f1, acak=40 + i)
        GA.ekspresi(t, f0, mata="senang", mulut="lebar")
        GA.ekspresi(t, S["4"][0] + 30 + i * 5, mata="senang", mulut="senyum")
        GA.ekspresi(t, S["4"][0] + 50 + i * 3, mata="senang", mulut="lebar")
        GA.terapkan(t, f0)
        g = GH.Gerak(t, f0, f1, acak=60 + i)
        s = SH.Siku(g)
        j = JH.Jalan(g, langkah=0.42, panjang=0.26)
        d = GP.DudukTinggi(g, j, tinggi_kursi=LT.BANGKU_KELAS_Z, duduk_awal=False, ayun_kaki=4)
        g.bicara_kepala(S["4"][0], S["4"][1], kuat=1.6)
        g.toleh(S["4"][0] + 20 + i * 6, -30 if i % 2 else 30, tunduk=8)
        g.lengan(f0, "R", (-55, 0, 6), durasi=2)
        if n in kelas:
            _pindah(j, g, S["5a"][0] - 4, kelas[n], 180)
            d.duduk(S["5a"][0] - 3, durasi=2)
            g.toleh(S["5c"][0], 40 if n == "dimas" else -40, tunduk=6)
            g.bicara_kepala(S["5c"][0], S["6b"][1], kuat=1.6)
            kunci_tampak(t.akar, [(S["4"][0], S["6b"][1])])
        else:
            kunci_tampak(t.akar, [(S["4"][0], S["4"][1])])
        s.tanam([j, d])


# ================================================================== benda di tangan
def _benda_pegang(kel, L):
    sc = bpy.context.scene
    bunda, nayla = kel["bunda"], kel["nayla"]
    tg = bpy.data.objects["bunda_tangan_R"]
    ct = BD.centong("centong_bunda", bpy.data.collections["benda"])
    ct.scale = (1.5, 1.5, 1.5)
    for f in list(range(1, AKHIR + 1, 2)) + [AKHIR]:
        sc.frame_set(f)
        p = tg.matrix_world.translation
        ct.location = p + Vector((0.0, 0.0, 0.1))
        ct.rotation_euler = (0, math.radians(14), 0)
        ct.keyframe_insert("location", frame=f)
        ct.keyframe_insert("rotation_euler", frame=f)
    GH._linear(ct)
    kunci_tampak(ct, [(S["14a"][0], S["14b"][1]), (S["20b"][0], S["20b"][1])])
    # kerupuk Nayla: di tangan kiri dekat mulut (11 dan 16-19), jatuh ke meja di 19
    kr = BD.kerupuk("kerupuk_nayla", bpy.data.collections["benda"], (0, 0, 0))
    tn = bpy.data.objects["nayla_tangan_L"]
    f_jatuh = S["19"][0] + 10
    meja = Vector((KURSI_NAYLA[0] + 0.08, LT.MEJA_DAPUR[2] + 0.12, LT.MEJA_DAPUR_Z + 0.01))
    for f in list(range(S["11"][0], S["20a"][0], 2)):
        sc.frame_set(f)
        if f < f_jatuh:
            p = tn.matrix_world.translation + Vector((0, -0.07, 0.06))
            r = (math.radians(75), 0, 0)
        else:
            x = min(1.0, (f - f_jatuh) / 10)
            sc.frame_set(f_jatuh)
            p0 = tn.matrix_world.translation + Vector((0, -0.07, 0.06))
            p = p0.lerp(meja, x)
            p.z = p0.z + (meja.z - p0.z) * x * x
            r = (math.radians(75 * (1 - x)), 0, math.radians(40 * x))
        kr.location = p
        kr.rotation_euler = r
        kr.keyframe_insert("location", frame=f)
        kr.keyframe_insert("rotation_euler", frame=f)
    GH._linear(kr)
    kunci_tampak(kr, [(S["11"][0], S["13"][1]), (S["16"][0], S["19"][1])])


# ================================================================== latar bergerak
def _latar_bergerak(L, LS, LK):
    for i, ob in enumerate(L["tirai"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.03 * math.sin(d * 0.9 + i), r0[1] + 0.018 * math.sin(d * 0.7 + i * 2), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(L["tirai_pintu"]):
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            ob.rotation_euler = (0.04 * math.sin(d * 1.1 + i * 0.7), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(L["daun"] + LS["daun"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.02 * math.sin(d * 1.1 + i), r0[1] + 0.02 * math.sin(d * 0.9 + 2 * i), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(LS["bendera"]):
        for f in range(1, AKHIR + 1, 4):
            d = f / FPS
            ob.rotation_euler = (0, 0, 0.15 * math.sin(d * 2.0 + i * 0.3))
            ob.keyframe_insert("rotation_euler", frame=f)
    for ik, sp in L["ikan"]:
        BD.renang(ik, sp, 1, AKHIR)
    BD.gerak_uap(L["uap"], L["panci_pusat"], 1, AKHIR)
    BD.gerak_jarum(L["jarum"], 1, AKHIR)
    BD.putar_kipas(LK["kipas"], 1, AKHIR)
    # lampu rumah kampung menyala satu per satu saat senja (22b), sebelum itu padam
    f0 = S["22b"][0]
    for i, em in enumerate(L["jendela_kampung"]):
        fn = f0 + 6 + (i * 37) % (S["22b"][1] - f0 - 10)
        for f, v in ((1, 0.0), (fn, 0.0), (fn + 3, 6.0), (AKHIR, 6.0)):
            em.inputs["Strength"].default_value = v
            em.inputs["Strength"].keyframe_insert("default_value", frame=f)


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
        """Titik kamera di depan wajah tokoh (sudut derajat ke kanan layar), setinggi mata + dz. Kalau jalur pandang
        tertutup, sudut digeser dan kamera dimajukan dengan lensa lebih lebar supaya bingkainya tetap sama."""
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
                 bidik=(0.0, 0.0), kejut=None, goyang=0.002):
        """Close-up layar HP: kamera di depan layar (sepanjang normal layar), sasaran mengikuti HP tiap frame
        supaya layar tetap di tengah walau tangan bergerak. geser = (x, z) kamera dalam ruang HP,
        sudut = (yaw, pitch) derajat, bidik = (x, z) titik bidik di layar (ruang HP, meter)."""
        f0, f1 = S[kode]
        ob = hp[nama_hp][0]
        fm = (f0 + f1) // 2
        sc.frame_set(fm)
        mw = ob.matrix_world.copy()
        n = mw.to_3x3() @ Vector((0, -1, 0))
        n.normalize()
        rot = Euler((math.radians(sudut[1]), 0, math.radians(sudut[0])))
        n2 = mw.to_3x3() @ (rot.to_matrix() @ Vector((0, -1, 0)))
        pusat = mw @ Vector((bidik[0], 0, bidik[1]))
        cam0 = pusat + n2.normalized() * jarak + mw.to_3x3() @ Vector((geser[0], 0, geser[1]))
        cam1 = pusat + n2.normalized() * (ke_jarak if ke_jarak else jarak) + mw.to_3x3() @ Vector((geser[0], 0, geser[1]))
        k = R.Kamera("k_" + kode, tuple(cam0), tuple(pusat), lensa=lensa, fstop=fstop)
        for f in range(f0, f1 + 1, 2):
            sc.frame_set(f)
            m = ob.matrix_world
            x = mulus((f - f0) / max(1, f1 - f0))
            p = m @ Vector((bidik[0], 0, bidik[1]))
            k.ke(f, cam0.lerp(cam1, x) + (p - pusat) * 0.7, p)
        GH._linear(k.ob)
        GH._linear(k.sasaran)
        kh = KH.KameraHidup(k, acak=len(rencana))
        kh.fokus(f0, lambda f, ob=ob: ob.matrix_world @ Vector((bidik[0], -0.01, bidik[1])), durasi=1)
        for fr, kuat, dur in kejut or []:
            kh.kejut(fr, kuat, dur)
        hidup.append((kh, f0, f1))
        rencana.append((f0, k))
        return k

    SX, LX, KX = LT.SX, LT.LX, LT.KX
    # ---- 1-3: gerbang sekolah, layar HP Arga
    layar_hp("1a", "arga", jarak=0.3, ke_jarak=0.22, lensa=30, sudut=(8, 4))
    wa = W_(arga, "1b")
    shot("1b", wa + Vector((0.12, 1.25, -0.1)), wa + Vector((0, 0, -0.08)), lensa=32, fstop=1.8, ke=wa + Vector((0.1, 1.0, -0.08)),
         fokus=wajah(arga), kejut=[(S["1b"][0] + 12, 0.008, 8)])
    layar_hp("2a", "arga", jarak=0.17, ke_jarak=0.14, lensa=30, bidik=(0.0, 0.02), sudut=(-6, 0))
    layar_hp("2b", "arga", jarak=0.09, ke_jarak=0.07, lensa=30, bidik=(0.01, 0.018), sudut=(10, -8))
    layar_hp("3", "arga", jarak=0.14, ke_jarak=0.13, lensa=30, bidik=(0.0, -0.035), sudut=(0, 6))
    # ---- 4: lorong, wide dari ujung
    shot("4", (LX - 5.6, -0.1, 1.45), (LX + 2.5, -0.2, 1.05), lensa=24, fstop=5.6, ke=(LX - 5.3, -0.1, 1.42), fokus=wajah(arga))
    # ---- 5-6: kelas
    layar_hp("5a", "arga", jarak=0.26, lensa=30, sudut=(4, 2))
    layar_hp("5b", "arga", jarak=0.22, lensa=30, sudut=(-4, 2))
    wa = W_(arga, "5c", 0.7)
    bx, by = LT.BANGKU_ARGA
    shot("5c", (bx + 1.45, by + 1.25, 1.15), (bx, by + 0.3, 0.85), lensa=26, fstop=2.0, fokus=wajah(arga), kejut=[(S["5c"][0] + 6, 0.012, 8)])
    k6 = layar_hp("6a", "arga", jarak=0.26, lensa=30, sudut=(14, -6))
    k6.ob.rotation_mode = "XYZ"
    layar_hp("6b", "arga", jarak=0.30, ke_jarak=0.23, lensa=30, sudut=(-4, 4))
    # ---- 7-8: pos satpam dan gerbang
    px, py = LT.POS
    shot("7a", (px + 1.1, -2.75, 1.2), (px - 1.5, -1.75, 1.05), lensa=20, fstop=4.0, ke=(px + 1.0, -2.72, 1.2), fokus=wajah(arga))
    sc.frame_set(S["7b"][0] + 20)
    ph = hp["satpam"][0].matrix_world.translation.copy()
    ka = arga.kepala.matrix_world.translation.copy()      # dari atas bahu Arga ke HP di meja pos
    shot("7b", ka + Vector((0.55, 0.35, 0.45)), ph + Vector((0, 0, 0.02)), lensa=42, fstop=2.8, fokus=tuple(ph),
         ke=ka + Vector((0.5, 0.33, 0.42)))
    wa = W_(arga, "8")
    shot("8", wa + Vector((0.25, 1.35, -0.75)), wa + Vector((0, 0, -0.1)), lensa=22, fstop=2.8, ke=wa + Vector((0.2, 1.05, -0.7)),
         fokus=wajah(arga))
    # ---- 9-10: ruang tengah
    shot("9", (1.35, 0.72, 1.45), (-2.5, 0.0, 0.62), lensa=20, fstop=5.6, ke=(1.2, 0.68, 1.42))
    p, w = depan(arga, "10", 1.5, sudut=40, dz=0.1)
    shot("10", p, w + Vector((0, 0, -0.15)), lensa=28, fstop=2.0, fokus=wajah(arga))
    # ---- 11-13: dapur
    p, w = depan(nayla, "11", 1.45, sudut=12, dz=0.05)
    shot("11", p, w + Vector((0, 0, -0.08)), lensa=30, fstop=1.8, fokus=wajah(nayla), kejut=[(S["11"][0] + 26, 0.006, 8)])
    wa, wn = W_(arga, "12a"), W_(nayla, "12a")
    tengah = (wa + wn) / 2
    shot("12a", tengah + Vector((0.05, 2.1, 0.1)), tengah + Vector((0, 0, -0.15)), lensa=24, fstop=2.4, ke=tengah + Vector((0.05, 1.95, 0.08)),
         fokus=wajah(nayla))
    wn = W_(nayla, "12b")
    shot("12b", (wa.x + 0.72, wa.y + 0.5, wa.z + 0.15), wn + Vector((0, 0, -0.1)), lensa=24, fstop=1.8, fokus=wajah(nayla),
         ke=(wa.x + 0.66, wa.y + 0.48, wa.z + 0.14))     # dari balik bahu kanan Arga
    p, w = depan(arga, "13", 1.1, sudut=-15)
    shot("13", p, w, lensa=34, fstop=1.6, fokus=wajah(arga))
    # ---- 14: Bunda di kompor
    wb = W_(bunda, "14a")
    hb = Vector((BUNDA_KOMPOR[0], BUNDA_KOMPOR[1], 0.95))
    shot("14a", (4.9, -0.35, 1.5), hb + Vector((0.15, 0, -0.2)), lensa=20, fstop=2.8, fokus=wajah(bunda), ke=(4.88, -0.28, 1.48))
    p, w = depan(bunda, "14b", 1.05, sudut=-25, dz=0.05)
    shot("14b", p, w + Vector((0, 0, -0.04)), lensa=32, fstop=1.8, fokus=wajah(bunda))
    # ---- 15: Abah di teras (dari jendela dapur), saku, galeri
    jx, jz = LT.JENDELA_DAPUR
    wa = W_(abah, "15a")
    shot("15a", (jx, -1.2, 1.5), wa + Vector((0, 0, -0.15)), lensa=30, fstop=2.8, fokus=wajah(abah), ke=(jx, -1.28, 1.48))
    ps = Vector((4.08, LT.RAK_TERAS_Y + 0.03, 0.67))      # HP retak tergeletak di rak toples
    shot("15b", ps + Vector((-0.25, 0.45, 0.22)), ps + Vector((-0.05, 0, 0.03)), lensa=35, fstop=2.4,
         ke=ps + Vector((-0.2, 0.36, 0.18)), fokus=tuple(ps))
    layar_hp("15c", "abah", jarak=0.26, lensa=30, sudut=(-6, 4))
    # ---- 16-21: info paket
    layar_hp("16", "arga", jarak=0.40, ke_jarak=0.32, lensa=26, sudut=(0, 6))
    layar_hp("17", "arga", jarak=0.22, ke_jarak=0.32, lensa=30)
    layar_hp("18", "arga", jarak=0.26, ke_jarak=0.20, lensa=30, sudut=(6, 0))
    p, w = depan(nayla, "19", 1.05, sudut=10)
    shot("19", p, w + Vector((0, 0, -0.1)), lensa=34, fstop=1.6, fokus=wajah(nayla), kejut=[(S["19"][0] + 4, 0.01, 8)])
    layar_hp("20a", "arga", jarak=0.24, lensa=30, sudut=(-8, 2))
    wb = W_(bunda, "20b")
    shot("20b", (4.85, 0.15, 1.3), wb + Vector((0, 0, -0.2)), lensa=26, fstop=2.4, fokus=wajah(bunda), ke=(4.82, 0.2, 1.28))
    layar_hp("21", "arga", jarak=0.24, ke_jarak=0.22, lensa=30, sudut=(4, -2))
    # ---- 22: dapur, jendela kampung
    wa, wn = W_(arga, "22a"), W_(nayla, "22a")
    tengah = (wa + wn) / 2
    shot("22a", (tengah.x - 0.05, 1.25, 1.8), tengah + Vector((0, 0, -0.1)), lensa=22, fstop=2.0, ke=(tengah.x - 0.05, 1.15, 1.78),
         fokus=wajah(arga))
    shot("22b", (jx + 0.02, -0.55, 1.5), (jx + 0.0, -6.5, 1.2), lensa=22, fstop=4.0, ke=(jx + 0.02, -0.8, 1.48), fokus=(jx, -5.5, 1.2))
    # ---- 23: paling bawah, Raja Stiker 1975
    layar_hp("23a", "arga", jarak=0.24, lensa=30, sudut=(0, 6))
    layar_hp("23b", "arga", jarak=0.14, ke_jarak=0.10, lensa=30, bidik=(-0.005, -0.05), kejut=[(S["23b"][0] + 4, 0.004, 8)])
    # ---- 24: saling pandang (mata), kalender, lirikan
    for kode, t, sudut in (("24a", arga, 10), ("24a2", nayla, -10)):
        p, w = depan(t, kode, 0.55, sudut=sudut)
        shot(kode, p, w + Vector((0, 0, 0.04)), lensa=45, fstop=1.4, fokus=wajah(t))
    kal = Vector((LT.DP["x1"] - 0.01, -0.95, 1.6))
    wa = W_(arga, "24b", 0.8)
    shot("24b", (3.2, -1.15, 1.4), kal, lensa=35, fstop=2.0, sasaran_ke=wa + Vector((0, 0, 0.02)), ke=(3.18, -1.18, 1.38),
         fokus=tuple(kal), fokus_pindah=[(S["24b"][0] + 50, wajah(arga), 24)])
    # ---- 25-28: ruang tengah, Abah di sofa
    shot("25", (3.55, 0.85, 1.5), (-2.4, 0.0, 0.95), lensa=26, fstop=2.0, ke=(3.45, 0.84, 1.48), fokus=wajah(arga),
         fokus_pindah=[(S["25"][0] + 40, (-2.4, 0.0, 0.95), 20)])
    shot("26a", (1.72, 0.66, 1.3), (-2.4, 0.0, 0.85), lensa=22, fstop=3.5, ke=(1.62, 0.64, 1.28))
    layar_hp("26b", "abah", jarak=0.3, lensa=30, sudut=(28, 12))
    p, w = depan(abah, "26c", 1.2, sudut=-18, dz=0.0)
    shot("26c", p, w + Vector((0, 0, -0.05)), lensa=32, fstop=1.6, fokus=wajah(abah), kejut=[(S["26c"][0] + 8, 0.008, 10)])
    wa_pintu = (Vector(PINTU_A) + Vector(PINTU_N)) / 2
    shot("27", (wa_pintu.x + 0.05, wa_pintu.y, 1.4), (-2.3, 0.0, 1.0), lensa=30, fstop=2.2, ke=(0.6, 0.45, 1.3),
         fokus=wajah(abah), dorong=[(S["27"][0] + 40, 38, 40)])
    p, w = depan(abah, "28a", 1.0, sudut=8)
    shot("28a", p, w, lensa=34, fstop=1.6, fokus=wajah(abah))
    layar_hp("28b", "abah", jarak=0.26, lensa=30, sudut=(0, 4), kejut=[(W.JEPRET, 0.012, 10)])

    # kepala pemegang HP disembunyikan selama close-up layarnya (kamera ada di antara mata dan layar)
    for nama_hp, t in (("arga", arga), ("abah", abah)):
        sembunyi(t.kepala, [W.S[k] for k in LY.SHOT_HP[nama_hp]])
    for kh, f0, f1 in hidup:
        kh.tanam(f0, f1)
    KH.pasang_potongan(sc, rencana)
    _SIMPAN["rencana"] = [(f, k.ob.name) for f, k in rencana]
