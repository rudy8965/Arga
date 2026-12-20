"""Perbaikan gerak lama untuk tokoh Arga (file baru, 20 Des 2026). Dipakai bersama gerak_halus, jalan_halus,
siku_halus, duduk_halus dan gerak_lanjut; file-file itu tidak diubah.

Tiga hal yang dulu kurang:
1. Bangku terlalu rendah (sekitar 0,14 m). DudukTinggi membuat tokoh duduk di bangku setinggi berapa pun:
   paha mendatar di dudukan, kaki menggantung atau bertumpu di pijakan, dan bisa berayun pelan saat duduk.
   bangku_tinggi() membuat bangku baru dengan pijakan kaki setinggi telapak tokoh.
2. Gelas hanya sampai dagu. Minum menghitung sasaran tangan dari bibir gelas, bukan dari tangan: gelas digenggam
   di bagian bawah, bibir gelas diarahkan tepat ke mulut, kepala menunduk menyambut lalu mendongak saat menenggak,
   dan gelas miring ke arah wajah. Posisi gelas dihitung dari tangan tiap frame.
3. Belum ada pelukan. PelukSamping membuat dua tokoh yang berdampingan saling merangkul dari samping:
   tangan yang dekat masuk ke punggung tokoh lain, badan dan kepala saling condong, tangan menepuk pelan.
   (Pelukan dari depan tidak dipakai karena kepala besar dan lengan pendek.)

Contoh:
    ga = GH.Gerak(arga, 1, 330); sa = SH.Siku(ga); ja = JH.Jalan(ga)
    da = GP.DudukTinggi(ga, ja, tinggi_kursi=0.34, duduk_awal=True)
    m = GP.Minum(ga, sa, gelas, "R", tinggi=0.12)
    m.ambil(150); m.minum(170, tenggak=40); m.taruh(240)
    peluk = GP.PelukSamping((ga, sa), (gn, sn)); peluk.peluk(270, lama=50)
    peluk.tanam([ja, da], [jn, dn])          # menggantikan sa.tanam dan sn.tanam
    m.tanam(1, 330)
"""
import math
import bpy
from mathutils import Matrix, Vector

from .gerak_halus import mulus, _linear, _Jalur
from . import bentuk as B
from . import bahan as M
from . import duduk_halus as DH
from . import jalan_halus as JH
from . import gerak_lanjut as GL


