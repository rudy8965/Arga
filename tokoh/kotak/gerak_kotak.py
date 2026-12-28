"""Gerak untuk rangka keluarga kotak (tokoh_kotak.Rangka): jalan, duduk, toleh, angguk, siku, napas, kedip, mulut.

Semua fungsi menaruh keyframe per frame pada titik putar rangka. Wajah (ekspresi, kedip, mulut)
dijadwalkan di objek Jadwal lalu dipasang tiap frame lewat terapkan_wajah(rangka, jadwal, f).
"""
import math, random, subprocess
import numpy as np
import bpy

R = math.radians

def _k(obj, path, f, nilai, idx=None):
    if idx is None:
        setattr(obj, path, nilai); obj.keyframe_insert(path, frame=f)
    else:
        getattr(obj, path)[idx] = nilai; obj.keyframe_insert(path, index=idx, frame=f)

def halus(t):  # ease in-out 0..1
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

class Gerak:
    """Kumpulan nilai per frame untuk satu tokoh; tulis() memasang semuanya sebagai keyframe."""
    def __init__(self, r, f0, f1):
        self.r, self.f0, self.f1 = r, f0, f1
        n = f1 - f0 + 1
        loc = tuple(r.root.location); rot = r.root.rotation_euler.z
        self.x = np.full(n, loc[0]); self.y = np.full(n, loc[1]); self.putar = np.full(n, rot)
        self.pz = np.zeros(n)                       # tambahan tinggi pinggul
        self.duduk = np.zeros(n)                    # 0 berdiri .. 1 duduk
        self.kaki = np.zeros((2, n)); self.bahu_x = np.zeros((2, n)); self.bahu_y = np.zeros((2, n)); self.siku = np.zeros((2, n))
        self.kep_z = np.zeros(n); self.kep_x = np.zeros(n); self.kep_y = np.zeros(n); self.badan_z = np.zeros(n)
        self.badan_x = np.zeros(n); self.geser = np.zeros(n)
        self.tinggi_duduk = 0.55
    def i(self, f): return int(f - self.f0)
    def _rentang(self, a, b): return range(max(self.i(a), 0), min(self.i(b), len(self.x) - 1) + 1)

    def jalan(self, a, b, dari, ke, langkah=22, ayun=32):
        """Jalan balok: kaki kaku berayun dari pinggul, badan turun saat kaki terbuka lebar dan naik saat kaki
        sejajar, badan condong ke depan, lengan berayun berlawanan dengan siku menekuk saat ke depan,
        mulai dan berhenti pelan lalu badan sedikit mengayun maju saat berhenti."""
        dx, dy = ke[0] - dari[0], ke[1] - dari[1]
        arah = math.atan2(dx, -dy)
        ia, ib = self.i(a), self.i(b); n = max(1, ib - ia); ramp = min(8, n // 3)
        # jarak tempuh mengikuti kecepatan yang naik-turun pelan
        v = np.array([min(1.0, (j + 0.5) / ramp, (n - j - 0.5) / ramp) for j in range(n)]); s = np.concatenate([[0], np.cumsum(v)]); s /= s[-1]
        fase = 0.0
        for j in self._rentang(a, b):
            k = j - ia; t = s[k]; amp = v[k - 1] if k > 0 else 0.0
            self.x[j] = dari[0] + dx * t; self.y[j] = dari[1] + dy * t; self.putar[j] = arah
            fase += 2 * math.pi / langkah * (0.6 + 0.4 * amp)
            sn = math.sin(fase)
            self.kaki[0, j] = R(ayun) * sn * amp; self.kaki[1, j] = -R(ayun) * sn * amp
            for sisi, tanda in ((0, -1), (1, 1)):
                ay = tanda * R(ayun * 1.05) * sn * amp          # negatif = lengan ke depan
                self.bahu_x[sisi, j] = ay
                self.siku[sisi, j] = -R(8) * amp - R(28) * max(0.0, -ay / R(ayun)) * amp
            self.pz[j] = (0.05 * (1 - abs(sn)) - 0.02) * amp
            self.badan_x[j] = R(5) * amp
            self.badan_z[j] = R(5) * sn * amp
            self.kep_z[j] += -R(3) * sn * amp
            self.geser[j] = 0.025 * math.sin(fase / 2) * amp
        # mengayun maju sedikit saat berhenti, lalu tegak
        for j in self._rentang(b, b + 14):
            t = (j - ib) / 14
            self.badan_x[j] += R(4) * math.sin(math.pi * t) * (1 - t)
            self.pz[j] -= 0.015 * math.sin(math.pi * t)
        for j in self._rentang(b, self.f1):
            self.x[j] = ke[0]; self.y[j] = ke[1]; self.putar[j] = arah

    def putar_ke(self, a, b, sudut):
        mulai = self.putar[self.i(a)]
        for j in self._rentang(a, self.f1):
            t = halus((j - self.i(a)) / max(1, self.i(b) - self.i(a)))
            self.putar[j] = mulai + (R(sudut) - mulai) * t

    def duduk_di(self, a, b, tinggi=0.55, turun=True):
        """Duduk: badan condong ke depan sambil pinggul turun, lengan maju menyeimbangkan,
        lalu badan tegak dan tangan bertumpu di lutut."""
        self.tinggi_duduk = tinggi
        ia, ib = self.i(a), self.i(b)
        for j in self._rentang(a, self.f1):
            t = (j - ia) / max(1, ib - ia)
            d = halus(t) if turun else 1 - halus(t)
            self.duduk[j] = d
            gerak = math.sin(math.pi * min(1.0, max(0.0, t)))
            self.badan_x[j] += R(18) * gerak
            for sisi in (0, 1):
                self.bahu_x[sisi, j] += -R(35) * gerak - R(12) * d
                self.siku[sisi, j] += -R(20) * gerak - R(30) * d
        for j in self._rentang(b, b + 10):
            self.pz[j] -= 0.02 * math.sin(math.pi * (j - ib) / 10)

    def toleh(self, a, b, z=0.0, x=0.0, y=0.0):
        """Kepala menoleh (z), mengangguk/menunduk (x, negatif = menunduk), memiring (y), mulai di a selesai di b."""
        z0, x0, y0 = self.kep_z[self.i(a)], self.kep_x[self.i(a)], self.kep_y[self.i(a)]
        for j in self._rentang(a, self.f1):
            t = halus((j - self.i(a)) / max(1, self.i(b) - self.i(a)))
            self.kep_z[j] = z0 + (R(z) - z0) * t; self.kep_x[j] = x0 + (R(x) - x0) * t; self.kep_y[j] = y0 + (R(y) - y0) * t

    def gestur(self, sisi, puncak, kuat=14, lebar=6):
        """Tangan ikut irama bicara: siku menekuk sebentar di tiap suku kata keras."""
        for p in puncak:
            for j in self._rentang(p - lebar, p + lebar):
                t = (j - self.i(p)) / lebar
                self.siku[sisi, j] -= R(kuat) * max(0.0, 1 - t * t)
                self.bahu_x[sisi, j] -= R(kuat * 0.3) * max(0.0, 1 - t * t)

    def angguk(self, f, kuat=8, lama=10):
        for j in self._rentang(f, f + lama):
            t = (j - self.i(f)) / lama
            self.kep_x[j] -= R(kuat) * math.sin(math.pi * t)

    def lengan(self, sisi, a, b, bahu_x=0, bahu_y=0, siku=0, tahan=None):
        """sisi 0 kiri / 1 kanan. bahu_x negatif = lengan maju, siku negatif = lengan bawah naik ke depan."""
        bx0, by0, s0 = self.bahu_x[sisi, self.i(a)], self.bahu_y[sisi, self.i(a)], self.siku[sisi, self.i(a)]
        akhir = self.f1 if tahan is None else tahan
        for j in self._rentang(a, akhir):
            t = halus((j - self.i(a)) / max(1, self.i(b) - self.i(a)))
            self.bahu_x[sisi, j] = bx0 + (R(bahu_x) - bx0) * t
            self.bahu_y[sisi, j] = by0 + (R(bahu_y) - by0) * t
            self.siku[sisi, j] = s0 + (R(siku) - s0) * t

    def hidup(self, seed=0, kuat=1.0):
        """Napas dan goyang kepala kecil terus-menerus, supaya tokoh tidak membeku."""
        rnd = random.Random(seed); p1, p2, p3 = rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)
        self.napas = np.zeros(len(self.x))
        for j in range(len(self.x)):
            t = (self.f0 + j) / 30.0
            self.napas[j] = 0.012 * math.sin(2 * math.pi * t / 3.4 + p1)
            self.kep_z[j] += R(2.5 * kuat) * math.sin(2 * math.pi * t / 4.1 + p2)
            self.kep_x[j] += R(1.5 * kuat) * math.sin(2 * math.pi * t / 2.9 + p3)
            self.kep_y[j] += R(1.2 * kuat) * math.sin(2 * math.pi * t / 5.3 + p1)
            self.geser[j] += 0.008 * kuat * math.sin(2 * math.pi * t / 6.2 + p3)   # pindah tumpuan berat badan

    def tulis(self):
        r = self.r; sk = r.root.scale.z
        if not hasattr(self, "napas"): self.napas = np.zeros(len(self.x))
        for j in range(len(self.x)):
            f = self.f0 + j; d = self.duduk[j]
            _k(r.root, "location", f, (self.x[j], self.y[j], 0.0))
            _k(r.root, "rotation_euler", f, (0, 0, self.putar[j]))
            hip = (0.14 + 0.86) * (1 - d) + self.tinggi_duduk / sk * d + self.pz[j]
            _k(r.pinggul, "location", f, (self.geser[j] * (1 - d), 0, hip))
            _k(r.pinggul, "rotation_euler", f, (0, -self.geser[j] * 1.5 * (1 - d), 0))
            _k(r.atas, "rotation_euler", f, (self.badan_x[j] - R(3) * d, self.geser[j] * 1.5 * (1 - d), self.badan_z[j]))
            _k(r.atas, "scale", f, (1.0, 1.0, 1.0 + self.napas[j]))
            for s in (0, 1):
                _k(r.kaki[s], "rotation_euler", f, (self.kaki[s, j] * (1 - d) - R(90) * d, 0, 0))
                sx = -1 if s == 0 else 1
                _k(r.bahu[s], "rotation_euler", f, (self.bahu_x[s, j], sx * R(-4) + self.bahu_y[s, j] * (-sx), 0))
                _k(r.siku[s], "rotation_euler", f, (self.siku[s, j], 0, 0))
            _k(r.kepala, "rotation_euler", f, (self.kep_x[j], self.kep_y[j], self.kep_z[j]))

