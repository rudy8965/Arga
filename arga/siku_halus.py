"""Siku tangan, meraih titik dan memegang benda untuk tokoh Arga (30 fps). File baru, dipakai bersama gerak_halus.

Tokoh dari arga/tokoh.py punya lengan lurus tanpa siku. Saat adegan dibangun, file ini menambah sendi siku
(empty baru) di tiap bahu dan memindahkan lengan bawah, tangan dan jempol ke sendi itu. Untuk lengan panjang
(Bunda, Kak Nayla) lengan baju dipotong di siku dan bagian bawahnya diganti potongan baru berbahan sama, jadi
saat lurus tampilannya sama seperti semula. File tokoh tidak diubah.

Siku(g)
    .tekuk(f, sisi, derajat, durasi)        siku menekuk tanpa sasaran (derajat positif = lengan bawah ke depan)
    .raih(f, sisi, sasaran, datang, tahan, pergi)
        tangan menuju titik dunia (x, y, z) atau fungsi f -> titik (misalnya mulut, panci yang diaduk).
        Bahu dan siku dihitung dengan dua ruas (lengan atas dan lengan bawah), lalu dicampur mulus dengan
        gerak biasa di awal dan akhir. pergi=None: tahan sampai raihan berikutnya di tangan yang sama.
    .tanam(lainnya=[j, d])                  menulis semua kunci. Menggantikan g.tanam(): dipanggil sekali,
        lalu jangan panggil g.tanam() atau tanam() lain lagi.

Pegang(benda, tokoh, sisi)
    .ambil(f) / .taruh(f, tujuan) / .genggam_dari_awal(geser)
    .tanam(f0, f1)  dipanggil setelah Siku.tanam(); posisi benda dihitung dari tangan tiap frame.
"""
import math
import bpy
from mathutils import Matrix, Vector
from .gerak_halus import mulus, durasi_putar, _linear, _Jalur
from . import bentuk as B

ATAS = 0.15        # bahu ke siku (ukuran tokoh sebelum skala)
SIKU_DIAM = 8.0    # siku sedikit menekuk saat santai, seperti video contoh


