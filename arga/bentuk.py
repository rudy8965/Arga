"""Bentuk dasar: kotak bersudut tumpul, bola, silinder, bidang. Dibuat dengan bmesh, tanpa bpy.ops."""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector


def _objek(nama, bm, koleksi=None):
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nama, me)
    (koleksi or bpy.context.scene.collection).objects.link(ob)
    return ob


def halus(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def kotak(nama, ukuran, lokasi=(0, 0, 0), tumpul=0.05, segmen=5, bahan=None, induk=None, koleksi=None, lancip=1.0):
    """Kotak dengan sudut tumpul. ukuran = (lebar x, dalam y, tinggi z).
    lancip < 1 membuat bagian atas sedikit lebih kecil dari bawah (> 1 sebaliknya)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        s = lancip if v.co.z > 0 else 1.0
        v.co.x *= ukuran[0] * s
        v.co.y *= ukuran[1] * s
        v.co.z *= ukuran[2]
    ob = _objek(nama, bm, koleksi)
    ob.location = lokasi
    halus(ob)
    if tumpul > 0:
        m = ob.modifiers.new("tumpul", "BEVEL")
        m.width = min(tumpul, min(ukuran) * 0.49)
        m.segments = segmen
        m.limit_method = "NONE"
        w = ob.modifiers.new("normal", "WEIGHTED_NORMAL")
        w.keep_sharp = False
        w.mode = "FACE_AREA"
    if bahan:
        ob.data.materials.append(bahan)
    if induk:
        ob.parent = induk
    return ob


def bola(nama, jari, lokasi=(0, 0, 0), skala=(1, 1, 1), bahan=None, induk=None, koleksi=None, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=jari)
    ob = _objek(nama, bm, koleksi)
    ob.location = lokasi
    ob.scale = skala
    halus(ob)
    if bahan:
        ob.data.materials.append(bahan)
    if induk:
        ob.parent = induk
    return ob


def silinder(nama, jari, tinggi, lokasi=(0, 0, 0), jari_atas=None, bahan=None, induk=None, koleksi=None, seg=40, tutup=True, tumpul=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=tutup, cap_tris=False, segments=seg,
                          radius1=jari, radius2=jari if jari_atas is None else jari_atas, depth=tinggi)
    ob = _objek(nama, bm, koleksi)
    ob.location = lokasi
    halus(ob)
    if tumpul > 0:
        m = ob.modifiers.new("tumpul", "BEVEL")
        m.width = tumpul
        m.segments = 4
        m.limit_method = "ANGLE"
        w = ob.modifiers.new("normal", "WEIGHTED_NORMAL")
    if bahan:
        ob.data.materials.append(bahan)
    if induk:
        ob.parent = induk
    return ob


def bidang(nama, lebar, tinggi, lokasi=(0, 0, 0), rotasi=(0, 0, 0), bahan=None, induk=None, koleksi=None):
    """Bidang tegak menghadap -Y (ke kamera) dengan UV penuh."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    w, h = lebar / 2, tinggi / 2
    vs = [bm.verts.new((x, 0, z)) for x, z in ((-w, -h), (w, -h), (w, h), (-w, h))]
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (u, v)
    ob = _objek(nama, bm, koleksi)
    ob.location = lokasi
    ob.rotation_euler = rotasi
    if bahan:
        ob.data.materials.append(bahan)
    if induk:
        ob.parent = induk
    return ob


def lantai(nama, lebar, dalam, lokasi=(0, 0, 0), ulang=(1, 1), bahan=None, koleksi=None):
    """Bidang mendatar dengan UV yang diulang (untuk ubin)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    w, d = lebar / 2, dalam / 2
    vs = [bm.verts.new((x, y, 0)) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))]
    f = bm.faces.new(vs)
    for loop, (u, v) in zip(f.loops, ((0, 0), (ulang[0], 0), (ulang[0], ulang[1]), (0, ulang[1]))):
        loop[uv].uv = (u, v)
    ob = _objek(nama, bm, koleksi)
    ob.location = lokasi
    if bahan:
        ob.data.materials.append(bahan)
    return ob


def kotak_uv(nama, ukuran, lokasi=(0, 0, 0), bahan=None, induk=None, koleksi=None, tumpul=0.0):
    """Kotak dengan UV kubus sederhana (untuk tekstur motif di baju, taplak)."""
    ob = kotak(nama, ukuran, lokasi, tumpul=tumpul, bahan=bahan, induk=induk, koleksi=koleksi)
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        n = p.normal
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.5:
                u, v = co.x, co.y
            elif abs(n.x) > 0.5:
                u, v = co.y, co.z
            else:
                u, v = co.x, co.z
            uvl[li].uv = (u * 2 + 0.5, v * 2 + 0.5)
    return ob


def kosong(nama, lokasi=(0, 0, 0), induk=None, koleksi=None):
    ob = bpy.data.objects.new(nama, None)
    (koleksi or bpy.context.scene.collection).objects.link(ob)
    ob.location = lokasi
    ob.empty_display_size = 0.1
    if induk:
        ob.parent = induk
    return ob
