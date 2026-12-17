"""Bahan (material) Cycles untuk gaya mainan: plastik doff, warna hangat."""
import bpy


def warna(hex_):
    """'#ffaa33' -> RGBA linear untuk Blender."""
    h = hex_.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def _baru(nama):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    return m, nt, out


def polos(nama, hex_, kasar=0.55, kilap=0.0, sss=0.0):
    m, nt, out = _baru(nama)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = warna(hex_)
    p.inputs["Roughness"].default_value = kasar
    if kilap:
        p.inputs["Coat Weight"].default_value = kilap
        p.inputs["Coat Roughness"].default_value = 0.35
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.12, 0.06)
        p.inputs["Subsurface Scale"].default_value = 0.05
    nt.links.new(p.outputs[0], out.inputs[0])
    m.diffuse_color = warna(hex_)
    return m


def gambar(nama, path, kasar=0.6, alpha=False, emisi=0.0, ulang=None):
    """Bahan bertekstur gambar. alpha=True memakai kanal alpha gambar (wajah, stiker)."""
    m, nt, out = _baru(nama)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = kasar
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path), check_existing=True)
    t.interpolation = "Cubic"
    if ulang:
        mp = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.inputs["Scale"].default_value = (ulang[0], ulang[1], 1)
        nt.links.new(tc.outputs["UV"], mp.inputs[0])
        nt.links.new(mp.outputs[0], t.inputs[0])
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    if emisi:
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emisi
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def cahaya(nama, hex_, kuat=8.0):
    """Bahan yang menyala (bohlam, layar)."""
    m, nt, out = _baru(nama)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = warna(hex_)
    e.inputs["Strength"].default_value = kuat
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def kaca(nama, hex_="#e8f4f0", kasar=0.05):
    m, nt, out = _baru(nama)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = warna(hex_)
    p.inputs["Roughness"].default_value = kasar
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["IOR"].default_value = 1.45
    nt.links.new(p.outputs[0], out.inputs[0])
    return m
