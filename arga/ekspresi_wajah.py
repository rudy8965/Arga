"""Ekspresi wajah hidup untuk tokoh Arga (file baru, 20 Des 2026). Dipakai bersama tokoh/wajah_hidup.py
(lapisan mata, alis dan mulut baru) dan arga/mulut_sinkron.py (mulut bicara sinkron VO).

Yang diatur per frame:
- mata: bentuk (buka, senang, kaget, sipit, sedih, curiga) dan kedip dengan kelopak setengah di awal dan akhir;
  kedip otomatis tiap 2 sampai 5 detik, kadang dua kali berturut-turut, dan saat tokoh menoleh jauh;
- lirikan: bola mata bergeser pelan ke kiri, kanan, atas atau bawah (bukan gambar lompat), lalu kembali;
- alis: bentuk (biasa, naik, marah, sedih, curiga) dan tinggi alis yang bisa naik turun halus, ikut terangkat
  sedikit pada suku kata yang paling keras saat bicara;
- mulut: bentuk bicara dari mulut_sinkron selama kalimat terdengar, lalu kembali ke mulut emosi
  (senyum, cemberut, tawa, miring, gelombang).

Lapisan wajah lama (keluarga_cerah) disembunyikan di adegan ini saja; filenya tidak diubah.

Contoh:
    WH.pasang(arga, folder)
    e = EW.Ekspresi(arga, 1, 330, acak=2)
    e.emosi(1, "netral")
    e.lirik(20, 0.8, 0, durasi=6)          # melirik ke arah +X kepala (kiri tokoh = kanan layar saat menghadap kamera)
    e.bicara(ucapan)                        # dari mulut_sinkron.Ucapan
    e.emosi(110, "kaget"); e.emosi(130, "tawa")
    e.kedip_otomatis()
    e.tanam()
"""
import math
import random
import bpy
from .gerak_halus import mulus, _linear
from . import bentuk as B

# emosi: (mata, alis, mulut saat diam, tinggi alis -1..1)
EMOSI = {
    "netral": ("buka", "biasa", "diam", 0.0),
    "ramah": ("buka", "biasa", "senyum", 0.15),
    "senang": ("senang", "naik", "senyum", 0.3),
    "tawa": ("senang", "naik", "tawa", 0.45),
    "kaget": ("kaget", "naik", "kaget", 1.0),
    "marah": ("sipit", "marah", "cemberut", -0.35),
    "kesal": ("sipit", "marah", "miring", -0.2),
    "sedih": ("sedih", "sedih", "cemberut", 0.1),
    "curiga": ("curiga", "curiga", "miring", 0.0),
    "khawatir": ("buka", "sedih", "gelombang", 0.25),
    "bingung": ("buka", "curiga", "gelombang", 0.2),
}
TANPA_KEDIP = {"senang", "tutup"}
GESER_ALIS = 0.014      # meter (ukuran tokoh) per satu satuan tinggi alis
GESER_MATA = (0.0085, 0.006)  # meter per satu satuan lirikan (x, z)


