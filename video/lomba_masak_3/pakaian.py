"""Pakaian baru Lomba Masak bagian 3 (malam tahun baru). Gudang di shot 1-7 masih malam yang sama dengan akhir
bagian 2, jadi Arga dan Kak Nayla tetap memakai baju bagian 2 (pakaian_gudang). Mulai lapangan RT semua ganti baju.

Hanya bahan objek di adegan ini yang diganti, ditambah celemek peserta dan bando baru; file tokoh tidak diubah.
- Arga: kaos putih bergambar kembang api, celana panjang hitam, celemek peserta merah bernomor 7.
- Kak Nayla: jaket jins di atas kaos kuning, celana krem, bando bintang.
- Bunda: gamis merah marun, kerudung kuning kunyit.
- Abah: kemeja koko biru tua, peci hitam, sarung abu-abu.
- Pak RT: kemeja batik hijau baru. Bu Wati: kebaya oranye dengan celemek bunga.
"""
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont

from arga import bahan as M, bentuk as B
from arga.gerak import _fcurves

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"


def _kembang_api_kaos(p):
    import math
    im = Image.new("RGB", (512, 512), (246, 246, 240))
    d = ImageDraw.Draw(im)
    for cx, cy, rr, w in ((200, 200, 90, (230, 70, 80)), (320, 290, 70, (60, 140, 230)), (230, 330, 50, (245, 190, 40))):
        for i in range(14):
            a = i / 14 * 6.283
            d.line([(cx + math.cos(a) * rr * 0.3, cy + math.sin(a) * rr * 0.3), (cx + math.cos(a) * rr, cy + math.sin(a) * rr)], fill=w, width=7)
            d.ellipse([cx + math.cos(a) * rr - 6, cy + math.sin(a) * rr - 6, cx + math.cos(a) * rr + 6, cy + math.sin(a) * rr + 6], fill=w)
    im.save(p)
    return p


def _jins(p):
    im = Image.new("RGB", (512, 512), (76, 112, 160))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 6):
        d.line([(x, 0), (x + 40, 512)], fill=(86, 124, 172), width=2)
    d.line([(256, 0), (256, 512)], fill=(230, 180, 80), width=4)
    im.save(p)
    return p


def _koko(p):
    im = Image.new("RGB", (512, 512), (30, 52, 104))
    d = ImageDraw.Draw(im)
    for y in range(40, 512, 60):
        d.ellipse([248, y, 264, y + 16], fill=(230, 220, 190))
    for x in (180, 332):
        d.line([(x, 0), (x, 512)], fill=(220, 190, 110), width=5)
    im.save(p)
    return p


def _batik(p, dasar, motif, titik):
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    for j, y in enumerate(range(0, 512, 72)):
        for x in range(36 if j % 2 else 0, 512, 72):
            d.polygon([(x + 36, y + 6), (x + 66, y + 36), (x + 36, y + 66), (x + 6, y + 36)], outline=motif, width=6)
            d.ellipse([x + 30, y + 30, x + 42, y + 42], fill=titik)
    im.save(p)
    return p


def _kotak_abu(p):
    im = Image.new("RGB", (512, 512), (120, 122, 128))
    d = ImageDraw.Draw(im)
    for i in range(0, 512, 64):
        d.rectangle([i, 0, i + 20, 512], fill=(96, 98, 104))
        d.rectangle([0, i, 512, i + 20], fill=(96, 98, 104))
    im.save(p)
    return p


