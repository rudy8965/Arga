"""Gerak jalan dengan langkah kaki untuk tokoh Arga (30 fps). File baru, dipakai bersama gerak_halus.

Tokoh dari arga/tokoh.py tidak punya sendi kaki, jadi saat adegan dibangun file ini menambah
sendi pinggul dan lutut (empty baru) dan memindahkan paha, betis dan sepatu ke sendi itu.
File tokoh tidak diubah; perubahan hanya terjadi di adegan yang sedang dibangun.

Langkah: paha berayun, lutut menekuk saat kaki diangkat, pinggul naik-turun dan sedikit
berputar, tangan berayun berlawanan dengan kaki. Kecepatan naik pelan di awal dan turun pelan
di akhir, jadi tokoh mulai dan berhenti tanpa sentakan, lalu kedua kaki kembali rapat.

Contoh:
    from arga import gerak_halus as GH, jalan_halus as JH
    g = GH.Gerak(t, 1, 150, acak=2)
    j = JH.Jalan(g)
    j.jalan(20, (1.5, 0.2))      # mulai frame 20 berjalan ke titik (x, y); tokoh menghadap arah jalan dulu
    g.tanam()
    j.tanam()                    # harus setelah g.tanam()
"""
import math
from .gerak_halus import mulus, durasi_putar, _linear
from . import bentuk as B


def _arah(dari, ke):
    """Sudut Z akar (derajat) supaya tokoh menghadap dari 'dari' ke 'ke'. Tokoh menghadap -Y saat 0."""
    dx, dy = ke[0] - dari[0], ke[1] - dari[1]
    return math.degrees(math.atan2(dx, -dy))


def _sudut_terdekat(sekarang, tujuan):
    d = (tujuan - sekarang + 180) % 360 - 180
    return sekarang + d


