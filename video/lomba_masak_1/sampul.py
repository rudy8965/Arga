"""Sampul "Aku Didaftarkan Lomba Masak" Bagian 1: ilustrasi khusus dari kamera dan pose khusus, bukan potongan adegan.

Di depan pos ronda yang dihias untuk tahun baru: Arga (baju baru) close-up kaget mengangkat formulir bertulisan anak
kecil (huruf R terbalik, bintang kuning), Pak RT mengintip dari belakang sambil nyengir, spanduk lomba dan papan
peserta di latar. Tokoh diberi garis tepi putih tipis bercahaya. Judul huruf Special Elite: label BAGIAN 1/3 di pil
kuning, AKU DIDAFTARKAN (putih) dan LOMBA MASAK (kuning), keterangan kecil.

Pakai: python -m video.lomba_masak_1.sampul --keluar sampul.png [--mutu akhir]
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from arga import render as R, bahan as M, bentuk as B, cahaya_terang as CT, ekspresi_wajah as EW   # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE, wajah_hidup as WH                 # noqa: E402
from video.lomba_masak_1 import latar as LT, tokoh_baru as TB, pakaian as PK                     # noqa: E402

r = math.radians
FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "AKU DIDAFTARKAN", "baris2": "LOMBA MASAK", "kecil": "Padahal masak mi saja gosong"}
UKURAN = (1080, 1920)


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def _bangun(kerja, mutu):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.cycles.samples = 24
    sc.frame_start, sc.frame_end = 1, 10
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    kol_t = bpy.data.collections.new("tokoh")
    kol_tt = bpy.data.collections.new("tokoh_hiasan")
    for k in (kol, kol_tg, kol_t, kol_tt):
        sc.collection.children.link(k)
    R.dunia(sc, "#c4dcf2", 0.9)
    LT.pos_ronda(kol, kol_tg, kerja / "latar")
    sun = bpy.data.lights.new("matahari_sampul", "SUN")
    sun.energy, sun.color, sun.angle = 3.4, (1.0, 0.93, 0.82), r(2.5)
    so = bpy.data.objects.new("matahari_sampul", sun)
    kol_tg.objects.link(so)
    so.rotation_euler = (r(52), r(8), r(-38))

    arga = KC.buat(kerja, kol_t, kol_tt, ("arga",))["arga"]
    PK.pakai({"arga": arga}, kerja)
    WE.pasang(arga, kerja)
    rt = TB.buat(kerja, kol_t, kol_tt, ("pak_rt",))["pak_rt"]
    WH.pasang(rt, kerja / "wajah_hidup_baru", TB.gaya_wajah("pak_rt", kerja))
    arga.taruh(0.55, 0.8, 0, r(-8), KC.SKALA["arga"])
    arga.kepala.rotation_euler = (r(-4), r(-5), r(-6))
    arga.bahu["R"].rotation_euler = (r(-105), 0, r(28))
    arga.bahu["L"].rotation_euler = (r(-150), 0, r(10))
    rt.taruh(-0.35, 1.5, 0, r(18), TB.SKALA["pak_rt"])
    rt.kepala.rotation_euler = (0, r(10), r(-12))
    rt.bahu["R"].rotation_euler = (r(-40), 0, r(10))
    p = LT.tulisan_anak(kerja / "prop", "formulir_sampul", ["FORMULIR LOMBA", "NAMA: ARGA", "MASAK: NASI GORENG"])
    f = B.bidang("formulir_sampul", 0.36, 0.27, (0, 0, 0), (0, 0, 0), bahan=M.gambar("formulir_sampul", p, kasar=0.8), koleksi=kol_t)
    bpy.context.view_layer.update()
    hk = arga.kepala.matrix_world @ Vector((0, 0, 0))
    f.location = hk + Vector((0.43, -0.5, -0.12))
    f.rotation_euler = (0, r(-12), r(-8))
    bpy.context.view_layer.update()
    for t, em in ((arga, "kaget"), (rt, "tawa")):
        e = EW.Ekspresi(t, 1, 10, acak=3)
        e.emosi(1, em)
        e.tanam()
    sc.frame_set(5)
    h = arga.kepala.matrix_world @ Vector((0, 0, 0.3))
    k = R.Kamera("kam_sampul", tuple(h + Vector((0.25, -2.3, 0.2))), tuple(h + Vector((-0.05, 0, -0.05))), 27, fstop=2.0, fokus=arga.kepala)
    sc.camera = k.ob
    CT.terapkan(sc)
    return sc, (kol_t, kol_tt)


def _render(sc, path):
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _cahaya_tepi(utama, topeng, tebal=7):
    """Garis tepi putih tipis bercahaya di sekeliling tokoh, dari topeng alpha render tokoh saja."""
    a = topeng.split()[-1]
    besar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    tepi = ImageChops.subtract(besar, a)
    pendar = besar.filter(ImageFilter.GaussianBlur(tebal * 1.6))
    lapis = Image.new("RGB", utama.size, (255, 255, 255))
    hasil = Image.composite(lapis, utama, pendar.point(lambda v: int(v * 0.45)))
    hasil = Image.composite(lapis, hasil, tepi.filter(ImageFilter.GaussianBlur(1.2)))
    return Image.composite(utama, hasil, a)


def _teks(im):
    w, h = im.size
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.55) / 0.45)
        gr.putpixel((0, y), int(230 * t ** 1.3))
    im = Image.composite(Image.new("RGB", (w, h), GELAP), im, gr.resize((w, h)))
    d = ImageDraw.Draw(im, "RGBA")
    tepi = int(w * 0.06)
    lebar = w - 2 * tepi
    f1 = _pas(d, JUDUL["baris1"], lebar, int(w * 0.12))
    f2 = _pas(d, JUDUL["baris2"], lebar, int(w * 0.13))
    fl = ImageFont.truetype(str(FONT), int(w * 0.055))
    fk = ImageFont.truetype(str(FONT), int(w * 0.045))
    garis = max(3, int(w * 0.006))
    y = int(h * 0.7)
    lb = d.textlength(JUDUL["bagian"], font=fl)
    px, py = int(w * 0.035), int(w * 0.014)
    tl = fl.size + py * 2
    x0 = (w - lb) / 2 - px
    d.rounded_rectangle((x0, y, x0 + lb + px * 2, y + tl), radius=tl // 2, fill=KUNING)
    d.text(((w - lb) / 2, y + py - fl.size * 0.05), JUDUL["bagian"], font=fl, fill=GELAP)
    y += tl + int(h * 0.018)
    for teks, f, warna in ((JUDUL["baris1"], f1, (255, 255, 255)), (JUDUL["baris2"], f2, KUNING)):
        lt = d.textlength(teks, font=f)
        d.text(((w - lt) / 2, y), teks, font=f, fill=warna, stroke_width=garis, stroke_fill=GELAP)
        y += int(f.size * 1.3)
    y += int(h * 0.008)
    lk = d.textlength(JUDUL["kecil"], font=fk)
    d.text(((w - lk) / 2, y), JUDUL["kecil"], font=fk, fill=(255, 255, 255), stroke_width=2, stroke_fill=GELAP)
    return im


def _render_semua(kerja, mutu):
    sc, kol_tokoh = _bangun(kerja, mutu)
    sc.frame_set(5)
    _render(sc, kerja / "utama.png")
    simpan = {}
    for ob in sc.objects:
        luar = not any(ob.name in k.objects for k in kol_tokoh) or "bayang" in ob.name
        if luar and ob.type not in ("LIGHT", "CAMERA") and not ob.hide_render:
            simpan[ob.name] = ob.is_holdout
            ob.is_holdout = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    _render(sc, kerja / "tokoh.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--kerja", default=str(AKAR / "build" / "lomba_masak_1_sampul"))
    ap.add_argument("--dari-render", action="store_true")
    a = ap.parse_args()
    keluar = Path(a.keluar)
    kerja = Path(a.kerja)
    kerja.mkdir(parents=True, exist_ok=True)
    if not a.dari_render:
        _render_semua(kerja, a.mutu)
    utama = Image.open(kerja / "utama.png").convert("RGB").resize(UKURAN, Image.LANCZOS)
    topeng = Image.open(kerja / "tokoh.png").convert("RGBA").resize(UKURAN, Image.LANCZOS)
    hasil = _teks(_cahaya_tepi(utama, topeng))
    keluar.parent.mkdir(parents=True, exist_ok=True)
    hasil.save(keluar)
    print("sampul:", keluar)


if __name__ == "__main__":
    main()
