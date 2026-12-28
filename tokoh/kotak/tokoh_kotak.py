"""Keluarga Arga gaya kotak balok + tokoh pendukung, dengan rangka gerak.

    import tokoh_kotak as TK
    r = TK.buat("arga", lokasi=(0, 0, 0), putar=0)   # -> Rangka
    r.wajah("kaget", kedip=False, mulut="a")         # ganti gambar wajah
    r.kaki[0], r.bahu[1], r.siku[1], r.kepala, r.pinggul, r.atas  # titik putar

Tokoh: arga, nayla, bunda, abah, nenek, pakrt, buwati, dodi, lala, busri.
Semua desain buatan sendiri; file tokoh lama di tokoh/ tidak dipakai atau diubah.
"""
import bpy, math, os, random
from mathutils import Vector
import wajah as WJ

DIR = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(DIR, "tex")
R = math.radians
W, H, D = 0.9, 0.9, 0.46      # badan
AW = 0.44                     # lebar lengan
LH = 0.86                     # tinggi kaki
SH = 0.14                     # tinggi sepatu
HW, HD, HH = 0.56, 0.52, 0.5  # kepala
FD = -HD / 2 - 0.004
_cache = {}

# ------------------------------------------------------------------ bahan
def _kerut(nt, b, tc, kuat=0.12, halus=0.2, skala=180):
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = skala; n1.inputs["Detail"].default_value = 6
    n2 = nt.nodes.new("ShaderNodeTexWave"); n2.wave_type = "BANDS"; n2.bands_direction = "Z"
    n2.inputs["Scale"].default_value = 2.2; n2.inputs["Distortion"].default_value = 9; n2.inputs["Detail"].default_value = 2
    for n in (n1, n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = halus; b1.inputs["Distance"].default_value = 0.01
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = kuat; b2.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], b1.inputs["Height"]); nt.links.new(n2.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"]); nt.links.new(b2.outputs["Normal"], b.inputs["Normal"])

def kain(name, col, rough=0.8, bump=0.25, skala=180):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (*col, 1)
    if bump: _kerut(nt, b, nt.nodes.new("ShaderNodeTexCoord"), halus=bump, skala=skala)
    return m

def tekstur(name, file, skala=1.6, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (skala,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, file), check_existing=True)
    t.projection = "BOX"; t.projection_blend = 0.15
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    _kerut(nt, b, tc)
    return m

def polos(name, col, rough=0.5, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.4, 0.15, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.03
    return m

# ------------------------------------------------------------------ bentuk
def kosong(nama, pos, induk=None):
    e = bpy.data.objects.new(nama, None); bpy.context.scene.collection.objects.link(e)
    e.location = pos
    if induk: e.parent = induk
    return e

def kotak(nama, uk, pos, m, bevel=0.02, induk=None, rot=(0, 0, 0), seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "NONE"
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if induk: o.parent = induk
    return o

def silinder(nama, uk, pos, m, induk, bevel=0.06, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=pos, rotation=rot)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 8; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = induk
    return o

def bola(nama, uk, pos, m, induk):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=pos)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = induk
    return o

def tali(pos, panjang, m, induk):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=panjang, location=pos, vertices=12)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = induk
    kotak("ujung", (0.026, 0.026, 0.04), (pos[0], pos[1], pos[2] - panjang / 2 - 0.02), m, 0.006, induk)

def helai(kp, pos, arah, panjang, tebal, m, pipih=0.6, runcing=0.55):
    """Seikat rambut lembut: elipsoid memanjang, ujung sedikit meruncing tapi tumpul."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=1)
    o = bpy.context.object; o.scale = (tebal * 1.1, tebal * pipih, panjang * 0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in o.data.vertices:
        t = min(1.0, max(0.0, (v.co.z / (panjang * 0.5) + 1) / 2))
        k = 1.0 - runcing * t ** 2.2
        v.co.x *= k; v.co.y *= k
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    v = Vector(arah).normalized()
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v)
    o.location = Vector(pos) + v * panjang * 0.42
    o.parent = kp
    return o

# ------------------------------------------------------------------ kepala dan wajah
def kepala_bulat(kp, zk, nama, kulit_rgb):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=(0, 0, zk))
    o = bpy.context.object; o.name = "kepala"; o.scale = (HW, HD, HH)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.075; bv.segments = 8; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth(); o.parent = kp
    m = bpy.data.materials.new("muka_" + nama); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.5
    b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Radius"].default_value = (0.4, 0.15, 0.1)
    b.inputs["Subsurface Scale"].default_value = 0.03
    fw, fh, zc = WJ.letak(nama)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = 1 / fw; mu.inputs[2].default_value = 0.5
    mv = nt.nodes.new("ShaderNodeMath"); mv.operation = "MULTIPLY_ADD"; mv.inputs[1].default_value = 1 / fh; mv.inputs[2].default_value = 0.5 - zc / fh
    nt.links.new(sep.outputs[0], mu.inputs[0]); nt.links.new(sep.outputs[2], mv.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mu.outputs[0], cb.inputs[0]); nt.links.new(mv.outputs[0], cb.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage"); t.name = "MUKA"; t.extension = "CLIP"; t.interpolation = "Cubic"
    t.image = bpy.data.images.load(WJ.buat(nama), check_existing=True)
    nt.links.new(cb.outputs[0], t.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sn.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = -0.25
    nt.links.new(sn.outputs[1], lt.inputs[0])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"
    nt.links.new(t.outputs["Alpha"], ml.inputs[0]); nt.links.new(lt.outputs[0], ml.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*kulit_rgb, 1)
    nt.links.new(ml.outputs[0], mx.inputs[0]); nt.links.new(t.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    o.data.materials.append(m)
    return t

def kacamata(kp, zk, cx, ez, lebar, tinggi, warna, bulat=False):
    B = polos("bingkai", warna, 0.3); f = FD - 0.022
    for sx in (-1, 1):
        x = sx * cx
        if bulat:
            bpy.ops.mesh.primitive_torus_add(major_radius=lebar / 2, minor_radius=0.008, location=(x, f, zk + ez), rotation=(R(90), 0, 0))
            o = bpy.context.object; o.data.materials.append(B); bpy.ops.object.shade_smooth(); o.parent = kp
        else:
            for dz in (tinggi / 2, -tinggi / 2):
                kotak("kc", (lebar, 0.012, 0.016), (x, f, zk + ez + dz), B, 0.004, kp)
            for dx in (-lebar / 2, lebar / 2):
                kotak("kc", (0.016, 0.012, tinggi + 0.016), (x + dx, f, zk + ez), B, 0.004, kp)
        kotak("gagang", (0.014, HD * 0.55, 0.016), (sx * (HW / 2 + 0.004), -HD * 0.22, zk + ez + tinggi * 0.3), B, 0.004, kp)
    kotak("kc_tengah", (cx * 2 - lebar, 0.012, 0.016), (0, f, zk + ez + tinggi * 0.3), B, 0.004, kp)

# ------------------------------------------------------------------ rambut
def rambut_helai(kp, zk, m, seed, n=80):
    rnd = random.Random(seed)
    kotak("dasar", (HW + 0.09, HD + 0.09, 0.26), (0, 0.02, zk + HH / 2 + 0.02), m, 0.12, kp, seg=6)
    kotak("belakang", (HW + 0.08, 0.1, HH * 0.8), (0, HD / 2 + 0.02, zk + HH * 0.12), m, 0.05, kp, seg=5)
    for sx in (-1, 1):
        kotak("samping", (0.07, HD * 0.75, HH * 0.48), (sx * (HW / 2 + 0.02), 0.05, zk + HH * 0.2), m, 0.03, kp)
    top = zk + HH / 2 + 0.12
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.05, 0.27)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.9
        arah = (x * 3 + rnd.uniform(-0.25, 0.25), y * 3 + rnd.uniform(-0.25, 0.25) - 0.35, rnd.uniform(-0.25, 0.08))
        helai(kp, (x, y, top - 0.06), arah, rnd.uniform(0.2, 0.3), rnd.uniform(0.06, 0.085), m, runcing=0.45)
    for i in range(14):
        x = rnd.uniform(-0.25, 0.25)
        helai(kp, (x, -HD / 2 + 0.03, zk + HH / 2 + 0.08), (x * 1.5 + rnd.uniform(-0.6, 0.6), -0.45, -1.0),
              rnd.uniform(0.16, 0.25), rnd.uniform(0.06, 0.08), m, runcing=0.45)
    for sx in (-1, 1):
        for k in range(4):
            helai(kp, (sx * (HW / 2 + 0.02), -0.15 + k * 0.12, zk + HH * 0.38), (sx * 0.5, rnd.uniform(-0.2, 0.3), -1.0), rnd.uniform(0.15, 0.22), 0.06, m, runcing=0.45)
    for k in range(6):
        x = -0.25 + k * 0.1
        helai(kp, (x, HD / 2 + 0.05, zk + HH * 0.3), (x * 0.5, 0.5, -1.0), rnd.uniform(0.18, 0.25), 0.07, m, runcing=0.45)

def poni_lembut(kp, zk, m, seed, x0=-0.25, x1=0.25, n=9, panjang=(0.17, 0.21)):
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        helai(kp, (x, -HD / 2 + 0.04, zk + HH / 2 + 0.08), (x * 0.5 + rnd.uniform(-0.1, 0.1), -0.25, -1.0),
              rnd.uniform(*panjang), 0.085, m, pipih=0.45, runcing=0.3)

# ------------------------------------------------------------------ rangka
class Rangka:
    def __init__(self, nama): self.nama = nama; self.kaki = []; self.bahu = []; self.siku = []
    def wajah(self, ekspresi="netral", kedip=False, mulut=None):
        self.muka.image = bpy.data.images.load(WJ.buat(self.nama, ekspresi, kedip, mulut), check_existing=True)

def susun(nama, c):
    r = Rangka(nama)
    root = kosong(nama, (0, 0, 0)); r.root = root
    hipz = SH + LH
    pg = kosong("pinggul", (0, 0, hipz), root); r.pinggul = pg
    # kaki
    for sx in (-1, 1):
        k = kosong("kaki", (sx * W / 4, 0, 0), pg); r.kaki.append(k)
        if not c.get("rok"):
            pendek = c.get("celana_pendek")
            if pendek:
                kotak("paha", (W / 2 - 0.004, D, LH * pendek), (0, 0, -LH * pendek / 2), c["celana"], 0.02, k)
                kotak("betis", (W / 2 - 0.05, D - 0.05, LH * (1 - pendek) + 0.01), (0, 0, -LH * pendek - LH * (1 - pendek) / 2), c["kulit"], 0.02, k)
            else:
                kotak("kaki", (W / 2 - 0.004, D, LH), (0, 0, -LH / 2), c["celana"], 0.02, k)
            if c.get("lipatan"):
                kotak("lipat", (W / 2 - 0.01, D + 0.006, 0.06), (0, 0, -LH + 0.03), c["lipatan"], 0.01, k)
        else:
            kotak("betis", (W / 2 - 0.08, D - 0.08, LH * 0.5), (0, 0, -LH * 0.75), c["kulit"], 0.02, k)
        kotak("sepatu", (W / 2 - 0.01, D + 0.12, SH), (0, -0.05, -LH - SH / 2), c["sepatu"], 0.05, k)
        if c.get("sol"):
            kotak("sol", (W / 2, D + 0.13, 0.045), (0, -0.05, -LH - SH + 0.022), c["sol"], 0.015, k)
            for j in range(3):
                kotak("garis", (W / 2 * 0.55, 0.01, 0.012), (0, -(D + 0.12) / 2 - 0.05 - 0.002, -LH - SH * 0.45 + j * 0.025), c["sol"], 0.003, k)
    if c.get("rok"):
        kotak("rok", (W + 0.06, D + 0.06, LH * c.get("panjang_rok", 1.0) + 0.02), (0, 0, -LH * c.get("panjang_rok", 1.0) / 2 + 0.01), c["rok"], 0.04, pg)
        if c.get("motif_rok"):
            kotak("tepi_rok", (W + 0.07, D + 0.07, 0.07), (0, 0, -LH * c.get("panjang_rok", 1.0) + 0.05), c["motif_rok"], 0.02, pg)
    # badan
    at = kosong("atas", (0, 0, 0), pg); r.atas = at
    kotak("badan", (W, D, H), (0, 0, H / 2), c["baju"], 0.035, at)
    if c.get("detail"): c["detail"](at, H / 2)
    # lengan dengan siku
    kh = c.get("kulit_lengan", 0.13); L1 = H * 0.5; Lb = H - kh   # panjang lengan baju
    for sx in (-1, 1):
        b = kosong("bahu", (sx * (W / 2 + AW / 2 + 0.005), 0, H), at); r.bahu.append(b)
        lm = c.get("lengan", c["baju"])
        mat_atas = lm if Lb >= L1 else c["kulit"]
        kotak("lengan_atas", (AW, D, L1 + 0.02), (0, 0, -L1 / 2), lm if Lb >= L1 else c["kulit"], 0.035, b)
        silinder("sendi", (D * 0.98, D * 0.98, AW * 0.97), (0, 0, -L1), lm if Lb > L1 + 0.02 else c["kulit"], b, 0.02, rot=(0, R(90), 0))
        s = kosong("siku", (0, 0, -L1), b); r.siku.append(s)
        if Lb > L1:
            kotak("lengan_bawah", (AW, D, Lb - L1), (0, 0, -(Lb - L1) / 2), lm, 0.035, s)
            kotak("tangan", (AW - 0.01, D - 0.01, kh + 0.02), (0, 0, -(Lb - L1) - kh / 2), c["kulit"], 0.03, s)
            if c.get("manset"):
                kotak("manset", (AW + 0.008, D + 0.008, 0.07), (0, 0, -(Lb - L1) + 0.035), c["manset"], 0.015, s)
        else:
            kotak("tangan", (AW - 0.01, D - 0.01, H - L1), (0, 0, -(H - L1) / 2), c["kulit"], 0.03, s)
            if c.get("manset"):
                kotak("manset", (AW + 0.008, D + 0.008, 0.06), (0, 0, -(Lb - (H - L1)) / 2 + 0.03), c["manset"], 0.015, b)
        b.rotation_euler = (0, sx * R(-4), 0)
    # leher + kepala
    kotak("leher", (0.24, 0.24, 0.08), (0, 0, H + 0.03), c["kulit"], 0.02, at)
    kp = kosong("pkepala", (0, 0, H + 0.06), at); r.kepala = kp
    zk = HH / 2
    r.muka = kepala_bulat(kp, zk, nama, c["kulit_rgb"])
    c["wajah"](kp, zk)
    c["rambut"](kp, zk)
    return r

def _kulit(rgb): return polos("kulit", rgb, 0.5, sss=0.12)

# ------------------------------------------------------------------ keluarga
def arga():
    rgb = (0.6, 0.36, 0.23); kulit = _kulit(rgb)
    hoodie = kain("hoodie", (0.08, 0.22, 0.17), 0.85, 0.3); rib = kain("rib", (0.06, 0.17, 0.13), 0.9, 0.5, 400)
    tali_m = polos("tali", (0.92, 0.9, 0.85), 0.6)
    def detail(at, zb):
        kotak("tudung_bel", (0.5, 0.14, 0.26), (0, D / 2 - 0.05, zb + H / 2 + 0.08), hoodie, 0.06, at)
        for sx in (-1, 1): kotak("tudung_sisi", (0.1, 0.42, 0.18), (sx * 0.21, 0.0, zb + H / 2 + 0.05), hoodie, 0.05, at)
        kotak("tudung_depan", (0.34, 0.06, 0.06), (0, -D / 2 + 0.02, zb + H / 2 + 0.01), hoodie, 0.03, at)
        for sx in (-1, 1): tali((sx * 0.07, -D / 2 - 0.012, zb + H / 2 - 0.17), 0.3, tali_m, at)
        kotak("saku", (0.5, 0.03, 0.24), (0, -D / 2 - 0.01, zb - H * 0.17), hoodie, 0.015, at)
        kotak("saku_tepi", (0.5, 0.035, 0.025), (0, -D / 2 - 0.013, zb - H * 0.17 + 0.12), rib, 0.008, at)
        kotak("rib_bawah", (W + 0.01, D + 0.01, 0.07), (0, 0, zb - H / 2 + 0.035), rib, 0.015, at)
        kotak("logo", (0.16, 0.01, 0.05), (0.2, -D / 2 - 0.006, zb + H * 0.25), polos("sablon", (0.9, 0.75, 0.4), 0.6), 0.005, at)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=hoodie, manset=rib, celana=kain("jins_hitam", (0.05, 0.05, 0.06), 0.85, 0.35, 220),
                sepatu=polos("sneaker", (0.94, 0.94, 0.93), 0.55), sol=polos("sol", (0.8, 0.8, 0.78), 0.7), detail=detail,
                wajah=lambda kp, zk: None, rambut=lambda kp, zk: rambut_helai(kp, zk, polos("rambut", (0.025, 0.02, 0.018), 0.4), 7))

def nayla():
    rgb = (0.66, 0.42, 0.3); kulit = _kulit(rgb)
    sweter = kain("sweter", (0.62, 0.52, 0.78), 0.9, 0.45, 260); rib = kain("rib", (0.55, 0.45, 0.7), 0.9, 0.6, 420)
    kemeja = polos("kemeja", (0.97, 0.96, 0.93), 0.6)
    def detail(at, zb):
        for sx in (-1, 1): kotak("kerah", (0.2, 0.05, 0.12), (sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05), kemeja, 0.015, at, rot=(0, sx * R(-28), 0))
        kotak("rib_bawah", (W + 0.01, D + 0.01, 0.08), (0, 0, zb - H / 2 + 0.04), rib, 0.015, at)
        kotak("ujung_kemeja", (W - 0.06, D - 0.01, 0.05), (0, 0, zb - H / 2 - 0.02), kemeja, 0.01, at)
        for k in range(6): kotak("kepang", (0.09, 0.02, 0.11), (0, -D / 2 - 0.006, zb + 0.25 - k * 0.11), rib, 0.02, at, rot=(0, R(25 if k % 2 else -25), 0))
        kotak("pin", (0.06, 0.015, 0.06), (-0.24, -D / 2 - 0.008, zb + 0.2), polos("pin", (0.95, 0.75, 0.3), 0.3, metal=0.6), 0.01, at)
    def rambut(kp, zk):
        m = polos("rambut", (0.04, 0.028, 0.024), 0.45)
        silinder("dasar", (HW + 0.08, HD + 0.08, 0.28), (0, 0.02, zk + HH / 2 + 0.02), m, kp, 0.12)
        silinder("belakang", (HW + 0.12, HD * 0.6, HH * 1.5), (0, HD * 0.27, zk - HH * 0.15), m, kp, 0.05)
        for sx in (-1, 1): kotak("panjang", (0.09, HD * 0.55, HH * 1.4), (sx * (HW / 2 + 0.03), -0.02, zk - HH * 0.15), m, 0.04, kp)
        poni_lembut(kp, zk, m, 5)
        kotak("jepit", (0.12, 0.03, 0.035), (0.2, -HD / 2 - 0.05, zk + HH * 0.47), polos("jepit", (0.98, 0.85, 0.4), 0.3), 0.01, kp, rot=(0, R(-12), 0))
    return dict(kulit_rgb=rgb, kulit=kulit, baju=sweter, manset=rib, celana=kain("jins_muda", (0.42, 0.55, 0.72), 0.8, 0.35, 220),
                lipatan=kain("lipat", (0.36, 0.48, 0.65), 0.8, 0.3), sepatu=polos("sepatu", (0.95, 0.9, 0.82), 0.5),
                sol=polos("sol", (0.75, 0.6, 0.45), 0.6), detail=detail, wajah=lambda kp, zk: None, rambut=rambut)

def kerudung_bulat(kp, zk, m, inner=(0.96, 0.9, 0.85)):
    silinder("kerudung", (HW + 0.11, HD + 0.06, HH + 0.16), (0, 0.065, zk + 0.03), m, kp, 0.09)
    silinder("inner", (HW + 0.03, HD + 0.02, 0.05), (0, 0.0, zk + HH / 2 - 0.025), polos("inner", inner, 0.8), kp, 0.02)

def bunda():
    rgb = (0.63, 0.39, 0.27); kulit = _kulit(rgb)
    kerudung = kain("kerudung", (0.8, 0.48, 0.46), 0.9, 0.2, 150); tunik = tekstur("tunik", "parang.png", 1.3)
    def detail(at, zb):
        kotak("tunik_bawah", (W + 0.03, D + 0.03, 0.34), (0, 0, zb - H / 2 - 0.15), tunik, 0.03, at)
        kotak("kerudung_dada", (W * 0.8, D + 0.08, 0.4), (0, 0.0, zb + H / 2 - 0.14), kerudung, 0.16, at, seg=8)
        kotak("bros", (0.07, 0.025, 0.07), (0.16, -D / 2 - 0.04, zb + H / 2 - 0.14), polos("bros", (0.95, 0.78, 0.35), 0.25, metal=0.8), 0.01, at)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=tunik, rok=kain("rok", (0.25, 0.15, 0.13), 0.8, 0.25, 200), motif_rok=tunik,
                sepatu=polos("selop", (0.45, 0.25, 0.18), 0.5), detail=detail, wajah=lambda kp, zk: None,
                rambut=lambda kp, zk: kerudung_bulat(kp, zk, kerudung))

def abah():
    rgb = (0.52, 0.31, 0.19); kulit = _kulit(rgb); batik = tekstur("batik", "kawung.png", 1.1)
    def detail(at, zb):
        for sx in (-1, 1): kotak("kerah", (0.2, 0.06, 0.12), (sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05), batik, 0.015, at, rot=(0, sx * R(-25), 0))
        for k in range(4): kotak("kancing", (0.035, 0.02, 0.035), (0, -D / 2 - 0.008, zb + 0.3 - k * 0.2), polos("kancing", (0.9, 0.85, 0.7), 0.3), 0.008, at)
        kotak("saku", (0.17, 0.02, 0.16), (-0.24, -D / 2 - 0.006, zb + 0.17), batik, 0.01, at)
        kotak("pena", (0.022, 0.03, 0.12), (-0.2, -D / 2 - 0.016, zb + 0.25), polos("pena", (0.75, 0.72, 0.7), 0.3, metal=0.7), 0.005, at)
    def wajah(kp, zk):
        kacamata(kp, zk, 0.111, 0.025, 0.13, 0.085, (0.2, 0.12, 0.06))
        kotak("kumis", (0.2, 0.03, 0.045), (0, FD - 0.012, zk - 0.095), polos("uban", (0.3, 0.29, 0.28), 0.5), 0.02, kp)
    def rambut(kp, zk):
        uban = polos("uban2", (0.3, 0.29, 0.28), 0.5)
        for sx in (-1, 1): kotak("jambang", (0.04, HD * 0.55, HH * 0.35), (sx * (HW / 2 + 0.01), 0.06, zk + HH * 0.18), uban, 0.015, kp)
        peci(kp, zk)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=batik, lengan=batik, kulit_lengan=0.42, manset=batik,
                celana=kain("khaki", (0.55, 0.45, 0.3), 0.8, 0.25), sepatu=polos("pantofel", (0.18, 0.09, 0.05), 0.25),
                detail=detail, wajah=wajah, rambut=rambut)

def peci(kp, zk, warna=(0.02, 0.02, 0.024)):
    m = kain("peci", warna, 0.55, 0.6, 900)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.5, radius2=0.46, depth=1)
    o = bpy.context.object; o.scale = (HW * 0.98, (HD - 0.02) * 0.98, 0.18); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = (0, 0.01, zk + HH / 2 + 0.06); bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.015; bv.segments = 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = kp
    kotak("lekuk", (0.012, HD * 0.7, 0.012), (0, 0.01, zk + HH / 2 + 0.15), polos("lekuk", (0.01, 0.01, 0.012), 0.6), 0.004, kp)
    kotak("bawah_peci", (HW, HD - 0.03, 0.03), (0, 0.01, zk + HH / 2 - 0.02), polos("peci_b", warna, 0.5), 0.01, kp)

# ------------------------------------------------------------------ tokoh pendukung
def nenek():
    rgb = (0.55, 0.34, 0.22); kulit = _kulit(rgb)
    kebaya = kain("kebaya", (0.9, 0.82, 0.68), 0.75, 0.35, 300); sogan = tekstur("sogan", "sogan.png", 1.4)
    selendang = kain("selendang", (0.55, 0.16, 0.14), 0.85, 0.3)
    def detail(at, zb):
        kotak("selendang", (0.22, D + 0.05, H + 0.06), (-0.26, 0, zb + 0.02), selendang, 0.05, at, rot=(0, R(14), 0))
        for k in range(3): kotak("bros", (0.05, 0.02, 0.05), (0.04, -D / 2 - 0.01, zb + 0.28 - k * 0.16), polos("bros_n", (0.92, 0.78, 0.4), 0.25, metal=0.8), 0.01, at)
        kotak("tepi_kebaya", (0.04, 0.02, H * 0.95), (0.0, -D / 2 - 0.006, zb), polos("renda", (0.97, 0.94, 0.86), 0.7), 0.006, at)
    def wajah(kp, zk):
        kacamata(kp, zk, 0.105, 0.03, 0.12, 0.0, (0.75, 0.6, 0.3), bulat=True)
    def rambut(kp, zk):
        m = polos("uban_n", (0.62, 0.6, 0.58), 0.55)
        silinder("dasar", (HW + 0.06, HD + 0.06, 0.2), (0, 0.03, zk + HH / 2 + 0.0), m, kp, 0.09)
        kotak("belakang", (HW + 0.06, 0.08, HH * 0.6), (0, HD / 2 + 0.02, zk + HH * 0.2), m, 0.04, kp)
        bola("konde", (0.17, 0.12, 0.15), (0, HD / 2 + 0.12, zk + HH * 0.38), m, kp)
        kotak("tusuk", (0.3, 0.02, 0.02), (0, HD / 2 + 0.16, zk + HH * 0.42), polos("tusuk", (0.8, 0.6, 0.25), 0.3, metal=0.7), 0.005, kp, rot=(0, R(-20), 0))
        poni_lembut(kp, zk, m, 9, -0.22, 0.22, 7, (0.08, 0.1))
    return dict(kulit_rgb=rgb, kulit=kulit, baju=kebaya, rok=sogan, sepatu=polos("selop_n", (0.3, 0.2, 0.14), 0.5),
                detail=detail, wajah=wajah, rambut=rambut, skala=0.92)

def pakrt():
    rgb = (0.5, 0.29, 0.17); kulit = _kulit(rgb)
    safari = kain("safari", (0.55, 0.46, 0.3), 0.75, 0.3); tua = kain("safari_tua", (0.45, 0.37, 0.23), 0.75, 0.3)
    def detail(at, zb):
        for sx in (-1, 1):
            kotak("saku", (0.22, 0.03, 0.2), (sx * 0.22, -D / 2 - 0.01, zb + 0.15), tua, 0.012, at)
            kotak("tutup_saku", (0.23, 0.035, 0.06), (sx * 0.22, -D / 2 - 0.014, zb + 0.26), tua, 0.01, at)
            kotak("kerah", (0.22, 0.06, 0.12), (sx * 0.1, -D / 2 - 0.01, zb + H / 2 - 0.05), tua, 0.015, at, rot=(0, sx * R(-25), 0))
        for k in range(4): kotak("kancing", (0.035, 0.02, 0.035), (0, -D / 2 - 0.008, zb + 0.3 - k * 0.2), polos("kancing_rt", (0.25, 0.2, 0.12), 0.3), 0.008, at)
        kotak("papan_nama", (0.2, 0.02, 0.05), (0.22, -D / 2 - 0.03, zb + 0.36), polos("nama_rt", (0.1, 0.1, 0.12), 0.4), 0.005, at)
        kotak("sabuk", (W + 0.02, D + 0.03, 0.07), (0, 0, zb - H / 2 + 0.04), polos("sabuk_rt", (0.08, 0.05, 0.04), 0.4), 0.01, at)
    def wajah(kp, zk):
        kotak("kumis", (0.24, 0.035, 0.06), (0, FD - 0.014, zk - 0.09), polos("kumis_rt", (0.03, 0.025, 0.02), 0.5), 0.025, kp)
    def rambut(kp, zk):
        m = polos("rambut_rt", (0.04, 0.035, 0.03), 0.5)
        for sx in (-1, 1): kotak("samping", (0.05, HD * 0.8, HH * 0.4), (sx * (HW / 2 + 0.01), 0.04, zk + HH * 0.18), m, 0.02, kp)
        kotak("belakang", (HW * 0.9, 0.05, HH * 0.35), (0, HD / 2 + 0.005, zk + HH * 0.18), m, 0.02, kp)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=safari, celana=kain("celana_rt", (0.1, 0.1, 0.12), 0.8, 0.3),
                sepatu=polos("sandal_rt", (0.08, 0.06, 0.05), 0.4), detail=detail, wajah=wajah, rambut=rambut, lebar=1.1)

def buwati():
    rgb = (0.62, 0.38, 0.25); kulit = _kulit(rgb)
    blus = tekstur("blus_wati", "bunga_wati.png", 1.6); kerudung = kain("kerudung_wati", (0.85, 0.6, 0.12), 0.9, 0.2)
    celemek = kain("celemek", (0.95, 0.95, 0.92), 0.8, 0.3)
    def detail(at, zb):
        kotak("celemek", (W * 0.7, 0.03, H * 0.75), (0, -D / 2 - 0.012, zb - 0.06), celemek, 0.02, at)
        kotak("celemek_bawah", (W * 0.75, 0.03, 0.5), (0, -D / 2 - 0.03, zb - H / 2 - 0.22), celemek, 0.02, at)
        kotak("saku_celemek", (0.3, 0.035, 0.16), (0, -D / 2 - 0.035, zb - H / 2 - 0.18), polos("saku_cel", (0.88, 0.3, 0.25), 0.7), 0.01, at)
        kotak("kerudung_dada", (W * 0.8, D + 0.08, 0.36), (0, 0.0, zb + H / 2 - 0.12), kerudung, 0.15, at, seg=8)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=blus, rok=kain("rok_wati", (0.08, 0.07, 0.09), 0.8, 0.3),
                sepatu=polos("selop_w", (0.6, 0.35, 0.2), 0.5), detail=detail, wajah=lambda kp, zk: None,
                rambut=lambda kp, zk: kerudung_bulat(kp, zk, kerudung, (0.98, 0.95, 0.85)))

def dodi():
    rgb = (0.55, 0.32, 0.2); kulit = _kulit(rgb); kaus = tekstur("kaus_dodi", "kaus_dodi.png", 1.2)
    def detail(at, zb):
        kotak("kerah", (0.36, 0.06, 0.05), (0, -D / 2 + 0.01, zb + H / 2 - 0.01), polos("kerah_d", (0.9, 0.2, 0.2), 0.6), 0.015, at)
        kotak("nomor", (0.18, 0.01, 0.22), (0, -D / 2 - 0.006, zb + 0.05), polos("nomor_d", (0.95, 0.85, 0.2), 0.6), 0.01, at)
    def rambut(kp, zk):
        m = polos("rambut_d", (0.03, 0.025, 0.02), 0.45)
        kotak("rambut", (HW + 0.04, HD + 0.04, 0.12), (0, 0.02, zk + HH / 2 - 0.01), m, 0.05, kp)
        topi = kain("topi", (0.8, 0.12, 0.1), 0.6, 0.3)
        silinder("topi", (HW + 0.06, HD + 0.06, 0.16), (0, 0.02, zk + HH / 2 + 0.07), topi, kp, 0.07)
        kotak("lidah_topi", (HW * 0.8, 0.3, 0.03), (0, -HD / 2 - 0.1, zk + HH / 2 + 0.01), topi, 0.03, kp, rot=(R(-8), 0, 0))
        for sx in (-1, 1): kotak("jambang", (0.05, HD * 0.5, HH * 0.35), (sx * (HW / 2 + 0.015), 0.05, zk + HH * 0.2), m, 0.02, kp)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=kaus, kulit_lengan=0.5, celana=kain("celana_d", (0.15, 0.17, 0.2), 0.8, 0.3),
                celana_pendek=0.5, sepatu=polos("sepatu_d", (0.15, 0.15, 0.17), 0.5), sol=polos("sol_d", (0.9, 0.9, 0.9), 0.6),
                detail=detail, wajah=lambda kp, zk: None, rambut=rambut)

def lala():
    rgb = (0.68, 0.44, 0.31); kulit = _kulit(rgb); gaun = tekstur("gaun_lala", "gaun_lala.png", 1.8)
    def detail(at, zb):
        kotak("kerah", (0.4, 0.05, 0.08), (0, -D / 2 - 0.01, zb + H / 2 - 0.05), polos("kerah_l", (1, 1, 1), 0.7), 0.03, at)
        kotak("pita", (0.16, 0.04, 0.08), (0, -D / 2 - 0.03, zb + H / 2 - 0.1), polos("pita_l", (0.9, 0.3, 0.4), 0.5), 0.02, at)
    def rambut(kp, zk):
        m = polos("rambut_l", (0.04, 0.028, 0.022), 0.45)
        silinder("dasar", (HW + 0.07, HD + 0.07, 0.24), (0, 0.02, zk + HH / 2 + 0.02), m, kp, 0.11)
        kotak("belakang", (HW + 0.06, 0.08, HH * 0.75), (0, HD / 2 + 0.02, zk + HH * 0.12), m, 0.04, kp)
        poni_lembut(kp, zk, m, 3, -0.24, 0.24, 8, (0.14, 0.18))
        for sx in (-1, 1):
            helai(kp, (sx * (HW / 2 + 0.06), 0.12, zk + HH * 0.32), (sx * 0.35, 0.15, -1.0), 0.36, 0.1, m, pipih=0.9, runcing=0.4)
            bola("ikat", (0.06, 0.06, 0.045), (sx * (HW / 2 + 0.06), 0.12, zk + HH * 0.34), polos("ikat_l", (0.9, 0.3, 0.4), 0.4), kp)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=gaun, rok=gaun, panjang_rok=0.55, kulit_lengan=0.55,
                sepatu=polos("sandal_l", (0.95, 0.5, 0.6), 0.5), detail=detail, wajah=lambda kp, zk: None, rambut=rambut, skala=0.68)

def busri():
    rgb = (0.6, 0.37, 0.24); kulit = _kulit(rgb); daster = tekstur("daster", "daster_sri.png", 1.4)
    def rambut(kp, zk):
        m = polos("rambut_s", (0.03, 0.025, 0.022), 0.45)
        silinder("dasar", (HW + 0.07, HD + 0.07, 0.24), (0, 0.02, zk + HH / 2 + 0.01), m, kp, 0.11)
        kotak("belakang", (HW + 0.06, 0.08, HH * 0.6), (0, HD / 2 + 0.02, zk + HH * 0.2), m, 0.04, kp)
        bola("cepol", (0.16, 0.14, 0.13), (0, 0.06, zk + HH / 2 + 0.17), m, kp)
        poni_lembut(kp, zk, m, 11, -0.24, 0.1, 6, (0.12, 0.15))
        kotak("jepit", (0.14, 0.03, 0.04), (0.17, -HD / 2 - 0.02, zk + HH * 0.47), polos("jepit_s", (0.3, 0.7, 0.6), 0.3), 0.01, kp)
    return dict(kulit_rgb=rgb, kulit=kulit, baju=daster, rok=daster, panjang_rok=0.85, kulit_lengan=0.42,
                sepatu=polos("sandal_s", (0.2, 0.4, 0.7), 0.5), wajah=lambda kp, zk: None, rambut=rambut)

RESEP = dict(arga=arga, nayla=nayla, bunda=bunda, abah=abah, nenek=nenek, pakrt=pakrt, buwati=buwati, dodi=dodi, lala=lala, busri=busri)

def buat(nama, lokasi=(0, 0, 0), putar=0.0):
    c = RESEP[nama]()
    r = susun(nama, c)
    sk = c.get("skala", 1.0); lb = c.get("lebar", 1.0)
    r.root.scale = (sk * lb, sk * (1 + (lb - 1) * 0.6), sk)
    r.root.location = lokasi; r.root.rotation_euler = (0, 0, R(putar))
    r.skala = sk
    return r

# ------------------------------------------------------------------ studio potret
def studio(cahaya=1.0):
    sc = bpy.context.scene
    latar = polos("studio", (0.78, 0.74, 0.69), 0.9)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(latar)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 8, 0), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(latar)
    def lampu(pos, e, col, size, rot):
        bpy.ops.object.light_add(type="AREA", location=pos, rotation=rot); l = bpy.context.object
        l.data.energy = e * cahaya; l.data.color = col; l.data.size = size
    lampu((-2.5, -3.5, 4.2), 380, (1.0, 0.9, 0.78), 3, (R(50), 0, R(-35)))
    lampu((3.0, -3.0, 2.0), 110, (0.9, 0.93, 1.0), 4, (R(70), 0, R(45)))
    lampu((0, 2.5, 4.0), 160, (1.0, 0.85, 0.7), 2, (R(-40), 0, 0))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.88, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.22

def atur_render(lebar=1080, tinggi=1920, persen=100, sampel=16):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = sampel; sc.cycles.use_denoising = True
    sc.render.resolution_x = lebar; sc.render.resolution_y = tinggi; sc.render.resolution_percentage = persen
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.15
