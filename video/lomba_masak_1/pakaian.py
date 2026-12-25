"""Pakaian baru keluarga Arga khusus video Lomba Masak (permintaan Xb 25 Des 2026: "Bajunya ganti dong").

Hanya bahan (material) objek di adegan ini yang diganti dengan bahan baru; file tokoh/keluarga*.py tidak diubah,
jadi video lain tetap memakai baju lama. Suasana hari libur menjelang malam tahun baru:
- Arga: kemeja flanel kotak-kotak biru tua dan putih, celana pendek krem (betis kulit), sandal cokelat.
- Bunda: gamis ungu muda bertotol putih, kerudung hijau mint, celemek kotak-kotak merah putih.
- Abah: kaos polo hijau tua berkerah krem, sarung kotak-kotak biru, sandal hitam.
- Kak Nayla: kaos lengan panjang garis kuning dan putih, celana kulot krem tua, jepit merah muda.
"""
from pathlib import Path

import bpy
from PIL import Image, ImageDraw

from arga import bahan as M


def _kotak2(p, a, b, garis, n=8, lebar_garis=10):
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


def _flanel(p):
    im = Image.new("RGB", (512, 512), (40, 60, 110))
    d = ImageDraw.Draw(im)
    for i in range(0, 512, 128):
        d.rectangle([i, 0, i + 48, 512], fill=(236, 236, 230))
        d.rectangle([0, i, 512, i + 48], fill=(236, 236, 230))
        d.rectangle([i, i, i + 48, i + 48], fill=(250, 250, 246))
        d.rectangle([i + 80, 0, i + 88, 512], fill=(200, 60, 60))
        d.rectangle([0, i + 80, 512, i + 88], fill=(200, 60, 60))
    # kancing di tengah depan
    for y in range(40, 512, 110):
        d.ellipse([248, y, 264, y + 16], fill=(240, 236, 220))
    im.save(p)
    return p


def _totol(p, dasar, totol):
    im = Image.new("RGB", (512, 512), dasar)
    d = ImageDraw.Draw(im)
    for j, y in enumerate(range(16, 512, 48)):
        for x in range(16 + (24 if j % 2 else 0), 512, 48):
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=totol)
    im.save(p)
    return p


def _garis(p, a, b, tebal=36):
    im = Image.new("RGB", (512, 512), a)
    d = ImageDraw.Draw(im)
    for y in range(0, 512, tebal * 2):
        d.rectangle([0, y, 512, y + tebal], fill=b)
    im.save(p)
    return p


def _polo(p):
    im = Image.new("RGB", (512, 512), (46, 96, 66))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 512, 60], fill=(232, 220, 186))
    d.polygon([(200, 0), (312, 0), (256, 120)], fill=(232, 220, 186))
    for y in (130, 190):
        d.ellipse([248, y, 264, y + 16], fill=(232, 220, 186))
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


def pakai(kel, folder):
    folder = Path(folder) / "pakaian"
    folder.mkdir(parents=True, exist_ok=True)
    baju = ("dada", "lengan_baju_L", "lengan_baju_R")
    if "arga" in kel:
        t = kel["arga"]
        _ganti(t, baju, M.gambar("lm_arga_flanel", _flanel(folder / "flanel_arga.png"), kasar=0.85, ulang=(1.5, 1.5)))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1"), M.polos("lm_arga_celana_pendek", "#d8c49a", kasar=0.85))
        _ganti(t, ("betis_-1", "betis_1"), t.bahan_kulit)
        _ganti(t, ("sepatu_-1", "sepatu_1"), M.polos("lm_arga_sandal", "#7a4a2a", kasar=0.7))
    if "bunda" in kel:
        t = kel["bunda"]
        _ganti(t, baju, M.gambar("lm_bunda_gamis", _totol(folder / "gamis_bunda.png", (176, 150, 214), (250, 248, 252)), kasar=0.8, ulang=(1.2, 1.2)))
        _ganti(t, ("sarung",), M.gambar("lm_bunda_rok", _totol(folder / "rok_bunda.png", (160, 132, 200), (246, 244, 250)), kasar=0.8, ulang=(1.2, 1.2)))
        _semua_bahan(t, "bunda_kerudung", M.polos("lm_bunda_kerudung", "#8fd3bf", kasar=0.75))
        _ganti(t, ("celemek", "celemek_bawah"),
               M.gambar("lm_bunda_celemek", _kotak2(folder / "celemek_bunda.png", (246, 244, 240), (214, 58, 58), (236, 150, 150)), kasar=0.85))
    if "abah" in kel:
        t = kel["abah"]
        _ganti(t, baju, M.gambar("lm_abah_polo", _polo(folder / "polo_abah.png"), kasar=0.8))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1"),
               M.gambar("lm_abah_sarung", _kotak2(folder / "sarung_abah.png", (40, 70, 140), (90, 130, 200), (230, 230, 240), n=6, lebar_garis=6), kasar=0.85))
        _ganti(t, ("sepatu_-1", "sepatu_1"), M.polos("lm_abah_sandal", "#2a2a2e", kasar=0.7))
    if "nayla" in kel:
        t = kel["nayla"]
        _ganti(t, baju, M.gambar("lm_nayla_kaos", _garis(folder / "kaos_nayla.png", (250, 250, 246), (246, 196, 60)), kasar=0.8, ulang=(1.0, 1.4)))
        _ganti(t, ("celana_atas", "paha_-1", "paha_1", "betis_-1", "betis_1"), M.polos("lm_nayla_kulot", "#b48a5e", kasar=0.85))
        _semua_bahan(t, "nayla_jepit", M.polos("lm_nayla_jepit", "#f28ab8", kasar=0.4, kilap=0.3))
    return kel
