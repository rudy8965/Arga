"""Gerak lanjutan untuk tokoh Arga (30 fps): berlari, berbaring dan bangun, membuka pintu, menepuk dan merangkul.
File baru, dipakai bersama gerak_halus, jalan_halus, siku_halus dan duduk_halus. File tokoh dan file gerak lama
tidak diubah; sendi dan kunci baru hanya dibuat di adegan yang sedang dibangun.

Langkah(g, siku=None)            pengganti Jalan (sendi kaki sama), bisa berjalan dan berlari:
    .jalan(f, ke) / .lari(f, ke)  ke = (x, y). Saat berlari badan condong, lutut naik tinggi, pinggul memantul,
                                  siku menekuk (kalau siku diberikan) dan tangan berayun lebar.
Baring(g, duduk)                 dari duduk di tepi kasur, tubuh rebah ke belakang sambil berputar dan kaki naik ke kasur.
    .rebah(f, pinggul, arah_kepala, tinggi_kasur, durasi) / .bangun(f, durasi)
Pintu(engsel, gagang)            daun pintu berputar di engselnya, tuas gagang ditekan dulu.
    .tuas(f) / .buka(f, derajat, durasi) / .sasaran(geser) untuk Siku.raih / .tanam(f0, f1)
titik(tokoh, bagian, geser)      fungsi f -> titik dunia di tubuh tokoh lain (bahu, punggung, kepala) untuk Siku.raih.
tepuk(siku, f, sisi, sasaran)    tangan mendarat lalu menepuk-nepuk sasaran.

Urutan tanam: tokoh yang disentuh ditanam dulu, lalu tokoh yang menyentuh, supaya titik di tubuhnya sudah bergerak.
    sb.tanam([lb])                          # tokoh yang disentuh
    sa.tanam([la, da, ba])                  # Langkah, Duduk, Baring, berurutan begini
    pintu.tanam(1, akhir)

Contoh:
    ga = GH.Gerak(arga, 1, 400); sa = SH.Siku(ga)
    la = GL.Langkah(ga, siku=sa); da = DH.Duduk(ga, la); ba = GL.Baring(ga, da)
    la.lari(10, (2.0, 0.4))
    sa.raih(70, "R", pintu.sasaran((0, -0.05, 0)), datang=10, tahan=30, pergi=12); pintu.tuas(80); pintu.buka(86, -80)
    da.duduk(300); ba.rebah(330, pinggul=(1.1, 2.0), arah_kepala=(1, 0), tinggi_kasur=kasur_z)
"""
import math
import bpy
from mathutils import Euler, Matrix, Vector
from .gerak_halus import mulus, _linear, _Jalur
from . import jalan_halus as JH
from . import siku_halus as SH

# berlari: detik per langkah, panjang langkah (ukuran tokoh), ayun paha, tekuk lutut, ayun tangan,
# condong badan (derajat), pantul pinggul (ukuran tokoh), putar pinggul (derajat)
LARI = {"langkah": 0.30, "panjang": 0.40, "ayun_paha": 30.0, "tekuk_lutut": 82.0, "ayun_tangan": 30.0,
        "condong": 11.0, "pantul": 0.032, "putar": 8.0}
SIKU_LARI = 80.0


def _sudut_terdekat(sekarang, tujuan):
    return sekarang + (tujuan - sekarang + 180) % 360 - 180


