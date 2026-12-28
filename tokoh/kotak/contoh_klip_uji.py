"""Klip uji gerak keluarga kotak (disetujui Xb 28 Des 2026): Arga berjalan masuk dan bicara, Kak Nayla duduk, Bunda menjawab, Abah duduk di sofa.
python3 contoh_klip_uji.py -- folder_frame   (PERSEN, SAMPEL, DARI, SAMPAI)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import tokoh_kotak as TK, gerak_kotak as GK
R = math.radians
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; sc.render.fps = 30
F0, F1 = 1, 280
VO = os.environ.get("VO", "/mnt/project-files/arga/lomba-masak/vo-bagian1/")  # folder rekaman uji
A_ARGA, T_ARGA = 106, "Masak... air, Bu."
A_BUNDA, T_BUNDA = 170, "Ikut saja, Ga. Siapa tahu kamu berbakat."

# ---------------- ruang keluarga (baru)
P = TK.polos
def kayu_lantai():
    m = bpy.data.materials.new("lantai"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.6; br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (0.52, 0.32, 0.18, 1); br.inputs["Color2"].default_value = (0.46, 0.27, 0.15, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.14, 0.08, 1); br.offset = 0.5; br.squash = 1
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    return m
TK.kotak("lantai", (40, 40, 0.1), (0, 0, -0.05), kayu_lantai(), 0)
DIND = P("dinding", (0.85, 0.66, 0.45), 0.9)
TK.kotak("dinding", (40, 0.2, 14), (0, 3.2, 7), DIND, 0)
TK.kotak("plint", (40, 0.1, 0.2), (0, 3.06, 0.1), P("plint", (0.45, 0.27, 0.16), 0.5), 0.01)
SOFA = TK.kain("sofa", (0.62, 0.22, 0.16), 0.85, 0.3)
TK.kotak("sofa_duduk", (2.6, 1.0, 0.5), (-2.6, 2.35, 0.25), SOFA, 0.08)
TK.kotak("sofa_sandar", (2.6, 0.35, 0.9), (-2.6, 2.85, 0.9), SOFA, 0.08)
for sx in (-1, 1): TK.kotak("sofa_lengan", (0.3, 1.05, 0.75), (-2.6 + sx * 1.4, 2.4, 0.5), SOFA, 0.08)
for i, c in enumerate(((0.95, 0.75, 0.3), (0.3, 0.55, 0.6))):
    TK.kotak("bantal", (0.5, 0.18, 0.45), (-3.3 + i * 1.4, 2.6, 0.75), P(f"bantal{i}", c, 0.9), 0.08, rot=(R(-12), 0, R(8 - i * 16)))
BK = P("bingkai", (0.35, 0.2, 0.1), 0.4)
for i, (fx, fz, w, h, c) in enumerate(((-2.6, 2.8, 0.8, 0.6, (0.55, 0.75, 0.85)), (-1.5, 3.0, 0.55, 0.75, (0.92, 0.75, 0.5)), (0.3, 2.9, 1.0, 0.7, (0.6, 0.78, 0.55)))):
    TK.kotak(f"bingkai{i}", (w, 0.06, h), (fx, 3.08, fz), BK, 0.015)
    TK.kotak(f"foto{i}", (w - 0.12, 0.07, h - 0.12), (fx, 3.075, fz), P(f"foto{i}", c, 0.5), 0.005)
TK.kotak("jam", (0.45, 0.08, 0.45), (1.6, 3.08, 3.3), P("jam", (0.97, 0.95, 0.9), 0.4), 0.07)
TK.kotak("jarum1", (0.025, 0.09, 0.16), (1.6, 3.03, 3.36), P("hitam", (0.02, 0.02, 0.02)), 0.002)
TK.kotak("jarum2", (0.12, 0.09, 0.025), (1.66, 3.03, 3.3), P("hitam2", (0.02, 0.02, 0.02)), 0.002)
kaca = P("kaca", (1, 0.95, 0.8), 0.2); nb = kaca.node_tree.nodes["Principled BSDF"]
nb.inputs["Emission Color"].default_value = (1, 0.9, 0.7, 1); nb.inputs["Emission Strength"].default_value = 2.5
TK.kotak("jendela", (1.4, 0.08, 1.7), (3.0, 3.08, 2.4), kaca, 0.01)
TK.kotak("kusen", (1.5, 0.1, 0.08), (3.0, 3.05, 2.4), BK, 0.01); TK.kotak("kusen2", (0.08, 0.1, 1.8), (3.0, 3.05, 2.4), BK, 0.01)
TK.kotak("gorden", (0.45, 0.14, 2.3), (2.1, 3.0, 2.3), TK.kain("gorden", (0.93, 0.82, 0.55), 0.9, 0.4), 0.06)
# lampu berdiri (sumber cahaya terlihat)
TK.silinder("tiang", (0.06, 0.06, 1.9), (-3.9, 2.6, 0.95), P("logam", (0.2, 0.18, 0.15), 0.3, metal=0.8), None, 0.005)
tudung = P("tudung", (1, 0.85, 0.6), 0.6); tb = tudung.node_tree.nodes["Principled BSDF"]
tb.inputs["Emission Color"].default_value = (1, 0.78, 0.45, 1); tb.inputs["Emission Strength"].default_value = 6
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.38, radius2=0.24, depth=0.45, location=(-3.9, 2.6, 2.05))
bpy.context.object.data.materials.append(tudung)
bpy.ops.object.light_add(type="POINT", location=(-3.9, 2.6, 1.95)); l = bpy.context.object; l.data.energy = 250; l.data.color = (1, 0.75, 0.45); l.data.shadow_soft_size = 0.3
# meja + tanaman + bangku Nayla
TK.kotak("meja", (1.1, 0.7, 0.08), (-2.6, 0.75, 0.5), BK, 0.02)
for dx in (-0.45, 0.45):
    for dy in (-0.25, 0.25): TK.kotak("kaki_meja", (0.06, 0.06, 0.46), (-2.6 + dx, 0.75 + dy, 0.23), BK, 0.01)
TK.kotak("toples", (0.2, 0.2, 0.26), (-2.8, 0.75, 0.67), P("toples", (0.9, 0.7, 0.3), 0.15), 0.04)
TK.kotak("koran", (0.4, 0.3, 0.03), (-2.4, 0.8, 0.555), P("koran", (0.9, 0.88, 0.82), 0.8), 0.005, rot=(0, 0, R(12)))
POT = P("pot", (0.72, 0.38, 0.24), 0.6); DAUN = P("daun", (0.18, 0.48, 0.2), 0.6)
def tanaman(x, y, sk):
    TK.kotak("pot", (0.5 * sk, 0.5 * sk, 0.55 * sk), (x, y, 0.275 * sk), POT, 0.05)
    for i in range(9):
        a = i * 0.7
        TK.helai(None, (x + math.cos(a) * 0.08, y + math.sin(a) * 0.08, 0.5 * sk), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0), 0.7 * sk, 0.12 * sk, DAUN, pipih=0.25, runcing=0.8)
tanaman(3.9, 2.5, 1.4); tanaman(-2.3, -3.6, 1.3); tanaman(2.9, -3.9, 1.0)
TK.kotak("karpet", (4.5, 2.6, 0.02), (0, -0.1, 0.01), TK.tekstur("karpet", "kawung.png", 0.6), 0.01)
TK.kotak("bangku", (0.9, 0.6, 0.5), (3.0, 1.5, 0.25), TK.kain("bangku", (0.3, 0.45, 0.6), 0.8, 0.3), 0.06)

# ---------------- tokoh
abah = TK.buat("abah", (-2.75, 2.05, 0), 10)
bunda = TK.buat("bunda", (-1.1, 0.55, 0), 24)
nayla = TK.buat("nayla", (2.2, 0.8, 0), -16)
arga = TK.buat("arga", (3.9, 0.3, 0), -90)

g_abah = GK.Gerak(abah, F0, F1); g_abah.duduk_di(F0 - 30, F0 - 10); g_abah.hidup(1)
g_bunda = GK.Gerak(bunda, F0, F1); g_bunda.hidup(2)
g_nayla = GK.Gerak(nayla, F0, F1); g_nayla.hidup(3)
g_arga = GK.Gerak(arga, F0, F1)
j_arga = GK.Jadwal(F0, F1, "senang", 4); j_bunda = GK.Jadwal(F0, F1, "netral", 5)
j_nayla = GK.Jadwal(F0, F1, "netral", 6); j_abah = GK.Jadwal(F0, F1, "netral", 7)

# Arga berjalan masuk, berhenti, menghadap Bunda
g_arga.jalan(F0, 52, (3.9, 0.3), (1.05, 0.4)); g_arga.putar_ke(54, 66, -32); g_arga.hidup(4, 0.7)
g_arga.toleh(48, 58, z=-12, x=3); j_arga.ekspresi(50, "kaget")
# Abah membaca, menoleh ke arah Arga
g_abah.toleh(F0, F0 + 1, z=8, x=-14); g_abah.toleh(46, 60, z=-30, x=0)
# Kak Nayla kaget, melangkah ke bangku, berbalik, lalu duduk
g_nayla.toleh(22, 34, z=-35); j_nayla.ekspresi(30, "kaget")
g_nayla.putar_ke(58, 64, 60)
g_nayla.jalan(62, 82, (2.2, 0.8), (3.0, 1.3), langkah=20, ayun=26)
g_nayla.putar_ke(82, 92, -12); g_nayla.toleh(82, 92, z=-25)
g_nayla.duduk_di(90, 108, tinggi=0.5); j_nayla.ekspresi(100, "senang")
# Arga menjawab Bunda, malu
j_arga.ekspresi(A_ARGA - 4, "sedih")
puncak, n = j_arga.bicara(VO + "vo_09.mp3", A_ARGA, T_ARGA)
for p in puncak: g_arga.angguk(p, 6, 9)
g_arga.toleh(A_ARGA - 6, A_ARGA + 4, z=-8, x=-4)
g_arga.lengan(1, A_ARGA, A_ARGA + 10, bahu_x=-22, bahu_y=6, siku=-65, tahan=A_ARGA + n + 4)
g_arga.gestur(1, puncak, 16)
g_arga.lengan(1, A_ARGA + n + 4, A_ARGA + n + 16, bahu_x=0, siku=0)
g_arga.lengan(0, A_ARGA + n, A_ARGA + n + 10, bahu_x=-6, siku=-20)      # garuk tengkuk tidak, cukup tangan turun pelan
g_arga.toleh(A_ARGA + n, A_ARGA + n + 10, z=-26, x=-10)
# Bunda menjawab sambil tersenyum, tangan kiri (jauh dari Arga) bergerak
g_bunda.toleh(30, 46, z=16); j_bunda.ekspresi(A_BUNDA - 8, "senang")
puncak, nb_ = j_bunda.bicara(VO + "vo_16.mp3", A_BUNDA, T_BUNDA)
for p in puncak: g_bunda.angguk(p, 5, 10)
g_bunda.lengan(0, A_BUNDA + 2, A_BUNDA + 14, bahu_x=-30, bahu_y=12, siku=-55, tahan=A_BUNDA + 70)
g_bunda.gestur(0, puncak, 14)
g_bunda.lengan(0, A_BUNDA + 70, A_BUNDA + 84, bahu_x=0, siku=0)
j_arga.ekspresi(A_BUNDA + 60, "senang"); g_arga.toleh(A_BUNDA + 56, A_BUNDA + 68, z=-14, x=4); g_arga.angguk(A_BUNDA + 80, 8, 12)
j_abah.ekspresi(A_BUNDA + 40, "senang"); g_abah.angguk(A_BUNDA + 50, 8, 12)
for g in (g_abah, g_bunda, g_nayla, g_arga): g.tulis()
pasangan = ((abah, j_abah), (bunda, j_bunda), (nayla, j_nayla), (arga, j_arga))

# ---------------- cahaya dan kamera
def area(pos, e, col, size, sasaran):
    bpy.ops.object.light_add(type="AREA", location=pos); l = bpy.context.object
    l.data.energy = e; l.data.color = col; l.data.size = size
    c = l.constraints.new("TRACK_TO"); c.target = sasaran
tgt = TK.kosong("pusat", (0.3, 0.8, 1.6))
area((3.5, -4.0, 5.0), 420, (1.0, 0.86, 0.68), 4, tgt)
area((-4.0, -4.5, 3.0), 150, (0.85, 0.9, 1.0), 5, tgt)
area((0.5, 1.5, 6.5), 160, (1.0, 0.85, 0.7), 4, tgt)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.92, 0.82, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.2

def kamera(nama, pos, sasaran, lensa):
    bpy.ops.object.camera_add(location=pos); c = bpy.context.object; c.name = nama; c.data.lens = lensa
    t = TK.kosong("sasaran_" + nama, sasaran); k = c.constraints.new("TRACK_TO"); k.target = t
    c.data.dof.use_dof = True; c.data.dof.focus_object = t; c.data.dof.aperture_fstop = 5.6
    return c
cam_a = kamera("A", (-0.3, -8.6, 1.75), (-0.3, 1.0, 1.45), 30)
cam_c = kamera("C", (2.5, -3.2, 1.8), (3.0, 1.3, 1.3), 30)
cam_b = kamera("B", (0.0, -5.6, 2.2), (0.0, 0.5, 1.7), 28)
TK.atur_render(1080, 1920, int(os.environ.get("PERSEN", "50")), int(os.environ.get("SAMPEL", "12")))
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
dari, sampai = int(os.environ.get("DARI", F0)), int(os.environ.get("SAMPAI", F1))
for f in range(dari, sampai + 1):
    sc.frame_set(f)
    sc.camera = cam_a if f < 59 else (cam_c if f < 101 else cam_b)
    for r, j in pasangan: j.pasang(r, f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
print("OK")