# ------------------------------------------------------------------ wajah
class Jadwal:
    """Ekspresi, kedip dan mulut per frame untuk satu tokoh."""
    def __init__(self, f0, f1, ekspresi="netral", seed=0):
        self.f0, self.f1 = f0, f1; n = f1 - f0 + 1
        self.eks = [ekspresi] * n; self.kedip = [False] * n; self.mulut = [None] * n
        rnd = random.Random(seed); f = f0 + rnd.randint(10, 40)
        while f < f1:
            for k in range(3):
                if f + k <= f1: self.kedip[f + k - f0] = True
            f += rnd.randint(70, 110)
    def ekspresi(self, f, nama):
        for j in range(f - self.f0, len(self.eks)): self.eks[j] = nama
    def kedip_di(self, f):
        for k in range(3):
            if 0 <= f + k - self.f0 < len(self.kedip): self.kedip[f + k - self.f0] = True
    def bicara(self, path_suara, f_mulai, teks, fps=30, maju=1):
        """Mulut dari suara + teks (waktu dari suara, vokal dari teks). Mengembalikan puncak suara untuk angguk."""
        import sinkron_kotak as SK
        s = SK.baca_suara(path_suara)
        keras = SK.keras(s, fps)
        bentuk = SK.jadwal_dari_teks(keras, teks)
        for i, b in enumerate(bentuk):
            f = f_mulai + i - maju
            if self.f0 <= f <= self.f1: self.mulut[f - self.f0] = b if b else None
        h = np.convolve(keras, np.ones(3) / 3, "same"); puncak = []; akhir = -99
        for i in range(1, len(h) - 1):
            if h[i] > 0.75 and h[i] >= h[i - 1] and h[i] >= h[i + 1] and i - akhir > 9:
                puncak.append(f_mulai + i); akhir = i
        return puncak, len(bentuk)
    def pasang(self, r, f):
        j = f - self.f0
        if 0 <= j < len(self.eks):
            m = self.mulut[j]
            if m == "buka": m = "buka"
            r.wajah(self.eks[j], kedip=self.kedip[j], mulut=m)
