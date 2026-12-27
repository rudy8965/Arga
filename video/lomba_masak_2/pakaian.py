"""Pakaian baru keluarga Arga untuk Lomba Masak bagian 2 (tiga hari setelah bagian 1, jadi baju diganti lagi).

Hanya bahan objek di adegan ini yang diganti, ditambah celemek baru untuk Arga; file tokoh/keluarga*.py tidak diubah.
- Arga: kaos merah bata bergambar roket kecil, celana training abu-abu dengan garis putih, celemek kebesaran.
- Kak Nayla: hoodie biru muda, celana panjang krem, ikat rambut kuning.
- Bunda: daster batik hijau tosca, kerudung krem (tanpa celemek).
- Abah: kaos oblong putih bertulisan RT 07 JUARA VOLI 2019, sarung kotak hijau, sandal jepit.
"""
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont

from arga import bahan as M, bentuk as B

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"


def _roket(p):
    im = Image.new("RGB", (512, 512), (182, 74, 52))
    d = ImageDraw.Draw(im)
    cx, cy = 256, 230
    d.ellipse([cx - 26, cy - 70, cx + 26, cy + 50], fill=(246, 240, 228))
    d.polygon([(cx - 26, cy + 20), (cx - 50, cy + 60), (cx - 20, cy + 50)], fill=(250, 200, 60))
    d.polygon([(cx + 26, cy + 20), (cx + 50, cy + 60), (cx + 20, cy + 50)], fill=(250, 200, 60))
    d.ellipse([cx - 11, cy - 30, cx + 11, cy - 8], fill=(80, 160, 230))
    d.polygon([(cx - 14, cy + 50), (cx + 14, cy + 50), (cx, cy + 90)], fill=(250, 150, 40))
    im.save(p)
    return p


def _training(p):
    im = Image.new("RGB", (512, 512), (120, 124, 132))
    d = ImageDraw.Draw(im)
    for x in (60, 440):
        d.rectangle([x, 0, x + 14, 512], fill=(240, 240, 240))
    im.save(p)
    return p


def _batik(p, dasar, motif, titik):
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    for j, y in enumerate(range(0, 512, 64)):
        for x in range(32 if j % 2 else 0, 512, 64):
            d.ellipse([x + 10, y + 10, x + 54, y + 54], outline=motif, width=6)
            d.ellipse([x + 26, y + 26, x + 38, y + 38], fill=titik)
    im.save(p)
    return p


def _kaos_abah(p):
    im = Image.new("RGB", (512, 512), (246, 246, 242))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), 46)
    for i, teks in enumerate(("RT 07", "JUARA VOLI", "2019")):
        w = d.textlength(teks, font=f)
        d.text(((512 - w) / 2, 150 + i * 56), teks, font=f, fill=(200, 40, 40))
    im.save(p)
    return p


def _kotak2(p, a, b, garis, n=6, lebar_garis=6):
    im = Image.new("RGB", (512, 512), a)
    d = ImageDraw.Draw(im)
    s = 512 // n
    for i in range(n):
        if i % 2:
            d.rectangle([i * s, 0, i * s + s, 512], fill=b)
            d.rectangle([0, i * s, 512, i * s + s], fill=b)
    for i in range(n):
        d.rectangle([i * s + s // 2 - lebar_garis // 2, 0, i * s + s // 2 + lebar_garis // 2, 512], fill=garis)
        d.rectangle([0, i * s + s // 2 - lebar_garis // 2, 512, i * s + s // 2 + lebar_garis // 2], fill=garis)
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


def celemek_arga(t, kol):
    """Celemek Bunda yang kebesaran di badan Arga (objek baru, anak dada Arga)."""
    dada = bpy.data.objects[f"{t.nama}_dada"]
    m = M.polos("lm2_celemek_arga", "#f2a63a", kasar=0.85)
    ob = B.kotak("celemek_arga2", (0.46, 0.03, 0.62), (0, 0, 0), 0.02, bahan=m, induk=dada, koleksi=kol)
    bpy.context.view_layer.update()
    ukur = dada.dimensions
    ob.location = (0, -ukur.y / 2 / max(dada.scale.y, 1e-6) - 0.01, -0.12)
    B.kotak("kantong_celemek2", (0.2, 0.01, 0.12), (0, -0.02, -0.12), 0.01, bahan=M.polos("lm2_kantong", "#e0802a"), induk=ob, koleksi=kol)
    return ob


def pakai(kel, folder, kol=None):
    folder = Path(folder) / "pakaian2"
    folder.mkdir(parents=True, exist_ok=True)
    baju = ("dada", "lengan_baju_L", "lengan_baju_R")
    if "arga" in kel:
        t = kel["arga"]
        _ganti(t, baju, M.gambar("lm2_arga_kaos", _roket(folder / "kaos_roket.png"), kasar=0.85))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1"),
               M.gambar("lm2_arga_training", _training(folder / "training.png"), kasar=0.85))
        _ganti(t, ("sepatu_-1", "sepatu_1"), M.polos("lm2_arga_sandal", "#2a5aa8", kasar=0.7))
    if "bunda" in kel:
        t = kel["bunda"]
        daster = M.gambar("lm2_bunda_daster", _batik(folder / "daster.png", (40, 150, 140), (240, 220, 160), (200, 90, 60)), kasar=0.85, ulang=(1.3, 1.3))
        _ganti(t, baju + ("sarung",), daster)
        _semua_bahan(t, "bunda_kerudung", M.polos("lm2_bunda_kerudung", "#ead8b8", kasar=0.75))
        for o in t.akar.children_recursive:
            if o.name in (f"{t.nama}_celemek", f"{t.nama}_celemek_bawah"):
                o.hide_render = True
                o.hide_viewport = True
    if "abah" in kel:
        t = kel["abah"]
        _ganti(t, ("dada",), M.gambar("lm2_abah_kaos", _kaos_abah(folder / "kaos_abah.png"), kasar=0.85))
        _ganti(t, ("lengan_baju_L", "lengan_baju_R"), M.polos("lm2_abah_lengan", "#f6f6f2", kasar=0.85))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1"),
               M.gambar("lm2_abah_sarung", _kotak2(folder / "sarung_hijau.png", (40, 110, 70), (90, 160, 110), (230, 236, 220)), kasar=0.85))
        _ganti(t, ("sepatu_-1", "sepatu_1"), M.polos("lm2_abah_sandal", "#3a3a3e", kasar=0.7))
    if "nayla" in kel:
        t = kel["nayla"]
        _ganti(t, baju, M.polos("lm2_nayla_hoodie", "#9fd0ee", kasar=0.85))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1"), M.polos("lm2_nayla_celana", "#e0cba4", kasar=0.85))
        _semua_bahan(t, "nayla_jepit", M.polos("lm2_nayla_ikat", "#f6cc2e", kasar=0.4, kilap=0.3))
    return kel
