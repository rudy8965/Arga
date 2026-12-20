"""Kamera lebih hidup untuk video Arga (file baru, 20 Des 2026), dipakai bersama R.Kamera dan GH.KameraHalus.

Yang ditambahkan, gaya video acuan 3D balok:
- fokus pindah (rack focus): latar dan tokoh lain buram, lalu titik fokus berpindah pelan dari satu tokoh ke tokoh
  lain saat giliran bicara berganti. Jarak fokus dihitung tiap frame ke wajah tokoh yang dituju, jadi tetap tajam
  walaupun tokoh atau kamera bergerak;
- dorong cepat (punch-in): lensa memanjang cepat beberapa frame untuk menegaskan reaksi, lalu ditahan;
- kejut kecil: goyang singkat saat ada kejadian (gol, kaget, benda jatuh);
- potongan reaksi: rencana shot yang memotong ke wajah pendengar sebentar menjelang akhir kalimat pembicara,
  lalu kembali, seperti serial keluarga pendek.

arga/render.py dan arga/gerak_halus.py tidak diubah.

Contoh:
    k = R.Kamera("k_dua", lokasi, sasaran, lensa=50, fstop=1.6)
    kh = KH.KameraHidup(k)
    kh.fokus(1, KH.wajah(arga))               # fokus ke wajah Arga sejak awal
    kh.fokus(96, KH.wajah(nayla), durasi=14)  # pindah ke Kak Nayla mulai frame 96, 14 frame
    kh.dorong(150, 85, durasi=6)              # lensa 85 mm cepat
    kh.kejut(150, kuat=0.01, durasi=10)
    kh.tanam(1, 330)

    rencana = KH.rencana_reaksi([(f0, f1, "arga"), (f2, f3, "nayla")], {"arga": k_arga, "nayla": k_nayla},
                                umum=k_dua, f_awal=1, f_akhir=330)
    KH.pasang_potongan(sc, rencana)
"""
import math
import random
import bpy
from mathutils import Vector
from .gerak_halus import mulus, _linear


def wajah(tokoh, geser=(0, 0, 0)):
    """f -> titik wajah tokoh di dunia (di antara mata dan mulut), untuk fokus atau sasaran kamera."""
    kw, kd, kh = tokoh.ukuran_kepala
    lokal = Vector(getattr(tokoh, "titik_mata", (0, -kd / 2, kh / 2 + 0.02))) + Vector((0, 0, -0.04)) + Vector(geser)

    def f_(f):
        return tokoh.kepala.matrix_world @ lokal
    return f_


