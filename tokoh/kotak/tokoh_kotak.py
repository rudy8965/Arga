"""Keluarga Arga gaya kotak balok (desain sendiri, disetujui Xb 28 Des 2026).
Pakai: python3 tokoh_kotak.py -- <arga|nayla|bunda|abah> keluaran.png
Variabel SAMPEL (bawaan 16) dan PERSEN (bawaan 100) mengatur mutu render.
"""
import bpy, math, sys, os, random
DIR = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(DIR, "tex")
NAMA = sys.argv[-2]; OUT = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
R = math.radians

def kain(name, col, rough=0.8, bump=0.25, skala=180, pola=None, c2=None, ps=10):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if pola:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*c2,1); mix.inputs[7].default_value = (*col,1)
        if pola == "batik":
            v = nt.nodes.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"
            v.inputs["Scale"].default_value = ps
            nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
            r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value=0.025; r.inputs[2].default_value=0.05
            nt.links.new(v.outputs["Distance"], r.inputs[0]); nt.links.new(r.outputs[0], mix.inputs[0])
            # titik isen-isen
            v2 = nt.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = ps*3
            nt.links.new(tc.outputs["Object"], v2.inputs["Vector"])
        elif pola == "kotak":
            w1 = nt.nodes.new("ShaderNodeTexWave"); w1.bands_direction="X"; w1.inputs["Scale"].default_value=ps
            w2 = nt.nodes.new("ShaderNodeTexWave"); w2.bands_direction="Z"; w2.inputs["Scale"].default_value=ps
            for w in (w1,w2):
                w.inputs["Distortion"].default_value=0; nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
            mx = nt.nodes.new("ShaderNodeMath"); mx.operation="MULTIPLY"
            nt.links.new(w1.outputs["Fac"], mx.inputs[0]); nt.links.new(w2.outputs["Fac"], mx.inputs[1])
            r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value=0.25; r.inputs[2].default_value=0.35
            nt.links.new(mx.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*col,1)
    if bump:
        kerut(nt, b, tc, kuat=0.12, halus=bump, skala=skala)
    return m

def tekstur(name, path, skala=1.6, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala,)*3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    t.projection = "BOX"; t.projection_blend = 0.15
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    kerut(nt, b, tc)
    return m

