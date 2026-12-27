"""Sampul "Aku Didaftarkan Lomba Masak" Bagian 3 (tamat): ilustrasi khusus dari kamera dan pose khusus, bukan potongan
adegan.

Di teras malam tahun baru: Bunda duduk tersenyum memegang piring nasi goreng buatan Arga, Arga bercelemek nomor 7
berdiri di sampingnya tersenyum malu, lampu teras kuning menyala, kembang api mekar di langit di atas rumah.
Tokoh diberi garis tepi putih tipis bercahaya. Judul huruf Special Elite: label BAGIAN 3/3 di pil kuning,
AKU DIDAFTARKAN (putih) dan LOMBA MASAK (kuning), keterangan kecil.

Pakai: python -m video.lomba_masak_3.sampul --keluar sampul.png [--mutu akhir]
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
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE                                    # noqa: E402
from video.lomba_masak_3 import latar as LT, pakaian as PK, adegan as AD                         # noqa: E402

r = math.radians
FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 3/3", "baris1": "AKU DIDAFTARKAN", "baris2": "LOMBA MASAK", "kecil": "Masakan pertama untuk Bunda"}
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
    R.dunia(sc, "#16203a", 0.25)
    (kerja / "latar").mkdir(parents=True, exist_ok=True)
    (kerja / "prop").mkdir(parents=True, exist_ok=True)
    TR = LT.teras(kol, kol_tg, kerja / "latar")
    tx = LT.TERAS_X
    # langit terbuka di atas teras untuk ilustrasi: kanopi dan atap disembunyikan, kembang api mekar penuh
    for nama in ("kanopi3", "atap_rumah3"):
        ob = bpy.data.objects[nama]
        ob.hide_render = True
    lg = bpy.data.objects["langit_teras3"]
    lg.scale = (1.0, 1.0, 2.2)
    lg.location.z += 8
    for ak in TR["kembang"]:
        ak.scale = (0.001,) * 3
    for i, (dx, y, z, w_, j) in enumerate(((-1.8, 8.0, 8.4, "#ff5a5a", 2.0), (1.4, 9.0, 9.6, "#5ab0ff", 2.3), (-0.1, 7.5, 7.2, "#ffd23a", 1.5),
                                            (2.8, 8.5, 7.0, "#7aff8a", 1.5), (-3.2, 9.0, 10.2, "#e070ff", 1.8))):
        ak = LT.kembang_api(f"kembang_sampul3_{i}", (tx + dx, y, z), w_, kol_tg, jari=j, kuat=16.0)
        ak.scale = (1, 1, 1)
    kel = KC.buat(kerja, kol_t, kol_tt, ("arga", "bunda"))
    BM = PK.bahan_malam(kerja)
    for n in ("arga", "bunda"):
        PK.pakai_malam(kel[n], BM[n])
    PK.kerudung_bunda(kel["bunda"])
    for t in kel.values():
        WE.pasang(t, kerja)
    arga, bunda = kel["arga"], kel["bunda"]
    AD.duduk_bersarung(bunda, kol_t)
    for o in bunda.akar.children_recursive:
        if o.name in (f"{bunda.nama}_celemek", f"{bunda.nama}_celemek_bawah"):
            o.hide_render = True
    PK.celemek_nomor(arga, kol_t, kerja)
    bunda.taruh(tx - 0.75, 1.15, 0, r(12), KC.SKALA["bunda"])
    bunda.kepala.rotation_euler = (r(-4), r(-4), r(-14))
    bunda.bahu["R"].rotation_euler = (r(-80), 0, r(14))
    bunda.bahu["L"].rotation_euler = (r(-80), 0, r(-14))
    bpy.context.view_layer.update()
    z_pg = bunda.pinggul.matrix_world.translation.z
    AD.kursi_plastik("kursi_sampul3", (tx - 0.75, 1.22, 0), z_pg - 0.12, kol)
    arga.taruh(tx + 0.05, 0.85, 0, r(-28), KC.SKALA["arga"])
    arga.kepala.rotation_euler = (r(6), r(5), r(18))
    arga.bahu["R"].rotation_euler = (r(-25), 0, r(10))
    arga.bahu["L"].rotation_euler = (r(-15), 0, 0)
    bpy.context.view_layer.update()
    pang = bpy.data.objects[f"{bunda.nama}_pangkuan3"].matrix_world.translation.copy()
    pl = AD._piring_nasi(kol_t, "piring_sampul3")
    pl.location = pang + Vector((0.0, -0.28, 0.42))
    pl.rotation_euler = (r(28), 0, 0)
    sen = AD._sendok(kol_t, "sendok_sampul3")
    sen.location = pang + Vector((0.1, -0.3, 0.5))
    sen.rotation_euler = (r(60), 0, r(-20))
    R.lampu_bidang("pengisi_sampul3", (tx - 0.4, -2.4, 1.8), (tx - 0.4, 1.0, 1.2), "#ffd6a0", watt=70, ukuran=1.6, koleksi=kol_tg)
    for t, em in ((arga, "nyengir"), (bunda, "haru")):
        e = EW.Ekspresi(t, 1, 10, acak=3)
        e.emosi(1, em)
        e.tanam()
    sc.frame_set(5)
    hb = bunda.kepala.matrix_world @ Vector((0, 0, 0))
    k = R.Kamera("kam_sampul3", (tx - 0.3, -3.2, 0.95), (tx - 0.35, 1.2, 1.7), 30, fstop=3.2, fokus=bunda.kepala)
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
    ap.add_argument("--kerja", default=str(AKAR / "build" / "lomba_masak_3_sampul"))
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
