"""Video "Surat di Saku Seragam" bagian 3 (tamat), 30 fps, 1080x1920.

Lanjut dari akhir bagian 2 (telur pecah di lantai ruang makan): yang datang ke pohon jambu ternyata Darto,
petunjuknya "peci miring", Bunda dan Abah bertemu lagi di kampus, surat Darto akhirnya sampai ke Bu Ratih
(wali kelas Arga, kini istri Pak Darto), dan sore itu Abah dan Bunda menunggu Arga di bawah pohon jambu.

Storyboard per kalimat ada di storyboard.md. Waktu tiap shot dari VO Xb (waktu.py, waktu.json).
Setiap segmen (shot berurutan di satu latar) dibangun sebagai adegan Blender sendiri: bangun(kerja, mutu, segmen).
Semua latar, tokoh tambahan, benda dan adegan di folder ini baru. Keluarga Arga dibangun dengan
tokoh/keluarga_cerah dan dihidupkan dengan alat gerak halus, siku, duduk, langkah, mulut sinkron,
ekspresi wajah, cahaya lembut dan kamera hidup (tidak ada file lama yang diubah).
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

from arga import render as R, bentuk as B, bahan as M
from arga import gerak_halus as GH, siku_halus as SH, gerak_lanjut as GL, gerak_perbaikan as GP
from arga import mulut_sinkron as MS, ekspresi_wajah as EW, cahaya_lembut as CL, kamera_hidup as KH
from tokoh import keluarga_cerah as KC, wajah_hidup as WH
from . import waktu as W, latar as LT, benda as BD, tokoh_baru as TB

FPS = W.FPS
FRAME_AKHIR = W.FRAME_AKHIR
VO = W.DIR / "vo.mp3"
RAD = math.radians
SAMPEL = {"cepat": 12, "video": 20, "pratinjau": 32, "akhir": 64}
_SUARA = None


def suara():
    global _SUARA
    if _SUARA is None:
        _SUARA = MS.Suara(VO)
    return _SUARA


def S(kode):
    return W.SHOT[kode][0], W.SHOT[kode][1]


def Fk(no, i):
    """Frame saat kata ke-i kalimat no terdengar."""
    return W.F(W.kata(no, i))


# ------------------------------------------------------------------ bantuan umum
def arah(dari, ke):
    """Sudut Z (derajat) supaya tokoh di 'dari' menghadap titik 'ke'. Tokoh menghadap -Y saat 0."""
    dx, dy = ke[0] - dari[0], ke[1] - dari[1]
    return math.degrees(math.atan2(dx, -dy))


def beda(a, b):
    return (a - b + 180) % 360 - 180


def depan(rz):
    a = RAD(rz)
    return Vector((math.sin(a), -math.cos(a), 0.0))


BATAS = [None]      # (xmin, xmax, ymin, ymax, zmax) ruangan segmen ini; kamera dijaga di dalamnya
HALANG = []         # bola (pusat, jari) benda diam yang tidak boleh dilewati garis kamera (lampu, pohon)
SEMUA = []          # pemain di segmen yang sedang dibangun (untuk menghindari kepala yang menghalangi kamera)


def _bola_tubuh(t):
    """Bola kasar yang menutupi kepala (dengan rambut/kerudung) dan badan tokoh, untuk cek halangan kamera."""
    kw, kd, kh = t.ukuran_kepala
    sk = t.akar.scale[0]
    bw, bd, bh = t.ukuran_badan
    return [(t.kepala.matrix_world @ Vector((0, 0, kh / 2 + 0.02)), max(kw, kh) / 2 * sk * 1.4),
            (t.badan.matrix_world @ Vector((0, 0, bh / 2)), max(bw, bh) / 2 * sk * 1.1)]


def jarak_bebas(dari, ke, kecuali=()):
    """Jarak terdekat garis kamera -> sasaran ke tubuh tokoh lain, dikurangi jari-jarinya (negatif = terhalang)."""
    a, b = Vector(dari), Vector(ke)
    ab = b - a
    terbaik = 9.0
    bola = [(Vector(c), r) for c, r in HALANG]
    for p in SEMUA:
        if p.t not in kecuali:
            bola += _bola_tubuh(p.t)
    for c, r in bola:
        x = max(0.0, min(0.95, (c - a).dot(ab) / ab.length_squared))
        terbaik = min(terbaik, (a + ab * x - c).length - r)
    return terbaik


def pilih(calon, sasaran, kecuali):
    """Calon lokasi kamera pertama yang bebas halangan, atau yang paling bebas."""
    if BATAS[0]:
        x0, x1, y0, y1, z1 = BATAS[0]
        calon = [Vector((min(x1, max(x0, c.x)), min(y1, max(y0, c.y)), min(z1, c.z))) for c in calon]
    nilai = [(jarak_bebas(c, sasaran, kecuali), i, c) for i, c in enumerate(calon)]
    for v, i, c in nilai:
        if v > 0.08:
            return c
    return max(nilai)[2]


class Pemain:
    """Satu tokoh dengan semua alat geraknya untuk satu segmen."""

    def __init__(self, t, f0, f1, acak, posisi, rz, skala, duduk=None, ayun_kaki=5.0, wajah=True):
        SEMUA.append(self)
        self.t, self.f0, self.f1 = t, f0, f1
        self.pos, self.rz = posisi, rz
        t.taruh(posisi[0], posisi[1], 0, RAD(rz), skala)
        self.g = GH.Gerak(t, f0, f1, acak=acak)
        self.s = SH.Siku(self.g)
        self.j = GL.Langkah(self.g, self.s)
        self.d = GP.DudukTinggi(self.g, self.j, tinggi_kursi=duduk, duduk_awal=True, ayun_kaki=ayun_kaki) if duduk else None
        # matriks harus segar sebelum lapisan mata dan alis dipindah ke induk barunya,
        # kalau tidak mata dan alis tertinggal di dalam kepala
        bpy.context.view_layer.update()
        self.e = EW.Ekspresi(t, f0, f1, acak=acak) if (wajah and hasattr(t, "wajah_hidup")) else None
        self.pegang = []
        self.hadap_kini = rz

    # arah kepala ke sebuah titik, relatif terhadap badan
    def toleh_ke(self, f, titik, tunduk=None, durasi=None):
        sudut = beda(arah(self.pos, titik), self.hadap_kini)
        self.g.toleh(f, max(-75, min(75, sudut)), durasi=durasi, tunduk=tunduk)

    def hadap(self, f, rz, durasi=None):
        self.hadap_kini = rz
        self.g.hadap(f, rz, durasi)

    def tangan_meja(self, f, z, maju=0.32, lebar=0.16, datang=1, sisi=("L", "R")):
        """Kedua tangan bertumpu di meja di depan tokoh."""
        d = depan(self.hadap_kini)
        kanan = Vector((-d.y, d.x, 0))
        for s in sisi:
            k = -1 if s == "L" else 1
            p = Vector((self.pos[0], self.pos[1], z)) + d * maju + kanan * (k * lebar)
            self.s.raih(f, s, tuple(p), datang=datang, pergi=None)

    def bicara(self, ucapan, emosi=None, kuat=1.0):
        a, b = ucapan.rentang_frame(FPS)
        if self.e:
            if emosi:
                self.e.emosi(a - 2, emosi)
            self.e.bicara(ucapan)
        self.g.bicara_kepala(a, b, kuat=kuat)

    def kam(self, jarak, sudut=0.0, dz=0.04, sz=0.0, lensa=40):
        """Kamera di depan wajah, mengikuti arah kepala yang sebenarnya di tengah shot (jadi wajah selalu terlihat):
        jarak (m), sudut dari arah pandang (derajat, positif = berlawanan jarum jam dilihat dari atas),
        dz = tinggi kamera dari wajah, sz = geser sasaran ke atas. Mengembalikan (fungsi lokasi, fungsi sasaran)."""
        def m(f):
            return Vector(KH.wajah(self.t)(f))

        def lok(f):
            maju = self.t.kepala.matrix_world.to_3x3() @ Vector((0, -1, 0))
            maju.z = 0
            maju.normalize()
            calon = []
            for naik in (0.0, 0.25, 0.5):
                for tambah in (0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75):
                    for kali in (1.0, 0.8):
                        a = RAD(sudut + tambah)
                        arah_ = Vector((maju.x * math.cos(a) - maju.y * math.sin(a), maju.x * math.sin(a) + maju.y * math.cos(a), 0))
                        calon.append(m(f) + arah_ * jarak * kali + Vector((0, 0, dz + naik)))
            return pilih(calon, m(f) + Vector((0, 0, sz)), (self.t,))

        def sas(f):
            return m(f) + Vector((0, 0, sz))
        return lok, sas

    def tanam(self, lain=()):
        self.s.tanam([self.j] + ([self.d] if self.d else []) + list(lain))

    def tanam_wajah(self):
        if self.e:
            self.e.kedip_otomatis()
            self.e.tanam()


def ucapkan(pemain, f0, f1, emosi=None):
    """Pasang mulut sinkron untuk semua kalimat berkutip milik tokoh-tokoh ini di rentang frame segmen."""
    out = {}
    for siapa, t0, t1, teks in W.ucapan_di(f0, f1):
        if siapa not in pemain:
            continue
        u = MS.Ucapan(suara(), siapa, t0, t1, teks, geser=0.0)
        pemain[siapa].bicara(u, (emosi or {}).get((siapa, round(t0, 2))))
        out.setdefault(siapa, []).append(u)
    return out


class Sutradara:
    """Kamera per shot: ditahan dan hanyut pelan (KameraHalus), fokus mengikuti wajah (KameraHidup).
    Kamera baru dipasang di selesai(), setelah semua gerak tokoh ditanam, supaya posisi wajah sudah benar.
    dari dan sasaran boleh berupa titik atau fungsi f -> titik (dibaca di tengah shot)."""

    def __init__(self, sc):
        self.sc = sc
        self.potong = []
        self.daftar = []

    def shot(self, kode, dari, sasaran, **kw):
        self.daftar.append((kode, dari, sasaran, kw))
        return None

    def _pasang(self, kode, dari, sasaran, lensa=35, fstop=2.0, ke=None, sasaran_ke=None, fokus=None, dorong=None,
                kejut=None, acak=0, mulai=None, akhir=None, goyang=0.004):
        a, b = S(kode)
        a = mulai or a
        b = akhir or b
        tengah = (a + b) // 2
        if callable(dari) or callable(sasaran):
            self.sc.frame_set(tengah)
        dari = tuple(dari(tengah)) if callable(dari) else dari
        sasaran = tuple(sasaran(tengah)) if callable(sasaran) else sasaran
        k = R.Kamera(f"k_{kode}_{a}", dari, sasaran, lensa=lensa, fstop=fstop)
        if ke is None:
            ke = tuple(Vector(dari) + (Vector(sasaran) - Vector(dari)) * 0.05)
        GH.KameraHalus(k, acak=acak + a, goyang=goyang).shot(a, b, dari, ke, sasaran, sasaran_ke)
        kh = KH.KameraHidup(k)
        kh.fokus(a, fokus if fokus is not None else (sasaran_ke or sasaran), durasi=1)
        if dorong:
            kh.dorong(*dorong)
        if kejut:
            kh.kejut(*kejut)
        kh.tanam(a, b)
        self.potong.append((a, k))
        return k

    def selesai(self):
        for kode, dari, sasaran, kw in self.daftar:
            self._pasang(kode, dari, sasaran, **kw)
        self.potong.sort(key=lambda x: x[0])
        KH.pasang_potongan(self.sc, self.potong)


def ots(pembicara, pendengar, lewat=2.3, samping=0.8, dz=0.12):
    """Kamera dari balik bahu pendengar ke wajah pembicara (dihitung saat kamera dipasang). Pakai lensa panjang."""
    def _d(f):
        a, b = Vector(KH.wajah(pembicara.t)(f)), Vector(KH.wajah(pendengar.t)(f))
        d = b - a
        d.z = 0
        d.normalize()
        return a, b, d

    def lok(f):
        a, b, d = _d(f)
        kanan = Vector((-d.y, d.x, 0))
        calon = []
        for sp, tz, lw in ((samping, 0, lewat), (-samping, 0, lewat), (samping * 1.4, 0.2, lewat), (-samping * 1.4, 0.2, lewat),
                           (samping, 0.5, lewat + 0.4), (-samping, 0.5, lewat + 0.4), (samping * 2, 0.1, lewat)):
            pp = b + d * (lw - 0.0) + kanan * sp
            calon.append(Vector((pp.x, pp.y, a.z + dz + tz)))
        return pilih(calon, a, (pembicara.t,))

    def sas(f):
        return _d(f)[0]
    return lok, sas


def muka(t, f=None):
    """Titik wajah tokoh (dunia) pada frame f."""
    if f is not None:
        bpy.context.scene.frame_set(f)
    return Vector(t.kepala.matrix_world @ Vector(t.titik_mata))


def mulut(t):
    return lambda f: t.kepala.matrix_world @ Vector(t.titik_mulut)


def angkat(t, nama):
    """Empty baru sebagai induk akar tokoh, untuk memindah atau menaik-turunkan seluruh tokoh antar shot."""
    e = B.kosong(f"{t.nama}_{nama}", (0, 0, 0), None, t.kol)
    t.akar.parent = e
    return e


def kunci_lokasi(ob, f, lok, tetap=True):
    ob.location = lok
    ob.keyframe_insert("location", frame=f)
    if tetap and ob.animation_data and ob.animation_data.action:
        for fc in _fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def kunci_tampak(ob, f, tampak):
    ob.hide_render = not tampak
    ob.keyframe_insert("hide_render", frame=f)


def _fcurves(ob):
    act = ob.animation_data.action
    if hasattr(act, "fcurves"):
        return act.fcurves
    out = []
    for lay in getattr(act, "layers", []):
        for st in lay.strips:
            for cb in st.channelbags:
                out.extend(cb.fcurves)
    return out


def _siapkan(kerja, mutu, f0, f1, dunia=("#ffe6cc", 0.22)):
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = SAMPEL[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = f0, f1
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, *dunia)
    SEMUA.clear()
    HALANG.clear()
    BATAS[0] = None
    folder = Path(kerja) / "aset"
    folder.mkdir(parents=True, exist_ok=True)
    return sc, kol, kol_tg, folder


def _keluarga(folder, kol, kol_tg, siapa=("arga", "bunda", "abah", "nayla")):
    kel = KC.buat(folder, kol, kol_tg, siapa)
    for t in kel.values():
        WH.pasang(t, folder)
    if "abah" in kel:
        kel["abah"].peci = TB.peci(kel["abah"], miring=10.0)
    return kel


# ================================================================== ruang makan
def seg_makan(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1)
    L = LT.ruang_makan(folder, kol, kol_tg, f0, f1)
    BATAS[0] = (-2.85, 2.85, -3.6, 1.95, 2.9)
    HALANG.append((LT.LAMPU_ROTAN, 0.34))
    kel = _keluarga(folder, kol, kol_tg)
    P = {}
    acak = {"abah": 3, "bunda": 5, "nayla": 7, "arga": 9}
    for n, (x, y, rz) in LT.DUDUK.items():
        P[n] = Pemain(kel[n], f0, f1, acak[n] + f0, (x, y), rz, KC.SKALA[n], duduk=LT.KURSI_Z,
                      ayun_kaki=4.0 if n in ("arga", "nayla") else 0.0)
    abah, bunda, nayla, arga = P["abah"], P["bunda"], P["nayla"], P["arga"]
    mz = LT.MEJA_Z + 0.07
    for p in P.values():
        p.tangan_meja(f0, mz, maju=0.36)
    pos = {n: Vector((x, y, 0)) for n, (x, y, _) in LT.DUDUK.items()}
    # kepala saling memandang (titik di dunia)
    wajah_z = 1.32
    W_ = {n: (v.x, v.y, wajah_z) for n, v in pos.items()}
    # Kak Nayla memegang kerupuk, Arga memegang kain lap (diambil setelah telur jatuh)
    kr = BD.kerupuk("rm_kerupuk_nayla", kol)
    pg_kr = SH.Pegang(kr, nayla.t, "R")
    pg_kr.genggam_dari_awal((0, -0.08, 0.02))
    nayla.pegang.append(pg_kr)
    lap = BD.kain_lap("rm_lap_arga", (1.2, 0.1, LT.MEJA_Z + 0.015), kol, folder)
    fokus_meja = (0.0, 0.0, LT.MEJA_Z)
    sd = Sutradara(sc)
    emosi = {}
    tel = L["telur"]

    if nama == "makan_1":
        # 1a: telur meleleh, kamera di lantai
        a, b = S("1a")
        for f, sx in ((a, 1.0), (b, 1.45)):
            tel["leleh"].scale = (1.6 * sx, 0.7 * (1 + (sx - 1) * 0.5), 1)
            tel["leleh"].keyframe_insert("scale", frame=f)
            tel["genangan"].scale = (1.25 * (1 + (sx - 1) * 0.3), 0.85 * (1 + (sx - 1) * 0.2), 1)
            tel["genangan"].keyframe_insert("scale", frame=f)
        tx, ty = LT.TELUR
        sd.shot("1a", (tx + 0.45, ty - 0.55, 0.14), (tx, ty, 0.02), lensa=55, fstop=1.6,
                ke=(tx + 0.36, ty - 0.44, 0.12), fokus=(tx, ty, 0.02))
        # 1b: semua menunduk melihat ke lantai, dari bawah
        a1, b1 = S("1b")
        for n, p in P.items():
            p.g.condong(a1 - 20, maju=10 if n in ("bunda", "nayla") else 6, durasi=16)
            p.toleh_ke(a1 - 20, (tx, ty, 0), tunduk=30, durasi=18)
            if p.e:
                p.e.emosi(a1 - 18, "khawatir")
                p.e.lirik(a1 - 18, 0.0, -0.7, durasi=8)
        sd.shot("1b", (-0.55, -2.05, 0.1), (-0.55, 0.3, 1.3), lensa=20, fstop=4.0, fokus=(-0.7, 0.2, 1.45))
        # 2a: Abah mengangkat kepala, menatap Bunda
        a2, b2 = S("2a")
        abah.g.condong(a2 - 4, maju=0, durasi=14)
        abah.toleh_ke(a2, W_["bunda"], tunduk=0, durasi=18)
        abah.e.emosi(a2, "khawatir")
        abah.e.lirik(a2 + 4, 0.0, 0.0)
        for n in ("bunda", "nayla", "arga"):
            P[n].g.condong(a2 + 8, maju=0, durasi=16)
            P[n].toleh_ke(a2 + 8, W_["abah"], tunduk=0, durasi=20)
            P[n].e.lirik(a2 + 8, 0.0, 0.0)
        sd.shot("2a", *abah.kam(2.0, -25, dz=0.05, sz=-0.1, lensa=35), fstop=1.8, fokus=KH.wajah(abah.t))
        # 2b: Abah bertanya, dari balik bahu Bunda
        sd.shot("2b", *abah.kam(1.7, 10, lensa=40), fstop=1.6, fokus=KH.wajah(abah.t))
        # 3a: Bunda menjawab datar
        a3, b3 = S("3a")
        bunda.toleh_ke(a3 - 6, W_["abah"], tunduk=0)
        bunda.e.emosi(a3 - 4, "netral")
        sd.shot("3a", *bunda.kam(1.7, 12, lensa=40), fstop=1.6, fokus=KH.wajah(bunda.t))
        # 3b: Kak Nayla tersedak kerupuk, Arga kaget
        a4, b4 = S("3b")
        fk = Fk(3, 5)
        nayla.g.condong(fk - 4, maju=7, durasi=5)
        nayla.g.angguk(fk + 2, 7, 8)
        nayla.g.angguk(fk + 12, 6, 8)
        nayla.g.angguk(fk + 22, 5, 8)
        nayla.g.condong(fk + 36, maju=2, durasi=12)
        nayla.s.raih(fk - 2, "L", GL.titik(nayla.t, "badan", (0.0, -0.2, 0.33)), datang=8, tahan=30, pergi=14)
        nayla.e.emosi(fk - 3, "kaget")
        nayla.e.emosi(fk + 20, "sedih")
        arga.toleh_ke(fk, W_["nayla"], tunduk=0, durasi=8)
        arga.e.emosi(fk + 2, "kaget")
        arga.e.emosi(fk + 30, "khawatir")
        remah = []
        mn = M.polos("rm_remah", "#f3dca6", 0.8)
        for i in range(6):
            ob = B.bola(f"rm_remah_{i}", 0.012, (0, 0, 0), (1, 1, 0.5), mn, None, kol_tg, seg=8)
            remah.append(ob)
        sd.shot("3b", *nayla.kam(2.4, -22, sz=-0.15, lensa=35), fstop=2.0, fokus=KH.wajah(nayla.t), kejut=(fk, 0.01, 10))
        emosi[("bunda", round(W.rentang_kata(3, 0, 0)[0], 2))] = "netral"
        _remah = (remah, fk)
    elif nama == "makan_2":
        # 5a: Abah menunduk; 5b: Arga melirik Abah
        a, b = S("5a")
        for n in ("bunda", "nayla", "arga"):
            P[n].toleh_ke(f0, W_["abah"], tunduk=0, durasi=1)
        abah.toleh_ke(f0, W_["bunda"], durasi=1)
        abah.g.toleh(a + 6, 10, tunduk=22, durasi=24)
        abah.e.emosi(a + 4, "sedih")
        abah.e.lirik(a + 6, 0.0, -0.8, durasi=10)
        # tangan Abah memutar gelas
        g = bpy.data.objects["rm_gelas_abah"]
        abah.s.raih(a + 4, "R", (g.location.x + 0.06, g.location.y - 0.02, LT.MEJA_Z + 0.08), datang=12, pergi=None)
        for f in range(a + 16, f1 + 1, 2):
            g.rotation_euler = (0, 0, RAD(8 * math.sin((f - a) / 6)))
            g.keyframe_insert("rotation_euler", frame=f)
        sd.shot("5a", *abah.kam(1.8, -35, dz=0.1, lensa=40), fstop=1.6, fokus=KH.wajah(abah.t))
        a5, b5 = S("5b")
        arga.e.lirik(a5 + 2, -0.0, 0.0)
        arga.e.emosi(a5 + 2, "ramah")
        arga.toleh_ke(a5, W_["abah"], durasi=10)
        sd.shot("5b", *arga.kam(1.6, 30, lensa=40), fstop=1.4, fokus=KH.wajah(arga.t))
    elif nama == "makan_3":
        # 8a: semua menoleh ke kepala Abah; 8b: peci miring; 9a: Bunda mengenang
        for n in ("bunda", "nayla", "arga"):
            P[n].toleh_ke(f0, W_["bunda"] if n != "bunda" else W_["arga"], durasi=1)
        a, b = S("8a")
        for i, n in enumerate(("bunda", "nayla", "arga")):
            P[n].toleh_ke(a + 6 + i * 2, (pos["abah"].x, pos["abah"].y, 1.62), tunduk=-6, durasi=10)
            P[n].e.emosi(a + 6, "curiga")
            P[n].e.lirik(a + 8, 0.0, 0.5, durasi=6)
        abah.toleh_ke(f0, W_["nayla"], durasi=1)
        abah.e.emosi(a, "bingung")
        sd.shot("8a", (0.15, -0.6, 3.05), (-0.25, 0.15, 0.9), lensa=18, fstop=5.0, fokus=(-0.4, 0.15, 1.4))
        a2, b2 = S("8b")
        abah.e.lirik(a2 + 4, 0.0, 1.0, durasi=6, tahan=40)
        abah.g.toleh(a2 + 4, 0, tunduk=-8, durasi=12)
        pk = kel["abah"].peci
        sd.shot("8b", *abah.kam(1.3, -55, dz=0.28, sz=0.3, lensa=50), fstop=1.6, fokus=pk)
        a3, b3 = S("9a")
        bunda.toleh_ke(a3 - 4, (-0.5, -1.0, 2.3), durasi=16)
        bunda.e.emosi(a3, "ramah")
        bunda.e.lirik(a3 + 6, 0.3, 0.7, durasi=10)
        sd.shot("9a", *bunda.kam(1.6, 15, lensa=40), fstop=1.4, fokus=KH.wajah(bunda.t))
    elif nama == "makan_4":
        _makan_4(P, kel, L, sd, pos, W_, folder, kol, kol_tg, lap, emosi)
    elif nama == "makan_5":
        _makan_5(P, kel, L, sd, pos, W_, folder, kol, kol_tg, emosi)
    elif nama == "makan_6":
        # 28b: telur di lantai dari arah tomat, lalu memudar (diatur saat perakitan)
        tx, ty = LT.TELUR
        lap.location = (tx + 0.32, ty + 0.1, 0.013)
        tel["leleh"].scale = (2.3, 0.85, 1)
        for n, p in P.items():
            p.toleh_ke(f0, W_["abah"] if n != "abah" else W_["bunda"], durasi=1)
        sd.shot("28b", (tx - 0.55, ty - 0.2, 0.08), (tx, ty, 0.02), lensa=60, fstop=1.4, ke=(tx - 0.5, ty - 0.18, 0.075),
                fokus=(tx, ty, 0.02))

    ucapkan(P, f0, f1, emosi)
    # tanam: yang disentuh dulu
    for n in ("abah", "arga", "nayla", "bunda"):
        P[n].tanam()
    for p in P.values():
        for pg in p.pegang:
            pg.tanam(f0, f1)
        p.tanam_wajah()
    if nama == "makan_1":
        remah, fk = _remah
        for i, ob in enumerate(remah):
            sc.frame_set(fk)
            m0 = nayla.t.kepala.matrix_world @ Vector(nayla.t.titik_mulut)
            ob.location = m0
            ob.keyframe_insert("location", frame=fk - 1)
            arah_ = Vector((0.08 * math.cos(i * 1.1), -0.12 - 0.03 * (i % 3), 0.0))
            for k in range(1, 16):
                tt = k / 30
                ob.location = m0 + arah_ * (k / 6) + Vector((0, 0, 0.25 * tt - 4.9 * tt * tt * 0.5))
                ob.keyframe_insert("location", frame=fk + k)
            kunci_tampak(ob, f0, False)
            kunci_tampak(ob, fk - 1, True)
            kunci_tampak(ob, fk + 16, False)
    _cahaya_makan(P, kol_tg)
    sd.selesai()
    sc.frame_set(f0)
    return sc


def _cahaya_makan(P, kol_tg):
    CL.pasang_lampu((0, 0.1, 0.8), arah_jendela=(1.0, -0.35), tinggi=2.5, kuat=1.0, koleksi=kol_tg)
    for p in P.values():
        CL.bayang_kontak(p.t, kol_tg, kuat=0.45)
    CL.bayang_benda("rm_bayang_meja", (0, 0, 0), (2.2, 1.0), kol_tg, kuat=0.35)
    CL.bayang_sudut("rm_sudut_bel", (-2.95, 2.05, 0), (2.95, 2.05, 0), kol_tg, tinggi=0.5, kuat=0.4, normal=(0, -1, 0))
    for n, (x, y, rz) in LT.DUDUK.items():
        CL.bayang_benda(f"rm_bayang_kursi_{n}", (x, y, 0), (0.5, 0.5), kol_tg, kuat=0.4)


def _makan_4(P, kel, L, sd, pos, W_, folder, kol, kol_tg, lap, emosi):
    abah, bunda, nayla, arga = P["abah"], P["bunda"], P["nayla"], P["arga"]
    f0 = abah.f0
    for n in ("bunda", "nayla", "arga"):
        P[n].toleh_ke(f0, W_["abah"], durasi=1)
    abah.toleh_ke(f0, W_["bunda"], durasi=1)
    abah.g.toleh(f0, 10, tunduk=18, durasi=1)
    # 11a: Abah mengangkat kepala
    a, b = S("11a")
    abah.toleh_ke(a + 2, W_["bunda"], tunduk=-4, durasi=7)
    abah.e.emosi(a + 2, "kaget")
    sd.shot("11a", *abah.kam(1.5, -30, dz=-0.4, lensa=35), fstop=1.6, fokus=KH.wajah(abah.t), kejut=(a + 4, 0.008, 8))
    # 11b: "Itu... Abah." menunjuk dada sendiri
    a, b = S("11b")
    abah.s.raih(a - 4, "R", GL.titik(abah.t, "badan", (0.05, -0.24, 0.32)), datang=10, tahan=40, pergi=16)
    abah.e.emosi(a, "bingung")
    sd.shot("11b", *abah.kam(2.3, -45, sz=-0.2, lensa=35), fstop=1.6, fokus=KH.wajah(abah.t))
    # 12a: Bunda mengangguk; 12b: tersipu menyelipkan kerudung
    a, b = S("12a")
    bunda.g.angguk(a + 4, 10, 14)
    bunda.e.emosi(a, "ramah")
    sd.shot("12a", *bunda.kam(1.6, -35, lensa=40), fstop=1.4, fokus=KH.wajah(bunda.t))
    a, b = S("12b")
    bunda.s.raih(a + 6, "R", GL.titik(bunda.t, "kepala", (0.27, -0.05, 0.3)), datang=12, tahan=24, pergi=16)
    bunda.g.toleh(a + 4, beda(arah(pos["bunda"], W_["abah"]), 0) * 0.5, tunduk=12, durasi=16)
    bunda.e.emosi(a + 6, "senang")
    sd.shot("12b", *bunda.kam(1.9, -55, dz=0.12, lensa=40), fstop=1.6, fokus=KH.wajah(bunda.t))
    # 13a: Kak Nayla menjerit kecil; 13b: menunjuk peci Abah dengan kerupuk
    a, b = S("13a")
    nayla.s.raih(a, "L", GL.titik(nayla.t, "kepala", (0.06, -0.3, 0.2)), datang=6, tahan=26, pergi=12)
    nayla.e.emosi(a, "kaget")
    nayla.g.condong(a, maju=-6, durasi=6)
    sd.shot("13a", *nayla.kam(1.6, 10, lensa=40), fstop=1.4, fokus=KH.wajah(nayla.t), kejut=(a + 2, 0.01, 8))
    a, b = S("13b")
    nayla.g.condong(a, maju=6, durasi=10)
    nayla.toleh_ke(a, W_["abah"], durasi=10)
    nayla.s.raih(a + 2, "R", (pos["nayla"].x - 0.35, pos["nayla"].y - 0.3, 1.25), datang=10, tahan=60, pergi=16)
    nayla.e.emosi(a + 2, "tawa")
    abah.e.emosi(a + 10, "bingung")
    abah.g.toleh(a + 20, 20, tunduk=0)
    sd.shot("13b", (1.7, -2.5, 1.7), (-0.5, 0.3, 1.45), lensa=30, fstop=2.4, fokus=lambda f: (KH.wajah(nayla.t)(f) + KH.wajah(abah.t)(f)) / 2)
    # 14a: Abah meluruskan peci; 14b: memiringkannya lagi sambil tersenyum bangga
    a, b = S("14a")
    pk = kel["abah"].peci
    for s, dx in (("L", -0.2), ("R", 0.2)):
        abah.s.raih(a + 2, s, GL.titik(abah.t, "kepala", (dx * 1.35, 0.0, 0.62)), datang=12, tahan=int((b - a) * 0.6), pergi=14)
    pk.rotation_euler = (0, RAD(10), 0)
    pk.keyframe_insert("rotation_euler", frame=a + 12)
    pk.rotation_euler = (0, RAD(0), 0)
    pk.keyframe_insert("rotation_euler", frame=a + 24)
    abah.e.emosi(a, "netral")
    a2, b2 = S("14b")
    abah.s.raih(a2 + 2, "R", GL.titik(abah.t, "kepala", (0.3, 0.0, 0.62)), datang=10, tahan=20, pergi=14)
    pk.keyframe_insert("rotation_euler", frame=a2 + 12)
    pk.rotation_euler = (0, RAD(14), 0)
    pk.keyframe_insert("rotation_euler", frame=a2 + 22)
    abah.e.emosi(a2 + 18, "senang")
    abah.e.alis(a2 + 22, 1.0, durasi=6)
    abah.e.alis(a2 + 30, 0.0, durasi=6)
    abah.e.alis(a2 + 36, 1.0, durasi=6)
    abah.e.alis(a2 + 44, 0.0, durasi=6)
    sd.shot("14a", *abah.kam(1.4, -25, dz=0.2, sz=0.18, lensa=40), fstop=1.6, fokus=KH.wajah(abah.t))
    sd.shot("14b", *abah.kam(2.0, -60, lensa=35), fstop=2.0, fokus=KH.wajah(abah.t))
    # 15a: Bunda tertawa, mengusap mata; 15b: menepuk tangan Abah
    a, b = S("15a")
    bunda.e.emosi(a, "tawa")
    bunda.g.bicara_kepala(a, b, kuat=1.4)
    bunda.s.raih(a + 10, "R", GL.titik(bunda.t, "kepala", (0.1, -0.3, 0.3)), datang=12, tahan=18, pergi=14)
    sd.shot("15a", *bunda.kam(1.6, 5, lensa=40), fstop=1.4, fokus=KH.wajah(bunda.t))
    a, b = S("15b")
    tangan_abah = (-1.12, 0.22, LT.MEJA_Z + 0.08)
    abah.s.raih(a - 10, "L", tangan_abah, datang=10, pergi=None)
    GL.tepuk(bunda.s, a + 12, "L", (tangan_abah[0] + 0.04, tangan_abah[1] + 0.03, tangan_abah[2] + 0.05), kali=3, datang=14)
    bunda.toleh_ke(a, W_["abah"])
    abah.toleh_ke(a + 10, W_["bunda"])
    abah.e.emosi(a + 14, "senang")
    emosi[("bunda", round(W.rentang_kata(15, 4)[0], 2))] = "senang"
    sd.shot("15b", (-2.0, -1.9, 1.75), (-1.1, 0.4, 1.25), lensa=30, fstop=2.0, fokus=lambda f: (KH.wajah(bunda.t)(f) + KH.wajah(abah.t)(f)) / 2)
    # 16a: Kak Nayla mengangkat surat; 16b: "Terus, yang ini?"
    a, b = S("16a")
    srt = BD.surat("rm_surat_darto", kol, folder, terbuka=False, lokasi=(0.6, 0.3, LT.MEJA_Z + 0.006))
    srt.rotation_euler = (RAD(90), 0, 0)
    pg = SH.Pegang(srt, nayla.t, "L")
    nayla.s.raih(a - 6, "L", (0.6, 0.3, LT.MEJA_Z + 0.06), datang=12, pergi=None)
    pg.ambil(a + 6)
    nayla.s.raih(a + 10, "L", (pos["nayla"].x - 0.12, pos["nayla"].y - 0.45, 1.32), datang=14, pergi=None)
    nayla.pegang.append(pg)
    for n in ("bunda", "abah", "arga"):
        P[n].toleh_ke(a + 14, (0.5, 0.31, 1.32))
        P[n].e.emosi(a + 14, "netral")
    nayla.e.emosi(a, "curiga")
    sd.shot("16a", *nayla.kam(1.9, 20, dz=-0.4, sz=-0.15, lensa=35), fstop=2.0, fokus=srt)
    a, b = S("16b")
    nayla.g.miring(a + 2, -10, durasi=10)
    sd.shot("16b", *nayla.kam(1.5, -10, lensa=40), fstop=1.4, fokus=KH.wajah(nayla.t))
    # 17: surat makro
    sd.shot("17", lambda f: srt.matrix_world.translation + Vector((0.0, -0.75, 0.04)), lambda f: srt.matrix_world.translation, lensa=85, fstop=1.4, fokus=srt)
    # 18a: Abah berpikir; 18b: menunjuk Arga dan Nayla
    a, b = S("18a")
    abah.s.raih(a, "R", GL.titik(abah.t, "kepala", (0.05, -0.28, 0.05)), datang=10, tahan=b - a - 8, pergi=12)
    abah.g.toleh(a + 2, 8, tunduk=-12, durasi=14)
    abah.e.emosi(a, "bingung")
    abah.e.lirik(a + 4, 0.5, 0.8, durasi=8, tahan=40)
    sd.shot("18a", *abah.kam(1.6, 40, lensa=40), fstop=1.6, fokus=KH.wajah(abah.t))
    a, b = S("18b")
    abah.toleh_ke(a, W_["nayla"])
    abah.toleh_ke(a + 30, W_["arga"])
    abah.s.raih(a + 4, "R", lambda f: Vector((-1.05, 0.12 - 0.18 * min(1, max(0, (f - a - 26) / 18)), 1.12)), datang=10,
                tahan=60, pergi=14)
    abah.e.emosi(a, "ramah")
    sd.shot("18b", *abah.kam(2.3, -50, sz=-0.1, lensa=35), fstop=2.0, fokus=KH.wajah(abah.t))
    # 19a: Arga membeku, kain lap berhenti
    a, b = S("19a")
    pg_lap = SH.Pegang(lap, arga.t, "R")
    arga.s.raih(f0, "R", (1.2, 0.1, LT.MEJA_Z + 0.05), datang=1, pergi=None)
    pg_lap.genggam_dari_awal((0, -0.02, -0.08))
    arga.pegang.append(pg_lap)
    arga.s.raih(a - 30, "R", lambda f: Vector((1.1 + 0.05 * math.sin(f / 4), 0.05 * math.cos(f / 4), LT.MEJA_Z + 0.05)),
                datang=8, tahan=28, pergi=None)
    arga.s.raih(a + 2, "R", (1.1, 0.05, LT.MEJA_Z + 0.12), datang=4, pergi=None)
    arga.e.emosi(a + 2, "kaget")
    arga.toleh_ke(a + 2, W_["abah"], durasi=6)
    sd.shot("19a", *arga.kam(1.7, 35, lensa=40), fstop=1.4, fokus=KH.wajah(arga.t), kejut=(a + 4, 0.012, 8), dorong=(a + 4, 52, 6))


def _makan_5(P, kel, L, sd, pos, W_, folder, kol, kol_tg, emosi):
    abah, bunda, nayla, arga = P["abah"], P["bunda"], P["nayla"], P["arga"]
    f0 = abah.f0
    for n in ("abah", "nayla", "arga"):
        P[n].toleh_ke(f0, W_["bunda"], durasi=1)
    bunda.toleh_ke(f0, (-0.7, 0.25, 0.8), tunduk=20, durasi=1)
    # seragam di depan Bunda, surat terbuka di meja
    srg = L["seragam"]
    srg.location = (-0.5, 0.22, LT.MEJA_Z + 0.03)
    srg.rotation_euler = (0, 0, RAD(8))
    buka = BD.surat("rm_surat_buka", kol, folder, terbuka=True, lokasi=(-0.82, 0.3, LT.MEJA_Z + 0.004))
    lipat = BD.surat("rm_surat_lipat", kol, folder, terbuka=False, lokasi=(-0.82, 0.3, LT.MEJA_Z + 0.008))
    # 20a: melipat dua kali (skala), lalu jadi surat terlipat
    a, b = S("20a")
    for s in ("L", "R"):
        bunda.s.raih(a - 4, s, (-0.82 + (0.06 if s == "R" else -0.06), 0.3, LT.MEJA_Z + 0.04), datang=10, tahan=b - a - 4,
                     pergi=10)
    m1 = a + (b - a) // 3
    m2 = a + 2 * (b - a) // 3
    buka.scale = (1, 1, 1)
    buka.keyframe_insert("scale", frame=a + 4)
    buka.scale = (0.5, 1, 1)
    buka.keyframe_insert("scale", frame=m1)
    buka.scale = (0.5, 0.5, 2)
    buka.keyframe_insert("scale", frame=m2)
    kunci_tampak(buka, f0, True)
    kunci_tampak(buka, m2 + 1, False)
    kunci_tampak(lipat, f0, False)
    kunci_tampak(lipat, m2 + 1, True)
    bunda.e.emosi(a, "ramah")
    sd.shot("20a", *bunda.kam(2.0, 0, dz=0.35, sz=-0.45, lensa=40), fstop=2.4, fokus=(-0.82, 0.3, LT.MEJA_Z))
    # 20b: menyelipkan surat ke saku seragam, lalu menepuk saku dua kali
    a, b = S("20b")
    bpy.context.view_layer.update()
    saku = srg.matrix_world @ Vector((0.08, -0.01, 0.03))
    pg = SH.Pegang(lipat, bunda.t, "R")
    bunda.s.raih(a - 8, "R", (-0.82, 0.3, LT.MEJA_Z + 0.04), datang=8, pergi=None)
    pg.ambil(a)
    bunda.s.raih(a + 2, "R", (saku.x, saku.y + 0.02, saku.z + 0.06), datang=14, tahan=8, pergi=None)
    pg.taruh(a + 18, (saku.x, saku.y - 0.0, saku.z + 0.004), durasi=6)
    GL.tepuk(bunda.s, a + 30, "R", (saku.x, saku.y, saku.z + 0.05), kali=2, datang=8)
    bunda.pegang.append(pg)
    sd.shot("20b", (saku.x + 0.3, saku.y - 0.95, saku.z + 0.6), tuple(saku), lensa=40, fstop=2.0, fokus=tuple(saku))
    # 20c: "Besok, kamu yang antar." dari belakang Arga; Arga menelan ludah
    a, b = S("20c")
    bunda.toleh_ke(a - 6, W_["arga"], tunduk=0)
    bunda.e.emosi(a - 4, "senang")
    bunda.e.kedip(b - 20)
    arga.e.emosi(a, "khawatir")
    arga.g.angguk(b - 30, 8, 10)
    abah.toleh_ke(a, W_["arga"])
    nayla.toleh_ke(a, W_["arga"])
    nayla.e.emosi(a + 10, "tawa")
    emosi[("bunda", round(W.rentang_kata(20, 10)[0], 2))] = "senang"
    sd.shot("20c", *bunda.kam(1.9, -15, lensa=40), fstop=1.6, fokus=KH.wajah(bunda.t))


# ================================================================== kilas balik 1998
def _semak(kol, x0, x1, y, tinggi=1.1):
    m = M.polos("h98_semak", "#4c7a40", 0.8)
    n = int((x1 - x0) / 0.35)
    for i in range(n + 1):
        B.bola(f"h98_semak_{i}", 0.32, (x0 + i * 0.35, y, tinggi - 0.3), (1.1, 0.9, 1.2), m, None, kol, seg=14)
        B.kotak(f"h98_semak_bawah_{i}", (0.4, 0.5, tinggi - 0.3), (x0 + i * 0.35, y, (tinggi - 0.3) / 2), 0.1, bahan=m, koleksi=kol)


def seg_kilas(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1)
    L = LT.halaman_1998(folder, kol, kol_tg, f0, f1, sc)
    _semak(kol, -3.4, -1.3, -3.75)
    gadis = TB.siluet("gadis98", "gadis", folder, kol, kol_tg)
    darto = TB.siluet("darto98", "darto", folder, kol, kol_tg)
    abah98 = TB.siluet("abah98", "abah_muda", folder, kol, kol_tg)
    s = TB.SKALA["siluet"]
    pg = Pemain(gadis, f0, f1, 21, (0.0, -0.9), 0.0, s, duduk=0.45, ayun_kaki=8.0)
    pd = Pemain(darto, f0, f1, 23, (0.15, -1.8), 180.0, s)
    pa = Pemain(abah98, f0, f1, 25, (-2.2, -4.05), 180.0, s)
    naik = angkat(abah98, "naik")
    TB.ayun_rambut(gadis, f0, f1, kuat=5.0)
    pg.s.raih(f0, "L", (-0.12, -1.25, 0.72), datang=1, pergi=None)
    pg.s.raih(f0, "R", (0.12, -1.25, 0.72), datang=1, pergi=None)
    buku = B.kotak("h98_buku_gadis", (0.2, 0.05, 0.26), (0, -1.28, 0.78), 0.01, bahan=M.polos("h98_buku_m", "#2a1d16", 0.7), koleksi=kol)
    pgb = SH.Pegang(buku, gadis, "R")
    pgb.genggam_dari_awal((-0.08, -0.04, 0.05))
    pg.pegang.append(pgb)
    sd = Sutradara(sc)
    mat = Vector((0.6, -14.0, 2.6))
    if nama == "kilas_1":
        a, b = S("4a")
        pd.s.raih(a + 10, "R", GL.titik(darto, "kepala", (0.22, 0.0, 0.55)), datang=12, tahan=40, pergi=14)
        pd.g.bicara_kepala(a, b)
        pd.g.toleh(a + 6, 12, tunduk=8)
        pg.g.toleh(a + 20, 8, tunduk=-6)
        sd.shot("4a", (0.95, 0.4, 1.5), (0.05, -1.9, 1.35), lensa=28, fstop=3.2, fokus=(0.12, -1.8, 1.5))
        a, b = S("4b")
        for f, z in ((f0, -0.75), (a + 4, -0.75), (a + 12, 0.18), (a + 56, 0.18), (a + 62, -0.75)):
            naik.location = (0, 0, z)
            naik.keyframe_insert("location", frame=f)
        pa.g.toleh(a + 8, -15, tunduk=-5)
        sd.shot("4b", (-0.7, -1.2, 1.4), (-2.2, -4.05, 1.75), lensa=60, fstop=2.8, fokus=(-2.2, -4.05, 1.5))
    else:
        for f, z in ((f0, -1.5),):
            naik.location = (0, 0, z)
            naik.keyframe_insert("location", frame=f)
        a, b = S("6a")
        pg.g.toleh(a + 4, 10, tunduk=-12)
        pg.g.miring(a + 8, 10)
        pd.g.toleh(a, 0, tunduk=6)
        sd.shot("6a", (-2.3, -1.45, 1.1), (0.05, -1.35, 1.2), lensa=35, fstop=2.8, fokus=(0.05, -1.35, 1.3))
        a, b = S("6b")
        jari = GL.titik(darto, "kepala", (0.12, 0.0, 0.95))
        pd.s.raih(a - 6, "R", jari, datang=10, tahan=b - a + 30, pergi=12)
        sd.shot("6b", *pd.kam(2.2, 25, dz=-0.45, sz=0.3, lensa=35), fstop=2.4, fokus=KH.wajah(darto))
        a, b = S("7")
        pk = darto.peci
        pd.s.raih(a + 4, "L", GL.titik(darto, "kepala", (-0.25, 0.0, 0.62)), datang=10, tahan=26, pergi=14)
        pk.rotation_euler = (0, 0, 0)
        pk.keyframe_insert("rotation_euler", frame=a + 12)
        pk.rotation_euler = (0, RAD(-16), 0)
        pk.keyframe_insert("rotation_euler", frame=a + 22)
        pd.g.bicara_kepala(a, b)
        pg.g.angguk(a + 30, 10)
        sd.shot("7", *pd.kam(1.9, -20, dz=-0.3, sz=0.1, lensa=40), fstop=2.4, fokus=KH.wajah(darto))
    pd.tanam()
    pa.tanam()
    pg.tanam()
    pgb.tanam(f0, f1)
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== montase cowok berpeci miring
def seg_montase(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1)
    LT.montase(folder, kol, kol_tg, f0, f1, sc)
    s = TB.SKALA["siluet"]
    gadis = TB.siluet("gadis_mt", "gadis", folder, kol, kol_tg)
    cowok = [TB.siluet(f"cowok_mt_{i}", "cowok", folder, kol, kol_tg) for i in range(3)]
    TB.ayun_rambut(gadis, f0, f1, kuat=6.0, tempo=0.8)
    n = f1 - f0 + 1
    batas = [f0, f0 + n // 3, f0 + 2 * n // 3, f1 + 1]
    tempat_g = [(-5.4, -0.4, 140.0), (1.1, -0.2, 210.0), (6.9, 0.9, 200.0)]
    tempat_c = [(-6.3, 0.4, 20.0), (0.0, 0.9, 175.0), (6.0, 1.75, 10.0)]
    pc = [Pemain(c, f0, f1, 31 + i, tempat_c[i][:2], tempat_c[i][2], s) for i, c in enumerate(cowok)]
    pgad = Pemain(gadis, f0, f1, 37, (0, 0), 0.0, s)
    pindah = angkat(gadis, "pindah")
    for i in range(3):
        x, y, rz = tempat_g[i]
        pindah.location = (x, y, 0)
        pindah.rotation_euler = (0, 0, RAD(rz))
        pindah.keyframe_insert("location", frame=batas[i])
        pindah.keyframe_insert("rotation_euler", frame=batas[i])
        pgad.g.toleh(batas[i] + 3, -50 if i != 1 else 45, durasi=6)
        pgad.g.toleh(batas[i] + 14, 0, durasi=8)
    for fc in _fcurves(pindah):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    pc[0].j.jalan(f0, (-5.6, 1.4))
    pc[1].g.toleh(batas[1] + 4, 20)
    pc[2].g.toleh(batas[2] + 2, -25)
    sd = Sutradara(sc)
    sd.shot("9b", (-6.4, -3.6, 1.35), (-6.0, 0.6, 1.3), lensa=30, fstop=3.0, mulai=batas[0], akhir=batas[1] - 1, fokus=(-6.0, 0.3, 1.4))
    sd.shot("9b", (1.6, -2.1, 1.3), (0.3, 0.6, 1.35), lensa=40, fstop=2.8, mulai=batas[1], akhir=batas[2] - 1, fokus=(0.5, 0.4, 1.4))
    sd.shot("9b", (7.6, -0.9, 1.45), (6.0, 1.8, 1.35), lensa=35, fstop=2.8, mulai=batas[2], akhir=f1, fokus=(6.3, 1.5, 1.4))
    for p in pc + [pgad]:
        p.tanam()
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== kantin kampus (sekitar 2003)
def seg_kantin(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1, dunia=("#e8f0ff", 0.25))
    L = LT.kantin(folder, kol, kol_tg, f0, f1)
    BATAS[0] = (-3.05, 4.5, -4.0, 2.4, 2.8)
    s = TB.SKALA["muda"]
    bm = TB.bunda_muda(folder, kol, kol_tg)
    am = TB.abah_muda(folder, kol, kol_tg)
    TB.ayun_rambut(bm, f0, f1, kuat=3.0, tempo=0.5)
    pb = Pemain(bm, f0, f1, 41, (0.25, -0.7), 180.0, s, duduk=0.41, ayun_kaki=6.0)
    pa = Pemain(am, f0, f1, 43, (-2.6, -2.3), 60.0, s)
    pb.tangan_meja(f0, 0.81, maju=0.38, lebar=0.15)
    gelas = BD.gelas_es_teh("kt_gelas_abah", (0, 0, 0), kol, kol_tg)
    pgl = SH.Pegang(gelas, am, "R")
    pgl.genggam_dari_awal((0, -0.06, 0.02))
    pa.s.raih(f0, "R", GL.titik(am, "badan", (0.18, -0.32, 0.18)), datang=1, pergi=None)
    sd = Sutradara(sc)
    a10, b10 = S("10a")
    tiba = pa.j.jalan(a10 + 10, (-0.75, -1.35))
    pb.g.toleh(a10 + 30, 6, tunduk=14)
    sd.shot("10a", (2.9, -2.8, 1.75), (-0.4, 0.2, 1.0), lensa=24, fstop=4.0, fokus=(0.2, -0.6, 1.2))
    a, b = S("10b")
    sd.shot("10b", (-2.9, -3.4, 1.55), (-1.5, -1.6, 1.25), lensa=35, fstop=2.4, ke=(-1.6, -2.6, 1.5), sasaran_ke=(-0.4, -1.0, 1.15),
            fokus=KH.wajah(am))
    a, b = S("10c")
    # gelas di tangan Abah muda disembunyikan; gelas baru di tepi meja tumpah ke buku catatan Bunda
    kunci_tampak(gelas, f0, True)
    for ob in gelas.children:
        kunci_tampak(ob, f0, True)
        kunci_tampak(ob, a, False)
    kunci_tampak(gelas, a, False)
    jatuh_akar = B.kosong("kt_gelas_jatuh", (0.02, -0.28, 0.765), None, kol)
    g2 = BD.gelas_es_teh("kt_gelas_tumpah", (0, 0, 0), kol, kol_tg)
    g2.parent = jatuh_akar
    for f, rx, dy in ((a, 0, 0), (a + 5, 0, 0), (a + 13, 92, 0.05), (a + 16, 86, 0.06), (a + 19, 90, 0.06)):
        jatuh_akar.rotation_euler = (RAD(rx), 0, 0)
        jatuh_akar.location = (0.02, -0.28 + dy, 0.765 + (0.04 if rx > 45 else 0))
        jatuh_akar.keyframe_insert("rotation_euler", frame=f)
        jatuh_akar.keyframe_insert("location", frame=f)
    tumpah = BD.tumpahan_teh("kt_tumpahan", (0.14, -0.12, 0.768), kol_tg)
    for f, sk in ((a + 12, 0.02), (a + 30, 0.8), (b, 1.1)):
        tumpah.scale = (1.3 * sk, 0.8 * sk, 1)
        tumpah.keyframe_insert("scale", frame=f)
    for i in range(3):
        es = bpy.data.objects[f"kt_gelas_tumpah_es_{i}"]
        es.keyframe_insert("location", frame=a + 12)
        es.location = (es.location.x + 0.05 * (i - 1), es.location.y + 0.2 + 0.04 * i, es.location.z - 0.02)
        es.keyframe_insert("location", frame=a + 26)
    fk = a + 14
    for sisi, dx in (("L", -0.2), ("R", 0.2)):
        pb.s.raih(fk, sisi, (0.25 + dx, -0.25, 1.15), datang=6, tahan=b - fk, pergi=None)
    pb.g.condong(fk, maju=-8, durasi=6)
    sd.shot("10c", (0.75, -0.2, 0.95), (0.12, -0.18, 0.78), lensa=45, fstop=2.0, fokus=(0.12, -0.18, 0.78), kejut=(fk, 0.01, 8))
    pa.tanam()
    pb.tanam()
    pgl.tanam(f0, f1)
    CL.pasang_lampu((0, 0, 0.8), arah_jendela=(-0.3, -1.0), tinggi=2.6, kuat=0.35, koleksi=kol_tg)
    for p in (pa, pb):
        CL.bayang_kontak(p.t, kol_tg, kuat=0.45)
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== kelas (khayalan Arga)
def seg_kelas(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1, dunia=("#fff2dd", 0.3))
    LT.kelas(folder, kol, kol_tg, f0, f1)
    BATAS[0] = (-2.9, 4.5, -4.0, 1.45, 2.8)
    ratih = TB.bu_ratih(folder, kol, kol_tg)
    pr = Pemain(ratih, f0, f1, 51, (0.55, 0.85), -15.0, TB.SKALA["ratih"])
    pr.g.toleh(f0, 60, durasi=1)
    pr.g.toleh(f0 + 6, 0, durasi=14)
    pr.s.raih(f0 + 20, "R", GL.titik(ratih, "kepala", (0.16, -0.3, 0.28)), datang=12, tahan=16, pergi=14)
    pr.s.raih(f0, "L", GL.titik(ratih, "badan", (-0.05, -0.3, 0.2)), datang=1, pergi=None)
    pr.e.emosi(f0, "netral")
    pr.e.emosi(f0 + 30, "ramah")
    buku = BD.tumpukan_buku("kl_buku_ratih", (0, 0, 0), kol, 2, seed=8)
    pgb = SH.Pegang(buku, ratih, "L")
    pgb.genggam_dari_awal((0, -0.1, 0.05), (90, 0, 0))
    sd = Sutradara(sc)
    sd.shot("19b", *pr.kam(2.6, 5, dz=-0.1, sz=-0.12, lensa=45), fstop=2.8, fokus=KH.wajah(ratih))
    pr.tanam()
    pgb.tanam(f0, f1)
    pr.tanam_wajah()
    CL.pasang_lampu((0.4, 0.6, 0.9), arah_jendela=(-1.0, -0.3), tinggi=2.6, kuat=0.4, koleksi=kol_tg)
    CL.bayang_kontak(ratih, kol_tg, kuat=0.45)
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== ruang guru
def seg_guru(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1, dunia=("#f2f5ff", 0.28))
    L = LT.ruang_guru(folder, kol, kol_tg, f0, f1)
    BATAS[0] = (-3.05, 3.05, -4.0, 2.05, 2.8)
    ratih = TB.bu_ratih(folder, kol, kol_tg)
    kel = _keluarga(folder, kol, kol_tg, ("arga",))
    arga_t = kel["arga"]
    TB.seragam_arga(arga_t, folder)
    mx, my, mz = LT.MEJA_GURU
    bpy.context.view_layer.update()
    pr = Pemain(ratih, f0, f1, 53, (mx, my + 0.55), 0.0, TB.SKALA["ratih"], duduk=0.45, ayun_kaki=0.0)
    pa = Pemain(arga_t, f0, f1, 55, (mx + 0.05, my - 0.9), 180.0, KC.SKALA["arga"])
    pr.tangan_meja(f0, mz + 0.07, maju=0.4, lebar=0.17)
    srt = BD.surat("rg_surat_lipat", kol, folder, terbuka=False)
    meja_surat = (mx + 0.05, my - 0.05, mz + 0.008)
    srt_r = BD.surat("rg_surat_ratih", kol, folder, terbuka=False, lokasi=meja_surat)
    buka = BD.surat("rg_surat_buka", kol, folder, terbuka=True)
    # surat di ruang guru dibesarkan agar terbaca di antara tangan bulat
    for ob, k in ((srt, 1.7), (srt_r, 1.7), (buka, 1.5)):
        for v in ob.data.vertices:
            v.co *= k
    baca_surat = Vector((mx + 0.02, my + 0.2, 1.02))
    buka.location = baca_surat
    buka.rotation_mode = "ZXY"   # putar di bidangnya dulu agar tulisan tegak dilihat penonton
    buka.rotation_euler = (RAD(-60), 0, RAD(180))
    buka.scale = (-1.0, 1.0, 1.0)   # tulisan tidak terbalik cermin dari arah kamera
    buku = L["buku"]
    sd = Sutradara(sc)
    # 21a: lebar dari pintu
    a, b = S("21a")
    pa.s.raih(f0, "R", GL.titik(arga_t, "badan", (0.2, -0.3, 0.15)), datang=1, pergi=None)
    pr.g.toleh(f0, 0, tunduk=20, durasi=1)
    pr.e.emosi(f0, "netral")
    pr.e.lirik(f0, 0, -0.8, durasi=1)
    sd.shot("21a", (-2.7, -2.4, 1.75), (0.0, 0.0, 1.1), lensa=26, fstop=3.2, fokus=KH.wajah(arga_t))
    # 21b: tangan Arga gemetar menyodorkan surat
    a, b = S("21b")
    ujung = Vector((mx + 0.04, my - 0.2, mz + 0.18))
    pa.s.raih(a - 6, "R", lambda f: ujung + Vector((0.006 * math.sin(f * 1.9), 0.0, 0.006 * math.sin(f * 2.7 + 1))),
              datang=12, pergi=None)
    pa.e.emosi(a, "khawatir")
    pa.g.toleh(a, 0, tunduk=12)
    pr.g.toleh(a + 4, 0, tunduk=-4, durasi=12)
    pr.e.lirik(a + 4, 0, 0)
    pr.e.emosi(a + 10, "bingung")
    tangan_a = bpy.data.objects["arga_tangan_R"]
    sd.shot("21b", lambda f: tangan_a.matrix_world.translation + Vector((0.95, 0.45, 0.35)), lambda f: tangan_a.matrix_world.translation + Vector((0.0, 0.1, 0.05)), lensa=42, fstop=2.8, fokus=tangan_a)
    # 22a: Bu Ratih mengambil dan membaca surat
    a, b = S("22a")
    # surat berpindah tangan tepat di potongan 21b -> 22a: 22a dibuka dengan surat sudah di tangan Bu Ratih
    X = a
    a23 = S("23a")[0]
    pr.s.raih(X + 4, "R", tuple(baca_surat + Vector((0.15, 0.03, 0.0))), datang=16, pergi=None)
    pr.s.raih(X + 4, "L", tuple(baca_surat + Vector((-0.15, 0.03, 0.0))), datang=16, tahan=max(4, a23 - 12 - (X + 20)), pergi=14)
    pa.s.raih(X + 4, "R", GL.titik(arga_t, "badan", (0.2, -0.3, 0.15)), datang=14, pergi=None)
    pr.e.emosi(X + 20, "netral")
    pr.e.lirik(X + 22, 0.0, -0.4, durasi=8)
    pr.g.toleh(X + 20, 0, tunduk=8)
    sd.shot("22a", *pr.kam(2.2, 0, dz=-0.05, sz=-0.12, lensa=40), fstop=2.0, fokus=KH.wajah(ratih))
    a2, b2 = S("22b")
    pr.e.emosi(a2 + 4, "senang")
    pr.g.bicara_kepala(a2, b2, kuat=0.8)
    sd.shot("22b", *pr.kam(1.6, -12, lensa=40), fstop=1.4, fokus=KH.wajah(ratih), dorong=(a2 + 6, 46, 12))
    # 23a: "Bilang ke Abahmu, terima kasih" dari balik bahu Arga
    a, b = S("23a")
    pr.s.raih(a - 10, "R", (mx + 0.1, my - 0.2, mz + 0.08), datang=12, pergi=None)
    pr.g.toleh(a - 6, 0, tunduk=0)
    pr.e.lirik(a - 6, 0, 0)
    sd.shot("23a", *ots(pr, pa), lensa=60, fstop=1.6, fokus=KH.wajah(ratih))
    # 23b: menunjuk cincin, fokus pindah ke foto
    a, b = S("23b")
    cincin_titik = Vector((mx - 0.02, my + 0.05, 1.2))
    pr.s.raih(a - 4, "R", tuple(cincin_titik), datang=12, tahan=b - a + 10, pergi=16)
    pr.s.raih(a + 6, "L", tuple(cincin_titik + Vector((-0.1, -0.04, 0.0))), datang=12, tahan=b - a - 6, pergi=16)
    fot = L["foto"].matrix_world.translation + Vector((0, 0, 0.09))
    sd.shot("23b", (mx + 0.8, my - 0.55, 1.3), tuple(cincin_titik), lensa=45, fstop=3.2, fokus=tuple(cincin_titik))
    # 23c: dua tokoh dari samping
    a, b = S("23c")
    pa.e.emosi(a + 4, "kaget")
    pa.g.condong(a + 4, maju=-8, durasi=8)
    pr.e.emosi(a, "senang")
    sd.shot("23c", (2.0, -0.35, 1.45), (mx + 0.02, my - 0.18, 1.4), lensa=32, fstop=2.0,
            fokus=lambda f: (KH.wajah(ratih)(f) + KH.wajah(arga_t)(f)) / 2)
    # 24a: surat masuk ke buku
    a, b = S("24a")
    eng = buku["engsel"]
    for f, r in ((a, 0), (a + 10, -165), (b - 16, -165), (b - 4, 0)):
        eng.rotation_euler = (0, RAD(r), 0)
        eng.keyframe_insert("rotation_euler", frame=f)
    atas_buku = buku["akar"].matrix_world.translation + Vector((0.0, 0.0, 0.07))
    pr.s.raih(a + 4, "R", tuple(atas_buku + Vector((0.0, -0.02, 0.06))), datang=12, tahan=14, pergi=16)
    sd.shot("24a", (mx + 0.7, my - 0.85, 1.6), tuple(atas_buku), lensa=32, fstop=4.0, fokus=tuple(atas_buku))
    # 24b: buku dipeluk di dada
    a2, b2 = S("24b")
    pgb = SH.Pegang(buku["akar"], ratih, "R")
    pr.s.raih(a2 - 14, "R", tuple(buku["akar"].matrix_world.translation + Vector((0, 0.04, 0.06))), datang=10, tahan=1, pergi=None)
    pgb.ambil(a2 - 3)
    pr.s.raih(a2 + 2, "R", GL.titik(ratih, "badan", (0.05, -0.3, 0.3)), datang=14, pergi=None)
    pr.s.raih(a2 + 4, "L", GL.titik(ratih, "badan", (-0.05, -0.32, 0.34)), datang=14, pergi=None)
    pr.e.emosi(a2, "senang")
    sd.shot("24b", *pr.kam(2.1, 15, sz=-0.15, lensa=38), fstop=2.0, fokus=KH.wajah(ratih))
    # surat: dipegang Arga sampai 21b selesai; surat kedua (rupa sama) ada di tangan Bu Ratih sejak 22a,
    # dibuka saat membaca (surat terbuka), dilipat lagi, lalu masuk ke buku
    a22 = S("22a")[0]
    p1 = SH.Pegang(srt, arga_t, "R")
    p1.genggam_dari_awal((0, -0.07, 0.0))
    p2 = SH.Pegang(srt_r, ratih, "R")
    p2.genggam_dari_awal((0, -0.06, -0.02))
    a24, _ = S("24a")
    p2.taruh(a24 + 16, tuple(atas_buku), durasi=6)
    ucapkan({"ratih": pr}, f0, f1, {})
    pr.tanam()
    pa.tanam()
    p1.tanam(f0, f1)
    p2.tanam(f0, f1)
    pgb.tanam(a2 - 3, f1)
    # kunci tampak sesudah Pegang.tanam (tanam menghapus animasi benda)
    kunci_tampak(srt, f0, True)
    kunci_tampak(srt, X, False)
    kunci_tampak(srt_r, f0, False)
    kunci_tampak(srt_r, X, True)
    kunci_tampak(srt_r, X + 24, False)
    kunci_tampak(buka, f0, False)
    kunci_tampak(buka, X + 24, True)
    kunci_tampak(buka, S("23a")[0] - 12, False)
    kunci_tampak(srt_r, S("23a")[0] - 12, True)
    kunci_tampak(srt_r, S("24a")[1] - 13, False)   # hilang saat buku hampir tertutup
    for p in (pr, pa):
        p.tanam_wajah()
    CL.pasang_lampu((0, 0, 0.9), arah_jendela=(1.0, -0.4), tinggi=2.6, kuat=0.45, koleksi=kol_tg)
    for p in (pr, pa):
        CL.bayang_kontak(p.t, kol_tg, kuat=0.45)
    CL.bayang_benda("rg_bayang_meja", (mx, my, 0), (1.5, 0.8), kol_tg, kuat=0.35)
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== halaman sekolah sore
def _di_bangku(sudut, R_=1.05):
    a = RAD(sudut)
    p = (math.cos(a) * R_, math.sin(a) * R_)
    return p, arah((0, 0), (p[0] * 2, p[1] * 2))


def seg_halaman(kerja, mutu, nama, f0, f1, shot):
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1)
    L = LT.halaman_kini(folder, kol, kol_tg, f0, f1, sc)
    HALANG.extend([((0, 0, 1.2), 0.35), ((0, 0, 3.1), 1.4)])
    kel = _keluarga(folder, kol, kol_tg)
    TB.seragam_arga(kel["arga"], folder)
    (pab, rab), (pbu, rbu), (par, rar) = _di_bangku(-125), _di_bangku(-85), _di_bangku(-45)
    abah = Pemain(kel["abah"], f0, f1, 61, pab, rab, KC.SKALA["abah"], duduk=0.46, ayun_kaki=0.0)
    bunda = Pemain(kel["bunda"], f0, f1, 63, pbu, rbu, KC.SKALA["bunda"], duduk=0.46, ayun_kaki=0.0)
    arga = Pemain(kel["arga"], f0, f1, 65, (-1.7, -3.7), 30.0, KC.SKALA["arga"])
    nayla = Pemain(kel["nayla"], f0, f1, 67, (0.0, -7.5), 180.0, KC.SKALA["nayla"])
    arga.d = GP.DudukTinggi(arga.g, arga.j, tinggi_kursi=0.46, duduk_awal=False, ayun_kaki=4.0)
    for p in (abah, bunda):
        p.tangan_meja(f0, 0.6, maju=0.25, lebar=0.18)
    kel["abah"].peci.rotation_euler = (0, RAD(14), 0)
    # Abah makan jambu
    jb = BD.jambu_air("hk_jambu_abah", (0, 0, 0), kol)
    pj = SH.Pegang(jb, kel["abah"], "R")
    pj.genggam_dari_awal((0, -0.06, 0.04))
    abah.pegang.append(pj)
    # kantong belanja Nayla berisi karton telur
    kt = BD.kantong_belanja("hk_kantong", (0, 0, 0), kol)
    karton = B.kotak("hk_karton", (0.24, 0.16, 0.05), (0, 0, 0.16), 0.01, bahan=M.polos("hk_karton_m", "#c9b48f", 0.9), induk=kt, koleksi=kol)
    for i in range(6):
        B.bola(f"hk_telur_{i}", 0.032, ((i % 3 - 1) * 0.07, (i // 3 - 0.5) * 0.07, 0.04), (1, 1, 1.25),
               M.polos("hk_telur_m", "#f2dcc0", 0.5), karton, kol)
    pk_ = SH.Pegang(kt, kel["nayla"], "R")
    pk_.genggam_dari_awal((0, -0.02, -0.2))
    nayla.pegang.append(pk_)
    sd = Sutradara(sc)
    # 25a + 25b: Arga berjalan ke pohon jambu
    a, b = S("25a")
    tiba = arga.j.jalan(a + 6, (-0.5, -2.6))
    arga.pos = (-0.5, -2.6)
    tiba2 = arga.j.jalan(tiba, (0.05, -2.0))
    arga.pos = (0.05, -2.0)
    arga.hadap_kini = 0.0
    arga.g.toleh(a + 30, -25)
    sd.shot("25a", (0.6, -5.6, 1.7), (-0.3, 0.0, 1.9), lensa=26, fstop=4.0, fokus=(-0.6, -2.8, 1.5))
    a, b = S("25b")
    akar_a = arga.t.akar
    sd.shot("25b", lambda f: akar_a.matrix_world.translation + Vector((-1.9, -0.6, 1.25)),
            lambda f: akar_a.matrix_world.translation + Vector((0.7, 0.9, 0.95)), lensa=30, fstop=3.2, fokus=KH.wajah(arga.t))
    # 26a: Abah dan Bunda di bangku; Bunda melambai, Abah makan jambu
    a, b = S("26a")
    arga.hadap(tiba2 + 2, 180.0)
    bunda.g.lambai(a + 6, "L", kali=3)
    bunda.e.emosi(a, "senang")
    abah.s.raih(a, "R", mulut(kel["abah"]), datang=14, tahan=20, pergi=16)
    abah.e.emosi(a, "ramah")
    sd.shot("26a", (1.7, -3.2, 1.1), (-0.3, -0.9, 1.35), lensa=30, fstop=3.0, fokus=lambda f: (KH.wajah(abah.t)(f) + KH.wajah(bunda.t)(f)) / 2)
    # 26b: peci Abah miring, cahaya sore dari belakang
    a, b = S("26b")
    abah.toleh_ke(a + 4, (0.05, -2.0, 1.4))
    abah.e.emosi(a + 6, "senang")
    sd.shot("26b", (-1.15, -2.75, 1.75), lambda f: KH.wajah(abah.t)(f) + Vector((0.1, 0, 0.12)), lensa=32, fstop=1.8, fokus=KH.wajah(abah.t))
    # 27a: dari atas bangku; Arga duduk di sebelah Bunda
    a, b = S("27a")
    tiba3 = arga.j.jalan(a - 40, par)
    arga.pos = par
    arga.hadap(tiba3, rar)
    arga.d.duduk(tiba3 + 4)
    arga.e.emosi(tiba3, "ramah")
    sd.shot("27a", (1.5, -2.7, 1.0), (0.0, -0.9, 1.25), lensa=28, fstop=3.2, fokus=(0.1, -0.9, 1.3))
    # 27b: dari balik pohon, Kak Nayla berlari dari gerbang membawa kantong
    a, b = S("27b")
    tiba4 = nayla.j.lari(a - 50, (0.15, -1.9))
    nayla.pos = (0.15, -1.9)
    nayla.hadap(tiba4, 180.0)
    nayla.e.emosi(a, "senang")
    for p, n in ((abah, "abah"), (bunda, "bunda"), (arga, "arga")):
        p.toleh_ke(a + 4, (0.15, -1.9, 1.4))
        p.e.emosi(a + 10, "tawa")
        p.g.bicara_kepala(a + 10, f1, kuat=1.3)
    GL.tepuk(bunda.s, a + 16, "R", GL.titik(kel["abah"], "bahu_L", (0, -0.05, -0.05)), kali=3, datang=14)
    sd.shot("27b", (1.7, 1.3, 1.65), (0.05, -2.2, 1.2), lensa=26, fstop=3.2, fokus=lambda f: (KH.wajah(nayla.t)(f) + KH.wajah(bunda.t)(f)) / 2)
    # 28a: kantong berisi telur baru
    a, b = S("28a")
    nayla.s.raih(a - 8, "R", (0.1, -1.45, 1.05), datang=12, pergi=None)
    sd.shot("28a", lambda f: kt.matrix_world.translation + Vector((0.8, -0.15, 0.85)), lambda f: kt.matrix_world.translation + Vector((0, 0, 0.1)), lensa=40, fstop=2.8, fokus=kt)
    abah.tanam()
    for p in (bunda, arga, nayla):
        p.tanam()
    for p in (abah, bunda, arga, nayla):
        for pg in p.pegang:
            pg.tanam(f0, f1)
        p.tanam_wajah()
    for p in (abah, bunda, arga, nayla):
        CL.bayang_kontak(p.t, kol_tg, kuat=0.45)
    sd.selesai()
    sc.frame_set(f0)
    return sc


# ================================================================== pembagi segmen
def bangun(kerja, mutu, segmen):
    """Bangun satu segmen (nama dari waktu.SEGMEN). Mengembalikan scene."""
    for nama, latar, f0, f1, shot in W.SEGMEN:
        if nama == segmen:
            break
    else:
        raise KeyError(segmen)
    fungsi = {"makan": seg_makan}
    for k in ("kilas", "montase", "kantin", "kelas", "guru", "halaman"):
        if f"seg_{k}" in globals():
            fungsi[k] = globals()[f"seg_{k}"]
    return fungsi[latar](kerja, mutu, nama, f0, f1, shot)


def segmen_untuk(f0, f1):
    return [s for s in W.SEGMEN if s[3] >= f0 and s[2] <= f1]


# ================================================================== sampul (kamera khusus, bukan potongan adegan)
JUDUL = {"bagian": "BAGIAN 3 (TAMAT)", "baris1": "RAHASIANYA", "baris2": "DI PECI MIRING", "kecil": "Surat di Saku Seragam"}
NAMA_TOKOH = ("arga", "bunda", "abah", "nayla", "ratih")


def bangun_sampul(kerja, mutu="pratinjau"):
    f0, f1 = 1, 40
    sc, kol, kol_tg, folder = _siapkan(kerja, mutu, f0, f1)
    LT.halaman_kini(folder, kol, kol_tg, f0, f1, sc)
    kel = _keluarga(folder, kol, kol_tg)
    TB.seragam_arga(kel["arga"], folder)
    ratih = TB.bu_ratih(folder, kol, kol_tg)
    sk = KC.SKALA
    pab = Pemain(kel["abah"], f0, f1, 71, (0.0, -2.2), 0.0, sk["abah"])
    pbu = Pemain(kel["bunda"], f0, f1, 72, (-0.85, -1.85), 15.0, sk["bunda"])
    pna = Pemain(kel["nayla"], f0, f1, 73, (0.85, -1.8), -20.0, sk["nayla"])
    par = Pemain(kel["arga"], f0, f1, 74, (0.25, -1.05), -5.0, sk["arga"])
    prt = Pemain(ratih, f0, f1, 75, (-1.25, -0.6), 25.0, TB.SKALA["ratih"])
    kel["abah"].peci.rotation_euler = (0, RAD(18), 0)
    # Abah memiringkan peci dengan bangga
    pab.s.raih(f0, "R", GL.titik(kel["abah"], "kepala", (0.32, 0.0, 0.62)), datang=1, pergi=None)
    pab.e.emosi(f0, "senang")
    pab.e.alis(f0, 1.0, durasi=1)
    pab.g.toleh(f0, -8, durasi=1)
    # Bunda tersipu, tangan di pipi
    pbu.s.raih(f0, "L", GL.titik(kel["bunda"], "kepala", (-0.26, -0.18, 0.22)), datang=1, pergi=None)
    pbu.e.emosi(f0, "senang")
    pbu.g.miring(f0, 8, durasi=1)
    # Nayla menunjuk peci Abah dengan kerupuk
    kr = BD.kerupuk("sp_kerupuk", kol)
    pk = SH.Pegang(kr, kel["nayla"], "R")
    pk.genggam_dari_awal((0, -0.08, 0.02))
    pna.s.raih(f0, "R", (0.35, -2.3, 1.75), datang=1, pergi=None)
    pna.e.emosi(f0, "tawa")
    pna.g.toleh(f0, -25, durasi=1)
    # Arga memegang surat, wajah pucat
    srt = BD.surat("sp_surat", kol, folder, terbuka=False)
    srt.rotation_euler = (RAD(90), 0, 0)
    ps = SH.Pegang(srt, kel["arga"], "R")
    ps.genggam_dari_awal((0, -0.08, 0.05))
    par.s.raih(f0, "R", GL.titik(kel["arga"], "badan", (0.15, -0.35, 0.4)), datang=1, pergi=None)
    par.e.emosi(f0, "khawatir")
    # Bu Ratih menunjukkan cincin
    prt.s.raih(f0, "R", GL.titik(ratih, "badan", (0.12, -0.4, 0.55)), datang=1, pergi=None)
    prt.e.emosi(f0, "senang")
    for p in (pab, pbu, pna, par, prt):
        p.tanam()
        p.tanam_wajah()
    pk.tanam(f0, f1)
    ps.tanam(f0, f1)
    for p in (pab, pbu, pna, par, prt):
        CL.bayang_kontak(p.t, kol_tg, kuat=0.45)
    sc.frame_set(20)
    k = R.Kamera("k_sampul", (0.15, -5.4, 1.25), (0.0, -1.4, 1.75), lensa=32, fstop=4.0)
    k.ob.data.dof.focus_object = None
    k.ob.data.dof.focus_distance = 3.6
    sc.camera = k.ob
    return sc