class KameraHidup:
    def __init__(self, kam, acak=0):
        self.k = kam
        self.cam = kam.ob.data
        self.fokus_seg = []   # (f, durasi, sasaran)
        self.lensa_seg = []   # (f, durasi, lensa)
        self.kejutan = []     # (f, kuat, durasi)
        self.rnd = random.Random(acak * 13 + 1)

    def fokus(self, f, sasaran, durasi=12):
        """Titik fokus berpindah ke sasaran (titik, objek, atau fungsi f -> titik) mulai frame f."""
        self.fokus_seg.append((f, max(1, durasi), sasaran))
        self.fokus_seg.sort(key=lambda s: s[0])
        return self

    def dorong(self, f, lensa, durasi=6):
        self.lensa_seg.append((f, max(1, durasi), lensa))
        self.lensa_seg.sort(key=lambda s: s[0])
        return self

    def kejut(self, f, kuat=0.008, durasi=10):
        self.kejutan.append((f, kuat, durasi))
        return self

    @staticmethod
    def _titik(sasaran, f):
        if callable(sasaran):
            return Vector(sasaran(f))
        if hasattr(sasaran, "matrix_world"):
            return sasaran.matrix_world.translation.copy()
        return Vector(sasaran)

    def tanam(self, f0, f1):
        """Tulis jarak fokus (dan lensa, dan kejut) tiap frame. Panggil setelah semua gerak tokoh dan kamera ditanam."""
        sc = bpy.context.scene
        f_lama = sc.frame_current
        cam = self.cam
        if self.fokus_seg:
            cam.dof.use_dof = True
            cam.dof.focus_object = None
        lensa0 = cam.lens
        dasar_lok = {}
        if self.kejutan:
            from .gerak import _fcurves
            for f in range(f0, f1 + 1):
                dasar_lok[f] = [fc.evaluate(f) for fc in sorted(
                    [fc for fc in _fcurves(self.k.ob) if fc.data_path == "location"], key=lambda c: c.array_index)] or None
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            pos = self.k.ob.matrix_world.translation
            if self.fokus_seg:
                # jarak ke sasaran lama dan baru dicampur selama perpindahan
                d = None
                for fs, dur, sas in self.fokus_seg:
                    if f < fs:
                        break
                    jarak_baru = (self._titik(sas, f) - pos).length
                    d = jarak_baru if d is None else d + (jarak_baru - d) * mulus((f - fs) / dur)
                if d is None:
                    d = (self._titik(self.fokus_seg[0][2], f) - pos).length
                cam.dof.focus_distance = max(0.1, d)
                cam.dof.keyframe_insert("focus_distance", frame=f)
            if self.lensa_seg:
                v = lensa0
                for fs, dur, ln in self.lensa_seg:
                    if f < fs:
                        break
                    v = v + (ln - v) * _cepat((f - fs) / dur)
                cam.lens = v
                cam.keyframe_insert("lens", frame=f)
            if self.kejutan and dasar_lok.get(f):
                dx = dy = dz = 0.0
                for fk, kuat, dur in self.kejutan:
                    x = (f - fk) / dur
                    if 0 <= x <= 1:
                        a = kuat * (1 - x) ** 2
                        dx += a * math.sin(f * 2.9 + fk)
                        dz += a * math.sin(f * 3.7 + 1.3 * fk)
                        dy += a * 0.4 * math.sin(f * 2.3)
                lok = dasar_lok[f]
                self.k.ob.location = (lok[0] + dx, lok[1] + dy, lok[2] + dz)
                self.k.ob.keyframe_insert("location", frame=f)
        _linear(cam)
        if self.kejutan:
            _linear(self.k.ob)
        sc.frame_set(f_lama)
        return self


def _cepat(x):
    """Gerak cepat di awal lalu melambat (untuk dorong lensa)."""
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def rencana_reaksi(kalimat, kamera_tokoh, umum=None, f_awal=1, f_akhir=None, lama_reaksi=16, sebelum_akhir=12,
                   minimal=36, pendengar=None):
    """Susun potongan shot: tiap kalimat dibuka di kamera pembicara; kalimat yang cukup panjang dipotong ke wajah
    pendengar sebentar menjelang akhir kalimat (reaksi), lalu kembali ke pembicara atau kamera umum.
    kalimat = [(f0, f1, nama_pembicara)], kamera_tokoh = {nama: R.Kamera}. Mengembalikan [(frame, kamera)]."""
    hasil = [(f_awal, umum or kamera_tokoh[kalimat[0][2]])]
    nama_semua = list(kamera_tokoh)
    for f0, f1, siapa in kalimat:
        hasil.append((f0, kamera_tokoh[siapa]))
        lain = pendengar.get(siapa) if pendengar else next((n for n in nama_semua if n != siapa), None)
        if lain and f1 - f0 >= minimal:
            r0 = max(f0 + 12, f1 - sebelum_akhir - lama_reaksi)
            hasil.append((r0, kamera_tokoh[lain]))
            hasil.append((min(f1, r0 + lama_reaksi), kamera_tokoh[siapa]))
    hasil.sort(key=lambda x: x[0])
    rapi = []
    for f, k in hasil:
        if rapi and rapi[-1][0] == f:
            rapi[-1] = (f, k)
        elif not rapi or rapi[-1][1] is not k:
            rapi.append((f, k))
    return rapi


def pasang_potongan(sc, rencana):
    """Tulis rencana [(frame, R.Kamera)] sebagai penanda kamera di timeline."""
    for f, k in rencana:
        m = sc.timeline_markers.new(f"{k.ob.name}_{f}", frame=f)
        m.camera = k.ob
        if f <= sc.frame_start:
            sc.camera = k.ob
    return rencana
