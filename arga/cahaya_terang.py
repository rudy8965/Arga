"""Cahaya terang dan latar terbaca (file baru, 24 Des 2026), supaya gambar setara video acuan 3D balok:
terang, warna lampu mendekati putih hangat (tidak oranye pekat), wajah selalu dapat cahaya isi lembut dari arah
kamera, dan latar tidak terlalu kabur.

Dipanggil di akhir bangun(), sesudah semua lampu, kamera dan penanda kamera (timeline marker) dibuat.
arga/render.py dan arga/cahaya_lembut.py tidak diubah. Tidak memakai handler Python, jadi aman disimpan
ke .blend untuk render cepat (scripts/siapkan_blend.py).

    from arga import cahaya_terang as CT
    CT.terapkan(sc)
    CT.terapkan(sc, eksposur=0.0, netral=0.5, fstop_min=4.0, isi=70)
    CT.terapkan(sc, hemat=False)        # pantulan cahaya seperti cahaya_lembut (lebih lambat)

hemat=True (bawaan, disetujui Xb 25 Des 2026): pantulan cahaya dikurangi (max 4, diffuse 2). Uji 24 Des di dua shot
Stiker WA bagian 3: gambar hampir sama, render tiap frame 12-14% lebih cepat.
"""
import bpy

PUTIH_HANGAT = (1.0, 0.97, 0.92)
WARNA_ISI = (1.0, 0.98, 0.95)
LETAK_ISI = (0.0, 0.4, 0.6)     # di ruang kamera: sedikit di atas dan di belakang kamera


def _campur(c, ke, x):
    return tuple(a * (1 - x) + b * x for a, b in zip(c, ke))


def _fcurves(idblock):
    from .gerak import _fcurves as f
    return list(f(idblock))


def _konstan(idblock):
    for fc in _fcurves(idblock):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def _rentang_kamera(sc):
    """{kamera: [(f0, f1), ...]} dari penanda kamera. Tanpa penanda: kamera aktif untuk seluruh video."""
    tanda = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
    if not tanda:
        return {sc.camera: [(sc.frame_start, sc.frame_end)]} if sc.camera else {}
    hasil = {}
    for i, m in enumerate(tanda):
        f1 = tanda[i + 1].frame - 1 if i + 1 < len(tanda) else sc.frame_end
        hasil.setdefault(m.camera, []).append((m.frame, f1))
    return hasil


def terapkan(sc, eksposur=0.05, netral=0.65, isi=90.0, ukuran_isi=2.5, fstop_min=5.6, kali_fstop=3.0, hemat=True):
    if hemat:
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
    sc.view_settings.exposure = eksposur
    sc.view_settings.gamma = 1.0
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and not ob.name.startswith("terang_isi"):
            ob.data.color = _campur(tuple(ob.data.color), PUTIH_HANGAT, netral)
    # satu lampu isi per kamera, menempel di kamera, menyala hanya selama kamera itu aktif
    for cam, rentang in _rentang_kamera(sc).items():
        lt = bpy.data.lights.new(f"terang_isi_{cam.name}", "AREA")
        lt.size, lt.color, lt.use_shadow = ukuran_isi, WARNA_ISI, False
        ob = bpy.data.objects.new(f"terang_isi_{cam.name}", lt)
        ob.visible_camera = False
        sc.collection.objects.link(ob)
        ob.parent = cam
        ob.location = LETAK_ISI
        lt.energy = 0.0
        lt.keyframe_insert("energy", frame=sc.frame_start)
        for f0, f1 in rentang:
            lt.energy = isi
            lt.keyframe_insert("energy", frame=f0)
            lt.energy = 0.0
            lt.keyframe_insert("energy", frame=f1 + 1)
        _konstan(lt)
    for cam in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        ada = False
        for fc in _fcurves(cam.data):
            if fc.data_path == "dof.aperture_fstop":
                ada = True
                for k in fc.keyframe_points:
                    for v in (k.co, k.handle_left, k.handle_right):
                        v[1] = max(v[1] * kali_fstop, fstop_min)
        if not ada:
            cam.data.dof.aperture_fstop = max(cam.data.dof.aperture_fstop * kali_fstop, fstop_min)
    return sc
