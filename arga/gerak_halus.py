"""Gerak halus tokoh untuk video Arga berikutnya (30 fps).

File baru; arga/gerak.py tetap dipakai untuk wajah (kedip, bicara, ekspresi) dan tidak diubah.

Cara kerja: setiap tokoh punya beberapa jalur gerak (akar, pinggul, badan, leher, kepala, bahu).
Setiap jalur = gerak diam yang selalu ada (goyang pelan, napas) + gerak yang dijadwalkan
(toleh, tunduk, angkat tangan) dengan awal dan akhir yang melambat. Hasilnya ditulis sebagai
kunci di setiap frame, jadi tidak ada sendi yang membeku atau berhenti serentak.

Pola yang diambil dari video contoh (gaya saja):
- tokoh jarang benar-benar diam: kepala dan badan bergoyang sangat pelan, napas terlihat;
- setiap gerak mulai pelan, cepat di tengah, lalu melambat (sekitar 0,6 sampai 1 detik);
- kepala mendahului badan saat menoleh, tangan menyusul dan sedikit melewati lalu kembali;
- kamera hampir diam tapi hanyut pelan, shot ditahan sekitar 3 detik.

Contoh:
    from arga import gerak_halus as GH
    g = GH.Gerak(t, f0=1, f1=150, acak=3)
    g.hadap(30, 150)            # seluruh tubuh berputar ke 150 derajat mulai frame 30
    g.lengan(70, "R", (-110, 0, 15), tahan=25)   # melambai, lalu turun lagi
    g.angguk(100, 12)           # mengangguk
    g.tanam()
"""
import math
import random

FPS = 30


def mulus(x):
    """Smootherstep 0..1: mulai dan berhenti tanpa sentakan."""
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def durasi_putar(derajat, fps=FPS):
    """Lama gerak putar menurut besar sudut: 180 derajat sekitar 0,9 detik, minimal 0,4 detik."""
    return int(round(max(0.4 * fps, (0.35 + 0.55 * abs(derajat) / 180.0) * fps)))


class _Jalur:
    """Satu nilai (misalnya rotasi Z kepala) dengan daftar perpindahan yang melambat di ujung."""

    def __init__(self, awal):
        self.awal = awal
        self.seg = []  # (f_mulai, durasi, nilai_tujuan)

    def ke(self, f, durasi, tujuan):
        self.seg.append((f, max(1, durasi), tujuan))
        self.seg.sort(key=lambda s: s[0])

    def nilai(self, f):
        v = self.awal
        for fm, d, tujuan in self.seg:
            if f < fm:
                break
            v = v + (tujuan - v) * mulus((f - fm) / d) if f < fm + d else tujuan
        return v


class _Pegas:
    """Pegas teredam: nilai mengikuti sasaran, sedikit melewati lalu kembali (gerak susulan)."""

    def __init__(self, frekuensi=2.2, redam=0.55, fps=FPS):
        self.w = 2 * math.pi * frekuensi
        self.z = redam
        self.dt = 1.0 / fps
        self.x = None
        self.v = 0.0

    def langkah(self, sasaran):
        if self.x is None:
            self.x = sasaran
            return self.x
        n = 4
        h = self.dt / n
        for _ in range(n):
            a = self.w * self.w * (sasaran - self.x) - 2 * self.z * self.w * self.v
            self.v += a * h
            self.x += self.v * h
        return self.x


class _Gelombang:
    """Goyang pelan acak: jumlah beberapa gelombang sinus lambat dengan fase acak."""

    def __init__(self, rnd, besar, frek=(0.12, 0.45), lapis=3):
        self.k = []
        for i in range(lapis):
            f = rnd.uniform(*frek)
            self.k.append((besar / (1.0 + 0.6 * i), f, rnd.uniform(0, 2 * math.pi)))
        norm = sum(a for a, _, _ in self.k)
        self.norm = besar / norm if norm else 0

    def nilai(self, detik):
        return self.norm * sum(a * math.sin(2 * math.pi * f * detik + p) for a, f, p in self.k)