class Ekspresi:
    def __init__(self, t, f0, f1, acak=0, fps=30):
        if not hasattr(t, "wajah_hidup"):
            raise ValueError(f"{t.nama}: panggil tokoh.wajah_hidup.pasang(t, folder) dulu")
        self.t, self.f0, self.f1, self.fps = t, f0, f1, fps
        self.rnd = random.Random(acak * 7 + 3)
        self.L = t.wajah_hidup
        self.emosi_seg = [(f0, "netral", 1)]
        self.alis_seg = []       # (f, durasi, nilai tambahan)
        self.lirik_seg = []      # (f, durasi, x, y)
        self.kedipan = set()
        self.ucapan = []
        self.kuat_bicara = {}
        self.pusat_mata = self._pusat("mata")
        self.pusat_alis = self._pusat("alis")

    def _pusat(self, jenis):
        """Empty baru di kepala sebagai induk lapisan mata atau alis, supaya bisa digeser halus."""
        t = self.t
        e = bpy.data.objects.get(f"{t.nama}_pusat_{jenis}")
        if e is None:
            e = B.kosong(f"{t.nama}_pusat_{jenis}", (0, 0, 0), t.kepala, t.kol_tg)
            for ob in self.L[jenis].values():
                m = ob.matrix_local.copy()
                ob.parent = e
                ob.matrix_parent_inverse.identity()
                ob.matrix_local = m
        return e

    # ---- jadwal
    def emosi(self, f, nama, durasi=None):
        """Ganti emosi mulai frame f. Bentuk mata, alis dan mulut berganti, tinggi alis bergerak halus."""
        if nama not in EMOSI:
            raise ValueError(f"emosi tidak dikenal: {nama}")
        self.emosi_seg.append((f, nama, durasi or int(0.25 * self.fps)))
        self.emosi_seg.sort(key=lambda s: s[0])
        return self

    def alis(self, f, naik, durasi=None):
        """Tinggi alis tambahan (-1 turun, 1 naik penuh) mulai frame f, bertahan sampai diubah lagi."""
        self.alis_seg.append((f, durasi or int(0.2 * self.fps), naik))
        self.alis_seg.sort(key=lambda s: s[0])
        return self

    def lirik(self, f, x=0.0, y=0.0, durasi=None, tahan=None):
        """Mata bergeser ke (x, y), -1..1. tahan = sekian frame lalu kembali ke tengah."""
        d = durasi or int(0.18 * self.fps)
        self.lirik_seg.append((f, d, x, y))
        if tahan is not None:
            self.lirik_seg.append((f + d + tahan, d, 0.0, 0.0))
        self.lirik_seg.sort(key=lambda s: s[0])
        # lirikan jauh sering disertai kedip
        if abs(x) > 0.6 and self.rnd.random() < 0.5:
            self.kedip(f)
        return self

    def kedip(self, f):
        self.kedipan.add(int(f))
        return self

    def kedip_otomatis(self, jarak=(2.2, 4.8), dua_kali=0.2):
        f = self.f0 + self.rnd.randint(8, int(1.5 * self.fps))
        while f < self.f1 - 5:
            self.kedip(f)
            if self.rnd.random() < dua_kali:
                self.kedip(f + 6)
            f += int(self.rnd.uniform(*jarak) * self.fps)
        # kedip dari gerak_halus (saat menoleh jauh)
        for fr, k in getattr(self.t, "jadwal_mata", {}).items():
            if k == "tutup" and self.f0 <= fr <= self.f1:
                self.kedip(fr)
        return self

    def bicara(self, ucapan, kuat=1.0, alis=True):
        """Mulut ikut ucapan (mulut_sinkron.Ucapan). Alis terangkat sedikit pada suku kata paling keras."""
        self.ucapan.append(ucapan.jadwal(self.fps))
        if alis:
            for f in ucapan.tekanan(self.fps):
                self.kuat_bicara[f] = 0.35 * kuat
        return self

    # ---- hitung per frame
    def _emosi_pada(self, f):
        aktif = self.emosi_seg[0]
        for s in self.emosi_seg:
            if s[0] <= f:
                aktif = s
        return aktif

    def _alis_tinggi(self, f):
        # dasar dari emosi, berpindah halus
        v = EMOSI[self.emosi_seg[0][1]][3]
        for fs, nama, d in self.emosi_seg:
            if f < fs:
                break
            tujuan = EMOSI[nama][3]
            v = v + (tujuan - v) * mulus((f - fs) / max(1, d))
        tambah = 0.0
        for fs, d, nilai in self.alis_seg:
            if f < fs:
                break
            tambah = tambah + (nilai - tambah) * mulus((f - fs) / max(1, d))
        aksen = 0.0
        for fa, k in self.kuat_bicara.items():
            x = (f - fa + 3) / 9.0
            if 0 <= x <= 1:
                aksen = max(aksen, k * math.sin(math.pi * x) ** 2)
        return v + tambah + aksen

    def _lirik_pada(self, f):
        x = y = 0.0
        for fs, d, tx, ty in self.lirik_seg:
            if f < fs:
                break
            w = mulus((f - fs) / max(1, d))
            x, y = x + (tx - x) * w, y + (ty - y) * w
        return x, y

    def _mulut_pada(self, f, mulut_emosi):
        for jad in self.ucapan:
            if jad and jad[0][0] <= f < jad[-1][0]:
                b = jad[0][1]
                for fr, bb in jad:
                    if fr <= f:
                        b = bb
                return mulut_emosi if b == "diam" else b
        return mulut_emosi

    def _mata_pada(self, f, mata_emosi):
        if mata_emosi in TANPA_KEDIP:
            return mata_emosi
        for fk in self.kedipan:
            x = f - fk
            if x == 0 or x == 3:
                return "setengah"
            if x in (1, 2):
                return "tutup"
        return mata_emosi

    # ---- tulis kunci
    def tanam(self):
        t = self.t
        # lapisan wajah lama disembunyikan sepanjang adegan
        lama = list(t.lapis_mata.values()) + list(t.lapis_mulut.values())
        for ob in lama:
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=self.f0)
        keadaan = {"mata": [], "alis": [], "mulut": []}
        for f in range(self.f0, self.f1 + 1):
            _, nama, _ = self._emosi_pada(f)
            m, a, mu, _ = EMOSI[nama]
            keadaan["mata"].append((f, self._mata_pada(f, m)))
            keadaan["alis"].append((f, a))
            keadaan["mulut"].append((f, self._mulut_pada(f, mu)))
            lx, ly = self._lirik_pada(f)
            self.pusat_mata.location = (lx * GESER_MATA[0], 0.0, ly * GESER_MATA[1])
            self.pusat_mata.keyframe_insert("location", frame=f)
            self.pusat_alis.location = (lx * GESER_MATA[0] * 0.3, 0.0, self._alis_tinggi(f) * GESER_ALIS + ly * GESER_MATA[1] * 0.4)
            self.pusat_alis.keyframe_insert("location", frame=f)
        _linear(self.pusat_mata)
        _linear(self.pusat_alis)
        for jenis, daftar in keadaan.items():
            lapis = self.L[jenis]
            lalu = None
            for f, k in daftar:
                if k != lalu:
                    if k not in lapis:
                        raise ValueError(f"{t.nama}: lapisan {jenis} '{k}' tidak ada")
                    for nama_l, ob in lapis.items():
                        ob.hide_render = nama_l != k
                        ob.keyframe_insert("hide_render", frame=f)
                    lalu = k
        from .gerak import _fcurves
        for jenis in self.L.values():
            for ob in jenis.values():
                for fc in _fcurves(ob):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
        return self