def _nomor(p, teks="7"):
    im = Image.new("RGB", (512, 640), (206, 40, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([90, 120, 422, 470], fill=(250, 248, 240))
    f = ImageFont.truetype(str(FONT), 300)
    w = d.textlength(teks, font=f)
    d.text(((512 - w) / 2, 120), teks, font=f, fill=(30, 30, 40))
    f2 = ImageFont.truetype(str(FONT), 56)
    w = d.textlength("PESERTA", font=f2)
    d.text(((512 - w) / 2, 520), "PESERTA", font=f2, fill=(255, 230, 120))
    im.save(p)
    return p


def _ganti(t, potongan, bahan):
    for o in t.akar.children_recursive:
        if o.type == "MESH" and any(o.name == f"{t.nama}_{k}" for k in potongan):
            o.data.materials.clear()
            o.data.materials.append(bahan)


def _semua_bahan(t, nama_bahan, bahan):
    for o in t.akar.children_recursive:
        if o.type == "MESH" and o.active_material and o.active_material.name == nama_bahan:
            o.active_material = bahan


def _sumber_warna(nt_baru, mat):
    """Salin sumber Base Color bahan polos/gambar ke node tree baru; hasil: soket keluaran warna."""
    p = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    soket = p.inputs["Base Color"]
    if not soket.is_linked:
        rgb = nt_baru.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = tuple(soket.default_value)
        return rgb.outputs[0], p.inputs["Roughness"].default_value
    tex = soket.links[0].from_node
    t = nt_baru.nodes.new("ShaderNodeTexImage")
    t.image = tex.image
    t.interpolation = tex.interpolation
    if tex.inputs[0].is_linked:
        mp0 = tex.inputs[0].links[0].from_node
        mp = nt_baru.nodes.new("ShaderNodeMapping")
        tc = nt_baru.nodes.new("ShaderNodeTexCoord")
        mp.inputs["Scale"].default_value = tuple(mp0.inputs["Scale"].default_value)
        nt_baru.links.new(tc.outputs["UV"], mp.inputs[0])
        nt_baru.links.new(mp.outputs[0], t.inputs[0])
    return t.outputs["Color"], p.inputs["Roughness"].default_value


def campur(nama, mat_a, mat_b, f_ganti):
    """Bahan yang memakai warna mat_a sampai frame f_ganti-1 lalu warna mat_b (faktor dikunci CONSTANT)."""
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    a, ka = _sumber_warna(nt, mat_a)
    b, kb = _sumber_warna(nt, mat_b)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(a, mix.inputs[6])
    nt.links.new(b, mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = kb
    nt.links.new(p.outputs[0], out.inputs[0])
    fak = mix.inputs[0]
    for f, v in ((1, 0.0), (f_ganti, 1.0)):
        fak.default_value = v
        fak.keyframe_insert("default_value", frame=f)
    for fc in _fcurves(nt):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    m["_konstan"] = 1
    return m


def ganti_pada(t, potongan, bahan_b, f_ganti):
    """Bahan potongan tokoh berganti dari bahan sekarang ke bahan_b mulai frame f_ganti."""
    cache = {}
    for o in t.akar.children_recursive:
        if o.type == "MESH" and any(o.name == f"{t.nama}_{k}" for k in potongan) and o.active_material:
            a = o.active_material
            if a.name not in cache:
                cache[a.name] = campur(f"{a.name}_ke_{bahan_b.name}", a, bahan_b, f_ganti)
            o.data.materials.clear()
            o.data.materials.append(cache[a.name])


BAJU = ("dada", "lengan_baju_L", "lengan_baju_R")
KAKI = ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1")


def bahan_malam(folder):
    """Bahan baju malam tahun baru per tokoh: {tokoh: [(potongan, bahan)]}."""
    folder = Path(folder) / "pakaian3"
    folder.mkdir(parents=True, exist_ok=True)
    return {
        "arga": [(BAJU, M.gambar("lm3_arga_kaos", _kembang_api_kaos(folder / "kaos_kembang_api.png"), kasar=0.85)),
                 (KAKI, M.polos("lm3_arga_celana", "#26262c", kasar=0.85)),
                 (("sepatu_-1", "sepatu_1"), M.polos("lm3_arga_sepatu", "#f2f2ee", kasar=0.6))],
        "nayla": [(("dada",), M.polos("lm3_nayla_kaos", "#f6cc2e", kasar=0.85)),
                  (("lengan_baju_L", "lengan_baju_R"), M.gambar("lm3_nayla_jins", _jins(folder / "jins.png"), kasar=0.85)),
                  (KAKI, M.polos("lm3_nayla_celana", "#e2d0aa", kasar=0.85))],
        "bunda": [(BAJU + ("sarung",), M.polos("lm3_bunda_gamis", "#7a1f2e", kasar=0.8))],
        "abah": [(BAJU, M.gambar("lm3_abah_koko", _koko(folder / "koko.png"), kasar=0.8)),
                 (KAKI + ("sarung",), M.gambar("lm3_abah_sarung", _kotak_abu(folder / "sarung_abu.png"), kasar=0.85))],
        "pak_rt": [(BAJU, M.gambar("lm3_rt_batik", _batik(folder / "batik_hijau.png", (36, 120, 70), (240, 210, 120), (200, 70, 50)), kasar=0.8))],
        "bu_wati": [(BAJU + ("sarung",), M.polos("lm3_wati_kebaya", "#ee8a2a", kasar=0.8))],
    }


def pakai_malam(t, daftar, f_ganti=None):
    """f_ganti None: langsung baju malam. Kalau ada, baju lama dipakai sampai f_ganti-1."""
    for potongan, bahan in daftar:
        if f_ganti:
            ganti_pada(t, potongan, bahan, f_ganti)
        else:
            _ganti(t, potongan, bahan)


def kerudung_bunda(t):
    _semua_bahan(t, "bunda_kerudung", M.polos("lm3_bunda_kerudung", "#e8b23a", kasar=0.75))


def peci_abah(t, kol):
    kw, kd, kh = t.ukuran_kepala
    return B.kotak("peci_abah3", (kw * 0.86, kd * 0.86, 0.16), (0, 0.01, kh + 0.09), 0.03,
                   bahan=M.polos("lm3_peci", "#1d1a1c", kasar=0.45), induk=t.kepala, koleksi=kol)


def bando_nayla(t, kol):
    kw, kd, kh = t.ukuran_kepala
    ob = B.kotak("bando_nayla3", (kw * 1.04, 0.05, 0.05), (0, 0.02, kh + 0.06), 0.02,
                 bahan=M.polos("lm3_bando", "#e8473c", kasar=0.5), induk=t.kepala, koleksi=kol)
    for s in (-1, 1):
        B.bola(f"bintang_bando3_{s}", 0.045, (s * 0.12, -0.02, 0.06), (1, 0.4, 1), bahan=M.polos("lm3_bintang", "#ffd23a", kilap=0.4),
               induk=ob, koleksi=kol, seg=10)
    return ob


def celemek_nomor(t, kol, folder):
    """Celemek peserta merah bernomor 7 (objek baru, anak dada Arga)."""
    folder = Path(folder) / "pakaian3"
    dada = bpy.data.objects[f"{t.nama}_dada"]
    bpy.context.view_layer.update()
    ukur = dada.dimensions
    ob = B.kotak("celemek_nomor3", (0.44, 0.02, 0.6), (0, -ukur.y / 2 / max(dada.scale.y, 1e-6) - 0.012, -0.1), 0.02,
                 bahan=M.polos("lm3_celemek", "#ce282e", kasar=0.85), induk=dada, koleksi=kol)
    B.bidang("celemek_nomor3_muka", 0.3, 0.375, (0, -0.012, 0.05), (0, 0, 0),
             bahan=M.gambar("lm3_nomor7", _nomor(folder / "nomor7.png"), kasar=0.8), induk=ob, koleksi=kol)
    return ob