class Gerak:
    """Gerak halus satu tokoh antara frame f0 dan f1."""

    def __init__(self, t, f0, f1, acak=0, fps=FPS, diam=1.0, napas=1.0):
        self.t, self.f0, self.f1, self.fps = t, f0, f1, fps
        self.rnd = random.Random(acak * 101 + 17)
        r = self.rnd
        d = diam
        # rotasi dalam derajat, lokasi dalam meter (sebelum skala tokoh)
        self.idle = {
            ("pinggul", "loc", 0): _Gelombang(r, 0.010 * d, (0.08, 0.22)),
            ("pinggul", "rot", 1): _Gelombang(r, 0.8 * d, (0.08, 0.22)),
            ("badan", "rot", 0): _Gelombang(r, 1.0 * d, (0.10, 0.30)),
            ("badan", "rot", 1): _Gelombang(r, 0.8 * d, (0.10, 0.30)),
            ("badan", "rot", 2): _Gelombang(r, 1.2 * d, (0.06, 0.20)),
            ("leher", "rot", 0): _Gelombang(r, 1.6 * d, (0.15, 0.40)),
            ("leher", "rot", 1): _Gelombang(r, 1.4 * d, (0.12, 0.35)),
            ("leher", "rot", 2): _Gelombang(r, 2.2 * d, (0.08, 0.25)),
            ("bahu_L", "rot", 0): _Gelombang(r, 1.8 * d, (0.10, 0.30)),
            ("bahu_L", "rot", 1): _Gelombang(r, 1.2 * d, (0.10, 0.30)),
            ("bahu_R", "rot", 0): _Gelombang(r, 1.8 * d, (0.10, 0.30)),
            ("bahu_R", "rot", 1): _Gelombang(r, 1.2 * d, (0.10, 0.30)),
        }
        self.tempo_napas = r.uniform(3.0, 3.8)  # detik per tarikan
        self.fase_napas = r.uniform(0, 2 * math.pi)
        self.kuat_napas = 0.014 * napas
        self.bagian = {
            "akar": t.akar, "pinggul": t.pinggul, "badan": t.badan, "leher": t.leher,
            "kepala": t.kepala, "bahu_L": t.bahu["L"], "bahu_R": t.bahu["R"],
        }
        self.rest = {}
        for n, ob in self.bagian.items():
            self.rest[n] = {
                "loc": tuple(ob.location), "rot": tuple(math.degrees(a) for a in ob.rotation_euler),
                "scl": tuple(ob.scale),
            }
        self.jalur = {}
        self.anggukan = []  # (frame, derajat, durasi)
        self.pegas_lengan = {}

    # ---- jalur gerak yang dijadwalkan ----
    def _j(self, bagian, jenis, sumbu):
        k = (bagian, jenis, sumbu)
        if k not in self.jalur:
            self.jalur[k] = _Jalur(self.rest[bagian][jenis][sumbu])
        return self.jalur[k]

    def hadap(self, f, derajat, durasi=None):
        """Seluruh tubuh berputar ke arah 'derajat' (sumbu Z akar). Kepala mendahului, badan menyusul."""
        j = self._j("akar", "rot", 2)
        selisih = derajat - j.nilai(f)
        d = durasi or durasi_putar(selisih, self.fps)
        jeda = max(2, int(d * 0.18))
        # kepala dan mata berangkat lebih dulu, lalu kembali lurus saat badan sampai
        dulu = max(-30.0, min(30.0, selisih * 0.3))
        jk = self._j("kepala", "rot", 2)
        dasar = jk.nilai(f)
        jk.ke(f, int(d * 0.45), dasar + dulu)
        jk.ke(f + int(d * 0.55), int(d * 0.7), dasar)
        j.ke(f + jeda, d, derajat)
        # badan sedikit condong ke arah putaran lalu tegak lagi
        jb = self._j("badan", "rot", 1)
        b0 = jb.nilai(f)
        condong = max(-4.0, min(4.0, -selisih * 0.03))
        jb.ke(f + jeda, int(d * 0.5), b0 + condong)
        jb.ke(f + jeda + int(d * 0.5), int(d * 0.7), b0)
        # kedip saat menoleh jauh, seperti orang sungguhan
        if abs(selisih) > 60 and hasattr(self.t, "jadwal_mata"):
            from . import gerak as G
            G.kedip(self.t, f + 1)
        return f + jeda + d

    def toleh(self, f, derajat, durasi=None, tunduk=None):
        """Kepala saja menoleh (sumbu Z) dan bisa sekaligus menunduk/mendongak (sumbu X)."""
        j = self._j("kepala", "rot", 2)
        d = durasi or durasi_putar(derajat - j.nilai(f), self.fps)
        j.ke(f, d, derajat)
        if tunduk is not None:
            self._j("kepala", "rot", 0).ke(f, d, tunduk)
        # leher ikut sedikit agar tidak seperti kepala boneka diputar
        self._j("badan", "rot", 2).ke(f + 2, int(d * 1.3), self.rest["badan"]["rot"][2] + derajat * 0.12)
        return f + d

    def miring(self, f, derajat, durasi=None):
        self._j("kepala", "rot", 1).ke(f, durasi or int(0.6 * self.fps), derajat)

    def condong(self, f, maju=0.0, samping=0.0, durasi=None):
        """Badan condong ke depan (maju, derajat) atau ke samping."""
        d = durasi or int(0.7 * self.fps)
        self._j("badan", "rot", 0).ke(f, d, self.rest["badan"]["rot"][0] + maju)
        self._j("badan", "rot", 1).ke(f, d, self.rest["badan"]["rot"][1] + samping)

    def geser(self, f, x=None, y=None, durasi=None):
        """Pindah tempat (lokasi akar) dengan awal dan akhir melambat."""
        d = durasi or int(0.9 * self.fps)
        if x is not None:
            self._j("akar", "loc", 0).ke(f, d, x)
        if y is not None:
            self._j("akar", "loc", 1).ke(f, d, y)

    def lengan(self, f, sisi, derajat, durasi=None, tahan=None):
        """Putar bahu ke (x, y, z) derajat. x negatif = tangan maju/naik ke depan.
        Tangan memakai pegas, jadi sedikit melewati sasaran lalu kembali.
        tahan = berapa frame ditahan sebelum turun lagi ke posisi semula."""
        n = "bahu_" + sisi
        jalur = [self._j(n, "rot", i) for i in range(3)]
        awal = [jl.nilai(f) for jl in jalur]
        mx = max(abs(a - b) for a, b in zip(derajat, awal))
        d = durasi or durasi_putar(mx * 1.3, self.fps)
        for jl, v in zip(jalur, derajat):
            jl.ke(f, d, v)
        if tahan is not None:
            for jl, v in zip(jalur, self.rest[n]["rot"]):
                jl.ke(f + d + tahan, int(d * 1.2), v)
        self.pegas_lengan[n] = True
        return f + d

    def lambai(self, f, sisi="R", kali=3, besar=18):
        """Angkat tangan lalu melambai kiri-kanan, lalu turun."""
        naik = self.lengan(f, sisi, (-150, 0, 18 if sisi == "R" else -18), durasi=int(0.55 * self.fps))
        j = self._j("bahu_" + sisi, "rot", 1)
        g = int(0.28 * self.fps)
        fx = naik
        for i in range(kali * 2):
            j.ke(fx, g, besar if i % 2 == 0 else -besar)
            fx += g
        j.ke(fx, g, 0)
        for jl, v in zip([self._j("bahu_" + sisi, "rot", i) for i in range(3)], self.rest["bahu_" + sisi]["rot"]):
            jl.ke(fx + g, int(0.7 * self.fps), v)
        return fx + g + int(0.7 * self.fps)

    def angguk(self, f, derajat=10, durasi=None):
        """Angguk sekali: turun lalu kembali, ditambahkan di leher."""
        self.anggukan.append((f, derajat, durasi or int(0.45 * self.fps)))

    def bicara_kepala(self, f0, f1, kuat=1.0):
        """Kepala ikut bergerak kecil saat bicara (angguk ringan tak beraturan)."""
        f = f0 + self.rnd.randint(0, 6)
        while f < f1 - 8:
            self.angguk(f, self.rnd.uniform(3, 7) * kuat, int(self.rnd.uniform(0.3, 0.5) * self.fps))
            f += int(self.rnd.uniform(0.55, 1.1) * self.fps)

    # ---- tulis ke keyframe ----
    def _angguk_pada(self, f):
        v = 0.0
        for fa, d, dur in self.anggukan:
            x = (f - fa) / dur
            if 0 <= x <= 1:
                v += d * math.sin(math.pi * x) ** 2
        return v

    def tanam(self):
        pegas = {}
        for n in self.pegas_lengan:
            for i in range(3):
                pegas[(n, i)] = _Pegas(2.0, 0.5, self.fps)
        akar_lalu = None
        for f in range(self.f0, self.f1 + 1):
            detik = f / self.fps
            vals = {}
            for n in self.bagian:
                r = self.rest[n]
                loc = list(r["loc"])
                rot = list(r["rot"])
                for i in range(3):
                    if (n, "loc", i) in self.jalur:
                        loc[i] = self.jalur[(n, "loc", i)].nilai(f)
                    if (n, "rot", i) in self.jalur:
                        rot[i] = self.jalur[(n, "rot", i)].nilai(f)
                    g = self.idle.get((n, "loc", i))
                    if g:
                        loc[i] += g.nilai(detik)
                    g = self.idle.get((n, "rot", i))
                    if g:
                        rot[i] += g.nilai(detik)
                vals[n] = [loc, rot]
            # angguk di leher
            vals["leher"][1][0] += self._angguk_pada(f)
            # tangan susulan: pegas pada sasaran, lalu tertinggal saat tubuh berputar
            v_akar = 0.0 if akar_lalu is None else vals["akar"][1][2] - akar_lalu
            akar_lalu = vals["akar"][1][2]
            for n in ("bahu_L", "bahu_R"):
                for i in range(3):
                    if (n, i) in pegas:
                        vals[n][1][i] = pegas[(n, i)].langkah(vals[n][1][i])
                arah = 1 if n == "bahu_L" else -1
                vals[n][1][0] += arah * max(-12.0, min(12.0, v_akar * 1.6))
            # tulis
            for n, ob in self.bagian.items():
                loc, rot = vals[n]
                ob.location = loc
                ob.rotation_euler = [math.radians(a) for a in rot]
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
            # napas: dada mengembang (skala Z badan) dan bahu sedikit naik
            nf = 0.5 + 0.5 * math.sin(2 * math.pi * detik / self.tempo_napas + self.fase_napas)
            s = self.rest["badan"]["scl"]
            self.t.badan.scale = (s[0] * (1 + self.kuat_napas * 0.35 * nf), s[1] * (1 + self.kuat_napas * 0.5 * nf),
                                  s[2] * (1 + self.kuat_napas * nf))
            self.t.badan.keyframe_insert("scale", frame=f)
        for ob in self.bagian.values():
            _linear(ob)
        return self


