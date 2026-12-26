"""Keluarga Arga versi 23, disetujui Xb 26 Des 2026 ("Simpan").

Dibangun dari tokoh/keluarga_balok.py lalu kepala diganti bentuk baru yang lembut. Gayanya mengikuti pengerjaan
video Kacaurus (badan gempal, kepalan bulat besar, sepatu bot besar, permukaan seperti dipahat tangan, sendi siku,
pergelangan, lutut dan mata kaki), sedangkan wajah, rambut dan baju tetap milik keluarga Arga.

Pakai:
    from tokoh import keluarga_baru as KB2
    T = KB2.buat(folder, kol_tokoh, kol_tanpa_garis)
    T["arga"].taruh(x, y, 0, putar, KB2.SKALA["arga"])
    KB2.tekuk_siku(T["arga"], "R", 60); KB2.tekuk_lutut(T["arga"], -1, 35, angkat_paha=25)

gaya_lukis() adalah percobaan tampilan lukis kartun yang ditolak Xb ("Jangan lukisan"); jangan dipakai di video.
"""
import math
from tokoh import keluarga_balok as KB

SKALA = KB.SKALA
tekuk_siku = KB.tekuk_siku
tekuk_lutut = KB.tekuk_lutut

# (tinggi relatif, lebar relatif, tebal relatif): bawah dagu sedikit sempit, pipi penuh, atas datar membulat
PROFIL_KEPALA = [(0.0, 0.8, 0.78), (0.07, 0.92, 0.9), (0.22, 1.0, 0.97), (0.5, 1.0, 1.0),
                 (0.8, 0.985, 0.985), (0.94, 0.93, 0.93), (1.0, 0.72, 0.72)]


def _kepala_baru(t):
    import bpy
    kw, kd, kh = t.ukuran_kepala
    lama = bpy.data.objects.get(f"{t.nama}_kepala_bentuk")
    if lama:
        lama.hide_render = True; lama.hide_viewport = True
    KB._lathe(f"{t.nama}_kepala_lukis", [(0.02 + kh * z, kw / 2 * w, kd / 2 * d, 0) for z, w, d in PROFIL_KEPALA],
              t.bahan_kulit, t.kepala, t.kol, seg=36, eks=3.0)


def buat(folder, kol, kol_tg, siapa=("arga", "bunda", "abah", "nayla")):
    T = KB.buat(folder, kol, kol_tg, siapa)
    for t in T.values():
        _kepala_baru(t)
    return T


def gaya_lukis(sc, kuat_lukis=0.72, terang=1.0, kecuali=("wajah",)):
    """Ubah semua bahan adegan jadi gaya lukis kartun. Panggil sesudah lampu matahari dipasang."""
    import bpy
    from mathutils import Vector
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    L = (sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    for m in bpy.data.materials:
        if not m.use_nodes or any(k in m.name for k in kecuali):
            continue
        nt = m.node_tree
        pb = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not pb or not out or pb.inputs["Alpha"].is_linked or pb.inputs["Alpha"].default_value < 0.99:
            continue
        if not out.inputs["Surface"].is_linked or out.inputs["Surface"].links[0].from_node != pb:
            continue
        for k, v in (("Roughness", 1.0), ("Specular IOR Level", 0.0), ("Coat Weight", 0.0), ("Sheen Weight", 0.0)):
            if k in pb.inputs and not pb.inputs[k].is_linked:
                pb.inputs[k].default_value = v
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = tuple(L)
        nt.links.new(geo.outputs["Normal"], dot.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "EASE"
        cr.elements[0].position = 0.05; cr.elements[0].color = (0.58, 0.5, 0.52, 1)
        cr.elements[1].position = 0.32; cr.elements[1].color = (1.0, 0.97, 0.92, 1)
        nt.links.new(dot.outputs["Value"], ramp.inputs["Fac"])
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
        inp = pb.inputs["Base Color"]
        if inp.is_linked:
            nt.links.new(inp.links[0].from_socket, mul.inputs[6])
        else:
            mul.inputs[6].default_value = tuple(inp.default_value)
        nt.links.new(ramp.outputs["Color"], mul.inputs[7])
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = terang
        nt.links.new(mul.outputs[2], em.inputs["Color"])
        mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs["Fac"].default_value = kuat_lukis
        nt.links.new(pb.outputs["BSDF"], mix.inputs[1]); nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    fs = sc.view_layers[0].freestyle_settings; fs.crease_angle = math.radians(140)
    for ls in fs.linesets:
        ls.select_crease = True
        ls.linestyle.thickness = 1.7; ls.linestyle.alpha = 0.95
