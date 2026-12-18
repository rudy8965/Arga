"""Duduk dan berdiri halus untuk tokoh Arga (30 fps). File baru, dipakai bersama gerak_halus dan jalan_halus.

Memakai sendi pinggul dan lutut buatan jalan_halus (dibuat saat adegan dibangun, file tokoh tidak diubah).
Saat duduk: badan condong ke depan dulu, pinggul turun dan mundur sedikit, paha naik ke depan, lutut menekuk,
lalu badan tegak lagi. Berdiri kebalikannya. Paha sedikit memipih saat diduduki.

Contoh:
    g = GH.Gerak(t, 1, 300)
    j = JH.Jalan(g)                 # boleh tanpa berjalan, hanya untuk sendi kaki
    d = DH.Duduk(g, j, duduk_awal=True)
    d.berdiri(40)
    d.duduk(220)
    kursi_z = d.tinggi_kursi()      # tinggi permukaan kursi di dunia (meter), untuk membuat kursi
    ... lalu tanam: SH.Siku(g).tanam([j, d]) atau g.tanam(); j.tanam(); d.tanam()
"""
import math
from .gerak_halus import mulus, _linear
from . import jalan_halus as JH

PAHA = -75.0     # sudut paha saat duduk (negatif = ke depan)
PIPIH = 0.75     # tebal paha saat diduduki


class Duduk:
    def __init__(self, g, jalan=None, duduk_awal=False, condong=24.0, mundur=0.05):
        self.g, self.t, self.fps = g, g.t, g.fps
        self.j = jalan or JH.Jalan(g)
        self.kaki = self.j.kaki
        self.awal = 1.0 if duduk_awal else 0.0
        self.ubah = []  # (f, durasi, tujuan)
        self.condong, self.mundur = condong, mundur
        tk = self.t.pinggul.location.z
        L = tk * 0.55
        D = tk * 0.45 - 0.03
        self.tk = tk
        self.z_duduk = 0.03 + math.cos(math.radians(-PAHA)) * L + D
        bd = self.t.ukuran_badan[1]
        self.tebal_paha = bd * 0.8

    def duduk(self, f, durasi=None):
        d = durasi or int(1.0 * self.fps)
        self.ubah.append((f, d, 1.0))
        return f + d

    def berdiri(self, f, durasi=None):
        d = durasi or int(1.0 * self.fps)
        self.ubah.append((f, d, 0.0))
        return f + d

    def tinggi_kursi(self):
        """Tinggi permukaan kursi di dunia (meter) untuk tokoh ini."""
        s = self.t.akar.scale[2]
        return (self.z_duduk - 0.03 - self.tebal_paha / 2 * PIPIH) * s

    def maju_lutut(self):
        """Jarak lutut ke depan pinggul saat duduk (meter dunia), untuk menaruh kursi dan meja."""
        return math.sin(math.radians(-PAHA)) * self.tk * 0.55 * self.t.akar.scale[0]

    def _nilai(self, f):
        """(s, c): s = seberapa duduk (0..1), c = condong transisi (0..1, puncak di tengah)."""
        s = self.awal
        c = 0.0
        for fm, d, tujuan in sorted(self.ubah):
            if f < fm:
                break
            if f < fm + d:
                x = (f - fm) / d
                dari = s
                # pinggul turun sedikit terlambat dibanding condong (saat duduk), dan dulu (saat berdiri)
                if tujuan > dari:
                    y = mulus(max(0.0, (x - 0.15) / 0.85))
                else:
                    y = mulus(min(1.0, x / 0.85))
                s = dari + (tujuan - dari) * y
                c = math.sin(math.pi * x) ** 1.5
            else:
                s = tujuan
        return s, c

    def tanam(self):
        """Tambahkan duduk/berdiri ke kunci yang sudah ditulis (setelah g.tanam() dan Jalan.tanam())."""
        t, g = self.t, self.g
        drop = self.tk - self.z_duduk
        paha_ob = {k: [c for c in sendi.children if "_paha_" in c.name] for k, (sendi, lutut) in self.kaki.items()}
        for f in range(g.f0, g.f1 + 1):
            s, c = self._nilai(f)
            # pinggul
            for i, v in ((2, -drop * s), (1, self.mundur * s)):
                t.pinggul.location[i] = JH._nilai(t.pinggul, "location", i, f) + v
                t.pinggul.keyframe_insert("location", index=i, frame=f)
            # badan condong saat transisi, sedikit condong juga saat duduk; kepala mengimbangi
            for ob, v in ((t.badan, self.condong * c + 4.0 * s), (t.leher, -0.55 * self.condong * c - 2.0 * s)):
                ob.rotation_euler[0] = JH._nilai(ob, "rotation_euler", 0, f) + math.radians(v)
                ob.keyframe_insert("rotation_euler", index=0, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                sendi.rotation_euler[0] = JH._nilai(sendi, "rotation_euler", 0, f) + math.radians(PAHA * s)
                lutut.rotation_euler[0] = JH._nilai(lutut, "rotation_euler", 0, f) + math.radians(-PAHA * s)
                sendi.keyframe_insert("rotation_euler", index=0, frame=f)
                lutut.keyframe_insert("rotation_euler", index=0, frame=f)
                for ob in paha_ob[kode]:
                    ob.scale[1] = 1.0 - (1.0 - PIPIH) * s
                    ob.keyframe_insert("scale", index=1, frame=f)
        for ob in [t.pinggul, t.badan, t.leher] + [o for p in self.kaki.values() for o in p] + \
                [o for v in paha_ob.values() for o in v]:
            _linear(ob)
        return self