def kerut(nt, b, tc, kuat=0.12, halus=0.2, skala=180):
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = skala; n1.inputs["Detail"].default_value = 6
    n2 = nt.nodes.new("ShaderNodeTexWave"); n2.wave_type="BANDS"; n2.bands_direction="Z"
    n2.inputs["Scale"].default_value = 2.2; n2.inputs["Distortion"].default_value = 9; n2.inputs["Detail"].default_value = 2
    for n in (n1,n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = halus; b1.inputs["Distance"].default_value = 0.01
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = kuat; b2.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], b1.inputs["Height"]); nt.links.new(n2.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"]); nt.links.new(b2.outputs["Normal"], b.inputs["Normal"])

def polos(name, col, rough=0.5, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col,1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4,0.15,0.1); b.inputs["Subsurface Scale"].default_value = 0.03
    return m

def kotak(nama, uk, pos, m, bevel=0.02, induk=None, rot=(0,0,0), seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("bv","BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "NONE"
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if induk: o.parent = induk
    return o

def tali(pos, panjang, m, induk):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=panjang, location=pos, vertices=12)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = induk
    kotak("ujung", (0.026,0.026,0.04), (pos[0], pos[1], pos[2]-panjang/2-0.02), m, 0.006, induk)

HITAM = polos("hitam", (0.015,0.012,0.012), 0.4)
PUTIH = polos("putih_mata", (0.97,0.96,0.94), 0.35)
BIBIR = polos("bibir", (0.35,0.1,0.08), 0.5)
MERAH = polos("mulut_dalam", (0.55,0.15,0.12), 0.5)
PIPI = polos("pipi", (0.95,0.5,0.45), 0.9)

# ukuran dasar (meniru proporsi acuan: badan lebar, lengan setengah lebar badan)
W, H, D = 0.9, 0.9, 0.46        # badan
AW = 0.44                       # lebar lengan
LH = 0.86                       # tinggi kaki
SH = 0.14                       # tinggi sepatu
HW, HD, HH = 0.56, 0.52, 0.5    # kepala

def susun(c):
    root = bpy.data.objects.new("akar", None); sc.collection.objects.link(root)
    z0 = SH
    # sepatu
    for sx in (-1,1):
        kotak("sepatu", (W/2-0.01, D+0.12, SH), (sx*W/4, -0.05, SH/2), c["sepatu"], 0.05, root)
        if c.get("sol"):
            kotak("sol", (W/2, D+0.13, 0.045), (sx*W/4, -0.05, 0.022), c["sol"], 0.015, root)
            for k in range(3):
                kotak("garis", (W/2*0.55, 0.01, 0.012), (sx*W/4, -(D+0.12)/2-0.05-0.002, SH*0.55+k*0.025), c["sol"], 0.003, root)
    # kaki / rok
    zk = z0 + LH/2
    if c.get("rok"):
        kotak("rok", (W+0.04, D+0.04, LH+0.02), (0,0,zk+0.01), c["rok"], 0.04, root)
        if c.get("motif_rok"):
            kotak("tepi_rok", (W+0.05, D+0.05, 0.07), (0,0,z0+0.06), c["motif_rok"], 0.02, root)
    else:
        for sx in (-1,1):
            kotak("kaki", (W/2-0.004, D, LH), (sx*W/4, 0, zk), c["celana"], 0.02, root)
        if c.get("lipatan"):
            for sx in (-1,1):
                kotak("lipat", (W/2-0.01, D+0.006, 0.06), (sx*W/4, 0, z0+0.03), c["lipatan"], 0.01, root)
    # badan
    zb = z0 + LH + H/2
    kotak("badan", (W, D, H), (0,0,zb), c["baju"], 0.035, root)
    if c.get("detail"): c["detail"](root, zb)
    # lengan
    zbahu = zb + H/2
    for sx, sudut in ((-1, c.get("lengan_kiri",0)), (1, c.get("lengan_kanan",0))):
        p = bpy.data.objects.new("bahu", None); sc.collection.objects.link(p); p.parent = root
        p.location = (sx*(W/2+AW/2+0.005), 0, zbahu)
        kulit_h = c.get("kulit_lengan", 0.13)
        kotak("lengan", (AW, D, H-kulit_h), (0,0,-(H-kulit_h)/2), c.get("lengan", c["baju"]), 0.035, p)
        kotak("tangan", (AW-0.01, D-0.01, kulit_h+0.02), (0,0,-H+kulit_h/2), c["kulit"], 0.03, p)
        if c.get("manset"):
            kotak("manset", (AW+0.008, D+0.008, 0.07), (0,0,-(H-kulit_h)+0.035), c["manset"], 0.015, p)
        p.rotation_euler = (R(sudut[0]) if isinstance(sudut,tuple) else 0, -sx*R(sudut[1] if isinstance(sudut,tuple) else sudut), 0)
    # leher + kepala
    zl = zb + H/2
    kotak("leher", (0.24,0.24,0.08), (0,0,zl+0.03), c["kulit"], 0.02, root)
    kp = bpy.data.objects.new("pkepala", None); sc.collection.objects.link(kp); kp.parent = root
    kp.location = (0,0,zl+0.06)
    zk = HH/2
    kepala_bulat(kp, zk, c["kulit_rgb"], c["muka"])
    c["wajah"](kp, zk)
    c["rambut"](kp, zk)
    kp.rotation_euler = c.get("rot_kepala", (0,0,0))
    return root

FD = -HD/2 - 0.004   # muka depan

def silinder(nama, uk, pos, m, induk, bevel=0.06):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=pos)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new("bv","BEVEL"); bv.width = bevel; bv.segments = 8; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = induk
    return o

def kepala_bulat(kp, zk, kulit_rgb, muka_png):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=(0,0,zk))
    o = bpy.context.object; o.name = "kepala"; o.scale = (HW, HD, HH); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new("bv","BEVEL"); bv.width = 0.075; bv.segments = 8; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth(); o.parent = kp
    m = bpy.data.materials.new("kulit_muka"); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.5
    b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Radius"].default_value = (0.4,0.15,0.1)
    b.inputs["Subsurface Scale"].default_value = 0.03
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    import json
    meta = json.load(open(os.path.join(TEX, "wajah.json")))[os.path.basename(muka_png)[6:-4]]
    fw = HW*0.66*meta["w"]/606; fh = fw*meta["h"]/meta["w"]; zc = 0.035 if "bunda" in muka_png else -0.01
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation="MULTIPLY_ADD"; mu.inputs[1].default_value = 1/fw; mu.inputs[2].default_value = 0.5
    mv = nt.nodes.new("ShaderNodeMath"); mv.operation="MULTIPLY_ADD"; mv.inputs[1].default_value = 1/fh; mv.inputs[2].default_value = 0.5 - zc/fh
    nt.links.new(sep.outputs[0], mu.inputs[0]); nt.links.new(sep.outputs[2], mv.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mu.outputs[0], cb.inputs[0]); nt.links.new(mv.outputs[0], cb.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(muka_png); t.extension = "CLIP"
    t.interpolation = "Cubic"
    nt.links.new(cb.outputs[0], t.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sn.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = -0.25
    nt.links.new(sn.outputs[1], lt.inputs[0])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"
    nt.links.new(t.outputs["Alpha"], ml.inputs[0]); nt.links.new(lt.outputs[0], ml.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*kulit_rgb,1)
    nt.links.new(ml.outputs[0], mx.inputs[0]); nt.links.new(t.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    o.data.materials.append(m)

def mata(kp, zk, *, alis_miring=8, kelopak=0.0, ukuran=1.0, bulu=False, lirik=0.0, alis_tebal=1.0):
    for sx in (-1,1):
        ex = sx*0.12
        kotak("putih", (0.105*ukuran, 0.01, 0.07*ukuran), (ex, FD, zk+0.02), PUTIH, 0.02, kp)
        kotak("iris", (0.06*ukuran, 0.012, 0.066*ukuran), (ex+lirik, FD-0.003, zk+0.018), HITAM, 0.02, kp)
        kotak("kilau", (0.018,0.014,0.018), (ex+lirik+0.015, FD-0.006, zk+0.035), PUTIH, 0.005, kp)
        kotak("kelopak", (0.115*ukuran, 0.014, 0.016), (ex, FD-0.004, zk+0.055*ukuran-kelopak), HITAM, 0.006, kp)
        kotak("alis", (0.12, 0.012, 0.022*alis_tebal), (ex, FD, zk+0.1), HITAM, 0.008, kp, rot=(0, sx*R(-alis_miring), 0))
        if bulu:
            kotak("bulu", (0.03,0.012,0.012), (ex+sx*0.06, FD-0.004, zk+0.065), HITAM, 0.003, kp, rot=(0, sx*R(-35), 0))

def rambut_acak(kp, zk, m, seed, n=26, poni=True, panjang=False):
    rnd = random.Random(seed)
    kotak("tutup", (HW+0.05, HD+0.05, 0.12), (0, 0.01, zk+HH/2+0.03), m, 0.05, kp)
    kotak("belakang", (HW+0.05, 0.08, HH*0.75), (0, HD/2+0.015, zk+HH*0.15), m, 0.03, kp)
    for sx in (-1,1):
        kotak("samping", (0.05, HD*0.7, HH*0.5), (sx*(HW/2+0.015), 0.06, zk+HH*0.22), m, 0.02, kp)
    for i in range(n):
        x = rnd.uniform(-HW/2, HW/2); y = rnd.uniform(-HD/2, HD/2)
        kotak("helai", (rnd.uniform(0.14,0.22), rnd.uniform(0.16,0.26), rnd.uniform(0.06,0.09)),
              (x, y, zk+HH/2+0.06+rnd.uniform(0,0.04)), m, 0.035, kp,
              rot=(rnd.uniform(-0.45,0.25)+(-0.3 if y<0 else 0.25), rnd.uniform(-0.45,0.45), rnd.uniform(-0.8,0.8)))
    if poni:
        for i, x in enumerate((-0.2,-0.1,0.0,0.1,0.19)):
            kotak("poni", (0.13, 0.06, rnd.uniform(0.17,0.24)), (x, -HD/2-0.025, zk+HH*0.33), m, 0.025, kp,
                  rot=(R(-12), R(rnd.uniform(-28,28)+x*60), R(rnd.uniform(-10,10))))
    for sx in (-1,1):
        for k in range(3):
            kotak("jambang", (0.07,0.12,0.1), (sx*(HW/2+0.035), -0.05+k*0.12, zk+HH*0.3+rnd.uniform(-0.03,0.03)), m, 0.025, kp,
                  rot=(rnd.uniform(-0.4,0.4), sx*0.3, rnd.uniform(-0.4,0.4)))

def helai(kp, pos, arah, panjang, tebal, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1)
    o = bpy.context.object; o.scale = (tebal*1.1, tebal*0.6, panjang*0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in o.data.vertices:   # ujung meruncing
        t = (v.co.z/(panjang*0.5)+1)/2
        k = 1.0 - 0.75*t**2
        v.co.x *= k; v.co.y *= k
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    from mathutils import Vector
    v = Vector(arah).normalized()
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0,0,1)).rotation_difference(v)
    o.location = Vector(pos) + v*panjang*0.45
    o.parent = kp
    return o

def rambut_helai(kp, zk, m, seed):
    rnd = random.Random(seed)
    # dasar bervolume
    kotak("dasar", (HW+0.09, HD+0.09, 0.26), (0, 0.02, zk+HH/2+0.02), m, 0.12, kp, seg=6)
    kotak("belakang", (HW+0.08, 0.1, HH*0.8), (0, HD/2+0.02, zk+HH*0.12), m, 0.05, kp, seg=5)
    for sx in (-1,1):
        kotak("samping", (0.07, HD*0.75, HH*0.48), (sx*(HW/2+0.02), 0.05, zk+HH*0.2), m, 0.03, kp)
    top = zk+HH/2+0.12
    # helai atas mengembang ke segala arah
    for i in range(80):
        a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(0.05, 0.27)
        x, y = math.cos(a)*r, math.sin(a)*r*0.9
        arah = (x*3+rnd.uniform(-0.25,0.25), y*3+rnd.uniform(-0.25,0.25)-0.35, rnd.uniform(-0.2,0.12))
        helai(kp, (x, y, top-0.05), arah, rnd.uniform(0.18,0.3), rnd.uniform(0.045,0.07), m)
    # poni jatuh menutup dahi
    for i in range(14):
        x = rnd.uniform(-0.25, 0.25)
        helai(kp, (x, -HD/2+0.03, zk+HH/2+0.08), (x*1.5+rnd.uniform(-0.6,0.6), -0.5, -1.0), rnd.uniform(0.15,0.27), rnd.uniform(0.045,0.065), m)
    # sisi dan tengkuk
    for sx in (-1,1):
        for k in range(4):
            helai(kp, (sx*(HW/2+0.02), -0.15+k*0.12, zk+HH*0.38), (sx*0.5, rnd.uniform(-0.2,0.3), -1.0), rnd.uniform(0.15,0.22), 0.05, m)
    for k in range(6):
        x = -0.25+k*0.1
        helai(kp, (x, HD/2+0.05, zk+HH*0.3), (x*0.5, 0.5, -1.0), rnd.uniform(0.18,0.25), 0.06, m)

# ---------------- tokoh ----------------
def arga():
    kulit = polos("kulit", (0.6,0.36,0.23), 0.5, sss=0.12); kulit_rgb=(0.6,0.36,0.23); muka=os.path.join(TEX, "wajah_arga.png")
    hoodie = kain("hoodie", (0.08,0.22,0.17), 0.85, 0.3)          # hijau hutan
    rib = kain("rib", (0.06,0.17,0.13), 0.9, 0.5, 400)
    tali_m = polos("tali", (0.92,0.9,0.85), 0.6)
    def detail(root, zb):
        # tudung di leher
        kotak("tudung_bel", (0.5, 0.14, 0.26), (0, D/2-0.05, zb+H/2+0.08), hoodie, 0.06, root)
        for sx in (-1,1):
            kotak("tudung_sisi", (0.1, 0.42, 0.18), (sx*0.21, 0.0, zb+H/2+0.05), hoodie, 0.05, root)
        kotak("tudung_depan", (0.34, 0.06, 0.06), (0, -D/2+0.02, zb+H/2+0.01), hoodie, 0.03, root)
        for sx in (-1,1):
            tali((sx*0.07, -D/2-0.012, zb+H/2-0.17), 0.3, tali_m, root)
        kotak("saku", (0.5, 0.03, 0.24), (0, -D/2-0.01, zb-H*0.17), hoodie, 0.015, root)
        kotak("saku_tepi", (0.5, 0.035, 0.025), (0, -D/2-0.013, zb-H*0.17+0.12), rib, 0.008, root)
        kotak("rib_bawah", (W+0.01, D+0.01, 0.07), (0,0,zb-H/2+0.035), rib, 0.015, root)
        kotak("logo", (0.16,0.01,0.05), (0.2, -D/2-0.006, zb+H*0.25), polos("sablon",(0.9,0.75,0.4),0.6), 0.005, root)
    def wajah(kp, zk):
        pass
    def rambut(kp, zk): rambut_helai(kp, zk, polos("rambut",(0.025,0.02,0.018),0.4), 7)
    return dict(kulit_rgb=kulit_rgb, muka=muka, kulit=kulit, baju=hoodie, manset=rib, celana=kain("jins_hitam",(0.05,0.05,0.06),0.85,0.35,220),
                sepatu=polos("sneaker",(0.94,0.94,0.93),0.55), sol=polos("sol",(0.8,0.8,0.78),0.7),
                detail=detail, wajah=wajah, rambut=rambut, lengan_kanan=4, lengan_kiri=4,
                rot_kepala=(0,0,R(-6)))

def nayla():
    kulit = polos("kulit", (0.66,0.42,0.3), 0.5, sss=0.12); kulit_rgb=(0.66,0.42,0.3); muka=os.path.join(TEX, "wajah_nayla.png")
    sweter = kain("sweter", (0.62,0.52,0.78), 0.9, 0.45, 260)        # lavender rajut
    rib = kain("rib", (0.55,0.45,0.7), 0.9, 0.6, 420)
    kemeja = polos("kemeja", (0.97,0.96,0.93), 0.6)
    def detail(root, zb):
        for sx in (-1,1):
            kotak("kerah", (0.2, 0.05, 0.12), (sx*0.1, -D/2-0.01, zb+H/2-0.05), kemeja, 0.015, root, rot=(0, sx*R(-28), 0))
        kotak("rib_bawah", (W+0.01, D+0.01, 0.08), (0,0,zb-H/2+0.04), rib, 0.015, root)
        kotak("ujung_kemeja", (W-0.06, D-0.01, 0.05), (0,0,zb-H/2-0.02), kemeja, 0.01, root)
        # rajutan kepang tengah
        for k in range(6):
            kotak("kepang", (0.09,0.02,0.11), (0, -D/2-0.006, zb+0.25-k*0.11), rib, 0.02, root, rot=(0, R(25 if k%2 else -25),0))
        kotak("pin", (0.06,0.015,0.06), (-0.24, -D/2-0.008, zb+0.2), polos("pin",(0.95,0.75,0.3),0.3,metal=0.6), 0.01, root)
    def wajah(kp, zk):
        pass
    def rambut(kp, zk):
        m = polos("rambut",(0.04,0.028,0.024),0.45)
        silinder("dasar", (HW+0.08, HD+0.08, 0.28), (0, 0.02, zk+HH/2+0.02), m, kp, 0.12)
        silinder("belakang", (HW+0.12, HD*0.6, HH*1.5), (0, HD*0.27, zk-HH*0.15), m, kp, 0.05)
        for sx in (-1,1):
            kotak("panjang", (0.09, HD*0.55, HH*1.4), (sx*(HW/2+0.03), -0.02, zk-HH*0.15), m, 0.04, kp)
        rnd = random.Random(5)
        for x in (-0.24,-0.17,-0.1,-0.03,0.04,0.11,0.18,0.24):
            helai(kp, (x, -HD/2+0.03, zk+HH/2+0.08), (x*0.4+rnd.uniform(-0.12,0.12), -0.3, -1.0), rnd.uniform(0.18,0.22), 0.065, m)
        kotak("jepit", (0.12,0.03,0.035), (0.2, -HD/2-0.04, zk+HH*0.47), polos("jepit",(0.98,0.85,0.4),0.3), 0.01, kp, rot=(0,R(-12),0))
    return dict(kulit_rgb=kulit_rgb, muka=muka, kulit=kulit, baju=sweter, manset=rib, celana=kain("jins_muda",(0.42,0.55,0.72),0.8,0.35,220),
                lipatan=kain("lipat",(0.36,0.48,0.65),0.8,0.3), sepatu=polos("sepatu",(0.95,0.9,0.82),0.5),
                sol=polos("sol",(0.75,0.6,0.45),0.6), detail=detail, wajah=wajah, rambut=rambut,
                lengan_kiri=6, lengan_kanan=6, rot_kepala=(0,R(4),R(6)))

def bunda():
    kulit = polos("kulit", (0.63,0.39,0.27), 0.5, sss=0.12); kulit_rgb=(0.63,0.39,0.27); muka=os.path.join(TEX, "wajah_bunda.png")
    kerudung = kain("kerudung", (0.8,0.48,0.46), 0.9, 0.2, 150)
    tunik = tekstur("tunik", os.path.join(TEX, "parang.png"), 1.3)
    rok = kain("rok", (0.25,0.15,0.13), 0.8, 0.25, 200)
    def detail(root, zb):
        kotak("tunik_bawah", (W+0.03, D+0.03, 0.34), (0,0,zb-H/2-0.15), tunik, 0.03, root)
        kotak("kerudung_dada", (W*0.8, D+0.08, 0.4), (0, 0.0, zb+H/2-0.14), kerudung, 0.16, root, seg=8)
        kotak("bros", (0.07,0.025,0.07), (0.16, -D/2-0.04, zb+H/2-0.14), polos("bros",(0.95,0.78,0.35),0.25,metal=0.8), 0.01, root)
    def wajah(kp, zk):
        pass
    def rambut(kp, zk):
        silinder("kerudung", (HW+0.11, HD+0.06, HH+0.16), (0, 0.065, zk+0.03), kerudung, kp, 0.09)
        silinder("inner", (HW+0.03, HD+0.02, 0.05), (0, 0.0, zk+HH/2-0.025), polos("inner",(0.96,0.9,0.85),0.8), kp, 0.02)
    return dict(kulit_rgb=kulit_rgb, muka=muka, kulit=kulit, baju=tunik, rok=rok, motif_rok=tunik, sepatu=polos("selop",(0.45,0.25,0.18),0.5),
                detail=detail, wajah=wajah, rambut=rambut, lengan_kiri=5, lengan_kanan=5, rot_kepala=(0,R(-3),R(4)))

def abah():
    kulit = polos("kulit", (0.52,0.31,0.19), 0.5, sss=0.12); kulit_rgb=(0.52,0.31,0.19); muka=os.path.join(TEX, "wajah_abah.png")
    batik = tekstur("batik", os.path.join(TEX, "kawung.png"), 1.1)
    def detail(root, zb):
        for sx in (-1,1):
            kotak("kerah", (0.2, 0.06, 0.12), (sx*0.1, -D/2-0.01, zb+H/2-0.05), batik, 0.015, root, rot=(0, sx*R(-25), 0))
        for k in range(4):
            kotak("kancing", (0.035,0.02,0.035), (0, -D/2-0.008, zb+0.3-k*0.2), polos("kancing",(0.9,0.85,0.7),0.3), 0.008, root)
        kotak("saku", (0.17,0.02,0.16), (-0.24, -D/2-0.006, zb+0.17), batik, 0.01, root)
        kotak("pena", (0.022,0.03,0.12), (-0.2, -D/2-0.016, zb+0.25), polos("pena",(0.75,0.72,0.7),0.3,metal=0.7), 0.005, root)
    def wajah(kp, zk):
        BINGKAI = polos("bingkai",(0.2,0.12,0.06),0.3)
        for sx in (-1,1):
            cx = sx*0.111; f = FD-0.022
            for dz in (0.045, -0.04):
                kotak("kc", (0.13,0.012,0.016), (cx, f, zk+0.022+dz), BINGKAI, 0.004, kp)
            for dx in (-0.065, 0.065):
                kotak("kc", (0.016,0.012,0.1), (cx+dx, f, zk+0.025), BINGKAI, 0.004, kp)
            kotak("gagang", (0.014, HD*0.55, 0.016), (sx*(HW/2+0.004), -HD*0.22, zk+0.065), BINGKAI, 0.004, kp)
        kotak("kc_tengah", (0.1,0.012,0.016), (0, FD-0.022, zk+0.055), BINGKAI, 0.004, kp)
        uban = polos("uban",(0.3,0.29,0.28),0.5)
        kotak("kumis", (0.2,0.03,0.045), (0, FD-0.012, zk-0.095), uban, 0.02, kp)
    def rambut(kp, zk):
        uban = polos("uban2",(0.3,0.29,0.28),0.5)
        for sx in (-1,1):
            kotak("jambang", (0.04, HD*0.55, HH*0.35), (sx*(HW/2+0.01), 0.06, zk+HH*0.18), uban, 0.015, kp)
        peci = kain("peci",(0.02,0.02,0.024),0.55,0.6,900); RAMBUT_HITAM_TIPIS = polos("rambut_tipis",(0.02,0.02,0.024),0.5)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.5, radius2=0.46, depth=1)
        o = bpy.context.object; o.scale = (HW*0.98, (HD-0.02)*0.98, 0.18); bpy.ops.object.transform_apply(scale=True)
        o.location = (0, 0.01, zk+HH/2+0.06); bv = o.modifiers.new("bv","BEVEL"); bv.width=0.015; bv.segments=3
        bpy.ops.object.shade_smooth(); o.data.materials.append(peci); o.parent = kp
        # lekukan atas peci
        kotak("lekuk", (0.012, HD*0.7, 0.012), (0, 0.01, zk+HH/2+0.15), polos("lekuk",(0.01,0.01,0.012),0.6), 0.004, kp)
        kotak("bawah_peci", (HW, HD-0.03, 0.03), (0, 0.01, zk+HH/2-0.02), RAMBUT_HITAM_TIPIS, 0.01, kp)
    return dict(kulit_rgb=kulit_rgb, muka=muka, kulit=kulit, baju=batik, lengan=batik, kulit_lengan=0.42, manset=batik,
                celana=kain("khaki",(0.55,0.45,0.3),0.8,0.25), sepatu=polos("pantofel",(0.18,0.09,0.05),0.25),
                detail=detail, wajah=wajah, rambut=rambut, lengan_kiri=4, lengan_kanan=4, rot_kepala=(0,0,R(5)))

c = {"arga":arga,"nayla":nayla,"bunda":bunda,"abah":abah}[NAMA]()
root = susun(c)
root.rotation_euler = (0,0,R({"arga":-14,"nayla":14,"bunda":12,"abah":-12}[NAMA]))
skala = {"bunda":0.93}.get(NAMA, 1.0); root.scale = (skala,)*3

# studio
latar = polos("studio", (0.78,0.74,0.69), 0.9)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0,0,0)); bpy.context.object.data.materials.append(latar)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0,6,0), rotation=(R(90),0,0)); bpy.context.object.data.materials.append(latar)

tinggi = SH+LH+H+0.06+HH+0.15
bpy.ops.object.camera_add(location=(0, -5.1, tinggi*0.55)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 50
cam.rotation_euler = (R(90), 0, 0)
cam.location.z = tinggi*0.5 - 0.02
def lampu(pos, e, col, size, rot):
    bpy.ops.object.light_add(type="AREA", location=pos, rotation=rot); l = bpy.context.object
    l.data.energy = e; l.data.color = col; l.data.size = size
lampu((-2.5,-3.5,4.2), 380, (1.0,0.9,0.78), 3, (R(50),0,R(-35)))
lampu((3.0,-3.0,2.0), 110, (0.9,0.93,1.0), 4, (R(70),0,R(45)))
lampu((0,2.5,4.0), 160, (1.0,0.85,0.7), 2, (R(-40),0,0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.9,0.88,0.85,1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.22

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPEL","16")); sc.cycles.use_denoising = True
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.render.resolution_percentage = int(os.environ.get("PERSEN","100"))
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.15
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