class Siku:
    def __init__(self, g):
        self.g, self.t, self.fps = g, g.t, g.fps
        self.siku = {}
        self.bawah = {}
        self._siapkan()
        self.jalur = {k: _Jalur(SIKU_DIAM) for k in self.siku}
        self.raihan = {k: [] for k in self.siku}

    # ---- membangun sendi ----
    def _siapkan(self):
        t = self.t
        n = t.nama
        for kode, bahu in t.bahu.items():
            sisi = -1 if kode == "L" else 1
            siku = B.kosong(f"{n}_siku_{kode}", (0.0, 0.0, -ATAS), bahu, t.kol)
            anak = [c for c in bahu.children if c.name.startswith((f"{n}_lengan_{kode}", f"{n}_tangan_{kode}", f"{n}_jempol_{kode}"))]
            for ob in anak:
                ob.parent = siku
                ob.location = (ob.location[0], ob.location[1], ob.location[2] + ATAS)
            baju = bpy.data.objects.get(f"{n}_lengan_baju_{kode}")
            bahan = baju.active_material if baju else None
            tinggi = 0.0
            if baju:
                zs = [v.co.z for v in baju.data.vertices]
                tinggi = max(zs) - min(zs)
            if baju and tinggi > 0.22:
                # lengan panjang: potong di siku, bagian bawah jadi potongan baru di bawah siku
                atas = baju.location.z + tinggi / 2
                bawah = atas - tinggi
                pjg_atas = atas - (-ATAS) + 0.02
                baju.scale.z = pjg_atas / tinggi
                baju.location.z = atas - pjg_atas / 2
                pjg_bawah = (-ATAS) - bawah
                B.kotak(f"{n}_lengan_baju_bawah_{kode}", (0.145, 0.145, pjg_bawah + 0.03), (0, 0, -pjg_bawah / 2 + 0.01), 0.05,
                        bahan=bahan, induk=siku, koleksi=t.kol)
                B.bola(f"{n}_sendi_siku_{kode}", 0.072, (0, 0, 0), (1, 1, 1), bahan, siku, t.kol)
            else:
                kulit = t.bahan_kulit
                B.bola(f"{n}_sendi_siku_{kode}", 0.056, (0, 0, 0.005), (1, 1, 1), kulit, siku, t.kol)
            self.siku[kode] = siku

    # ---- jadwal ----
    def tekuk(self, f, sisi, derajat, durasi=None):
        j = self.jalur[sisi]
        d = durasi or durasi_putar(abs(derajat - j.nilai(f)) * 1.2, self.fps)
        j.ke(f, d, derajat)
        return f + d

    def raih(self, f, sisi, sasaran, datang=None, tahan=None, pergi=None, maju=0.0):
        """Tangan menuju sasaran mulai frame f. datang/pergi dalam frame. maju = geser sasaran ke arah depan tokoh."""
        datang = datang or int(0.6 * self.fps)
        self.raihan[sisi].append({"f": f, "datang": datang, "tahan": tahan, "pergi": pergi, "sasaran": sasaran, "maju": maju})
        self.raihan[sisi].sort(key=lambda r: r["f"])
        return f + datang

    # ---- hitungan dua ruas ----
    def _ik(self, kode, titik_dunia):
        """Sudut bahu (x, z) dan siku (derajat) supaya pusat tangan berada di titik_dunia."""
        t = self.t
        bahu = t.bahu[kode]
        induk = bahu.parent.matrix_world  # badan
        p = induk.inverted() @ Vector(titik_dunia)
        d = p - Vector(bahu.location)
        tangan = [c for c in self.siku[kode].children if c.name.startswith(f"{t.nama}_tangan_{kode}")][0]
        L2 = abs(tangan.location.z)
        L1 = ATAS
        r = max(0.06, min(L1 + L2 - 0.004, d.length))
        cos_e = (L1 * L1 + L2 * L2 - r * r) / (2 * L1 * L2)
        tekuk = math.pi - math.acos(max(-1.0, min(1.0, cos_e)))
        # posisi tangan di ruang bahu sebelum bahu diputar (siku menekuk ke depan = -Y)
        hy = -L2 * math.sin(tekuk)
        hz = -L1 - L2 * math.cos(tekuk)
        dz = max(-r, min(r, d.z * r / max(1e-6, d.length)))
        dx, dy = d.x * r / max(1e-6, d.length), d.y * r / max(1e-6, d.length)
        phi = math.atan2(hy, hz)
        best = None
        for tanda in (1, -1):
            a = phi + tanda * math.acos(max(-1.0, min(1.0, dz / r)))
            y1 = hy * math.cos(a) - hz * math.sin(a)
            if abs(y1) < 1e-6:
                continue
            gz = math.atan2(-dx / y1, dy / y1)
            nilai = abs(gz) + abs(a) * 0.3
            if best is None or nilai < best[0]:
                best = (nilai, a, gz)
        _, a, gz = best
        return math.degrees(a), math.degrees(gz), math.degrees(tekuk)

    # ---- tulis ----
    def _jendela(self, kode):
        """Bobot tiap raihan per frame: naik saat datang, 1 saat tahan, turun saat pergi."""
        daftar = self.raihan[kode]
        out = []
        for i, r in enumerate(daftar):
            mulai = r["f"]
            penuh = mulai + r["datang"]
            if r["pergi"] is None:
                if i + 1 < len(daftar):
                    nx = daftar[i + 1]
                    habis = nx["f"] + nx["datang"]
                    akhir = habis
                else:
                    akhir = habis = self.g.f1 + 1
                lepas = akhir
            else:
                lepas = penuh + (r["tahan"] or 0)
                akhir = lepas + r["pergi"]
            out.append((r, mulai, penuh, lepas, akhir))
        return out

    def _bobot(self, f, mulai, penuh, lepas, akhir):
        if f < mulai or f > akhir:
            return 0.0
        if f < penuh:
            return mulus((f - mulai) / max(1, penuh - mulai))
        if f <= lepas:
            return 1.0
        return 1.0 - mulus((f - lepas) / max(1, akhir - lepas))

    def tanam(self, lainnya=()):
        g, t = self.g, self.t
        sc = bpy.context.scene
        # tahap 1: gerak tubuh tanpa raihan, supaya posisi badan tiap frame diketahui
        g.tanam()
        for x in lainnya:
            x.tanam()
        jendela = {k: self._jendela(k) for k in self.siku}
        perlu = sorted({f for k in jendela for (r, m, p, l, a) in jendela[k] for f in range(m, a + 1)
                        if g.f0 <= f <= g.f1})
        hasil = {}
        f_lama = sc.frame_current
        for f in perlu:
            sc.frame_set(f)
            for k, daftar in jendela.items():
                for idx, (r, m, p, l, a) in enumerate(daftar):
                    if m <= f <= a:
                        sas = r["sasaran"](f) if callable(r["sasaran"]) else r["sasaran"]
                        sas = Vector(sas)
                        if r["maju"]:
                            depan = (t.akar.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
                            sas = sas + depan * r["maju"]
                        hasil[(k, idx, f)] = self._ik(k, sas)
        # tahap 2: tulis ulang gerak tubuh, lalu timpa bahu dan siku dengan raihan yang dicampur
        g.tanam()
        for x in lainnya:
            x.tanam()
        from .gerak_halus import _Pegas
        for k, bahu in t.bahu.items():
            siku = self.siku[k]
            pegas = [_Pegas(2.4, 0.6, self.fps) for _ in range(3)]
            for f in range(g.f0, g.f1 + 1):
                rot = [math.degrees(v) for v in _nilai(bahu, "rotation_euler", f)]
                tek = self.jalur[k].nilai(f)
                aktif = False
                for idx, (r, m, p, l, a) in enumerate(jendela[k]):
                    w = self._bobot(f, m, p, l, a)
                    if w <= 0 or (k, idx, f) not in hasil:
                        continue
                    ax, gz, te = hasil[(k, idx, f)]
                    sasaran = (ax, 0.0, gz)
                    rot = [v + (s - v) * w for v, s in zip(rot, sasaran)]
                    tek = tek + (te - tek) * w
                    aktif = True
                if aktif:
                    # sedikit lentur supaya tangan tidak berhenti kaku di titik
                    rot = [pg.langkah(v) for pg, v in zip(pegas, rot)]
                else:
                    for pg, v in zip(pegas, rot):
                        pg.x, pg.v = v, 0.0
                bahu.rotation_euler = [math.radians(v) for v in rot]
                bahu.keyframe_insert("rotation_euler", frame=f)
                siku.rotation_euler = (math.radians(-tek), 0, 0)  # menekuk ke depan
                siku.keyframe_insert("rotation_euler", frame=f)
            _linear(bahu)
            _linear(siku)
        sc.frame_set(f_lama)
        return self


def _nilai(ob, jalur, f):
    from .gerak import _fcurves
    out = list(getattr(ob, jalur))
    for fc in _fcurves(ob):
        if fc.data_path == jalur:
            out[fc.array_index] = fc.evaluate(f)
    return out


class Pegang:
    """Benda ikut tangan. Posisi dihitung dari tangan tiap frame (setelah semua gerak ditulis)."""

    def __init__(self, benda, tokoh, sisi="R", ikut_putar=False):
        """ikut_putar: False = arah benda tetap, True = ikut putaran tangan, "hadap" = ikut arah tubuh tokoh."""
        self.b, self.t, self.sisi, self.ikut_putar = benda, tokoh, sisi, ikut_putar
        self.tangan = bpy.data.objects[f"{tokoh.nama}_tangan_{sisi}"]
        self.acara = []  # ("ambil", f) / ("taruh", f, tujuan, durasi) / ("awal", geser_lokal)
        self.miring = _Jalur(0.0)

    def genggam_dari_awal(self, geser=(0, -0.06, 0), putar=(0, 0, 0)):
        """Sudah dipegang sejak awal. geser/putar dalam ruang tangan (ukuran tokoh)."""
        self.acara.append(("awal", Matrix.Translation(Vector(geser)) @ _euler(putar)))

    def ambil(self, f):
        self.acara.append(("ambil", f))

    def taruh(self, f, tujuan=None, durasi=5):
        self.acara.append(("taruh", f, tujuan, durasi))

    def tenggak(self, f, derajat, durasi):
        """Benda dimiringkan (misalnya minum dari gelas), lalu tetap miring sampai tenggak berikutnya."""
        self.miring.ke(f, durasi, derajat)

    def tanam(self, f0, f1):
        sc = bpy.context.scene
        b = self.b
        b.animation_data_clear()
        f_lama = sc.frame_current
        sc.frame_set(f0)
        awal = b.matrix_world.copy()
        pegang = None   # matriks benda di ruang tangan, atau None kalau tidak dipegang
        diam = awal
        rot_tetap = awal.to_quaternion()
        taruh_aktif = None
        yaw0 = None
        geser_dunia = yaw_ambil = None
        acara = sorted([a for a in self.acara if a[0] != "awal"], key=lambda a: a[1])
        for a in self.acara:
            if a[0] == "awal":
                pegang = a[1]
        mats = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            H = self.tangan.matrix_world.copy()
            for a in acara:
                if a[1] == f:
                    if a[0] == "ambil":
                        pegang = H.inverted() @ diam
                        rot_tetap = diam.to_quaternion()
                        geser_dunia = diam.to_translation() - H.to_translation()
                        yaw_ambil = self.t.akar.matrix_world.to_quaternion()
                    elif a[0] == "taruh" and pegang is not None:
                        lepas = diam.copy()
                        if not self.ikut_putar:
                            lepas = Matrix.LocRotScale(lepas.to_translation(), rot_tetap, diam.to_scale())
                        taruh_aktif = (f, lepas, a[2], a[3])
                        pegang = None
                        geser_dunia = None
            if pegang is not None:
                M = H @ pegang
                if self.ikut_putar == "hadap" and geser_dunia is not None:
                    # benda tetap di sisi tangan yang sama menurut arah tubuh (tidak ikut lengan bawah berputar)
                    yaw = self.t.akar.matrix_world.to_quaternion()
                    q = yaw @ yaw_ambil.inverted()
                    pos = H.to_translation() + q @ geser_dunia
                    M = Matrix.LocRotScale(pos, q @ rot_tetap, awal.to_scale())
                elif self.ikut_putar == "hadap":
                    # arah benda ikut putaran badan tokoh (bukan tangan): tetap tegak, ikut menghadap
                    yaw = self.t.akar.matrix_world.to_quaternion()
                    if yaw0 is None:
                        yaw0 = yaw
                    q = yaw @ yaw0.inverted() @ rot_tetap
                    M = Matrix.LocRotScale(M.to_translation(), q, awal.to_scale())
                elif not self.ikut_putar:
                    M = Matrix.LocRotScale(M.to_translation(), rot_tetap, awal.to_scale())
                diam = M
            elif taruh_aktif:
                fs, lepas, tujuan, dur = taruh_aktif
                x = mulus((f - fs) / max(1, dur))
                tuj = Vector(tujuan) if tujuan is not None else lepas.to_translation()
                pos = lepas.to_translation().lerp(tuj, x)
                diam = Matrix.LocRotScale(pos, rot_tetap, awal.to_scale())
            m = self.miring.nilai(f)
            if m:
                diam_m = diam @ Matrix.Rotation(math.radians(m), 4, "X")
            else:
                diam_m = diam
            mats.append((f, diam_m.copy()))
        for f, M in mats:
            b.matrix_world = M
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
        _linear(b)
        sc.frame_set(f_lama)
        return self


def _euler(deg):
    from mathutils import Euler
    return Euler([math.radians(v) for v in deg], "XYZ").to_matrix().to_4x4()