class Langkah(JH.Jalan):
    """Berjalan dan berlari. Membuat sendi kaki yang sama dengan Jalan, jadi Duduk(g, langkah) tetap bisa dipakai."""

    def __init__(self, g, siku=None, **kw):
        super().__init__(g, **kw)
        self.siku = siku
        self.jenis = []
        self.p_jalan = {"langkah": self.langkah, "panjang": self.panjang, "ayun_paha": self.ayun_paha,
                        "tekuk_lutut": self.tekuk_lutut, "ayun_tangan": self.ayun_tangan,
                        "condong": 3.0, "pantul": 0.0, "putar": 5.0}

    def jalan(self, f, ke, hadap_dulu=True):
        n = len(self.seg)
        hasil = JH.Jalan.jalan(self, f, ke, hadap_dulu)
        if len(self.seg) > n:
            self.jenis.append("jalan")
        return hasil

    def lari(self, f, ke, hadap_dulu=True):
        simpan = self.langkah, self.panjang
        self.langkah, self.panjang = LARI["langkah"], LARI["panjang"]
        n = len(self.seg)
        hasil = JH.Jalan.jalan(self, f, ke, hadap_dulu)
        self.langkah, self.panjang = simpan
        if len(self.seg) > n:
            self.jenis.append("lari")
            f0, f1 = self.seg[-1][0], self.seg[-1][1]
            if self.siku:
                for sisi in ("L", "R"):
                    self.siku.tekuk(max(self.g.f0, f0 - 4), sisi, SIKU_LARI, 10)
                    self.siku.tekuk(f1 - 6, sisi, SH.SIKU_DIAM, 16)
        return hasil

    def tanam(self):
        t, g = self.t, self.g
        fa = min([s[0] for s in self.seg] + [g.f0])
        fb = g.f1
        kanal = {"pinggul": t.pinggul, "badan": t.badan, "leher": t.leher,
                 "bahu_L": t.bahu["L"], "bahu_R": t.bahu["R"]}
        for f in range(fa, fb + 1):
            idx = None
            for i, s in enumerate(self.seg):
                if s[0] <= f <= s[1]:
                    idx = i
            pos, kuat, fase, lari = None, 0.0, 0.0, False
            P = self.p_jalan
            if idx is not None:
                f0, f1, dari, ke, profil, bobot = self.seg[idx]
                lari = self.jenis[idx] == "lari"
                P = LARI if lari else self.p_jalan
                i = f - f0
                d, tot = profil[i], profil[-1]
                x = d / tot if tot else 1.0
                pos = (dari[0] + (ke[0] - dari[0]) * x, dari[1] + (ke[1] - dari[1]) * x)
                fase = math.pi * d / P["panjang"]
                kuat = bobot[i]
            else:
                lalu = [s for s in self.seg if s[1] < f]
                if lalu:
                    pos = max(lalu, key=lambda s: s[1])[3]
            sa, ca = math.sin(fase), math.cos(fase)
            paha_L = P["ayun_paha"] * kuat * sa
            paha_R = -paha_L
            if lari:
                # paha depan terangkat lebih tinggi daripada paha belakang
                paha_L = paha_L * (1.35 if paha_L < 0 else 0.75)
                paha_R = paha_R * (1.35 if paha_R < 0 else 0.75)
            dasar_lutut = 18.0 * kuat if lari else 0.0
            lut_L = P["tekuk_lutut"] * kuat * max(0.0, -ca) + dasar_lutut
            lut_R = P["tekuk_lutut"] * kuat * max(0.0, ca) + dasar_lutut
            if lari:
                naik = P["pantul"] * kuat * abs(sa) - 0.012 * kuat
            else:
                naik = 0.014 * kuat * math.cos(2 * fase) * 0.5 - 0.004 * kuat
            tambah = {
                ("pinggul", "loc", 2): naik,
                ("pinggul", "loc", 0): 0.008 * kuat * sa,
                ("pinggul", "rot", 2): P["putar"] * kuat * sa,
                ("pinggul", "rot", 1): -1.5 * kuat * sa,
                ("badan", "rot", 2): -1.2 * P["putar"] * kuat * sa,
                ("badan", "rot", 0): P["condong"] * kuat,
                ("leher", "rot", 0): -0.45 * P["condong"] * kuat if lari else 0.0,
                ("bahu_L", "rot", 0): -P["ayun_tangan"] * kuat * sa,
                ("bahu_R", "rot", 0): P["ayun_tangan"] * kuat * sa,
            }
            for (n, jenis, i), v in tambah.items():
                ob = kanal[n]
                if jenis == "loc":
                    ob.location[i] = JH._nilai(ob, "location", i, f) + v
                    ob.keyframe_insert("location", index=i, frame=f)
                else:
                    ob.rotation_euler[i] = JH._nilai(ob, "rotation_euler", i, f) + math.radians(v)
                    ob.keyframe_insert("rotation_euler", index=i, frame=f)
            if pos is not None:
                for i in (0, 1):
                    t.akar.location[i] = pos[i]
                    t.akar.keyframe_insert("location", index=i, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                sendi.rotation_euler[0] = math.radians(paha_L if kode == "L" else paha_R)
                lutut.rotation_euler[0] = math.radians(lut_L if kode == "L" else lut_R)
                sendi.keyframe_insert("rotation_euler", index=0, frame=f)
                lutut.keyframe_insert("rotation_euler", index=0, frame=f)
        for ob in list(kanal.values()) + [t.akar] + [o for p in self.kaki.values() for o in p]:
            _linear(ob)
        return self


class Baring:
    """Rebah dari duduk di tepi kasur, dan bangun kembali ke duduk. Pakai bersama Duduk (tokoh harus sudah duduk)."""

    def __init__(self, g, duduk):
        self.g, self.t, self.fps = g, g.t, g.fps
        self.d = duduk
        self.kaki = duduk.kaki
        self.acara = []
        self.tujuan = None

    def rebah(self, f, pinggul, arah_kepala, tinggi_kasur, durasi=None):
        """pinggul = (x, y) titik pinggul saat berbaring, arah_kepala = (x, y) arah dari pinggul ke bantal,
        tinggi_kasur = tinggi permukaan kasur (meter dunia)."""
        d = durasi or int(1.5 * self.fps)
        yaw = math.degrees(math.atan2(-arah_kepala[0], arah_kepala[1]))
        self.tujuan = (Vector((pinggul[0], pinggul[1], 0.0)), yaw, tinggi_kasur)
        self.acara.append((f, d, 1.0))
        return f + d

    def bangun(self, f, durasi=None):
        d = durasi or int(1.5 * self.fps)
        self.acara.append((f, d, 0.0))
        return f + d

    def _nilai(self, f):
        s = 0.0
        for fm, d, tujuan in sorted(self.acara):
            if f < fm:
                break
            if f < fm + d:
                return s + (tujuan - s) * mulus((f - fm) / d)
            s = tujuan
        return s

    def tanam(self):
        """Ditanam setelah Duduk. Menimpa akar, pinggul, badan, leher dan kaki selama berbaring."""
        if not self.tujuan:
            return self
        t, g = self.t, self.g
        sk = t.akar.scale[0]
        P, yaw_l, kasur = self.tujuan
        tebal = t.ukuran_badan[1] / 2 * 0.92
        rest_p = Vector(g.rest["pinggul"]["loc"])
        kanal = [t.akar, t.pinggul, t.badan, t.leher] + [o for p in self.kaki.values() for o in p]
        for f in range(g.f0, g.f1 + 1):
            w = self._nilai(f)
            if w <= 0:
                continue
            wb = mulus(min(1.0, w / 0.8))            # badan rebah lebih dulu
            wl = mulus(max(0.0, (w - 0.15) / 0.85))  # kaki menyusul naik ke kasur
            rx0 = JH._nilai(t.akar, "rotation_euler", 0, f)
            rz0 = JH._nilai(t.akar, "rotation_euler", 2, f)
            rz1 = math.radians(_sudut_terdekat(math.degrees(rz0), yaw_l))
            rx = rx0 + math.radians(-90.0) * wb
            rz = rz0 + (rz1 - rz0) * wb
            pl = Vector([JH._nilai(t.pinggul, "location", i, f) for i in range(3)])
            pl_t = pl.lerp(rest_p, wb)
            A0 = Vector([JH._nilai(t.akar, "location", i, f) for i in range(3)])
            R0 = Euler((rx0, 0.0, rz0)).to_matrix()
            R1 = Euler((rx, 0.0, rz)).to_matrix()
            H0 = A0 + R0 @ (pl * sk)
            H1 = P + Vector((0, 0, kasur + tebal * sk))
            H = H0.lerp(H1, wb) + Vector((0, 0, 0.05 * math.sin(math.pi * wb)))
            A = H - R1 @ (pl_t * sk)
            t.akar.location = A
            t.akar.rotation_euler[0], t.akar.rotation_euler[2] = rx, rz
            t.akar.keyframe_insert("location", frame=f)
            t.akar.keyframe_insert("rotation_euler", frame=f)
            t.pinggul.location = pl_t
            t.pinggul.keyframe_insert("location", frame=f)
            # badan lurus, kepala sedikit terangkat oleh bantal
            for ob, sasaran in ((t.badan, -2.0), (t.leher, 12.0)):
                v = JH._nilai(ob, "rotation_euler", 0, f)
                ob.rotation_euler[0] = v + (math.radians(sasaran) - v) * wb
                ob.keyframe_insert("rotation_euler", index=0, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                for ob, sasaran in ((sendi, 3.0), (lutut, 2.0)):
                    v = JH._nilai(ob, "rotation_euler", 0, f)
                    ob.rotation_euler[0] = v + (math.radians(sasaran) - v) * wl
                    ob.keyframe_insert("rotation_euler", index=0, frame=f)
        for ob in kanal:
            _linear(ob)
        return self


class Pintu:
    """Daun pintu yang berputar di engsel (empty). gagang = objek tuas/gagang yang ikut daun pintu."""

    def __init__(self, engsel, gagang=None, sumbu=2, fps=30, sumbu_tuas=0):
        self.e, self.gg, self.sumbu, self.fps, self.sumbu_tuas = engsel, gagang, sumbu, fps, sumbu_tuas
        bpy.context.view_layer.update()
        self.induk = engsel.parent.matrix_world.copy() if engsel.parent else Matrix.Identity(4)
        self.loc, self.skala = engsel.location.copy(), engsel.scale.copy()
        self.rot0 = list(engsel.rotation_euler)
        self.jalur = _Jalur(math.degrees(self.rot0[sumbu]))
        self.jalur_tuas = _Jalur(0.0)
        self.rel = engsel.matrix_world.inverted() @ gagang.matrix_world if gagang else Matrix.Identity(4)
        self.tuas0 = list(gagang.rotation_euler) if gagang else None

    def buka(self, f, derajat, durasi=None):
        d = durasi or int(0.9 * self.fps)
        self.jalur.ke(f, d, derajat)
        return f + d

    def tuas(self, f, derajat=-35.0, durasi=5, tahan=12):
        self.jalur_tuas.ke(f, durasi, derajat)
        self.jalur_tuas.ke(f + durasi + tahan, durasi + 2, 0.0)
        return f + durasi

    def matriks(self, f):
        rot = list(self.rot0)
        rot[self.sumbu] = math.radians(self.jalur.nilai(f))
        return self.induk @ Matrix.LocRotScale(self.loc, Euler(rot), self.skala)

    def sasaran(self, geser=(0, 0, 0)):
        """f -> titik pegangan tangan di dunia (ikut daun pintu). geser dalam ruang gagang (meter)."""
        def f_(f):
            return (self.matriks(f) @ self.rel) @ Vector(geser)
        return f_

    def tanam(self, f0, f1):
        for f in range(f0, f1 + 1):
            self.e.rotation_euler[self.sumbu] = math.radians(self.jalur.nilai(f))
            self.e.keyframe_insert("rotation_euler", index=self.sumbu, frame=f)
            if self.gg is not None:
                self.gg.rotation_euler[self.sumbu_tuas] = self.tuas0[self.sumbu_tuas] + math.radians(self.jalur_tuas.nilai(f))
                self.gg.keyframe_insert("rotation_euler", index=self.sumbu_tuas, frame=f)
        _linear(self.e)
        if self.gg is not None:
            _linear(self.gg)
        return self


def titik(tokoh, bagian, geser=(0, 0, 0)):
    """f -> titik dunia di tubuh tokoh lain. bagian: "badan", "kepala", "leher", "pinggul", "bahu_L", "bahu_R".
    geser dalam ruang bagian itu (ukuran tokoh sebelum skala). Tokoh itu harus sudah ditanam lebih dulu."""
    peta = {"badan": tokoh.badan, "kepala": tokoh.kepala, "leher": tokoh.leher, "pinggul": tokoh.pinggul,
            "bahu_L": tokoh.bahu["L"], "bahu_R": tokoh.bahu["R"]}
    ob = peta[bagian]
    g = Vector(geser)

    def f_(f):
        return ob.matrix_world @ g
    return f_


def tepuk(siku, f, sisi, sasaran, kali=2, tinggi=0.06, tempo=12, datang=14, tahan=10, pergi=14):
    """Tangan mendarat di sasaran (titik atau fungsi f -> titik), menepuk 'kali' kali, lalu kembali."""
    mulai = f + datang

    def s_(fr):
        p = Vector(sasaran(fr) if callable(sasaran) else sasaran)
        x = (fr - mulai) / tempo
        if 0.0 <= x <= kali:
            p = p + Vector((0, 0, tinggi * abs(math.sin(math.pi * x))))
        return p
    siku.raih(f, sisi, s_, datang=datang, tahan=kali * tempo + tahan, pergi=pergi)
    return mulai + kali * tempo + tahan + pergi