class Jalan:
    def __init__(self, g, langkah=0.46, panjang=0.22, ayun_paha=17.0, tekuk_lutut=32.0, ayun_tangan=16.0):
        """langkah = detik per langkah, panjang = panjang langkah (ukuran tokoh sebelum skala)."""
        self.g = g
        self.t = g.t
        self.fps = g.fps
        self.langkah, self.panjang = langkah, panjang
        self.ayun_paha, self.tekuk_lutut, self.ayun_tangan = ayun_paha, tekuk_lutut, ayun_tangan
        self.seg = []  # (f_mulai, f_selesai, dari, ke, profil_jarak per frame)
        self.kaki = self._siapkan_kaki()
        self._posisi = tuple(self.t.akar.location[:2])
        self._hadap = math.degrees(self.t.akar.rotation_euler[2])

    def _siapkan_kaki(self):
        t = self.t
        nama = t.nama
        bw = t.ukuran_badan[0]
        tk = t.pinggul.location.z
        kaki = {}
        for sisi, kode in ((-1, "L"), (1, "R")):
            paha = [c for c in t.pinggul.children if c.name.startswith(f"{nama}_paha_{sisi}")]
            bawah = [c for c in t.pinggul.children
                     if c.name.startswith(f"{nama}_betis_{sisi}") or c.name.startswith(f"{nama}_sepatu_{sisi}")]
            if not paha:  # sarung atau rok: kaki tidak terlihat, cukup pinggul yang bergerak
                continue
            pinggul_pos = (sisi * bw * 0.22, 0.0, -0.03)
            lutut_pos = (0.0, 0.0, -tk * 0.55)
            sendi = B.kosong(f"{nama}_sendi_pinggul_{kode}", pinggul_pos, t.pinggul, t.kol)
            lutut = B.kosong(f"{nama}_sendi_lutut_{kode}", lutut_pos, sendi, t.kol)
            for ob in paha:
                ob.parent = sendi
                ob.location = [a - b for a, b in zip(ob.location, pinggul_pos)]
            for ob in bawah:
                ob.parent = lutut
                ob.location = [a - b - c for a, b, c in zip(ob.location, pinggul_pos, lutut_pos)]
            kaki[kode] = (sendi, lutut)
        return kaki

    def jalan(self, f, ke, hadap_dulu=True):
        """Berjalan dari posisi terakhir ke titik ke=(x, y) mulai frame f. Mengembalikan frame tiba."""
        dari = self._posisi
        skala = self.t.akar.scale[0]
        jarak = math.dist(dari, ke) / skala
        if jarak < 1e-4:
            return f
        if hadap_dulu:
            arah = _sudut_terdekat(self._hadap, _arah(dari, ke))
            if abs(arah - self._hadap) > 8:
                d = durasi_putar(arah - self._hadap, self.fps)
                self.g.hadap(f, arah, d)
                f = f + int(d * 0.55)  # mulai melangkah sebelum putaran selesai
            self._hadap = arah
        # kecepatan: naik pelan, rata, turun pelan
        v = self.panjang / self.langkah  # per detik, ukuran tokoh
        naik = 0.4
        tot = jarak / v + naik  # lama total (detik) karena naik dan turun masing-masing setengah hilang
        n = max(2, int(round(tot * self.fps)))
        bobot = []
        for i in range(n + 1):
            s = i / self.fps
            w = min(1.0, mulus(s / naik), mulus((tot - s) / naik))
            bobot.append(w)
        kum = [0.0]
        for i in range(1, n + 1):
            kum.append(kum[-1] + (bobot[i - 1] + bobot[i]) / 2)
        profil = [k / kum[-1] * jarak for k in kum]  # jarak tempuh per frame (ukuran tokoh)
        self.seg.append((f, f + n, dari, ke, profil, bobot))
        self._posisi = ke
        return f + n

    def tanam(self):
        """Tambahkan langkah ke kunci yang sudah ditulis gerak_halus.tanam()."""
        t, g = self.t, self.g
        fa = min([s[0] for s in self.seg] + [g.f0])
        fb = g.f1
        kanal = {
            "pinggul": t.pinggul, "badan": t.badan, "bahu_L": t.bahu["L"], "bahu_R": t.bahu["R"], "akar": t.akar,
        }
        fase = 0.0
        seg_aktif = None
        for f in range(fa, fb + 1):
            seg = None
            for s in self.seg:
                if s[0] <= f <= s[1]:
                    seg = s
            # posisi akar
            pos = None
            kuat = 0.0
            if seg:
                f0, f1, dari, ke, profil, bobot = seg
                i = f - f0
                d = profil[i]
                tot = profil[-1]
                x = d / tot if tot else 1
                pos = (dari[0] + (ke[0] - dari[0]) * x, dari[1] + (ke[1] - dari[1]) * x)
                if seg is not seg_aktif:
                    seg_aktif = seg
                    fase = 0.0
                    d_lalu = 0.0
                fase = math.pi * d / self.panjang
                kuat = bobot[i]
            else:
                lalu = [s for s in self.seg if s[1] < f]
                if lalu:
                    pos = max(lalu, key=lambda s: s[1])[3]
            # ayunan; setelah berhenti fase dibawa ke posisi kaki rapat oleh 'kuat' = 0
            sa = math.sin(fase)
            paha = self.ayun_paha * kuat * sa
            lut_L = self.tekuk_lutut * kuat * max(0.0, -math.cos(fase))
            lut_R = self.tekuk_lutut * kuat * max(0.0, math.cos(fase))
            tambah = {
                ("pinggul", "loc", 2): 0.014 * kuat * (math.cos(2 * fase)) * 0.5 - 0.004 * kuat,
                ("pinggul", "loc", 0): 0.008 * kuat * sa,
                ("pinggul", "rot", 2): 5.0 * kuat * sa,
                ("pinggul", "rot", 1): -1.5 * kuat * sa,
                ("badan", "rot", 2): -6.0 * kuat * sa,
                ("badan", "rot", 0): 3.0 * kuat,  # sedikit condong ke depan saat berjalan
                ("bahu_L", "rot", 0): -self.ayun_tangan * kuat * sa,
                ("bahu_R", "rot", 0): self.ayun_tangan * kuat * sa,
            }
            for (n, jenis, i), v in tambah.items():
                ob = kanal[n]
                if jenis == "loc":
                    nilai = _nilai(ob, "location", i, f) + v
                    ob.location[i] = nilai
                    ob.keyframe_insert("location", index=i, frame=f)
                else:
                    nilai = _nilai(ob, "rotation_euler", i, f) + math.radians(v)
                    ob.rotation_euler[i] = nilai
                    ob.keyframe_insert("rotation_euler", index=i, frame=f)
            if pos is not None:
                for i in (0, 1):
                    t.akar.location[i] = pos[i]
                    t.akar.keyframe_insert("location", index=i, frame=f)
            for kode, (sendi, lutut) in self.kaki.items():
                arah = 1 if kode == "L" else -1
                sendi.rotation_euler[0] = math.radians(arah * paha)
                lutut.rotation_euler[0] = math.radians(lut_L if kode == "L" else lut_R)
                sendi.keyframe_insert("rotation_euler", index=0, frame=f)
                lutut.keyframe_insert("rotation_euler", index=0, frame=f)
        for ob in list(kanal.values()) + [o for p in self.kaki.values() for o in p]:
            _linear(ob)
        return self


def _nilai(ob, jalur, i, f):
    """Nilai kunci yang sudah ada pada frame f (dari gerak_halus), atau nilai sekarang kalau belum ada."""
    from .gerak import _fcurves
    for fc in _fcurves(ob):
        if fc.data_path == jalur and fc.array_index == i:
            return fc.evaluate(f)
    return getattr(ob, jalur)[i]