def _linear(ob):
    from .gerak import _fcurves
    for fc in _fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


class KameraHalus:
    """Kamera yang ditahan lama dan hanyut pelan, seperti video contoh. Pakai R.Kamera di dalamnya."""

    def __init__(self, kam, acak=0, fps=FPS, goyang=0.004):
        self.kam, self.fps = kam, fps
        r = random.Random(acak * 31 + 5)
        self.g = [_Gelombang(r, goyang, (0.08, 0.25)) for _ in range(3)]
        self.gs = [_Gelombang(r, goyang * 0.6, (0.08, 0.25)) for _ in range(3)]

    def shot(self, f0, f1, dari, ke, sasaran_dari, sasaran_ke=None, lensa=None):
        """Bergerak pelan dari 'dari' ke 'ke' selama shot, mulus di awal dan akhir, dengan goyang tangan sangat kecil."""
        sasaran_ke = sasaran_ke or sasaran_dari
        for f in range(f0, f1 + 1):
            x = mulus((f - f0) / max(1, f1 - f0))
            d = f / self.fps
            lok = [a + (b - a) * x + g.nilai(d) for a, b, g in zip(dari, ke, self.g)]
            sas = [a + (b - a) * x + g.nilai(d) for a, b, g in zip(sasaran_dari, sasaran_ke, self.gs)]
            self.kam.ke(f, lok, sas, lensa if f == f0 else None)
        _linear(self.kam.ob)
        _linear(self.kam.sasaran)


def blur_gerak(sc, rana=0.3):
    """Motion blur ringan (video contoh hampir tidak buram, jadi rana kecil)."""
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = rana
    sc.render.motion_blur_position = "CENTER"
