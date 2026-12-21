"""Video "Surat di Saku Seragam" Bagian 2 (Arga, gaya 3D mainan balok, 1080x1920, 30 fps).

Lanjut tepat dari akhir Bagian 1: Abah baru membuka mulut lalu menutupnya lagi. Abah mengaku ada dua gadis berkepang
dua di kelas sebelah, Bunda dan Ratih. Darto menyalin surat Abah, mereka bertukar tugas mengantar, Abah tidak berani,
dan surat di saku seragam ternyata punya Darto. Semua tertawa lega, sampai Bunda bercerita: dia pernah menunggu di
bawah pohon jambu, tapi yang datang bukan Abah. Kantong belanja jatuh lagi, telurnya pecah. Bersambung.

Storyboard per kalimat ada di storyboard.md (55 shot). Waktu tiap shot dan kata dari waktu.py (transkrip VO Xb).
Latar, benda, tokoh kilas balik, pose dan kamera di folder ini semuanya baru. Dipakai: tokoh/keluarga_cerah,
tokoh/wajah_hidup, arga/gerak_halus, jalan_halus, siku_halus, duduk_halus, gerak_lanjut, mulut_sinkron,
ekspresi_wajah, cahaya_lembut, kamera_hidup, gerak_perbaikan.

Perubahan kecil dari storyboard yang disetujui: tomat yang dipungut Arga berserakan di meja (Arga tetap duduk),
dan kantong belanja jatuh dari tepi meja saat Abah tersentak, bukan dari pangkuan.
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector, Euler

from arga import render as R, bentuk as B, bahan as M
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH, gerak_lanjut as GL
from arga import mulut_sinkron as MS, ekspresi_wajah as EW, cahaya_lembut as CL, kamera_hidup as KH
from arga import gerak_perbaikan as GP, duduk_halus as DH
from tokoh import keluarga_cerah as KC, wajah_hidup as WH

from . import waktu as W
from . import latar as LT
from . import benda as BD
from . import tekstur as TX
from . import siluet as SL

FPS = W.FPS
F = W.F
S = W.S
AKHIR = W.AKHIR
VO = Path(__file__).resolve().parent / "vo.mp3"
MZ = LT.MEJA_Z
KX, MX, HX = LT.KORIDOR_X, LT.KELAS_X, LT.HALAMAN_X

# letak benda di meja makan
KANTONG = (0.3, 0.32)
TOMAT_MEJA = [(0.52, 0.3), (0.62, 0.22), (0.5, 0.16)]
SERAGAM = (-0.52, 0.2)
SURAT_MEJA = (-0.22, -0.38)   # dalam jangkauan tangan Bunda (lengan tokoh pendek)
TELUR_PECAH = (0.3, 0.72)

_SIMPAN = {}
_T0 = [0.0]


def _catat(teks):
    import time
    if not _T0[0]:
        _T0[0] = time.time()
    print(f"[bangun] {time.time() - _T0[0]:7.1f} dtk  {teks}", flush=True)


def _rata(ob):
    GH._linear(ob)


def kunci_tampak(ob, rentang, semua=None):
    """Objek hanya dirender di dalam rentang frame [(f0, f1), ...]."""
    obs = [o for o in [ob] + list(ob.children_recursive) if not o.hide_viewport]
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


def kunci_jalur(ob, nilai, jalur="location", langkah=1):
    """nilai = daftar (frame, vektor); ditulis berurutan."""
    for f, v in nilai:
        setattr(ob, jalur, v)
        ob.keyframe_insert(jalur, frame=f)


def mulus(x):
    return GH.mulus(x)


# ------------------------------------------------------------------ pembantu gerak tokoh keluarga
class Pemeran:
    def __init__(self, t, acak, tinggi_kursi, jalan=True):
        self.t = t
        self.g = GH.Gerak(t, 1, AKHIR, acak=acak)
        self.s = SH.Siku(self.g)
        self.j = JH.Jalan(self.g, langkah=0.36, panjang=0.3)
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
        """Pindah seketika di frame f+1 (saat potongan shot, tidak terlihat)."""
        _pindah(self.j, self.g, f, ke, hadap)


def wajah(t):
    return KH.wajah(t)


def titik_wajah(t, f):
    bpy.context.scene.frame_set(f)
    return Vector(KH.wajah(t)(f))


def mulut(t):
    def f_(f):
        return t.kepala.matrix_world @ Vector(t.titik_mulut)
    return f_


# ================================================================== bangun
def bangun(folder, mutu="video"):
    folder = Path(folder)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = {"cepat": 10, "video": 20, "pratinjau": 32, "akhir": 48}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.22)
    tx = TX.semua(folder / "tekstur")

    _catat('mulai')
    L = LT.ruang_makan(kol, kol_tg, tx)
    LK = LT.koridor(kol, kol_tg, tx)
    LM = LT.meja_kelas(kol, kol_tg, tx)
    LH = LT.halaman(kol, kol_tg, tx)

    # ---------------------------------------------------------- tokoh keluarga
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    awal = {"abah": (1.55, 0.62, 0), "bunda": (1.55, -0.3, 180), "arga": (2.15, 1.05, -63), "nayla": (2.2, -0.1, -107)}
    for n, t in kel.items():
        x, y, r = awal[n]
        t.taruh(x, y, 0, math.radians(r), KC.SKALA[n])
        WH.pasang(t, folder)
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    P = {n: Pemeran(t, i * 3 + 2, LT.TINGGI_KURSI[n]) for i, (n, t) in enumerate(kel.items())}
    pa, pb, pr, pn = P["abah"], P["bunda"], P["arga"], P["nayla"]

    # ---------------------------------------------------------- benda keluarga
    kantong, isi_kantong = BD.kantong_belanja(kol, tx, (0, 0, 0))
    surat = BD.surat("surat_darto", kol, tx, (0, 0, 0), lebar=0.16)
    seragam = BD.seragam_lama(kol, tx, (SERAGAM[0], SERAGAM[1], MZ), putar=8)
    tomat_meja = [BD.tomat(f"tomat_meja_{i}", kol, (x, y, MZ + 0.04)) for i, (x, y) in enumerate(TOMAT_MEJA)]
    kerupuk_n = BD.kerupuk("kerupuk_nayla", kol, (0.85, -0.2, MZ + 0.3))
    keringat = B.bola("abah_keringat", 0.012, (0, 0, 0), (0.8, 0.6, 1.3), M.kaca("keringat_b", "#e8f6ff", 0.02), abah.kepala, kol_tg, seg=12)
    kw, kd, kh = abah.ukuran_kepala
    keringat.location = (-kw / 2 + 0.03, -kd / 2 - 0.02, kh * 0.7)
    kunci_tampak(keringat, [(S["17b"][0], S["17b"][1]), (S["26a"][0], AKHIR)])
    # dua jari Abah (hanya saat "ada dua")
    jari = []
    tg_kanan = bpy.data.objects["abah_tangan_R"]
    for i, dx in enumerate((-0.04, 0.04)):
        # dua jari tegak (arah dunia) yang mengikuti posisi tangan kanan; cukup panjang untuk keluar dari kepalan bulat
        ob = B.kotak(f"abah_jari_{i}", (0.06, 0.06, 0.22), (dx, -0.04, 0.2), 0.026, bahan=abah.bahan_kulit, koleksi=kol)
        ob.rotation_euler = (0, math.radians(-dx * 150), 0)
        c = ob.constraints.new("COPY_LOCATION")
        c.target = tg_kanan
        c.use_offset = True
        jari.append(ob)
    for ob in jari:
        kunci_tampak(ob, [(F(11.0), F(14.1))])

    suara = MS.Suara(str(VO))
    UC = {}
    for siapa, t0, t1, teks in W.UCAPAN:
        UC.setdefault(siapa, []).append(MS.Ucapan(suara, siapa, t0, t1, teks, geser=0.0))

    kursi = {n: (LT.KURSI[n][0], LT.KURSI[n][1]) for n in kel}

    # ========================================================== 1-2: berdiri, lalu digiring ke meja makan
    # 1a: Abah kaku memegang kantong, Bunda memegang surat di depan dada, kepala miring menunggu
    pb.s.raih(1, "L", (1.55 - 0.08, -0.12, 0.98), datang=1, pergi=None)
    pb.g.miring(F(0.6), 9, durasi=40)
    pa.g.toleh(1, 0, tunduk=4)
    pr.g.toleh(F(0.4), -10)
    pn.g.toleh(F(0.4), 12)
    # Abah mulai berjalan saat Nayla mendorong; Bunda ikut ke kursinya; Nayla di belakang Abah
    f_jalan = F(4.2)
    pn.pindah(F(4.0), (1.86, 0.15), -147)
    f = pa.jalan(f_jalan, (1.15, 1.25), (-0.2, 1.25), kursi["abah"])
    f = pa.hadap(f, 0)
    f_abah_duduk = f + 2
    pa.d.duduk(f_abah_duduk, durasi=int(0.8 * FPS))
    fb = pb.jalan(F(4.4), (1.2, -1.22), (-0.2, -1.22), kursi["bunda"])
    fb = pb.hadap(fb, 180)
    pb.d.duduk(fb + 2, durasi=int(0.8 * FPS))
    fn = pn.jalan(f_jalan + 4, (1.45, 0.78), (1.0, 1.18))
    # Nayla mendorong punggung Abah dengan dua tangan
    for sisi, dx in (("L", -0.14), ("R", 0.14)):
        pn.s.raih(f_jalan + 2, sisi, GL.titik(abah, "badan", (dx, 0.2, 0.3)), datang=6, tahan=int(1.2 * FPS), pergi=10)
    fr = pr.jalan(F(4.5), (1.35, 1.62), (0.72, 1.62), kursi["arga"])
    pr.g.toleh(F(4.6), 70, durasi=10)          # Arga menoleh ke belakang
    pr.g.toleh(F(5.6), 0, durasi=12)
    fr = pr.hadap(fr, 0)
    pr.d.duduk(fr + 2, durasi=int(0.8 * FPS))
    # 2b: Nayla sudah duduk di depan toples
    f_nd = S["2b"][0] - 1
    pn.pindah(f_nd - 1, kursi["nayla"], 180)
    pn.d.duduk(f_nd, durasi=2)
    # buka tutup toples, ambil kerupuk, gigit
    toples_tutup = L["toples_tutup"]
    knop = Vector(toples_tutup.location) + Vector((0, 0, 0.04))
    pn.s.raih(f_nd + 1, "R", tuple(knop + Vector((0, 0, 0.03))), datang=6, tahan=4, pergi=None)
    f_tutup = f_nd + 8
    pn.s.raih(f_tutup + 4, "R", (1.05, -0.38, MZ + 0.12), datang=10, pergi=None)
    pn.s.raih(f_tutup + 16, "R", (0.98, -0.36, MZ + 0.07), datang=8, pergi=None)
    pn.s.raih(f_tutup + 10, "L", (0.86, -0.22, MZ + 0.3), datang=10, tahan=2, pergi=None)
    f_krupuk = f_tutup + 21
    pn.s.raih(f_krupuk + 2, "L", mulut(nayla), datang=12, tahan=10, pergi=None)
    pn.g.condong(f_krupuk, maju=5)
    # Nayla menunggu sambil memegang kerupuk di depan dada
    pn.s.raih(F(8.3), "L", lambda fr: nayla.badan.matrix_world @ Vector((-0.1, -0.32, 0.34)), datang=14, pergi=None)

    # Abah menaruh kantong di meja saat sampai, lalu tangan di meja
    f_taruh_kantong = f - 8
    pa.s.raih(f_taruh_kantong - 10, "R", (KANTONG[0] + 0.04, KANTONG[1] + 0.06, MZ + 0.46), datang=10, tahan=8, pergi=None)
    pa.s.raih(F(8.0), "R", (-0.05, 0.3, MZ + 0.06), datang=10, pergi=None)
    pa.s.raih(F(8.0), "L", (-0.36, 0.3, MZ + 0.06), datang=10, pergi=None)
    # Bunda: tangan kiri bertumpu di meja dengan surat
    pb.s.raih(F(8.2), "L", (-0.33, -0.3, MZ + 0.05), datang=12, pergi=None)
    pb.s.raih(F(8.2), "R", (-0.05, -0.32, MZ + 0.05), datang=14, pergi=None)
    pr.s.raih(F(7.8), "L", (0.55, 0.36, MZ + 0.06), datang=12, pergi=None)
    pr.s.raih(F(7.8), "R", (0.88, 0.36, MZ + 0.06), datang=12, pergi=None)

    # ========================================================== 3-8: pengakuan
    pa.g.condong(F(8.3), maju=-3, durasi=14)
    pa.g.condong(F(9.2), maju=4, durasi=20)
    pa.g.bicara_kepala(F(9.9), F(13.66))
    pa.g.toleh(F(10.2), 14, tunduk=3)
    pa.s.raih(F(11.1), "R", lambda fr: abah.badan.matrix_world @ Vector((0.16, -0.36, 0.58)), datang=10, tahan=int(2.6 * FPS), pergi=12)
    pa.g.toleh(F(13.9), 0, tunduk=0)
    pb.g.toleh(F(9.0), 0)
    pb.g.miring(F(9.0), 4)
    # 4b: surat diremas sedikit
    remas = bpy.data.objects[surat["remas"]]
    for fr, s, rz in ((1, 1.0, 0), (F(16.2), 1.0, 0), (F(16.7), 0.86, 3), (F(17.2), 0.8, -2), (F(17.6), 0.82, 0)):
        remas.scale = (s, 0.9 + 0.1 * s, 1 + (1 - s) * 6)
        remas.rotation_euler = (math.radians((1 - s) * 30), 0, math.radians(rz))
        remas.keyframe_insert("scale", frame=fr)
        remas.keyframe_insert("rotation_euler", frame=fr)
    # 5a: Abah menunjuk Bunda dengan dua tangan terbuka, cepat-cepat
    for sisi, dx in (("L", -0.2), ("R", 0.12)):
        pa.s.raih(F(17.8), sisi, (-0.2 + dx, 0.18, 0.92), datang=7, tahan=int(1.0 * FPS), pergi=None)
    pa.g.condong(F(17.8), maju=6, durasi=8)
    pa.g.bicara_kepala(F(17.8), F(18.8), kuat=1.4)
    # 5b: suara mengecil, menunduk, menggaruk tengkuk
    pa.s.raih(F(19.3), "L", (-0.38, 0.3, MZ + 0.06), datang=12, pergi=None)
    pa.g.condong(F(20.2), maju=-2, durasi=12)
    pa.g.toleh(F(20.3), -6, tunduk=14, durasi=14)
    pa.s.raih(F(20.5), "R", GL.titik(abah, "kepala", (0.12, 0.16, 0.12)), datang=12, tahan=int(1.4 * FPS), pergi=14)
    pa.g.toleh(F(22.4), 0, tunduk=4)
    # 6: Arga memungut tomat dengan pelan, lalu memasukkannya ke kantong
    pr.g.condong(F(22.5), maju=14, samping=-4, durasi=16)
    pr.s.raih(F(22.7), "L", (TOMAT_MEJA[0][0], TOMAT_MEJA[0][1], MZ + 0.05), datang=16, tahan=6, pergi=12)
    f_tomat = F(22.7) + 16
    pr.s.raih(f_tomat + 8, "L", (KANTONG[0] + 0.05, KANTONG[1] - 0.01, MZ + 0.4), datang=int(1.4 * FPS), tahan=4, pergi=None)
    f_masuk = f_tomat + 8 + int(1.4 * FPS)
    pr.s.raih(f_masuk + 8, "L", (KANTONG[0] + 0.05, KANTONG[1] - 0.01, MZ + 0.32), datang=int(0.8 * FPS), pergi=None)
    f_lepas = f_masuk + 8 + int(0.8 * FPS)
    pr.s.raih(f_lepas + 6, "L", (0.55, 0.36, MZ + 0.06), datang=16, pergi=None)
    pr.g.condong(f_lepas + 4, maju=0, durasi=16)
    pr.g.toleh(F(23.4), 22, tunduk=4, durasi=16)       # mengintip ke arah Abah dan Bunda
    pr.g.toleh(F(26.2), 30, tunduk=0)
    # 7: Bunda mengangkat surat setinggi wajah Abah
    pb.s.raih(F(25.7), "L", (-0.26, -0.3, 1.02), datang=12, tahan=int(2.4 * FPS), pergi=None)
    pb.g.miring(F(25.9), 10)
    pb.g.bicara_kepala(F(25.82), F(27.52), kuat=0.8)
    pb.s.raih(F(28.6), "L", (-0.33, -0.3, MZ + 0.05), datang=14, pergi=None)
    pb.g.miring(F(28.8), 3)
    # 8a: napas panjang, 8b: condong ke meja, telunjuk mengetuk meja
    pa.g.condong(F(28.6), maju=-7, durasi=24)
    pa.g.toleh(F(28.6), 0, tunduk=-6, durasi=24)
    pa.g.condong(F(30.0), maju=10, durasi=18)
    pa.g.toleh(F(30.2), 0, tunduk=6, durasi=14)
    GL.tepuk(pa.s, F(30.6), "R", (-0.12, 0.26, MZ + 0.05), kali=2, tinggi=0.05, tempo=9, datang=8, tahan=4, pergi=12)
    pa.g.bicara_kepala(F(30.64), F(32.0))

    # ========================================================== 14: Nayla menepuk dahi lalu menunjuk Abah dengan kerupuk
    kw_n, kd_n, kh_n = nayla.ukuran_kepala
    pn.s.raih(F(53.3), "R", GL.titik(nayla, "kepala", (0.06, -kd_n / 2 - 0.05, kh_n * 0.85)), datang=6, tahan=14, pergi=12)
    pn.g.toleh(F(53.4), 0, tunduk=-10, durasi=6)
    pn.g.toleh(F(54.3), -18, tunduk=0)
    pn.s.raih(F(54.85), "L", lambda fr: nayla.badan.matrix_world @ Vector((-0.1, -0.5, 0.52)), datang=10, tahan=int(1.8 * FPS), pergi=14)
    pn.g.bicara_kepala(F(54.82), F(57.24), kuat=1.3)
    pn.g.condong(F(54.8), maju=6)
    pn.g.condong(F(57.4), maju=0)
    # Abah mengangkat bahu: dua lengan sedikit terangkat ke samping, kepala miring
    pa.g.lengan(F(56.0), "L", (-10, 0, -22), durasi=10, tahan=20)
    pa.g.lengan(F(56.0), "R", (-10, 0, 22), durasi=10, tahan=20)
    pa.g.miring(F(56.0), -8)
    pa.g.miring(F(57.4), 0)
    pa.g.bicara_kepala(F(57.24), F(59.3))
    # 15c: Abah menepuk saku seragam lama di meja
    saku = (SERAGAM[0] - 0.09, SERAGAM[1] - 0.04, MZ + 0.07)
    GL.tepuk(pa.s, F(61.5), "L", saku, kali=2, tinggi=0.04, tempo=11, datang=8, tahan=6, pergi=12)
    pa.g.toleh(F(61.4), -20, tunduk=14)
    # 16a: Arga menatap seragam, mata melebar
    pr.g.toleh(F(63.2), 36, tunduk=10, durasi=16)
    # 17: semua tertawa
    kw_b, kd_b, kh_b = bunda.ukuran_kepala
    pb.s.raih(F(67.2), "R", mulut(bunda), datang=8, tahan=int(2.6 * FPS), pergi=14)
    pb.g.bicara_kepala(F(67.3), F(71.8), kuat=1.8)
    pa.s.raih(F(68.5), "L", GL.titik(abah, "kepala", (-kw / 2 - 0.02, -0.06, kh * 0.62)), datang=10, tahan=int(1.2 * FPS), pergi=14)
    pa.g.toleh(F(68.5), 0, tunduk=-12, durasi=12)
    pa.g.toleh(F(70.2), 0, tunduk=0)
    pa.g.bicara_kepala(F(68.6), F(72.6), kuat=1.6)
    pr.g.toleh(F(68.0), 24, tunduk=0)
    pr.g.bicara_kepala(F(70.4), F(73.8), kuat=1.4)
    pn.g.bicara_kepala(F(70.0), F(74.2), kuat=1.8)
    GL.tepuk(pn.s, F(70.4), "R", (1.0, -0.33, MZ + 0.05), kali=3, tinggi=0.08, tempo=8, datang=6, tahan=2, pergi=12)
    # 18: tawa Bunda berhenti, menatap surat di tangannya
    pb.g.toleh(F(72.6), 0, tunduk=12, durasi=8)
    # 19a: Bunda mengangkat surat sedikit
    pb.s.raih(F(73.7), "L", (-0.28, -0.34, 0.86), datang=12, tahan=int(3.0 * FPS), pergi=None)
    pb.g.toleh(F(73.8), 0, tunduk=0, durasi=12)
    pb.g.bicara_kepala(F(73.84), F(77.42), kuat=0.7)
    # 19b: tawa Abah membeku, mata melirik
    # 20a: Abah menggaruk kepala
    pa.s.raih(F(77.7), "R", GL.titik(abah, "kepala", (0.1, 0.02, kh + 0.06)), datang=10, tahan=int(1.4 * FPS), pergi=14)
    pa.g.miring(F(77.8), 7)
    pa.g.miring(F(79.3), -4)
    pa.g.bicara_kepala(F(79.24), F(80.94))
    # 21a: Bunda menaruh surat di meja, pelan sekali
    pb.s.raih(F(81.2), "L", (SURAT_MEJA[0] - 0.02, SURAT_MEJA[1] - 0.06, MZ + 0.04), datang=int(1.0 * FPS), tahan=6, pergi=12)
    f_surat_turun = F(81.2) + int(1.0 * FPS) + 2
    pb.s.raih(f_surat_turun + 8, "L", (-0.42, -0.34, MZ + 0.05), datang=14, pergi=None)
    pr.g.toleh(F(83.1), 0, durasi=10)
    pn.g.toleh(F(83.1), 0, durasi=10)
    pr.g.toleh(F(84.4), 30)
    pn.g.toleh(F(84.4), -20)
    # 22: Bunda menatap Abah, senyum hilang; telunjuk mengetuk surat dua kali
    pb.g.miring(F(84.2), 0)
    pb.g.bicara_kepala(F(84.2), F(90.16), kuat=0.6)
    GL.tepuk(pb.s, F(85.6), "R", (SURAT_MEJA[0] + 0.02, SURAT_MEJA[1] + 0.02, MZ + 0.04), kali=2, tinggi=0.035, tempo=12, datang=8,
             tahan=6, pergi=14)
    # 24: Abah tersenyum lebar, lalu menepuk meja
    pa.g.condong(F(90.5), maju=-3, durasi=16)
    GL.tepuk(pa.s, F(91.9), "R", (0.02, 0.25, MZ + 0.05), kali=1, tinggi=0.12, tempo=10, datang=6, tahan=6, pergi=12)
    pa.g.bicara_kepala(F(91.94), F(93.16), kuat=1.5)
    # 25a: Bunda menggeleng dua kali
    for i, (fr, deg) in enumerate(((93.6, 14), (93.85, -14), (94.1, 12), (94.35, -8), (94.6, 0))):
        pb.g.toleh(F(fr), deg, durasi=7)
    pb.g.bicara_kepala(F(95.0), F(97.5), kuat=0.5)
    # 26: Abah membeku, lalu tersentak; kantong jatuh dari tepi meja
    f_sentak = F(99.7)
    pa.g.condong(f_sentak, maju=-8, durasi=5)
    pa.s.raih(f_sentak - 2, "R", (KANTONG[0] - 0.02, KANTONG[1] + 0.02, MZ + 0.14), datang=5, tahan=4, pergi=12)
    # 27b: semua menunduk menatap telur di lantai
    for p, deg in ((pa, 30), (pr, -36), (pb, 150), (pn, 160)):
        p.g.toleh(F(101.6), 0 if p in (pa, pr) else 0, tunduk=24, durasi=18)
    pn.s.raih(F(102.4), "L", mulut(nayla), datang=12, tahan=40, pergi=None)

    # ========================================================== 16b: khayalan Arga di sekolah (koridor yang sama)
    f_k0, f_k1 = S["16b"]
    pr.d.berdiri(f_k0 - 2, durasi=2)
    pr.pindah(f_k0 - 2, (KX + 3.1, -0.25), -90)
    pr.jalan(f_k0 + 2, (KX + 1.75, -0.25))   # selesai sebelum Arga kembali ke kursinya
    pr.pindah(f_k1, kursi["arga"], 0)
    pr.d.duduk(f_k1 + 1, durasi=2)
    pr.g.toleh(f_k0 + 10, -14)
    pr.g.toleh(f_k1 - 20, 6)
    # seragam khayalan menutupi kaos Arga, saku dadanya berpendar kecil
    bw, bd, bh = arga.ukuran_badan
    seragam_k = B.kotak("arga_seragam_khayal", (bw + 0.03, bd + 0.03, bh * 0.98), (0, 0, bh / 2 + 0.02), 0.07,
                        bahan=M.polos("seragam_khayal_b", "#f4f1e8", 0.8), induk=arga.badan, koleksi=kol)
    saku_k = B.kotak("arga_saku_khayal", (0.11, 0.01, 0.1), (-0.11, -bd / 2 - 0.02, bh * 0.72), 0.01,
                     bahan=M.cahaya("saku_pendar_b", "#ffd36a", 3.0), induk=arga.badan, koleksi=kol_tg)
    lengan_k = []
    for kode in ("L", "R"):
        ob = B.kotak(f"arga_lengan_khayal_{kode}", (0.16, 0.16, 0.18), (0, 0, -0.06), 0.05, bahan=M.polos("seragam_khayal_b2", "#f4f1e8", 0.8),
                     induk=arga.bahu[kode], koleksi=kol)
        lengan_k.append(ob)
    for ob in [seragam_k, saku_k] + lengan_k:
        kunci_tampak(ob, [(f_k0, f_k1)])

    # ========================================================== ekspresi wajah keluarga
    bpy.context.view_layer.update()   # matrix_local lapisan wajah harus terbaru sebelum Ekspresi memindah induknya
    E = {n: EW.Ekspresi(t, 1, AKHIR, acak=i + 5) for i, (n, t) in enumerate(kel.items())}
    ea, eb, er, en = E["abah"], E["bunda"], E["arga"], E["nayla"]
    ea.emosi(1, "khawatir")
    eb.emosi(1, "ramah")
    er.emosi(1, "khawatir")
    en.emosi(1, "senang")
    ea.lirik(F(0.3), 0.0, -0.4, durasi=8)
    en.emosi(S["2b"][0], "senang")
    en.alis(S["2b"][0] + 10, 0.6)
    ea.emosi(F(8.1), "khawatir")
    ea.lirik(F(10.0), 0.7, -0.3, durasi=8, tahan=int(3.0 * FPS))
    eb.emosi(F(14.0), "senang")
    eb.alis(F(14.0), -0.2)
    eb.emosi(F(19.0), "ramah")
    ea.emosi(F(17.7), "senang")
    ea.emosi(F(20.2), "khawatir")
    ea.lirik(F(20.4), 0.0, -0.8, durasi=8, tahan=int(1.6 * FPS))
    er.emosi(F(22.6), "bingung")
    er.lirik(F(23.3), -0.8, 0.3, durasi=6, tahan=int(1.2 * FPS))
    eb.emosi(F(25.7), "ramah")
    eb.alis(F(25.8), 0.4)
    ea.emosi(F(28.5), "netral")
    ea.kedip(F(29.2))
    ea.emosi(F(30.6), "khawatir")
    en.emosi(F(53.3), "kesal")
    en.emosi(F(54.8), "curiga")
    ea.emosi(F(55.6), "bingung")
    ea.emosi(F(57.3), "sedih")
    ea.emosi(F(61.6), "khawatir")
    er.emosi(F(63.3), "kaget")
    er.emosi(F(66.0), "bingung")
    eb.emosi(F(67.2), "tawa")
    ea.emosi(F(68.4), "tawa")
    er.emosi(F(70.0), "tawa")
    en.emosi(F(69.8), "tawa")
    eb.emosi(F(72.6), "netral")
    eb.lirik(F(72.7), 0.0, -0.8, durasi=6)
    eb.lirik(F(73.9), 0.0, 0.0, durasi=6)
    ea.emosi(F(76.3), "kaget")
    ea.lirik(F(76.5), -0.8, 0, durasi=4, tahan=6)
    ea.lirik(F(77.0), 0.8, 0, durasi=4, tahan=6)
    er.emosi(F(74.0), "khawatir")
    en.emosi(F(74.2), "kaget")
    ea.emosi(F(79.2), "bingung")
    ea.alis(F(79.3), 0.7)
    en.emosi(F(82.0), "khawatir")
    er.lirik(F(83.2), 0.0, 0.0, durasi=4)
    en.lirik(F(83.2), 0.0, 0.0, durasi=4)
    eb.emosi(F(84.3), "netral")
    eb.emosi(F(86.3), "sedih")
    ea.emosi(F(90.5), "senang")
    ea.alis(F(90.6), 0.0)
    ea.emosi(F(91.9), "tawa")
    eb.emosi(F(93.5), "sedih")
    ea.emosi(F(96.6), "kaget")
    ea.emosi(F(98.0), "kaget")
    er.emosi(F(97.0), "kaget")
    en.emosi(F(97.0), "kaget")
    eb.emosi(F(97.4), "sedih")
    en.emosi(F(102.4), "netral")
    for n, daftar in UC.items():
        for u in daftar:
            E[n].bicara(u)
    for n, e in E.items():
        e.kedip_otomatis()

    # ========================================================== tanam gerak keluarga (yang disentuh dulu)
    _catat('jadwal keluarga selesai')
    pa.s.tanam([pa.j, pa.d])
    _catat('abah ditanam')
    pb.s.tanam([pb.j, pb.d])
    pr.s.tanam([pr.j, pr.d])
    pn.s.tanam([pn.j, pn.d])
    _catat('keluarga ditanam')
    for e in E.values():
        e.tanam()

    # ---------------------------------------------------------- benda yang dipegang
    sc.frame_set(1)
    tangan_a = bpy.data.objects["abah_tangan_R"]
    kantong.matrix_world = tangan_a.matrix_world.copy()
    kantong.rotation_euler = (0, 0, 0)
    kantong.location = tangan_a.matrix_world.translation + Vector((0, 0, -0.43))
    pk = SH.Pegang(kantong, abah, "R", ikut_putar=False)
    pk.genggam_dari_awal(geser=(0, 0, -0.43 / abah.akar.scale[0]))
    pk.taruh(f_taruh_kantong, tujuan=(KANTONG[0], KANTONG[1], MZ), durasi=8)
    pk.tanam(1, f_taruh_kantong + 12)
    _kantong_jatuh(kantong, isi_kantong, kol, kol_tg)

    surat.location = bpy.data.objects["bunda_tangan_L"].matrix_world.translation
    ps = SH.Pegang(surat, bunda, "L", ikut_putar=False)
    ps.genggam_dari_awal(geser=(0.0, -0.06, 0.11))   # surat di atas kepalan tangan, tidak tenggelam
    ps.taruh(f_surat_turun, tujuan=(SURAT_MEJA[0], SURAT_MEJA[1], MZ + 0.002), durasi=6)
    ps.tanam(1, f_surat_turun + 10)
    _arah_surat(surat, f_surat_turun)

    tutup = toples_tutup
    pt = SH.Pegang(tutup, nayla, "R", ikut_putar=False)
    pt.ambil(f_tutup)
    pt.taruh(f_tutup + 16, tujuan=(1.03, -0.4, MZ + 0.02), durasi=6)
    pt.tanam(f_tutup - 2, f_tutup + 26)
    # kerupuk menempel di tangan kiri Nayla sejak diambil dari toples
    kerupuk_n.parent = bpy.data.objects["nayla_tangan_L"]
    kerupuk_n.location = (0.0, -0.07, 0.02)
    kerupuk_n.rotation_euler = (math.radians(70), 0, 0)
    kunci_tampak(kerupuk_n, [(f_tutup + 20, AKHIR)])

    tm = tomat_meja[0]
    ptm = SH.Pegang(tm, arga, "L", ikut_putar=False)
    ptm.ambil(f_tomat)
    ptm.taruh(f_lepas, tujuan=(KANTONG[0] + 0.05, KANTONG[1] - 0.01, MZ + 0.27), durasi=6)
    ptm.tanam(f_tomat - 2, f_lepas + 10)
    kunci_tampak(tm, [(F(7.4), F(99.9))])
    for t2 in tomat_meja[1:]:
        kunci_tampak(t2, [(F(7.4), F(99.9))])

    # ---------------------------------------------------------- latar bergerak (ruang makan)
    _catat('benda dipegang')
    _latar_bergerak(L, LK, LH)

    # ========================================================== kilas balik 1998 dan sisipan
    _catat('latar bergerak')
    _kilas_balik(folder, kol, kol_tg, tx, LK, LH)
    _catat('kilas balik')
    for t in kel.values():
        t.kepala["ukuran_kepala"] = list(t.ukuran_kepala)
        t.kepala["titik_mata"] = list(t.titik_mata)
        t.kepala["titik_mulut"] = list(t.titik_mulut)
    sc["kantong_lantai"] = _SIMPAN["kantong_lantai"]
    import os
    if os.environ.get("ARGA_SIMPAN_BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["ARGA_SIMPAN_BLEND"])
    # ========================================================== kamera
    _kamera(sc, kel)
    _catat('kamera')
    sc.frame_set(1)
    _SIMPAN["kel"] = kel
    return sc


# ------------------------------------------------------------------ surat: arah lembar mengikuti adegan
def _arah_surat(surat, f_turun):
    """Pegang hanya memindah surat. Di sini arah lembarnya ditulis ulang: tegak menghadap Abah saat diangkat,
    mendatar saat tangan Bunda bertumpu di meja, lalu mendatar di taplak setelah ditaruh."""
    tegak = Euler((math.radians(90), 0, math.radians(180)))
    datar = Euler((0, 0, math.radians(180)))
    setengah = Euler((math.radians(55), 0, math.radians(180)))
    # sedikit miring (30 derajat): tepi atas tetap di bawah kepala Bunda yang menjorok ke depan
    lirik = Euler((math.radians(30), 0, math.radians(180)))
    # 4a-4b: Bunda menatap surat yang ia remas, lembarnya agak terangkat ke arahnya
    fase = [(1, tegak), (F(8.2), tegak), (F(8.7), datar), (F(14.0), datar), (F(14.6), lirik), (F(17.4), lirik),
            (F(18.0), datar), (F(25.7), datar), (F(26.1), tegak), (F(28.6), tegak),
            (F(29.0), datar), (F(73.7), datar), (F(74.1), setengah), (F(77.4), setengah), (F(81.4), datar)]

    def arah(f):
        for (fa, ea), (fb, eb) in zip(fase, fase[1:]):
            if fa <= f <= fb:
                x = mulus((f - fa) / max(1, fb - fa))
                return Euler([a + (b - a) * x for a, b in zip(ea, eb)])
        return fase[-1][1]
    for f in range(1, AKHIR + 1):
        surat.rotation_euler = arah(f)
        surat.keyframe_insert("rotation_euler", frame=f)
    _rata(surat)
    _maju_surat(surat, f_turun, arah)


def _maju_surat(surat, f_turun, arah):
    """Selama dipegang, lembar surat digeser 20 cm ke depan (ke arah Abah) dan 3 cm ke atas dari pusat kepalan,
    supaya tidak tenggelam di tangan bulat dan ujung kerudung Bunda. Geser ditulis dalam ruang dunia lalu
    diubah ke ruang lokal surat sesuai arah lembarnya di tiap frame."""
    remas = bpy.data.objects[surat["remas"]]
    geser = Vector((0.0, 0.2, 0.03))
    for f in range(1, f_turun + 7):
        k = 1.0 if f <= f_turun else 1.0 - mulus((f - f_turun) / 6)
        remas.location = arah(f).to_matrix().inverted() @ (geser * k)
        remas.keyframe_insert("location", frame=f)
    _rata(remas)


# ------------------------------------------------------------------ kantong jatuh, tomat menggelinding, telur pecah
def _kantong_jatuh(kantong, isi, kol, kol_tg):
    from arga.gerak import _fcurves
    f0 = F(99.82)
    f_tepi = f0 + 8
    f_lantai = f_tepi + 12
    sc = bpy.context.scene
    sc.frame_set(f0)
    p0 = Vector(kantong.location)
    # hapus kunci setelah f0 lalu tulis lintasan baru
    tepi = Vector((p0.x + 0.05, LT.MEJA[3] - 0.04, p0.z))
    lantai = Vector((TELUR_PECAH[0] - 0.12, TELUR_PECAH[1] + 0.06, 0.0))
    for f in range(f0, AKHIR + 1):
        if f <= f_tepi:
            x = mulus((f - f0) / (f_tepi - f0))
            pos = p0.lerp(tepi, x)
            rot = (math.radians(-12 * x), 0, 0)
        elif f <= f_lantai:
            x = (f - f_tepi) / (f_lantai - f_tepi)
            pos = Vector((tepi.x + (lantai.x - tepi.x) * x, tepi.y + (lantai.y - tepi.y) * x, tepi.z * (1 - x * x)))
            rot = (math.radians(-12 - 78 * x), 0, math.radians(10 * x))
        else:
            x = min(1.0, (f - f_lantai) / 14)
            pos = lantai + Vector((0, 0.02 * math.sin(x * math.pi) * (1 - x), 0.015 * abs(math.sin(x * 3 * math.pi)) * (1 - x)))
            rot = (math.radians(-90), 0, math.radians(10))
        kantong.location = pos
        kantong.rotation_euler = rot
        kantong.keyframe_insert("location", frame=f)
        kantong.keyframe_insert("rotation_euler", frame=f)
    _rata(kantong)
    # tomat menggelinding ke kaki Arga
    tujuan = [(0.62, 0.62), (0.7, 0.55), (0.52, 0.66)]
    for i, (tx_, ty_) in enumerate(tujuan):
        tm = BD.tomat(f"tomat_jatuh_{i}", kol, (lantai.x, lantai.y, 0.04))
        for f in range(f_lantai, f_lantai + 40, 2):
            x = 1 - (1 - (f - f_lantai) / 40) ** 2
            tm.location = (lantai.x + (tx_ - lantai.x) * x, lantai.y + (ty_ - lantai.y) * x, 0.038)
            tm.rotation_euler = (0, math.radians(-600 * x), math.radians(i * 40))
            tm.keyframe_insert("location", frame=f)
            tm.keyframe_insert("rotation_euler", frame=f)
        kunci_tampak(tm, [(f_lantai, AKHIR)])
    # telur pecah: putih dan kuning melebar pelan
    for i, (dx, dy, tunda) in enumerate(((0.0, 0.0, 0), (0.1, -0.05, 4))):
        akar, putih, kuning = BD.telur_pecah(f"telur_pecah_{i}", kol, kol_tg, (TELUR_PECAH[0] + dx, TELUR_PECAH[1] + dy))
        akar.rotation_euler = (0, 0, i * 1.3)
        fp = f_lantai + 2 + tunda
        for f, s in ((1, 0.25), (fp, 0.25), (fp + 6, 0.8), (F(102.4), 1.0), (AKHIR, 1.45)):
            putih.scale = (s, s * 0.85, 0.08)
            kuning.scale = (0.6 + 0.4 * s, 0.6 + 0.4 * s, 0.45 / (0.6 + 0.4 * s))
            putih.keyframe_insert("scale", frame=f)
            kuning.keyframe_insert("scale", frame=f)
        kunci_tampak(akar, [(fp, AKHIR)])
    for t in isi["telur"]:
        kunci_tampak(t, [(1, f_lantai)])
    _SIMPAN["kantong_lantai"] = f_lantai


# ------------------------------------------------------------------ latar bergerak
def _latar_bergerak(L, LK, LH):
    # tirai bergoyang pelan (angin pagi santai)
    for i, ob in enumerate(L["tirai"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 5):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.035 * math.sin(d * 0.9 + i), r0[1] + 0.02 * math.sin(d * 0.7 + i * 2), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(L["daun"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d = f / FPS
            ob.rotation_euler = (r0[0] + 0.02 * math.sin(d * 1.1 + i), r0[1] + 0.02 * math.sin(d * 0.9 + 2 * i), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)
    # jarum detik melangkah tiap detik, menit dan jam bergerak sangat pelan
    jarum = L["jarum"]
    for f in range(1, AKHIR + 1):
        d = (f - 1) / FPS
        detik = math.floor(d) + min(1.0, (d % 1.0) / 0.12)
        jarum["detik"].rotation_euler = (0, math.radians(-6 * (detik + 37)), 0)
        jarum["detik"].keyframe_insert("rotation_euler", frame=f)
    for f in (1, AKHIR):
        d = (f - 1) / FPS
        jarum["menit"].rotation_euler = (0, math.radians(-(6 * 12 + d * 0.1)), 0)
        jarum["jam"].rotation_euler = (0, math.radians(-(30 * 7 + 6 + d * 0.008)), 0)
        jarum["menit"].keyframe_insert("rotation_euler", frame=f)
        jarum["jam"].keyframe_insert("rotation_euler", frame=f)
    for n in ("menit", "jam", "detik"):
        _rata(jarum[n])
    # daun jambu dan buah bergoyang pelan, debu melayang di halaman
    for i, ob in enumerate(LH["daun"] + LH["buah"]):
        p0 = Vector(ob.location)
        for f in range(S["23a"][0] - 2, AKHIR + 1, 4):
            d = f / FPS
            ob.location = p0 + Vector((0.015 * math.sin(d * 1.2 + i), 0.01 * math.sin(d * 0.9 + i * 0.7), 0.008 * math.sin(d * 1.6 + i)))
            ob.keyframe_insert("location", frame=f)
    for i, ob in enumerate(LH["debu"]):
        p0 = Vector(ob.location)
        for f in range(S["23a"][0] - 2, AKHIR + 1, 6):
            d = f / FPS
            ob.location = p0 + Vector((0.1 * math.sin(d * 0.3 + i), 0.08 * math.sin(d * 0.25 + i * 1.7), 0.06 * math.sin(d * 0.4 + i * 0.5)))
            ob.keyframe_insert("location", frame=f)


# ================================================================== kilas balik 1998
def _kilas_balik(folder, kol, kol_tg, tx, LK, LH):
    sil = {n: SL.buat(n, folder, kol, kol_tg) for n in ("abah_muda", "darto", "ratih", "bunda_muda", "teman_a", "teman_b")}
    am, dt, rt, bm, ta, tb = (sil[n] for n in ("abah_muda", "darto", "ratih", "bunda_muda", "teman_a", "teman_b"))
    bx, by = LT.BANGKU_JENDELA
    # Abah muda dan Darto duduk di bangku sisi jendela (menghadap +y, membelakangi jendela)
    am.taruh(bx - 0.42, by, 0, math.radians(180), SL.SKALA["abah_muda"])
    dt.taruh(bx + 0.42, by, 0, math.radians(180), SL.SKALA["darto"])
    rt.taruh(KX + 4.6, 0.55, 0, math.radians(90), SL.SKALA["ratih"])
    bm.taruh(KX + 2.85, 0.85, 0, math.radians(-30), SL.SKALA["bunda_muda"])
    ta.taruh(KX - 2.6, 0.75, 0, math.radians(-120), SL.SKALA["teman_a"])
    tb.taruh(KX - 3.1, -0.45, 0, math.radians(-60), SL.SKALA["teman_b"])

    rentang = {"abah_muda": (S["9b"][0] - 10, S["15a"][1] + 2), "darto": (S["9b"][0] - 10, S["25b"][1] + 2),
               "ratih": (S["10a"][0] - 40, S["12b"][1] + 2), "bunda_muda": (S["12b"][0] - 10, S["23b"][1] + 2),
               "teman_a": (S["16b"][0] - 4, S["16b"][1] + 2), "teman_b": (S["16b"][0] - 4, S["16b"][1] + 2)}
    # wajah tokoh muda (Xb 21 Des: "Buat berwajah"): berkedip, ekspresi sesuai adegan
    from arga import gerak as GA
    for i, t in enumerate(sil.values()):
        f0, f1 = rentang[t.nama]
        GA.kedip_rutin(t, f0, f1, acak=70 + i)
    GA.ekspresi(dt, S["9b"][0], mulut="senyum")                # Darto bersahabat dengan Abah muda
    GA.ekspresi(rt, S["10a"][0] - 40, mulut="senyum")          # Ratih lewat membawa buku
    GA.ekspresi(bm, S["12b"][0] - 10, mulut="senyum")
    GA.ekspresi(am, S["15a"][0], mata="sedih", mulut="miring")  # Abah muda tidak berani
    GA.ekspresi(bm, S["23a"][0], mata="buka", mulut="diam")      # menunggu di bawah pohon jambu
    for t in sil.values():
        GA.terapkan(t)

    def pasang(t, acak):
        g = GH.Gerak(t, *rentang[t.nama], acak=acak)
        s = SH.Siku(g)
        j = JH.Jalan(g, langkah=0.42, panjang=0.26)
        return g, s, j

    gam, sam, jam_ = pasang(am, 31)
    gdt, sdt, jdt = pasang(dt, 32)
    grt, srt, jrt = pasang(rt, 33)
    gbm, sbm, jbm = pasang(bm, 34)
    gta, sta, jta = pasang(ta, 35)
    gtb, stb, jtb = pasang(tb, 36)
    tinggi_bangku = 0.385
    dam = GP.DudukTinggi(gam, jam_, tinggi_kursi=tinggi_bangku, duduk_awal=True, ayun_kaki=6)
    ddt = GP.DudukTinggi(gdt, jdt, tinggi_kursi=tinggi_bangku, duduk_awal=True, ayun_kaki=8)
    dbm = DH.Duduk(gbm, jbm, duduk_awal=False)

    # 9b: Darto merangkul bahu Abah muda, kepala menoleh bergantian
    f0, f1 = S["9b"]
    sdt.raih(f0 + 4, "L", GL.titik(am, "bahu_R", (0.0, 0.05, 0.08)), datang=12, tahan=f1 - f0 + 40, pergi=None)
    gdt.condong(f0 + 4, samping=-6)
    gam.toleh(f0 + 6, -25)
    gdt.toleh(f0 + 14, 30)
    gam.toleh(f0 + 34, 10)
    gdt.toleh(f0 + 46, -10)
    gam.bicara_kepala(f0, f1, kuat=1.2)
    gdt.bicara_kepala(f0 + 20, f1, kuat=1.2)
    # 10a: Ratih lewat di ujung koridor membawa buku; kepala Darto mengikuti
    f0, f1 = S["10a"]
    jrt.jalan(f0 - 6, (KX + 1.6, 0.35))
    srt.raih(f0 - 20, "L", lambda fr: rt.badan.matrix_world @ Vector((0.02, -0.3, 0.3)), datang=6, pergi=None)
    srt.raih(f0 - 20, "R", lambda fr: rt.badan.matrix_world @ Vector((-0.02, -0.3, 0.28)), datang=6, pergi=None)
    gdt.toleh(f0 + 4, -55, durasi=30)
    SL.ayun_kepang(rt, f0 - 30, S["12b"][1] + 10, kuat=1.4)
    # buku Ratih di dada
    buku = B.kotak("buku_ratih", (0.16, 0.04, 0.22), (0, 0, 0), 0.01, bahan=M.gambar("buku_ratih_b", tx["buku"], 0.7), koleksi=kol)
    # 12b: dua gadis berkepang mengobrol di depan pintu 3-C
    f0, f1 = S["12b"]
    rt_pos = (KX + 2.1, 0.9)
    jrt.jalan(S["10b"][0] + 2, rt_pos)
    grt.hadap(f0 - 10, 30, durasi=4)
    grt.toleh(f0 + 6, 22)
    gbm.toleh(f0 + 12, -24)
    grt.bicara_kepala(f0, f1, kuat=1.3)
    gbm.bicara_kepala(f0 + 10, f1, kuat=1.3)
    SL.ayun_kepang(bm, f0 - 10, f1 + 10, kuat=1.4, fase=1.0)
    # 13b: Abah muda dan Darto berdiri, berjabat tangan di bawah lampu neon, mengangguk mantap
    f0, f1 = S["13b"]
    jab_x = KX - 1.2
    dam.berdiri(f0 - 4, durasi=2)
    ddt.berdiri(f0 - 4, durasi=2)
    _pindah(jam_, gam, f0 - 4, (jab_x - 0.36, 0.25), -90)
    _pindah(jdt, gdt, f0 - 4, (jab_x + 0.36, 0.25), 90)
    tengah = (jab_x, 0.08, 0.95)
    sam.raih(f0 + 2, "R", tengah, datang=12, tahan=f1 - f0, pergi=None)
    sdt.raih(f0 + 2, "R", (tengah[0] + 0.02, tengah[1] + 0.02, tengah[2] + 0.02), datang=12, tahan=f1 - f0, pergi=None)
    gam.angguk(f0 + 30, 12)
    gdt.angguk(f0 + 32, 12)
    gam.angguk(f0 + 58, 8)
    gdt.angguk(f0 + 60, 8)
    # 15a: Abah muda berjalan ke pintu kelas sebelah, berhenti, mundur, lalu berbalik pergi
    f0, f1 = S["15a"]
    _pindah(jam_, gam, f0 - 4, (KX + 2.4, -0.4), 0)
    fx = jam_.jalan(f0 + 2, (KX + 2.4, 0.78))
    gam.toleh(fx + 4, 0, tunduk=10)
    fx = jam_.jalan(fx + 14, (KX + 2.4, 0.5), hadap_dulu=False)
    gam.toleh(fx, 0, tunduk=0)
    jam_.jalan(fx + 4, (KX + 0.9, 0.2))
    # 23b: Bunda muda duduk di bangku semen di bawah pohon jambu, memeluk buku, menoleh ke gerbang
    f0, f1 = S["23b"]
    bm_pos = (HX + 0.35, 0.6 - 0.62 - 0.05)
    _pindah(jbm, gbm, S["23a"][0] - 4, bm_pos, 0)
    dbm.duduk(S["23a"][0] - 3, durasi=2)
    sbm.raih(S["23a"][0], "L", lambda fr: bm.badan.matrix_world @ Vector((0.03, -0.3, 0.26)), datang=4, pergi=None)
    sbm.raih(S["23a"][0], "R", lambda fr: bm.badan.matrix_world @ Vector((-0.03, -0.3, 0.24)), datang=4, pergi=None)
    gbm.toleh(f0 + 8, 30, durasi=20)
    gbm.toleh(f0 + 40, 5)
    SL.ayun_kepang(bm, S["23a"][0], S["23b"][1] + 4, kuat=1.2, angin=1.5)
    # 25b: anak laki-laki (Darto) berjalan dari gerbang menuju pohon, matahari di belakangnya
    f0, f1 = S["25b"]
    _pindah(jdt, gdt, f0 - 6, (HX + 2.6, -5.6), 180)
    jdt.jalan(f0 - 2, (HX + 1.4, -1.6))
    # 16b: dua teman sekolah samar di koridor, mengobrol
    f0, f1 = S["16b"]
    gta.toleh(f0, 20)
    gtb.toleh(f0 + 10, -20)
    gta.bicara_kepala(f0, f1)
    gtb.bicara_kepala(f0 + 6, f1)

    sam.tanam([jam_, dam])
    sdt.tanam([jdt, ddt])
    srt.tanam([jrt])
    sbm.tanam([jbm, dbm])
    sta.tanam([jta])
    stb.tanam([jtb])
    buku.parent = rt.badan
    buku.location = (0.0, -0.24, 0.3)
    buku.rotation_euler = (0, 0, 0)
    # tampil hanya di shot masing-masing (supaya tidak muncul di shot lain di tempat yang sama)
    kunci_tampak(am.akar, [(S["9b"][0], S["9b"][1]), (S["10a"][0], S["10a"][1]), (S["13b"][0], S["13b"][1]), (S["15a"][0], S["15a"][1])])
    kunci_tampak(dt.akar, [(S["9b"][0], S["10a"][1]), (S["13b"][0], S["13b"][1]), (S["25b"][0], S["25b"][1])])
    kunci_tampak(rt.akar, [(S["10a"][0], S["10a"][1]), (S["12b"][0], S["12b"][1])])
    kunci_tampak(buku, [(S["10a"][0], S["10a"][1])])
    kunci_tampak(bm.akar, [(S["12b"][0], S["12b"][1]), (S["23a"][0], S["23b"][1])])
    kunci_tampak(ta.akar, [(S["16b"][0], S["16b"][1])])
    kunci_tampak(tb.akar, [(S["16b"][0], S["16b"][1])])
    _sisipan_kelas(kol, kol_tg, tx)


def _pindah(j, g, f, ke, hadap):
    """Pindah seketika di frame f+1. Langkah atau putaran yang masih berjalan sesudah f dipotong di f,
    supaya tokoh tidak melanjutkan jalan lamanya sesudah dipindah."""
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


def _sisipan_kelas(kol, kol_tg, tx):
    """Sisipan dekat di meja kelas 1998: kertas coretan diremas (10b), dua tangan menyalin (11a, 11b),
    dua surat kembar dilipat (12a), tukar surat di bawah meja (13a), surat masuk saku seragam (15b)."""
    z = 0.762
    # 10b: kertas coretan, pensil berhenti, kertas diremas dan dilempar
    f0, f1 = S["10b"]
    kc = BD.kertas("kertas_coretan", kol, tx["coretan"], (MX - 0.05, 0.0, z), 0.21, 0.27, putar=4)
    kunci_tampak(kc, [(f0, f0 + 34)])
    bola = B.bola("kertas_bola", 0.045, (MX - 0.05, 0.0, z + 0.04), (1, 0.9, 0.85), M.polos("kertas_bola_b", "#ece2c8", 0.9), None, kol, seg=10)
    for v in bola.data.vertices:
        v.co *= 1 + 0.18 * math.sin(v.co.x * 90) * math.cos(v.co.y * 70)
    kunci_tampak(bola, [(f0 + 35, f1)])
    for f, s in ((f0 + 24, 1.0), (f0 + 34, 0.3)):
        kc.scale = (s, s, 1)
        kc.keyframe_insert("scale", frame=f)
    kunci_jalur(bola, [(f0 + 35, (MX - 0.05, 0.0, z + 0.05)), (f0 + 44, (MX - 0.05, 0.02, z + 0.05)),
                       (f1, (MX + 0.6, 0.45, z + 0.3))])
    tg = BD.tangan_muda("tangan_darto", kol)
    ps = BD.pensil("pensil_darto", kol)
    ps.parent = tg
    ps.location = (0.0, -0.05, -0.03)
    ps.rotation_euler = (math.radians(-40), 0, 0)
    tg.rotation_euler = (0, 0, math.radians(-20))
    for f, (x, y) in ((f0, (MX + 0.02, 0.06)), (f0 + 8, (MX + 0.05, 0.05)), (f0 + 16, (MX + 0.04, 0.06)), (f0 + 20, (MX + 0.04, 0.06)),
                      (f0 + 26, (MX - 0.02, 0.02)), (f0 + 34, (MX - 0.04, 0.04)), (f0 + 44, (MX + 0.12, 0.08)), (f1, (MX + 0.2, 0.12))):
        tg.location = (x, y, z + 0.08)
        tg.keyframe_insert("location", frame=f)
    kunci_tampak(tg, [(f0, f1), (S["11a"][0], S["11b"][1])])
    # 11a/11b: dua kertas, dua tangan menulis; tulisan muncul kata demi kata (penutup menyusut)
    f0, f1 = S["11a"][0], S["11b"][1]
    kd = BD.kertas("kertas_darto", kol, tx["surat_darto"], (MX - 0.13, 0.02, z), 0.2, 0.26, putar=-3)
    ka = BD.kertas("kertas_abah", kol, tx["surat_abah"], (MX + 0.13, 0.02, z), 0.2, 0.26, putar=2)
    for kk in (kd, ka):
        kunci_tampak(kk, [(f0, f1)])
        penutup = B.bidang(kk.name + "_penutup", 0.17, 0.04, (0, 0, 0.0025), (-math.pi / 2, 0, 0),
                           M.polos(kk.name + "_penutup_b", "#f6eed6", 0.8), kk, kol_tg)
        penutup.location = (0.012, 0.085, 0.0025)
        mulai = f0 + (10 if kk is kd else 0)
        for f, sx, dx in ((mulai, 1.0, 0.012), (S["11b"][0], 0.55, 0.05), (f1, 0.0, 0.097)):
            penutup.scale = (max(0.001, sx), 1, 1)
            penutup.location = (dx, 0.085, 0.0025)
            penutup.keyframe_insert("scale", frame=f)
            penutup.keyframe_insert("location", frame=f)
    ta = BD.tangan_muda("tangan_abah_muda", kol)
    pa_ = BD.pensil("pensil_abah", kol)
    pa_.parent = ta
    pa_.location = (0.0, -0.05, -0.03)
    pa_.rotation_euler = (math.radians(-40), 0, 0)
    ta.rotation_euler = (0, 0, math.radians(20))
    kunci_tampak(ta, [(f0, f1)])
    for f in range(f0, f1 + 1, 3):
        d = (f - f0) / FPS
        tg.location = (MX - 0.1 + 0.05 * ((d * 1.3) % 1.0), 0.1 + 0.005 * math.sin(d * 25), z + 0.07 + 0.005 * abs(math.sin(d * 18)))
        tg.rotation_euler = (0, 0, math.radians(-20 + 14 * math.sin(d * 2.2)))   # sesekali melirik kertas Abah
        ta.location = (MX + 0.16 + 0.05 * ((d * 1.3 + 0.3) % 1.0), 0.1 + 0.005 * math.sin(d * 21), z + 0.07 + 0.005 * abs(math.sin(d * 15)))
        tg.keyframe_insert("location", frame=f)
        tg.keyframe_insert("rotation_euler", frame=f)
        ta.keyframe_insert("location", frame=f)
    # 12a: dua surat terlipat berdampingan, lipatan terakhir
    f0, f1 = S["12a"]
    s1 = BD.surat("surat_kembar_1", kol, tx, (MX - 0.1, -0.02, z), lebar=0.15)
    s2 = BD.surat("surat_kembar_2", kol, tx, (MX + 0.1, -0.02, z), lebar=0.15)
    s1.rotation_euler = (0, 0, math.radians(-4))
    s2.rotation_euler = (0, 0, math.radians(3))
    r2 = bpy.data.objects[s2["remas"]]
    for f, rx, dz in ((f0, -150, 0.08), (f0 + 14, -150, 0.08), (f0 + 26, 0, 0.0)):
        r2.rotation_euler = (math.radians(rx), 0, 0)
        r2.location = (0, 0, dz)
        r2.keyframe_insert("rotation_euler", frame=f)
        r2.keyframe_insert("location", frame=f)
    kunci_tampak(s1, [(f0, f1)])
    kunci_tampak(s2, [(f0, f1)])
    # 13a: di bawah meja, dua tangan cepat bertukar surat
    f0, f1 = S["13a"]
    zb = 0.56
    tk = BD.tangan_muda("tangan_tukar_kiri", kol)
    tn = BD.tangan_muda("tangan_tukar_kanan", kol, warna_lengan="#ece6d4", kulit="#c98a52")
    tk.rotation_euler = (0, 0, math.radians(90))
    tn.rotation_euler = (0, 0, math.radians(-90))
    sk = BD.surat("surat_tukar_1", kol, tx, (0, 0, 0), lebar=0.12)
    sn = BD.surat("surat_tukar_2", kol, tx, (0, 0, 0), lebar=0.12)
    for s_, ind, ry in ((sk, tk, -90), (sn, tn, 90)):
        s_.parent = ind
        s_.location = (-0.01, -0.06, 0.0)   # dua surat tidak sebidang
        s_.rotation_euler = (0, math.radians(ry), 0)   # muka surat menghadap kamera
    mid = (f0 + f1) // 2
    for f, xk, xn in ((f0, MX - 0.38, MX + 0.38), (f0 + 16, MX - 0.1, MX + 0.1), (f0 + 22, MX - 0.08, MX + 0.08), (mid, MX - 0.08, MX + 0.08),
                      (mid + 12, MX - 0.4, MX + 0.4), (f1, MX - 0.45, MX + 0.45)):
        gemetar = 0.004 * math.sin(f * 2.1)
        tk.location = (xk, -0.15, zb + gemetar)
        tn.location = (xn, -0.15, zb - gemetar)
        tk.keyframe_insert("location", frame=f)
        tn.keyframe_insert("location", frame=f)
    # surat berpindah tangan di tengah (penukaran)
    for s_, f_ in ((sk, f0 + 22), (sn, f0 + 22)):
        pass
    kunci_tampak(sk, [(f0, f0 + 22)])
    kunci_tampak(sn, [(f0, f0 + 22)])
    sk2 = BD.surat("surat_tukar_1b", kol, tx, (0, 0, 0), lebar=0.12)
    sn2 = BD.surat("surat_tukar_2b", kol, tx, (0, 0, 0), lebar=0.12)
    for s_, ind, ry in ((sk2, tk, -90), (sn2, tn, 90)):
        s_.parent = ind
        s_.location = (-0.01, -0.06, 0.0)   # dua surat tidak sebidang
        s_.rotation_euler = (0, math.radians(ry), 0)
        kunci_tampak(s_, [(f0 + 23, f1)])
    kunci_tampak(tk, [(f0, f1)])
    kunci_tampak(tn, [(f0, f1)])
    # 15b: surat diselipkan ke saku dada seragam, tutup saku ditekan
    f0, f1 = S["15b"]
    bx = MX + 2.2
    kain = M.polos("dada_seragam_b", "#f0eadb", 0.85)
    B.kotak("dada_seragam", (0.5, 0.25, 0.6), (bx, 0.0, 1.0), 0.06, bahan=kain, koleksi=kol)
    B.kotak("dada_saku", (0.13, 0.01, 0.14), (bx - 0.11, -0.13, 1.08), 0.008, bahan=kain, koleksi=kol)
    B.kotak("dada_kancing_baris", (0.012, 0.01, 0.5), (bx + 0.02, -0.128, 1.0), 0.004, bahan=M.polos("dada_kancing", "#d8d2c2", 0.5), koleksi=kol)
    tutup = B.kosong("dada_tutup_engsel", (bx - 0.11, -0.135, 1.15), None, kol)
    B.kotak("dada_tutup", (0.135, 0.012, 0.045), (0, 0, -0.022), 0.006, bahan=kain, induk=tutup, koleksi=kol)
    for f, rx in ((f0, -70), (f0 + 34, -70), (f0 + 46, 0), (f1, 0)):
        tutup.rotation_euler = (math.radians(rx), 0, 0)
        tutup.keyframe_insert("rotation_euler", frame=f)
    ss = BD.surat("surat_saku", kol, tx, (0, 0, 0), lebar=0.1)
    ts = BD.tangan_muda("tangan_saku", kol)
    ts.rotation_euler = (math.radians(90), 0, 0)
    for f, pos in ((f0, (bx - 0.11, -0.32, 1.32)), (f0 + 16, (bx - 0.11, -0.2, 1.27)), (f0 + 30, (bx - 0.11, -0.16, 1.18)),
                   (f0 + 40, (bx - 0.09, -0.25, 1.22)), (f0 + 48, (bx - 0.11, -0.17, 1.16)), (f0 + 54, (bx - 0.11, -0.17, 1.16)), (f1, (bx + 0.1, -0.4, 1.1))):
        ts.location = pos
        ts.keyframe_insert("location", frame=f)
    for f, pos in ((f0, (bx - 0.11, -0.3, 1.24)), (f0 + 16, (bx - 0.11, -0.18, 1.19)), (f0 + 30, (bx - 0.11, -0.142, 1.09)), (f1, (bx - 0.11, -0.142, 1.09))):
        ss.location = pos
        ss.rotation_euler = (math.radians(90), 0, 0)
        ss.keyframe_insert("location", frame=f)
    kunci_tampak(ss, [(f0, f1)])
    kunci_tampak(ts, [(f0, f1)])


# ================================================================== kamera per shot
class TokohSimpan:
    """Pengganti Tokoh saat kamera dipasang ulang dari berkas .blend (hanya yang dibutuhkan kamera)."""

    def __init__(self, nama):
        self.nama = nama
        self.kepala = bpy.data.objects[f"{nama}_kepala"]
        self.akar = bpy.data.objects[f"{nama}_akar"]
        self.ukuran_kepala = tuple(self.kepala["ukuran_kepala"])
        self.titik_mata = tuple(self.kepala["titik_mata"])
        self.titik_mulut = tuple(self.kepala["titik_mulut"])


def kamera_ulang(sc):
    """Hapus semua kamera shot dan penanda, lalu pasang ulang (untuk memperbaiki kamera tanpa membangun ulang)."""
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    for ob in list(bpy.data.objects):
        if ob.name.startswith("k_"):
            bpy.data.objects.remove(ob, do_unlink=True)
    _SIMPAN["kantong_lantai"] = sc["kantong_lantai"]
    kel = {n: TokohSimpan(n) for n in ("abah", "bunda", "arga", "nayla")}
    return _kamera(sc, kel)


def _kena(sc, dari, ke):
    """Objek pertama yang terkena sinar dari titik 'dari' ke titik 'ke' (None kalau tidak ada) dan jaraknya."""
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


def _bersih(sc, cam, wajah_titik, nama, lebar=0.32):
    """Skor jalur pandang kamera ke wajah: 1 = wajah dan sekitarnya terlihat tanpa penghalang."""
    baik = 0
    total = 0
    w = Vector(wajah_titik)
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


def _kamera(sc, kel):
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    hidup = []
    rencana = []
    LENSA = {}

    def shot(kode, dari, sasaran, lensa=35, fstop=2.0, ke=None, sasaran_ke=None, fokus=None, dorong=None, kejut=None, acak=0,
             fokus_pindah=None):
        f0, f1 = S[kode]
        dari, sasaran = Vector(dari), Vector(sasaran)
        lensa = LENSA.pop(kode, lensa)
        if ke is None:
            ke = dari + (sasaran - dari) * 0.05
        k = R.Kamera("k_" + kode, tuple(dari), tuple(sasaran), lensa=lensa, fstop=fstop)
        GH.KameraHalus(k, acak=acak + len(rencana)).shot(f0, f1, tuple(dari), tuple(ke), tuple(sasaran),
                                                         tuple(sasaran_ke) if sasaran_ke is not None else None)
        kh = KH.KameraHidup(k, acak=len(rencana))
        kh.fokus(f0, fokus if fokus is not None else tuple(sasaran_ke if sasaran_ke is not None else sasaran), durasi=1)
        if fokus_pindah:
            for fr, sas, dur in fokus_pindah:
                kh.fokus(fr, sas, durasi=dur)
        if dorong:
            for fr, ln, dur in dorong:
                kh.dorong(fr, ln, durasi=dur)
        if kejut:
            for fr, kuat, dur in kejut:
                kh.kejut(fr, kuat, dur)
        hidup.append((kh, f0, f1))
        rencana.append((f0, k))
        return k

    def W_(t, kode, frac=0.5):
        f0, f1 = S[kode]
        return titik_wajah(t, int(f0 + (f1 - f0) * frac))

    def depan(t, kode, jarak, sudut=0.0, dz=0.0, frac=0.5, lensa=30.0):
        """Titik kamera di depan wajah tokoh (sudut derajat ke kanan layar), setinggi mata + dz.
        'jarak' menentukan lebar bingkai (1,0 = kepala memenuhi sekitar 70% lebar layar). Kalau jalur pandang tertutup
        tokoh lain, benda atau dinding, sudut digeser dan kamera dimajukan dengan lensa lebih lebar supaya bingkainya
        tetap sama (diperiksa di awal, tengah dan akhir shot)."""
        f0, f1 = S[kode]
        f = int(f0 + (f1 - f0) * frac)
        bpy.context.scene.frame_set(f)
        w = Vector(KH.wajah(t)(f))
        arah0 = (t.kepala.matrix_world.to_3x3() @ Vector((0, -1, 0)))
        arah0.z = 0
        arah0.normalize()
        lebar = 0.62 * jarak + 0.35
        terbaik = None
        for ds in (0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75):
            for kj in (1.0, 0.8, 0.64):
                ln = max(17.0, lensa * kj)
                d = lebar * ln / 20.25
                arah = arah0.copy()
                arah.rotate(Euler((0, 0, math.radians(sudut + ds))))
                cam = w + arah * d + Vector((0, 0, dz * d / 1.5))
                skor = 0.0
                for fr in (f0 + 2, f, f1 - 2):
                    bpy.context.scene.frame_set(fr)
                    skor += _bersih(sc, cam, KH.wajah(t)(fr), t.nama, lebar=0.3)
                skor = skor / 3 - abs(ds) / 500 - (1 - kj) / 8
                if terbaik is None or skor > terbaik[0]:
                    terbaik = (skor, cam, ln)
                if skor > 0.97 - abs(ds) / 500 - (1 - kj) / 8:
                    break
            if terbaik[0] > 0.9:
                break
        bpy.context.scene.frame_set(f)
        LENSA[kode] = terbaik[2]
        print(f"[kamera] {kode}: skor {terbaik[0]:.2f} lensa {terbaik[2]:.0f}", flush=True)
        return terbaik[1], w

    # ---- 1-2
    wa, wb = W_(abah, "1a"), W_(bunda, "1a")
    tengah = (wa + wb) / 2
    shot("1a", tengah + Vector((-2.4, -0.25, -0.05)), tengah + Vector((0, 0, -0.1)), lensa=22, fstop=2.4,
         fokus=wajah(abah), fokus_pindah=[(S["1a"][0] + 30, wajah(bunda), 16)])
    shot("1b", (0.55, 1.18, 1.86), (0.55, 2.0, 1.92), lensa=40, fstop=2.0, ke=(0.55, 1.4, 1.88))
    shot("2a", (-1.55, 0.95, 1.25), (1.2, 1.05, 1.05), lensa=24, fstop=4.0, ke=(-1.45, 0.95, 1.24), fokus=wajah(nayla))
    w = W_(nayla, "2b")
    shot("2b", (1.3, 0.45, 0.9), w + Vector((0, 0, -0.3)), lensa=22, fstop=2.2, fokus=wajah(nayla))   # medium rendah, toples terlihat
    # ---- 3-8
    p, w = depan(abah, "3a", 2.0, sudut=0, dz=0.05)
    shot("3a", p, w + Vector((0, 0, 0.12)), lensa=28, fstop=2.2, fokus=wajah(abah))
    # sedikit lebih lebar dan dari sisi kiri Abah, supaya dua jari di depan dada tidak tertutup kantong
    # dari celah antara kepala Bunda dan Kak Nayla, kantong di luar garis pandang
    p, w = Vector((0.25, -0.55, 2.05)), W_(abah, "3b") + Vector((0, 0, -0.3))
    shot("3b", p, w, lensa=24, fstop=2.2, fokus=wajah(abah), dorong=[(F(13.3), 30, 5)], kejut=[(F(13.3), 0.008, 8)])
    p, w = depan(bunda, "4a", 1.2, sudut=6, dz=0.02)
    shot("4a", p, w, lensa=36, fstop=1.6, fokus=wajah(bunda))
    bpy.context.scene.frame_set(S["4b"][0] + 20)
    ps = bpy.data.objects["surat_darto"].matrix_world.translation.copy()
    # dari samping meja (sisi Nayla, di atas taplak), tangan Bunda dan surat yang teremas memenuhi bingkai
    # dari samping (sisi Nayla), sedikit di atas taplak dan di bawah kepala besar Bunda
    # dari depan (sisi Abah), rendah di atas taplak, di bawah kepala besar Bunda yang menjorok ke depan
    shot("4b", (ps.x - 0.03, 0.12, 1.12), ps + Vector((-0.02, 0.2, 0.02)), lensa=32, fstop=2.8, ke=(ps.x - 0.03, 0.05, 1.1),
         fokus=tuple(ps))
    p, w = depan(abah, "5a", 1.6, sudut=-35, dz=0.1)
    shot("5a", p, w + Vector((0, 0, -0.12)), lensa=30, fstop=2.0, fokus=wajah(abah))
    p, w = depan(abah, "5b", 1.15, sudut=20, dz=-0.42)
    shot("5b", p, w, lensa=32, fstop=1.6, fokus=wajah(abah))
    shot("6a", (1.32, -0.55, MZ + 0.3), (0.62, 0.5, 1.0), lensa=24, fstop=2.0, fokus=wajah(arga),
         fokus_pindah=[(S["6a"][0] + 2, (TOMAT_MEJA[0][0], TOMAT_MEJA[0][1], MZ + 0.05), 1), (S["6a"][0] + 34, wajah(arga), 14)])
    shot("6b", (KANTONG[0] + 0.02, KANTONG[1] - 0.47, MZ + 0.72), (KANTONG[0] + 0.03, KANTONG[1], MZ + 0.12), lensa=24, fstop=3.0,
         ke=(KANTONG[0] + 0.02, KANTONG[1] - 0.44, MZ + 0.68))
    p, w = depan(bunda, "7", 1.5, sudut=30, dz=0.1)
    shot("7", p, w + Vector((0, 0, -0.1)), lensa=30, fstop=1.8, fokus=wajah(bunda))
    p, w = depan(abah, "8a", 1.7, sudut=-52, dz=-0.05)
    shot("8a", p, w, lensa=32, fstop=1.8, fokus=wajah(abah))
    wa8 = W_(abah, "8b")
    shot("8b", (0.32, -0.22, 1.35), wa8 + Vector((0, 0, -0.05)), lensa=20, fstop=1.6, ke=(0.22, -0.06, 1.34), fokus=wajah(abah))
    # ---- 9-13 kilas balik
    shot("9a", (KX - 5.6, -0.25, 1.35), (KX + 1.0, 0.25, 1.25), lensa=22, fstop=5.6, ke=(KX - 5.2, -0.22, 1.35))
    bx, by = LT.BANGKU_JENDELA
    shot("9b", (bx + 0.25, by + 2.0, 1.1), (bx, by, 1.08), lensa=24, fstop=2.8, ke=(bx + 0.2, by + 1.88, 1.1))
    shot("10a", (bx + 0.05, by + 0.62, 1.42), (KX + 3.5, 0.45, 1.1), lensa=30, fstop=2.0, fokus=(KX + 3.0, 0.4, 1.0))
    shot("10b", (MX - 0.02, -0.08, 1.5), (MX - 0.02, 0.02, 0.76), lensa=35, fstop=5.6, ke=(MX - 0.02, -0.07, 1.42))
    shot("11a", (MX + 0.01, -0.06, 1.5), (MX + 0.01, 0.04, 0.76), lensa=32, fstop=5.6, ke=(MX + 0.01, -0.05, 1.44))
    shot("11b", (MX - 0.14, -0.1, 1.12), (MX - 0.13, 0.1, 0.76), lensa=50, fstop=4.0, ke=(MX + 0.14, -0.1, 1.12),
         sasaran_ke=(MX + 0.13, 0.1, 0.76))
    shot("12a", (MX, -0.25, 1.28), (MX, -0.02, 0.77), lensa=32, fstop=5.6, ke=(MX, -0.24, 1.24))
    shot("12b", (KX + 3.3, -0.6, 0.16), (KX + 2.5, 0.85, 0.95), lensa=22, fstop=4.0, ke=(KX + 3.25, -0.55, 0.18))
    shot("13a", (MX + 0.03, -0.38, 0.52), (MX, -0.12, 0.575), lensa=18, fstop=2.8, ke=(MX + 0.03, -0.36, 0.52), fokus=(MX, -0.15, 0.56))
    jx = KX - 1.2
    shot("13b", (jx + 0.1, -1.24, 1.05), (jx, 0.25, 1.12), lensa=16, fstop=4.0, ke=(jx + 0.08, -1.18, 1.05))
    # ---- 14-17
    p, w = depan(nayla, "14a", 1.15, sudut=-10, dz=0.03)
    shot("14a", p, w + Vector((0, 0, 0.05)), lensa=32, fstop=1.6, fokus=wajah(nayla), kejut=[(F(53.75), 0.008, 8)])
    wn14, wa14 = W_(nayla, "14b"), W_(abah, "14b")
    shot("14b", (2.4, -0.3, 1.45), (wn14 + wa14) / 2 + Vector((0, 0, -0.08)), lensa=26, fstop=2.8, fokus=wajah(nayla),
         fokus_pindah=[(F(56.0), wajah(abah), 12)])
    shot("15a", (KX + 2.4, 2.9, 1.15), (KX + 2.4, 0.4, 1.0), lensa=26, fstop=3.0, ke=(KX + 2.4, 2.75, 1.15))
    shot("15b", (MX + 2.2 + 0.05, -0.95, 1.2), (MX + 2.2 - 0.08, -0.13, 1.12), lensa=40, fstop=2.8, ke=(MX + 2.2 + 0.04, -0.88, 1.19))
    bpy.context.scene.frame_set(S["15c"][0])
    shot("15c", (SERAGAM[0] + 0.02, SERAGAM[1] - 0.6, MZ + 0.42), (SERAGAM[0] - 0.08, SERAGAM[1] - 0.02, MZ + 0.08), lensa=36, fstop=2.8)
    p, w = depan(arga, "16a", 1.45, sudut=-60, dz=0.0)
    shot("16a", p, w, lensa=34, fstop=1.6, fokus=wajah(arga), dorong=[(S["16a"][0] + 6, 40, 30)])
    shot("16b", (KX - 0.3, -0.35, 1.25), (KX + 2.0, -0.25, 1.15), lensa=34, fstop=1.4, fokus=wajah(arga))
    p, w = depan(bunda, "17a", 1.15, sudut=14)
    shot("17a", p, w, lensa=34, fstop=1.6, fokus=wajah(bunda))
    p, w = depan(abah, "17b", 1.7, sudut=-18, dz=-0.1)
    shot("17b", p, w + Vector((0, 0, -0.1)), lensa=30, fstop=2.0, fokus=wajah(abah))
    shot("17c", (1.75, 0.0, 2.35), (0.05, 0.0, 0.8), lensa=18, fstop=5.6, ke=(1.7, 0.02, 2.32))
    p, w = depan(bunda, "18", 1.4, sudut=-8)
    shot("18", p, w, lensa=32, fstop=1.6, fokus=wajah(bunda), dorong=[(S["18"][0] + 14, 46, 6)])
    # ---- 19-25
    shot("19a", (-1.2, -0.12, 0.5), W_(bunda, "19a") + Vector((0, 0, -0.12)), lensa=28, fstop=2.0, fokus=wajah(bunda))
    p, w = depan(abah, "19b", 1.15, sudut=6)
    shot("19b", p, w, lensa=34, fstop=1.6, fokus=wajah(abah), kejut=[(S["19b"][0] + 2, 0.01, 8)])
    p, w = depan(abah, "20a", 1.6, sudut=40, dz=0.1)
    shot("20a", p, w + Vector((0, 0, 0.02)), lensa=30, fstop=2.0, fokus=wajah(abah))
    p, w = depan(abah, "20b", 1.15, sudut=-20)
    shot("20b", p, w, lensa=34, fstop=1.6, fokus=wajah(abah))
    # dari sisi Abah, sejajar taplak: surat turun ke meja di depan kepalan Bunda
    shot("21a", (SURAT_MEJA[0] + 0.04, 0.22, MZ + 0.1), (SURAT_MEJA[0], SURAT_MEJA[1] - 0.04, MZ + 0.03), lensa=34, fstop=2.8,
         ke=(SURAT_MEJA[0] + 0.04, 0.16, MZ + 0.09), fokus=(SURAT_MEJA[0], SURAT_MEJA[1], MZ))
    wr, wn = W_(arga, "21b"), W_(nayla, "21b")
    shot("21b", (2.65, 0.0, 1.22), (wr + wn) / 2 + Vector((0, 0, -0.08)), lensa=16, fstop=2.8, fokus=(wr + wn) / 2)
    p, w = depan(bunda, "22a", 1.4, sudut=0, dz=-0.1)
    shot("22a", p, w + Vector((0, 0, 0.08)), lensa=32, fstop=1.6, fokus=wajah(bunda))
    # dari sisi Abah, agak tinggi: surat di taplak dan kepalan Bunda yang mengetuknya dua kali
    shot("22b", (SURAT_MEJA[0] + 0.02, 0.14, MZ + 0.32), (SURAT_MEJA[0] - 0.03, SURAT_MEJA[1] - 0.06, MZ + 0.05), lensa=32, fstop=2.8)
    shot("23a", (HX + 1.0, 4.2, 1.5), (HX + 1.9, -5.0, 1.5), lensa=22, fstop=5.6, ke=(HX + 1.0, 4.0, 1.5))
    shot("23b", (HX + 0.95, 1.9, 1.2), (HX + 0.55, -5.0, 0.75), lensa=24, fstop=4.0, ke=(HX + 0.92, 1.75, 1.18), fokus=(HX + 0.35, -0.07, 0.95))
    p, w = depan(abah, "24a", 1.35, sudut=14, dz=-0.3)
    shot("24a", p, w, lensa=30, fstop=1.8, fokus=wajah(abah))
    p, w = depan(abah, "24b", 1.2, sudut=-30, dz=0.05)
    shot("24b", p, w + Vector((0, 0, -0.1)), lensa=30, fstop=1.8, fokus=wajah(abah), kejut=[(F(92.2), 0.012, 9)])
    p, w = depan(bunda, "25a", 1.2, sudut=-70)
    shot("25a", p, w, lensa=34, fstop=1.6, fokus=wajah(bunda))
    shot("25b", (HX + 0.9, 0.2, 0.32), (HX + 2.3, -5.0, 1.1), lensa=24, fstop=4.0, ke=(HX + 0.92, 0.15, 0.33), fokus=(HX + 1.8, -3.2, 0.8))
    p, w = depan(bunda, "25c", 1.45, sudut=-28, dz=0.08)
    shot("25c", p, w, lensa=30, fstop=1.8, fokus=wajah(bunda))
    # ---- 26-27
    p, w = depan(abah, "26a", 1.4, sudut=5)
    shot("26a", p, w, lensa=34, fstop=1.6, ke=p + (w - p) * 0.35, fokus=wajah(abah))
    shot("26b", (0.28, -0.35, 0.22), (0.22, 0.6, 0.3), lensa=20, fstop=2.8, fokus=(0.15, 0.62, 0.2), kejut=[(_SIMPAN["kantong_lantai"], 0.01, 9)])
    shot("27a", (0.75, 1.3, 0.2), (0.15, 0.95, 0.05), lensa=28, fstop=2.8, fokus=(0.15, 0.97, 0.05))
    k27 = shot("27b", (TELUR_PECAH[0] - 0.02, TELUR_PECAH[1] - 0.42, 0.1), (TELUR_PECAH[0], TELUR_PECAH[1], 0.0), lensa=30, fstop=2.0)
    # makro telur di kolong meja, lalu kamera mundur keluar dari kolong dan naik di antara Bunda dan Nayla
    jalur = [(0.0, (0.28, 0.3, 0.1), (0.3, 0.72, 0.0)), (0.3, (0.28, 0.28, 0.1), (0.3, 0.72, 0.0)),
             (0.62, (0.28, -0.62, 0.32), (0.3, 0.7, 0.35)), (1.0, (0.28, -0.9, 1.72), (0.22, 0.78, 0.95))]
    f0, f1 = S["27b"]
    for f in range(f0, f1 + 1):
        x = (f - f0) / max(1, f1 - f0)
        for (xa, la, sa), (xb, lb, sb) in zip(jalur, jalur[1:]):
            if xa <= x <= xb:
                u = mulus((x - xa) / (xb - xa))
                k27.ke(f, Vector(la).lerp(Vector(lb), u), Vector(sa).lerp(Vector(sb), u))
                break
    GH._linear(k27.ob)
    GH._linear(k27.sasaran)

    for kh, f0, f1 in hidup:
        kh.tanam(f0, f1)
    KH.pasang_potongan(sc, rencana)
    _SIMPAN["rencana"] = [(f, k.ob.name) for f, k in rencana]


def periksa(sc):
    """Laporan tiap shot: objek pertama di tengah bingkai dan bagian bingkai yang tertutup benda sangat dekat."""
    hasil = []
    for kode, _ in W.SHOT:
        f0, f1 = S[kode]
        f = (f0 + f1) // 2
        sc.frame_set(f)
        cam = bpy.data.objects["k_" + kode]
        mw = cam.matrix_world
        dekat = 0
        n = 0
        tengah = None
        dg = bpy.context.evaluated_depsgraph_get()
        fr = cam.data.view_frame(scene=sc)
        for i in range(5):
            for j in range(9):
                u, v = (i + 0.5) / 5, (j + 0.5) / 9
                p = fr[2].lerp(fr[3], u)
                q = fr[1].lerp(fr[0], u)
                titik = mw @ q.lerp(p, v)
                arah = (titik - mw.translation).normalized()
                ok, lok, _, _, ob, _ = sc.ray_cast(dg, mw.translation, arah, distance=50)
                n += 1
                if ok and (lok - mw.translation).length < 0.18:
                    dekat += 1
                if i == 2 and j == 4:
                    tengah = (ob.name if ok else "-", round((lok - mw.translation).length, 2) if ok else 0)
        hasil.append((kode, tengah, dekat / n))
        print(f"[periksa] {kode:4s} tengah={tengah} tertutup_dekat={dekat / n:.0%}", flush=True)
    return hasil