# ================================================================== 1. duduk di bangku tinggi
class DudukTinggi(DH.Duduk):
    def __init__(self, g, jalan=None, tinggi_kursi=0.34, duduk_awal=False, paha=-86.0, condong=14.0, mundur=0.03,
                 ayun_kaki=6.0):
        """tinggi_kursi = tinggi permukaan dudukan di dunia (meter). paha = sudut paha saat duduk (negatif = ke depan).
        ayun_kaki = besar ayunan betis saat duduk (derajat), 0 = diam."""
        super().__init__(g, jalan, duduk_awal, condong, mundur)
        s = self.t.akar.scale[2]
        self.paha = paha
        self.ayun = ayun_kaki
        self.z_duduk = tinggi_kursi / s + 0.03 + self.tebal_paha / 2 * DH.PIPIH
        if self.z_duduk > self.tk + 0.06:
            print(f"[DudukTinggi] {self.t.nama}: bangku {tinggi_kursi} m lebih tinggi dari pinggul, tokoh akan naik")

    def maju_lutut(self):
        return math.sin(math.radians(-self.paha)) * self.tk * 0.55 * self.t.akar.scale[0]

    def tanam(self):
        t, g = self.t, self.g
        drop = self.tk - self.z_duduk
        paha_ob = {k: [c for c in sendi.children if "_paha_" in c.name] for k, (sendi, lutut) in self.kaki.items()}
        for f in range(g.f0, g.f1 + 1):
            s, c = self._nilai(f)
            detik = f / self.fps
            for i, v in ((2, -drop * s), (1, self.mundur * s)):
                t.pinggul.location[i] = JH._nilai(t.pinggul, "location", i, f) + v
                t.pinggul.keyframe_insert("location", index=i, frame=f)
            for ob, v in ((t.badan, self.condong * c + 3.0 * s), (t.leher, -0.55 * self.condong * c - 1.5 * s)):
                ob.rotation_euler[0] = JH._nilai(ob, "rotation_euler", 0, f) + math.radians(v)
                ob.keyframe_insert("rotation_euler", index=0, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                fase = 0.0 if kode == "L" else 2.1
                ayun = self.ayun * s * math.sin(2 * math.pi * detik / 2.3 + fase)
                sendi.rotation_euler[0] = JH._nilai(sendi, "rotation_euler", 0, f) + math.radians(self.paha * s)
                # betis menggantung sedikit ke depan (lutut tidak menekuk penuh) dan berayun pelan
                lutut.rotation_euler[0] = JH._nilai(lutut, "rotation_euler", 0, f) + math.radians(-(self.paha + 8.0) * s + ayun)
                sendi.keyframe_insert("rotation_euler", index=0, frame=f)
                lutut.keyframe_insert("rotation_euler", index=0, frame=f)
                for ob in paha_ob[kode]:
                    ob.scale[1] = 1.0 - (1.0 - DH.PIPIH) * s
                    ob.keyframe_insert("scale", index=1, frame=f)
        for ob in [t.pinggul, t.badan, t.leher] + [o for p in self.kaki.values() for o in p] + \
                [o for v in paha_ob.values() for o in v]:
            _linear(ob)
        return self

    def tinggi_telapak(self, f):
        """Tinggi telapak sepatu (dunia, meter) saat duduk pada frame f, untuk pijakan bangku."""
        sc = bpy.context.scene
        lama = sc.frame_current
        sc.frame_set(f)
        z = []
        for ob in bpy.data.objects:
            if ob.name.startswith(f"{self.t.nama}_sepatu_"):
                z += [(ob.matrix_world @ v.co).z for v in ob.data.vertices]
        sc.frame_set(lama)
        return min(z) if z else 0.0


def bangku_tinggi(nama, lokasi, tinggi, koleksi, pijakan=None, warna_kayu="#b77a46", warna_bantal="#e9a23b",
                  jari=0.2, putar=0.0):
    """Bangku bulat tinggi baru: dudukan berbantal, empat kaki kayu sedikit melebar, cincin pijakan kaki.
    lokasi = (x, y) di lantai, tinggi = tinggi permukaan dudukan (meter), pijakan = tinggi cincin pijakan."""
    x, y = lokasi
    kayu = M.polos(nama + "_kayu", warna_kayu, kasar=0.55, kilap=0.15)
    bantal = M.polos(nama + "_bantal", warna_bantal, kasar=0.85)
    akar = B.kosong(nama, (x, y, 0), None, koleksi)
    akar.rotation_euler[2] = putar
    tebal_bantal = 0.06
    B.silinder(nama + "_dudukan", jari, 0.035, (0, 0, tinggi - tebal_bantal - 0.0175), bahan=kayu, induk=akar,
               koleksi=koleksi, tumpul=0.01)
    B.silinder(nama + "_bantal", jari * 0.97, tebal_bantal, (0, 0, tinggi - tebal_bantal / 2), bahan=bantal, induk=akar,
               koleksi=koleksi, tumpul=0.025)
    rx = jari * 0.62
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        kaki = B.silinder(f"{nama}_kaki_{i}", 0.022, tinggi - tebal_bantal - 0.03,
                          (math.cos(a) * rx * 1.12, math.sin(a) * rx * 1.12, (tinggi - tebal_bantal - 0.03) / 2),
                          jari_atas=0.018, bahan=kayu, induk=akar, koleksi=koleksi)
        kaki.rotation_euler = (-math.sin(a) * math.radians(5), math.cos(a) * math.radians(5), 0)
    zp = pijakan if pijakan is not None else tinggi * 0.42
    rp = rx * 1.12 + 0.012
    for i in range(4):
        a = i * math.pi / 2
        p = B.silinder(f"{nama}_pijakan_{i}", 0.014, rp * 1.42, (math.cos(a + math.pi / 4) * rp * 0.71,
                       math.sin(a + math.pi / 4) * rp * 0.71, zp), bahan=kayu, induk=akar, koleksi=koleksi)
        p.rotation_euler = (math.radians(90), 0, a + math.pi / 4 + math.pi / 2)
    return akar


# ================================================================== 2. minum dari gelas
class Minum:
    """Gelas diambil dari meja, bibirnya dibawa ke mulut, ditenggak, lalu ditaruh lagi.
    gelas = objek dengan titik asal di dasar gelas (tegak). tinggi = tinggi gelas di dunia (meter)."""

    def __init__(self, g, siku, gelas, sisi="R", tinggi=0.14, jari=0.04, genggam=0.24):
        self.g, self.s, self.t, self.fps = g, siku, g.t, g.fps
        self.gelas, self.sisi, self.tinggi, self.jari, self.genggam = gelas, sisi, tinggi, jari, genggam
        self.tangan = bpy.data.objects[f"{self.t.nama}_tangan_{sisi}"]
        self.miring = _Jalur(0.0)
        bpy.context.view_layer.update()   # matrix_world objek baru belum dihitung sebelum ini
        self.awal = gelas.matrix_world.copy()
        self.f_ambil = self.f_taruh = None
        self.tujuan_taruh = None
        self.dur_taruh = 12

    # ---- arah tubuh pada frame aktif
    def _sumbu(self):
        q = self.t.akar.matrix_world.to_quaternion()
        depan = q @ Vector((0, -1, 0))
        samping = q @ Vector((1, 0, 0))
        arah_dalam = -1.0 if self.sisi == "R" else 1.0   # bahu R di +X tokoh; ke dalam = ke tengah badan
        return depan, samping, samping * arah_dalam

    def _rot(self, f):
        _, samping, _ = self._sumbu()
        return Matrix.Rotation(-math.radians(self.miring.nilai(f)), 4, samping)

    def _geser_tangan(self, f, ke_bibir=False):
        """Vektor dari pusat tangan ke titik asal gelas (atau ke bibir gelas)."""
        depan, _, dalam = self._sumbu()
        r_tangan = 0.085 * self.t.akar.scale[0]
        # gelas menempel di sisi dalam bola tangan, jadi tangan tidak perlu sampai ke tengah wajah
        lokal = dalam * 0.92 * (r_tangan + self.jari) + depan * 0.012
        naik = Vector((0, 0, (self.tinggi - self.tinggi * self.genggam) if ke_bibir else -self.tinggi * self.genggam))
        return self._rot(f).to_3x3() @ (lokal + naik)

    def _mulut(self, f):
        return self.t.kepala.matrix_world @ Vector(self.t.titik_mulut)

    # ---- jadwal
    def ambil(self, f, datang=14):
        """Tangan meraih gelas di meja mulai frame f; gelas terangkat saat tangan sampai."""
        pos = self.awal.translation.copy()

        def sas(fr):
            return pos - self._geser_tangan(fr)
        self.s.raih(f, self.sisi, sas, datang=datang, pergi=None)
        self.f_ambil = f + datang
        return self.f_ambil

    def minum(self, f, angkat=18, tenggak=36, miring_awal=35.0, miring_tenggak=70.0, kepala=True, putar_badan=20.0):
        """Gelas dibawa ke mulut (angkat frame), lalu ditenggak selama 'tenggak' frame.
        Badan sedikit berputar supaya bahu tangan yang minum maju, kepala diputar balik supaya wajah tetap ke depan
        (lengan tokoh pendek dan bahunya jauh di samping, jadi tanpa ini gelas berhenti di dagu)."""
        depan_jarak = self.jari * 0.85

        def sas(fr):
            depan, _, _ = self._sumbu()
            bibir = self._mulut(fr) + depan * depan_jarak
            return bibir - self._geser_tangan(fr, ke_bibir=True)
        self.s.raih(f, self.sisi, sas, datang=angkat, pergi=None)
        self.miring.ke(f, angkat, miring_awal)
        self.miring.ke(f + angkat, int(tenggak * 0.4), miring_tenggak)
        self.miring.ke(f + angkat + tenggak, 10, miring_awal * 0.6)
        if kepala:
            jk = self.g._j("kepala", "rot", 0)
            dasar = jk.nilai(f)
            jk.ke(f + int(angkat * 0.3), int(angkat * 0.7), dasar + 8.0)          # menunduk menyambut gelas
            jk.ke(f + angkat, int(tenggak * 0.4), dasar - 14.0)                   # mendongak saat menenggak
            jk.ke(f + angkat + tenggak, 12, dasar)
            self.g.condong(f, maju=6.0, durasi=angkat)
            self.g.condong(f + angkat + tenggak, maju=0.0, durasi=14)
        if putar_badan:
            arah = 1.0 if self.sisi == "L" else -1.0
            jb, jk2 = self.g._j("badan", "rot", 2), self.g._j("kepala", "rot", 2)
            b0, k0 = jb.nilai(f), jk2.nilai(f)
            jb.ke(f, angkat, b0 + arah * putar_badan)
            jk2.ke(f + 2, angkat, k0 - arah * putar_badan * 0.85)
            jb.ke(f + angkat + tenggak, 16, b0)
            jk2.ke(f + angkat + tenggak, 16, k0)
        return f + angkat + tenggak

    def taruh(self, f, tujuan=None, datang=16, pergi=14):
        """Gelas kembali ke meja (tujuan = titik dasar gelas, bawaan: tempat semula)."""
        tuj = Vector(tujuan) if tujuan is not None else self.awal.translation.copy()
        self.miring.ke(f, datang, 0.0)

        def sas(fr):
            return tuj - self._geser_tangan(fr)
        self.s.raih(f, self.sisi, sas, datang=datang, tahan=4, pergi=pergi)
        self.f_taruh = f + datang
        self.tujuan_taruh = tuj
        return f + datang + 4 + pergi

    # ---- tulis posisi gelas
    def tanam(self, f0, f1):
        """Dipanggil sesudah Siku.tanam (atau PelukSamping.tanam). Gelas mengikuti tangan antara ambil dan taruh."""
        sc = bpy.context.scene
        lama = sc.frame_current
        b = self.gelas
        b.animation_data_clear()
        rot0 = self.awal.to_quaternion()
        skl = self.awal.to_scale()
        jarak_bibir = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            dipegang = self.f_ambil is not None and f >= self.f_ambil and (self.f_taruh is None or f < self.f_taruh)
            if dipegang:
                pos = self.tangan.matrix_world.translation + self._geser_tangan(f)
                q = self._rot(f).to_quaternion() @ rot0
                M_ = Matrix.LocRotScale(pos, q, skl)
                bibir = self.tangan.matrix_world.translation + self._geser_tangan(f, ke_bibir=True)
                jarak_bibir.append(((bibir - self._mulut(f)).length, f))
            elif self.f_taruh is not None and f >= self.f_taruh:
                M_ = Matrix.LocRotScale(self.tujuan_taruh, rot0, skl)
            else:
                M_ = self.awal
            b.matrix_world = M_
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
        _linear(b)
        sc.frame_set(lama)
        if jarak_bibir:
            d, f = min(jarak_bibir)
            print(f"[Minum] {self.t.nama}: bibir gelas paling dekat ke mulut {d * 100:.1f} cm (frame {f})")
        return self


# ================================================================== 3. rangkul dari samping
class PelukSamping:
    """Dua tokoh berdampingan saling merangkul dari samping. a dan b = (Gerak, Siku)."""

    def __init__(self, a, b):
        self.ga, self.sa = a
        self.gb, self.sb = b
        self.acara = []

    @staticmethod
    def _sisi_ke(t_dari, t_ke):
        """Bahu mana yang menghadap tokoh lain: 'R' kalau tokoh lain di +X tokoh ini, selain itu 'L'."""
        bpy.context.view_layer.update()
        p = t_dari.akar.matrix_world.inverted() @ t_ke.akar.matrix_world.translation
        return ("R" if p.x > 0 else "L"), (1.0 if p.x > 0 else -1.0)

    def peluk(self, f, lama=50, datang=16, pergi=16, condong=7.0, miring=11.0, tepuk=2, siapa=("a", "b"), geser=0.18):
        """Mulai merangkul di frame f, tahan 'lama' frame, lalu lepas. siapa = tokoh yang merangkul ('a', 'b' atau keduanya).
        geser = seberapa jauh tangan dari tengah punggung tokoh lain ke arah si perangkul (bagian lebar badan)."""
        self.acara.append((f, lama, datang, pergi, condong, miring, tepuk, siapa, geser))
        return f + datang + lama + pergi

    def _jadwal(self):
        pasangan = {"a": (self.ga, self.sa, self.gb), "b": (self.gb, self.sb, self.ga)}
        for (f, lama, datang, pergi, condong, miring, tepuk, siapa, geser) in self.acara:
            for kunci, (g, s, g_lain) in pasangan.items():
                t, t_lain = g.t, g_lain.t
                sisi, arah = self._sisi_ke(t, t_lain)
                # badan dan kepala condong ke arah tokoh lain, lalu kembali
                g.condong(f, samping=arah * condong, durasi=datang + 4)
                g.condong(f + datang + lama, samping=0.0, durasi=pergi + 6)
                jm = g._j("kepala", "rot", 1)
                dasar = jm.nilai(f)
                jm.ke(f + 4, datang, dasar + arah * miring)
                jm.ke(f + datang + lama, pergi + 6, dasar)
                if kunci not in siapa:
                    continue
                bw, bd, bh = t_lain.ukuran_badan
                # tangan masuk ke punggung atas tokoh lain (belakang = +Y tokoh)
                sisi_lain, arah_lain = self._sisi_ke(t_lain, t)
                titik = GL.titik(t_lain, "badan", (arah_lain * bw * geser, bd / 2 + 0.06, bh * 0.74))
                if tepuk:
                    GL.tepuk(s, f + 2, sisi, titik, kali=tepuk, tinggi=0.035, tempo=12, datang=datang,
                             tahan=max(4, lama - tepuk * 12), pergi=pergi)
                else:
                    s.raih(f + 2, sisi, titik, datang=datang, tahan=lama, pergi=pergi)

    def tanam(self, lain_a=(), lain_b=()):
        """Menggantikan Siku.tanam kedua tokoh. lain_a / lain_b = Jalan, Duduk, dan sebagainya, berurutan."""
        self._jadwal()
        # badan b dulu (tangan a menuju punggung b), lalu a lengkap, lalu b lengkap (tangan b menuju punggung a)
        self.gb.tanam()
        for x in lain_b:
            x.tanam()
        self.sa.tanam(lain_a)
        self.sb.tanam(lain_b)
        return self
