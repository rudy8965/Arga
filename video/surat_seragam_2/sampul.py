"""Sampul "Surat di Saku Seragam" Bagian 2: ilustrasi khusus dari kamera dan pose khusus, bukan potongan adegan.

Bunda di depan memegang surat dengan senyum terlalu lebar, Abah di belakang berkeringat mengangkat dua jari,
Kak Nayla makan kerupuk, Arga mengintip dari balik tepi meja. Di pojok atas, sisipan sepia: siluet gadis berkepang
dua di bawah pohon jambu. Tokoh diberi garis tepi putih tipis bercahaya. Huruf Special Elite (lisensi Apache 2.0,
font/LICENSE-SpecialElite.txt), label BAGIAN 2, judul putih dan kuning.

Pakai: python -m video.surat_seragam_2.sampul --keluar sampul.png [--mutu akhir]
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from arga import render as R, bentuk as B, bahan as M                       # noqa: E402
from arga import gerak_halus as GH, siku_halus as SH, cahaya_lembut as CL   # noqa: E402
from arga import ekspresi_wajah as EW, gerak_perbaikan as GP, jalan_halus as JH  # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                   # noqa: E402
from video.surat_seragam_2 import latar as LT, benda as BD, tekstur as TX, siluet as SL  # noqa: E402
from video.surat_seragam_2 import rakit as RKT                              # noqa: E402

FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
MZ = LT.MEJA_Z
UKURAN = (1080, 1920)


def _bangun(folder, mutu):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.cycles.samples = 96 if mutu == "akhir" else 24
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, 12
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    kol_t = bpy.data.collections.new("tokoh")
    kol_tt = bpy.data.collections.new("tokoh_hiasan")
    for k in (kol, kol_tg, kol_t, kol_tt):
        sc.collection.children.link(k)
    R.dunia(sc, "#ffe6cc", 0.22)
    tx = TX.semua(folder / "tekstur")
    LT.ruang_makan(kol, kol_tg, tx)
    LT.halaman(kol, kol_tg, tx)
    kel = KC.buat(folder, kol_t, kol_tt, ("arga", "bunda", "abah", "nayla"))
    abah, bunda, arga, nayla = kel["abah"], kel["bunda"], kel["arga"], kel["nayla"]
    # pose khusus sampul: Bunda berdiri di depan meja (sisi -y), Abah duduk di belakang, Nayla di kanan,
    # Arga berjongkok di balik ujung meja sehingga hanya kepala dan tangan yang mengintip
    # tokoh menghadap -y (ke kamera) pada rotasi 0
    bunda.taruh(-0.62, -1.1, 0, math.radians(-8), KC.SKALA["bunda"])
    abah.taruh(0.08, 0.74, 0, math.radians(-4), KC.SKALA["abah"])
    nayla.taruh(0.82, 0.74, 0, math.radians(-18), KC.SKALA["nayla"])
    arga.taruh(1.42, -0.2, -0.5, math.radians(-40), KC.SKALA["arga"])
    for t in kel.values():
        WH.pasang(t, folder)
    G = {n: GH.Gerak(t, 1, 12, acak=i + 40, diam=0.0, napas=0.0) for i, (n, t) in enumerate(kel.items())}
    Sk = {n: SH.Siku(g) for n, g in G.items()}
    J = {n: JH.Jalan(g) for n, g in G.items()}
    D = {"abah": GP.DudukTinggi(G["abah"], J["abah"], tinggi_kursi=LT.TINGGI_KURSI["abah"], duduk_awal=True, ayun_kaki=0),
         "nayla": GP.DudukTinggi(G["nayla"], J["nayla"], tinggi_kursi=LT.TINGGI_KURSI["nayla"], duduk_awal=True, ayun_kaki=0)}
    G["bunda"].toleh(1, 8, durasi=1)
    G["bunda"].miring(1, 9, durasi=1)
    Sk["bunda"].raih(1, "L", (-0.1, -1.5, 1.02), datang=1, pergi=None)
    Sk["bunda"].raih(1, "R", (-0.72, -1.42, 0.86), datang=1, pergi=None)
    G["abah"].toleh(1, -10, tunduk=-4, durasi=1)
    G["abah"].miring(1, -6, durasi=1)
    Sk["abah"].raih(1, "R", lambda f: abah.badan.matrix_world @ Vector((0.18, -0.36, 0.62)), datang=1, pergi=None)
    Sk["abah"].raih(1, "L", (-0.15, 0.3, MZ + 0.06), datang=1, pergi=None)
    G["nayla"].toleh(1, 24, durasi=1)
    G["nayla"].condong(1, maju=6, durasi=1)
    Sk["nayla"].raih(1, "L", lambda f: nayla.kepala.matrix_world @ Vector(nayla.titik_mulut), datang=1, pergi=None)
    G["arga"].toleh(1, -20, tunduk=-8, durasi=1)
    Sk["arga"].raih(1, "L", (1.12, -0.34, MZ + 0.05), datang=1, pergi=None)
    Sk["arga"].raih(1, "R", (1.12, -0.02, MZ + 0.05), datang=1, pergi=None)
    Sk["abah"].tanam([J["abah"], D["abah"]])
    Sk["bunda"].tanam([J["bunda"]])
    Sk["nayla"].tanam([J["nayla"], D["nayla"]])
    Sk["arga"].tanam([J["arga"]])
    E = {n: EW.Ekspresi(t, 1, 12, acak=i) for i, (n, t) in enumerate(kel.items())}
    E["bunda"].emosi(1, "senang", durasi=1)
    E["bunda"].lirik(1, 0.5, 0.0, durasi=1)
    E["abah"].emosi(1, "khawatir", durasi=1)
    E["abah"].lirik(1, -0.7, -0.2, durasi=1)
    E["nayla"].emosi(1, "senang", durasi=1)
    E["nayla"].lirik(1, -0.6, 0.1, durasi=1)
    E["arga"].emosi(1, "kaget", durasi=1)
    E["arga"].lirik(1, -0.8, 0.0, durasi=1)
    for e in E.values():
        e.tanam()
    # surat Bunda, kerupuk Nayla, dua jari dan keringat Abah
    sc.frame_set(8)
    surat = BD.surat("surat_sampul", kol_t, tx, (0, 0, 0), lebar=0.26)
    # surat diangkat di samping wajah Bunda (kepala kotak besar menutupi bagian depan badan), menghadap kamera
    surat.location = (-0.04, -1.56, 1.16)
    surat.rotation_euler = (math.radians(84), 0, math.radians(-8))
    kr = BD.kerupuk("kerupuk_sampul", kol_t)
    kr.parent = bpy.data.objects["nayla_tangan_L"]
    kr.location = (0, -0.07, 0.03)
    for i, dx in enumerate((-0.04, 0.04)):
        # dua jari tegak mengikuti posisi tangan kanan Abah, cukup panjang untuk keluar dari kepalan bulat
        ob = B.kotak(f"jari_sampul_{i}", (0.06, 0.06, 0.22), (dx, -0.04, 0.2), 0.026, bahan=abah.bahan_kulit, koleksi=kol_t)
        ob.rotation_euler = (0, math.radians(-dx * 150), 0)
        c = ob.constraints.new("COPY_LOCATION")
        c.target = bpy.data.objects["abah_tangan_R"]
        c.use_offset = True
    kw, kd, kh = abah.ukuran_kepala
    for i, (x, z) in enumerate(((-kw / 2 + 0.03, kh * 0.72), (kw / 2 - 0.04, kh * 0.62))):
        B.bola(f"keringat_sampul_{i}", 0.014, (x, -kd / 2 - 0.03, z), (0.8, 0.6, 1.3), M.kaca("keringat_s", "#e8f6ff", 0.02), abah.kepala, kol_tt, seg=12)
    BD.toples_kerupuk(kol, kol_tg, (0.85, -0.2), MZ)
    # kamera di luar ruang makan seperti rumah boneka: dinding selatan disembunyikan
    for ob in list(sc.objects):
        if ob.name.startswith(("rm_dinding_selatan", "rm_panel_selatan", "rm_lis_selatan", "rm_pigura", "rm_sudut_selatan")):
            ob.hide_render = True
    # lantai dan plafon diteruskan ke arah kamera supaya tepi ruangan tidak terlihat
    D = LT.DINDING
    lebar = D["x1"] - D["x0"]
    B.lantai("sampul_lantai", lebar, 2.6, ((D["x0"] + D["x1"]) / 2, D["y0"] - 1.3, 0), (lebar / 1.6, 2.6 / 1.6),
             bpy.data.materials["rm_lantai"], kol)
    B.kotak("sampul_plafon", (lebar, 2.6, 0.08), ((D["x0"] + D["x1"]) / 2, D["y0"] - 1.3, D["z"] + 0.04), 0.0,
            bahan=bpy.data.materials["rm_plafon_b"], koleksi=kol)
    cam = R.Kamera("k_sampul", (0.2, -3.9, 1.5), (0.2, -0.2, 1.08), lensa=26, fstop=4.0)
    sc.camera = cam.ob
    cam.ob.data.dof.focus_object = None
    cam.ob.data.dof.focus_distance = 3.0
    # sisipan: siluet gadis berkepang di bawah pohon jambu (kamera kedua)
    bm = SL.buat("bunda_muda", folder, kol_t, kol_tt)
    bm.taruh(LT.HALAMAN_X + 0.35, 0.6 - 0.62 - 0.05, 0, math.radians(20), SL.SKALA["bunda_muda"])
    gb = GH.Gerak(bm, 1, 12, acak=3, diam=0.0)
    jb = JH.Jalan(gb)
    from arga import duduk_halus as DH
    db = DH.Duduk(gb, jb, duduk_awal=True)
    gb.toleh(1, 25, durasi=1)
    SH.Siku(gb).tanam([jb, db])
    # dari depan: wajah Bunda muda yang menunggu, pohon jambu dan langit sore di belakangnya
    cam2 = R.Kamera("k_sisipan", (LT.HALAMAN_X + 1.0, -1.7, 1.05), (LT.HALAMAN_X + 0.3, 0.1, 1.15), lensa=26, fstop=8.0)
    return sc, cam, cam2, [kol_t, kol_tt]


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


def _teks(im, sisipan):
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    # gradasi gelap di bawah supaya judul terbaca
    g = Image.new("L", (1, h))
    for y in range(h):
        g.putpixel((0, y), int(220 * max(0.0, (y / h - 0.58) / 0.42) ** 1.4))
    gelap = Image.new("RGB", im.size, (20, 12, 8))
    im.paste(gelap, (0, 0), g.resize(im.size))
    d = ImageDraw.Draw(im, "RGBA")
    f_label = ImageFont.truetype(str(FONT), int(w * 0.058))
    f_judul = ImageFont.truetype(str(FONT), int(w * 0.085))
    f_kecil = ImageFont.truetype(str(FONT), int(w * 0.042))
    # label BAGIAN 2
    tk = d.textbbox((0, 0), "BAGIAN 2", font=f_label)
    lw, lh = tk[2] - tk[0], tk[3] - tk[1]
    x0, y0 = w * 0.07, h * 0.705
    d.rounded_rectangle((x0, y0, x0 + lw + 50, y0 + lh + 34), radius=16, fill=(214, 52, 42, 255))
    d.text((x0 + 25, y0 + 17 - tk[1]), "BAGIAN 2", font=f_label, fill=(255, 255, 255))
    baris = [("SURATNYA ADA DUA,", (255, 255, 255)), ("TAPI YANG DATANG", (255, 214, 10)), ("BUKAN ABAH", (255, 214, 10))]
    y = h * 0.765
    for teks, warna in baris:
        f = f_judul
        while d.textlength(teks, font=f) > w * 0.88:
            f = ImageFont.truetype(str(FONT), f.size - 2)
        d.text((w * 0.07 + 4, y + 5), teks, font=f, fill=(0, 0, 0, 170))
        d.text((w * 0.07, y), teks, font=f, fill=warna, stroke_width=3, stroke_fill=(30, 18, 10))
        y += f.size * 1.12
    d.text((w * 0.07, h * 0.955), "Surat di Saku Seragam", font=f_kecil, fill=(255, 240, 220))
    # sisipan sepia di pojok kanan atas, bingkai kertas foto lama
    sw = int(w * 0.36)
    sp = RKT.sepia(sisipan.resize((sw, int(sw * 1.25)), Image.LANCZOS), 1.0)
    bingkai = Image.new("RGB", (sp.width + 28, sp.height + 70), (246, 236, 210))
    bingkai.paste(sp, (14, 14))
    db = ImageDraw.Draw(bingkai)
    db.text((bingkai.width / 2, sp.height + 42), "1998", font=ImageFont.truetype(str(FONT), 34), fill=(90, 60, 40), anchor="mm")
    bingkai = bingkai.rotate(-5, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    bayang = Image.new("L", bingkai.size, 0)
    ImageDraw.Draw(bayang).rectangle((10, 10, bingkai.width - 10, bingkai.height - 10), fill=150)
    bayang = bayang.filter(ImageFilter.GaussianBlur(14))
    px, py = int(w - bingkai.width - w * 0.04), int(h * 0.04)
    im.paste((0, 0, 0), (px + 10, py + 14), bayang)
    m = Image.new("L", bingkai.size, 0)
    ImageDraw.Draw(m).polygon(_sudut_putar(bingkai.size, sp.width + 28, sp.height + 70, -5), fill=255)
    im.paste(bingkai, (px, py), m)
    return im


def _sudut_putar(ukuran, w, h, derajat):
    cx, cy = ukuran[0] / 2, ukuran[1] / 2
    a = math.radians(derajat)
    hasil = []
    for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        hasil.append((cx + x * math.cos(a) + y * math.sin(a), cy - x * math.sin(a) + y * math.cos(a)))
    return hasil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--mutu", default="akhir")
    a = ap.parse_args()
    keluar = Path(a.keluar)
    kerja = AKAR / "build" / "surat_seragam_2_sampul"
    kerja.mkdir(parents=True, exist_ok=True)
    sc, cam, cam2, kol_tokoh = _bangun(kerja, a.mutu)
    sc.frame_set(8)
    _render(sc, kerja / "utama.png")
    # render tokoh saja (latar disembunyikan) untuk topeng garis tepi
    # benda lain jadi holdout: bagian tokoh yang tertutup meja atau kursi ikut transparan, jadi garis tepi hanya
    # mengikuti bagian tokoh yang benar-benar terlihat
    simpan = {}
    for ob in sc.objects:
        luar = not any(ob.name in k.objects for k in kol_tokoh) or any(w in ob.name for w in ("bayang", "lantai", "tanah"))
        if luar and ob.type not in ("LIGHT", "CAMERA") and not ob.hide_render:
            simpan[ob.name] = ob.is_holdout
            ob.is_holdout = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    _render(sc, kerja / "tokoh.png")
    for n, v in simpan.items():
        sc.objects[n].is_holdout = v
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = "RGB"
    sc.camera = cam2.ob
    _render(sc, kerja / "sisipan.png")
    utama = Image.open(kerja / "utama.png").convert("RGB").resize(UKURAN, Image.LANCZOS)
    topeng = Image.open(kerja / "tokoh.png").convert("RGBA").resize(UKURAN, Image.LANCZOS)
    hasil = _cahaya_tepi(utama, topeng)
    hasil = _teks(hasil, Image.open(kerja / "sisipan.png").convert("RGB"))
    keluar.parent.mkdir(parents=True, exist_ok=True)
    hasil.save(keluar)
    print("sampul:", keluar)


if __name__ == "__main__":
    main()
