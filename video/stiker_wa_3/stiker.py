"""Foto dan stiker untuk layar HP di "Mukaku Jadi Stiker WA" Bagian 3, dirender dari adegan kecil yang baru
(bukan potongan video, tidak mengambil stiker bagian 1 dan 2).

  abah_joget    Abah joget di depan kipas angin berdiri, kemeja dan rambut tertiup (6 frame berulang)
  bunda_tidur   Bunda ketiduran di kursi dapur memegang centong, kepala mengangguk-angguk (3 frame berulang)
  arga_mangap   muka Arga mangap (potongan bertepi putih, tulisan "Otw, Bos." ditambahkan di layar HP)
  berlima       foto berlima di depan pintu rumah Nenek, Sabtu pagi (stiker "Pulang, Bos.")
  nenek_foto    foto Nenek tersenyum memegang HP di teras (untuk layar HP Bunda)
  ayam_foto     foto profil ayam jago (bulat, untuk kontak tak dikenal)

Foto dirender utuh (berlatar), lalu dijadikan stiker foto: sudut membulat, tepi putih tebal, bayangan tipis.
Pakai: python -m video.stiker_wa_3.stiker --keluar video/stiker_wa_3/aset [--mutu akhir] [--hanya berlima,...]
Hasilnya disimpan di repo (aset/), jadi render video tidak perlu membuatnya lagi.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from arga import render as R, bentuk as B, bahan as M, cahaya_lembut as CL   # noqa: E402
from arga import ekspresi_wajah as EW                                         # noqa: E402
from arga import gerak_halus as GH, jalan_halus as JH, siku_halus as SH, gerak_perbaikan as GP   # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                     # noqa: E402
from video.stiker_wa_3 import tekstur as TX, benda as BD, nenek as NK        # noqa: E402

EW.EMOSI.setdefault("tidur", ("tutup", "biasa", "miring", -0.05))
EW.EMOSI.setdefault("mangap", ("kaget", "naik", "kaget", 1.0))
EW.EMOSI.setdefault("joget", ("senang", "naik", "tawa", 0.6))

STIKER = ["abah_joget", "bunda_tidur", "arga_mangap", "berlima", "nenek_foto", "ayam_foto"]
FRAME = {"abah_joget": 6, "bunda_tidur": 3, "arga_mangap": 1, "berlima": 1, "nenek_foto": 1, "ayam_foto": 1}


def _adegan(mutu, ukuran=(900, 900), transparan=False, dunia="#ffe6cc", kuat=0.3):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.render.resolution_x, sc.render.resolution_y = ukuran
    sc.cycles.samples = 40 if mutu == "akhir" else 12
    CL.atur(sc)
    sc.render.film_transparent = transparan
    sc.render.image_settings.color_mode = "RGBA" if transparan else "RGB"
    sc.frame_start, sc.frame_end = 1, 40
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, dunia, kuat)
    return sc, kol, kol_tg


def _ekspresi(t, emosi, folder, gaya=None, lirik=None):
    WH.pasang(t, folder, gaya)
    bpy.context.view_layer.update()
    e = EW.Ekspresi(t, 1, 40, acak=1)
    e.emosi(1, emosi, durasi=1)
    if lirik:
        e.lirik(1, *lirik, durasi=1)
    e.tanam()
    return e


def _mulut_besar(t, k=1.7):
    mx, my, mz = t.titik_mulut
    for ob in t.wajah_hidup["mulut"].values():
        p = ob.location.copy()
        ob.scale = (ob.scale[0] * k, ob.scale[1], ob.scale[2] * k)
        ob.location.x = mx + (p.x - mx) * k
        ob.location.z = mz + (p.z - mz) * k


def _pose(t, condong=0.0, tunduk=0.0, toleh=0.0, miring=0.0, duduk=None, raih=()):
    """Pose lewat alat gerak yang sama dengan video. raih = [(sisi, titik dunia)]."""
    g = GH.Gerak(t, 1, 40, acak=2, diam=0.0, napas=0.0)
    s = SH.Siku(g)
    j = JH.Jalan(g)
    lain = [j]
    if duduk is not None:
        lain.append(GP.DudukTinggi(g, j, tinggi_kursi=duduk, duduk_awal=True, ayun_kaki=0))
    g.condong(1, maju=condong, durasi=1)
    g.toleh(1, toleh, tunduk=tunduk, durasi=1)
    if miring:
        g.miring(1, miring, durasi=1)
    for sisi, titik in raih:
        s.raih(1, sisi, titik, datang=1, tahan=60, pergi=None)
    s.tanam(lain)
    return g


def _render(sc, cam, path, frame=30):
    sc.camera = cam.ob
    sc.frame_set(frame)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _ruang(kol, tx, dinding="#e6d0b0", lantai="teraso"):
    B.lantai("stk_lantai", 8, 8, (0, 1.5, 0), (8, 8), M.gambar("stk_lantai_b", tx[lantai], 0.3), kol)
    B.kotak("stk_dinding", (8, 0.1, 3.0), (0, 2.2, 1.5), 0.0, bahan=M.polos("stk_dinding_b", dinding, 0.9), koleksi=kol)


def _kipas(nama, kol, lokasi, putar=0.0):
    """Kipas angin berdiri baru: alas bundar, tiang, kepala dengan kisi dan tiga baling-baling biru."""
    akar = BD._akar(nama, lokasi, putar, kol)
    putih = M.polos(nama + "_putih", "#f2f0ea", 0.4)
    B.silinder(nama + "_alas", 0.2, 0.05, (0, 0, 0.025), bahan=putih, induk=akar, koleksi=kol, seg=32)
    B.silinder(nama + "_tiang", 0.025, 1.0, (0, 0, 0.53), bahan=putih, induk=akar, koleksi=kol, seg=12)
    kepala = B.kosong(nama + "_kepala", (0, 0, 1.1), akar, kol)
    B.bola(nama + "_motor", 0.09, (0, 0.1, 0), (1, 1.3, 1), putih, kepala, kol, seg=16)
    kisi = M.polos(nama + "_kisi", "#d8d8d4", 0.4, 0.4)
    for k in range(3):
        ob = B.silinder(f"{nama}_kisi_{k}", 0.3 - k * 0.08, 0.008, (0, -0.02, 0), bahan=kisi, induk=kepala, koleksi=kol, seg=40, tutup=False)
        ob.rotation_euler = (math.pi / 2, 0, 0)
    baling = B.kosong(nama + "_baling", (0, -0.03, 0), kepala, kol)
    biru = M.polos(nama + "_biru", "#4a9ad8", 0.3)
    for k in range(3):
        ob = B.bola(f"{nama}_daun_{k}", 0.13, (math.cos(k * 2.094) * 0.13, 0, math.sin(k * 2.094) * 0.13), (1.0, 0.08, 0.55), biru, baling, kol, seg=14)
        ob.rotation_euler = (0, -k * 2.094, 0)
    return akar, baling


def _centong(nama, kol):
    kayu = M.polos(nama + "_b", "#b88a58", 0.5)
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    B.silinder(nama + "_gagang", 0.018, 0.34, (0, 0, 0.17), bahan=kayu, induk=akar, koleksi=kol, seg=10)
    ob = B.bola(nama + "_kepala", 0.07, (0, -0.01, 0.38), (1, 0.35, 1.2), kayu, akar, kol, seg=16)
    return akar


def _sudut_bulat(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    im = im.convert("RGBA")
    im.putalpha(m)
    return im


# ------------------------------------------------------------------ adegan foto
def abah_joget(folder, mutu, keluar, i=0):
    sc, kol, kol_tg = _adegan(mutu, (900, 900))
    tx = TX.semua(folder / "tekstur")
    _ruang(kol, tx)
    B.kotak("stk_jendela", (1.0, 0.04, 0.9), (1.1, 2.14, 1.6), 0.01, bahan=M.polos("stk_jendela_b", "#9ac8e8", 0.2), koleksi=kol)
    kipas, baling = _kipas("stk_kipas", kol, (-0.85, -0.25, 0), putar=-40)
    baling.rotation_euler = (0, i * 0.7, 0)
    t = KC.buat(folder, kol, kol_tg, ("abah",))["abah"]
    t.taruh(0.15, 0.3, 0, math.radians(14), KC.SKALA["abah"])
    _ekspresi(t, "joget", folder)
    fase = i / FRAME["abah_joget"] * 2 * math.pi
    g = GH.Gerak(t, 1, 40, acak=2, diam=0.0, napas=0.0)
    g.miring(1, 14 * math.sin(fase), durasi=1)
    g.toleh(1, 12 * math.sin(fase + 1.0), tunduk=-6, durasi=1)
    g.lengan(1, "R", (-160 + 25 * math.sin(fase), 0, 25 + 15 * math.cos(fase)), durasi=4)
    g.lengan(1, "L", (-60 - 40 * math.cos(fase), 0, -40), durasi=4)
    g.condong(1, maju=0, samping=8 * math.sin(fase), durasi=1)
    g.tanam()
    # rambut tertiup angin kipas: bagian rambut condong menjauhi kipas
    for ob in t.kepala.children:
        if "rambut" in ob.name:
            ob.rotation_euler = (0, math.radians(6 + 4 * math.sin(fase * 2)), 0)
    R.lampu_titik("stk_k", (-1.0, -1.6, 2.2), "#ffd9a8", watt=260, jari=0.4, koleksi=kol_tg)
    R.lampu_titik("stk_k2", (1.6, -1.2, 1.6), "#e8eeff", watt=90, jari=0.5, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (-0.05, -2.2, 1.25), (-0.2, 0.3, 1.05), lensa=30, fstop=8)
    _render(sc, k, keluar / f"abah_joget_foto_{i}.png")


def bunda_tidur(folder, mutu, keluar, i=0):
    sc, kol, kol_tg = _adegan(mutu, (900, 900))
    tx = TX.semua(folder / "tekstur")
    _ruang(kol, tx, dinding="#f2e6c8")
    B.kotak("stk_keramik", (3.0, 0.05, 0.8), (0.4, 2.12, 1.15), 0.0, bahan=M.polos("stk_keramik_b", "#9ac8b8", 0.3), koleksi=kol)
    B.kotak("stk_meja", (1.6, 0.6, 0.8), (0.9, 1.8, 0.4), 0.02, bahan=M.polos("stk_meja_b", "#efe6d6", 0.4), koleksi=kol)
    B.silinder("stk_panci", 0.18, 0.2, (0.7, 1.8, 0.9), bahan=M.polos("stk_panci_b", "#b8bcc0", 0.3, 0.7), koleksi=kol, seg=24)
    kayu = M.polos("stk_kursi_b", "#9a6a3e", 0.5)
    B.kotak("stk_kursi", (0.6, 0.55, 0.05), (-0.3, 0.3, 0.42), 0.01, bahan=kayu, koleksi=kol)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.kotak(f"stk_kursi_kaki_{sx}_{sy}", (0.05, 0.05, 0.42), (-0.3 + sx * 0.25, 0.3 + sy * 0.22, 0.21), 0.005, bahan=kayu, koleksi=kol)
    B.kotak("stk_kursi_sandar", (0.6, 0.05, 0.55), (-0.3, 0.55, 0.72), 0.01, bahan=kayu, koleksi=kol)
    t = KC.buat(folder, kol, kol_tg, ("bunda",))["bunda"]
    t.taruh(-0.3, 0.28, 0, math.radians(-20), KC.SKALA["bunda"])
    _ekspresi(t, "tidur", folder)
    angguk = (0, 10, 4)[i % 3]
    ct = _centong("stk_centong", kol)
    g = _pose(t, condong=4, tunduk=18 + angguk, toleh=-6, miring=-10, duduk=0.44,
              raih=[("R", Vector((0.05, -0.18, 0.78)))])
    sc.frame_set(30)
    tg = bpy.data.objects["bunda_tangan_R"].matrix_world.translation
    ct.location = tg + Vector((0, 0, -0.02))
    ct.rotation_euler = (math.radians(-12), math.radians(18), 0)
    ct.scale = (1.4, 1.4, 1.4)
    R.lampu_titik("stk_k", (-1.2, -1.4, 2.3), "#ffe0b0", watt=260, jari=0.4, koleksi=kol_tg)
    R.lampu_titik("stk_k2", (1.4, -1.2, 1.6), "#e8eeff", watt=80, jari=0.5, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (0.35, -1.75, 1.2), (-0.15, 0.3, 0.9), lensa=30, fstop=8)
    _render(sc, k, keluar / f"bunda_tidur_foto_{i}.png")


def arga_mangap(folder, mutu, keluar, i=0):
    sc, kol, kol_tg = _adegan(mutu, (900, 900), transparan=True)
    t = KC.buat(folder, kol, kol_tg, ("arga",))["arga"]
    t.taruh(0, 0, 0, 0, KC.SKALA["arga"])
    _ekspresi(t, "mangap", folder)
    _mulut_besar(t, 4.5)
    _pose(t, tunduk=-8, miring=6)
    R.lampu_titik("stk_k", (-0.8, -1.6, 2.2), "#ffe6c0", watt=200, jari=0.4, koleksi=kol_tg)
    R.lampu_titik("stk_k2", (1.0, -1.4, 1.4), "#e8eeff", watt=80, jari=0.5, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (0.08, -1.55, 1.45), (0.0, 0, 1.3), lensa=35, fstop=8)
    _render(sc, k, keluar / "arga_mangap_foto.png")


def berlima(folder, mutu, keluar, i=0):
    """Swafoto berlima di depan pintu kayu rumah Nenek, sinar matahari pagi dari samping."""
    sc, kol, kol_tg = _adegan(mutu, (900, 900), dunia="#cfe4f6", kuat=0.7)
    tx = TX.semua(folder / "tekstur")
    B.lantai("stk_tanah", 10, 10, (0, 2, 0), (4, 4), M.gambar("stk_tanah_b", tx["jalan"], 0.95), kol)
    B.kotak_uv("stk_gedek", (6, 0.1, 2.8), (0, 2.0, 1.4), M.gambar("stk_gedek_b", tx["gedek"], 0.85, ulang=(3, 2)), None, kol)
    kayu = M.gambar("stk_kayu_b", tx["kayu_tua"], 0.55)
    B.kotak("stk_pintu_l", (0.66, 0.06, 2.0), (-0.5, 1.92, 1.0), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("stk_pintu_r", (0.66, 0.06, 2.0), (0.5, 1.92, 1.0), 0.01, bahan=kayu, koleksi=kol)
    for x in (-0.85, 0.85):
        B.kotak(f"stk_kusen_{x}", (0.08, 0.12, 2.1), (x, 1.9, 1.05), 0.01, bahan=kayu, koleksi=kol)
    for x in (-2.2, 2.2):
        B.kotak(f"stk_tiang_{x}", (0.14, 0.14, 2.8), (x, 1.2, 1.4), 0.01, bahan=kayu, koleksi=kol)
    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    nk = NK.buat(folder, kol, kol_tg, tx)
    letak = {"nenek": (0.0, 0.3, 0), "arga": (-0.6, 0.35, 14), "nayla": (0.6, 0.4, -12), "bunda": (1.05, 0.7, -22),
             "abah": (-1.08, 0.62, 24)}
    for n, (x, y, r) in letak.items():
        t = nk if n == "nenek" else kel[n]
        t.taruh(x, y, 0, math.radians(r), NK.SKALA if n == "nenek" else KC.SKALA[n])
        if n == "nenek":
            _ekspresi(t, "tawa", folder, NK.WAJAH)
            NK.pasang_keriput(t, folder)
        else:
            _ekspresi(t, "tawa" if n in ("arga", "abah") else "senang", folder)
    bpy.context.view_layer.update()
    _pose(nk, condong=6, tunduk=-4, miring=6)
    _pose(kel["arga"], miring=-10, toleh=-6, raih=[("L", nk.badan.matrix_world @ Vector((0.05, 0.2, 0.32)))])
    _pose(kel["nayla"], miring=8, toleh=6, raih=[("R", (0.85, 0.55, 1.55))])
    _pose(kel["bunda"], miring=6, toleh=8)
    _pose(kel["abah"], miring=-6, toleh=-6, raih=[("R", (-0.75, -0.35, 1.9))])
    sun = bpy.data.lights.new("stk_matahari", "SUN")
    sun.energy = 3.0
    sun.color = (1.0, 0.9, 0.78)
    so = bpy.data.objects.new("stk_matahari", sun)
    kol_tg.objects.link(so)
    so.rotation_euler = Vector((0.5, 0.6, -0.55)).to_track_quat("-Z", "Y").to_euler()
    R.lampu_titik("stk_k2", (0.4, -2.0, 1.8), "#fff4e6", watt=160, jari=0.8, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (-0.2, -2.1, 2.0), (0.0, 0.5, 1.25), lensa=24, fstop=8)
    _render(sc, k, keluar / "berlima_foto.png")


def nenek_foto(folder, mutu, keluar, i=0):
    sc, kol, kol_tg = _adegan(mutu, (720, 900), dunia="#cfe4f6", kuat=0.6)
    tx = TX.semua(folder / "tekstur")
    B.lantai("stk_lantai", 8, 8, (0, 1.5, 0), (4, 4), M.gambar("stk_lantai_b", tx["kayu"], 0.5), kol)
    B.kotak_uv("stk_gedek", (6, 0.1, 2.8), (0, 1.2, 1.4), M.gambar("stk_gedek_b", tx["gedek"], 0.85, ulang=(3, 2)), None, kol)
    nk = NK.buat(folder, kol, kol_tg, tx)
    nk.taruh(0, 0.2, 0, math.radians(8), NK.SKALA)
    _ekspresi(nk, "tawa", folder, NK.WAJAH)
    NK.pasang_keriput(nk, folder)
    hp, layar = BD.hp("stk_hp", kol, kol_tg, warna="#d8d0c0", lama=True)
    _pose(nk, condong=8, tunduk=-2, miring=-5, raih=[("R", nk.badan.matrix_world @ Vector((0.2, -0.38, 0.5)))])
    sc.frame_set(30)
    tg = bpy.data.objects["nenek_tangan_R"].matrix_world.translation
    hp.location = tg + Vector((0, -0.04, 0.12))
    hp.rotation_euler = (math.radians(-15), 0, math.radians(20))
    R.lampu_titik("stk_k", (-1.0, -1.6, 2.0), "#ffe6c0", watt=220, jari=0.5, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (0.1, -1.9, 1.15), (0.0, 0.2, 0.9), lensa=30, fstop=8)
    _render(sc, k, keluar / "nenek_foto_foto.png")


def ayam_foto(folder, mutu, keluar, i=0):
    sc, kol, kol_tg = _adegan(mutu, (700, 700), dunia="#bfe0a0", kuat=0.8)
    B.kotak("stk_latar", (6, 0.1, 4), (0, 1.2, 1.5), 0.0, bahan=M.polos("stk_latar_b", "#8cc86a", 0.9), koleksi=kol)
    B.lantai("stk_tanah", 6, 6, (0, 0, 0), (1, 1), M.polos("stk_tanah_b", "#c8a878", 0.9), kol)
    akar, kepala = BD.ayam_jago("stk_ayam", kol, (0, 0, 0), putar=-25, skala=1.0)
    kepala.rotation_euler = (math.radians(-8), 0, math.radians(-25))
    R.lampu_titik("stk_k", (-0.6, -1.0, 1.2), "#fff0d8", watt=60, jari=0.3, koleksi=kol_tg)
    k = R.Kamera("stk_cam", (0.15, -0.75, 0.62), (0.0, -0.1, 0.52), lensa=40, fstop=8)
    _render(sc, k, keluar / "ayam_foto_foto.png")


def stiker_potong(path, ukuran=600, tebal=0.035):
    """PNG transparan -> stiker potongan bertepi putih tebal dengan bayangan tipis (persegi ukuran x ukuran)."""
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    s = (ukuran * 0.82) / max(im.size)
    im = im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)
    kan = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    x, y = (ukuran - im.size[0]) // 2, (ukuran - im.size[1]) // 2
    a = Image.new("L", (ukuran, ukuran), 0)
    a.paste(im.split()[3], (x, y))
    tepi = a.filter(ImageFilter.MaxFilter(int(ukuran * tebal) * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    bayang = tepi.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.35))
    kan.paste((0, 0, 0, 255), (4, 8), bayang)
    kan.paste((255, 255, 255, 255), (0, 0), tepi)
    kan.paste(im, (x, y), im)
    return kan


def stiker_foto(path, ukuran=600, miring=0.0):
    """Foto utuh -> stiker foto: dipotong persegi, sudut membulat, tepi putih tebal, bayangan tipis, sedikit miring."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((int(ukuran * 0.84), int(ukuran * 0.84)), Image.LANCZOS)
    tepi = int(ukuran * 0.04)
    kartu = Image.new("RGBA", (im.size[0] + tepi * 2, im.size[1] + tepi * 2), (0, 0, 0, 0))
    ImageDraw.Draw(kartu).rounded_rectangle((0, 0, kartu.size[0] - 1, kartu.size[1] - 1), int(ukuran * 0.07), fill=(255, 255, 255, 255))
    kartu.paste(_sudut_bulat(im, int(ukuran * 0.05)), (tepi, tepi), _sudut_bulat(im, int(ukuran * 0.05)))
    if miring:
        kartu = kartu.rotate(miring, resample=Image.BICUBIC, expand=True)
    kan = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    x, y = (ukuran - kartu.size[0]) // 2, (ukuran - kartu.size[1]) // 2
    bayang = kartu.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.3))
    kan.paste((0, 0, 0, 255), (x + 5, y + 10), bayang)
    kan.paste(kartu, (x, y), kartu)
    return kan


FUNGSI = {"abah_joget": abah_joget, "bunda_tidur": bunda_tidur, "arga_mangap": arga_mangap, "berlima": berlima,
          "nenek_foto": nenek_foto, "ayam_foto": ayam_foto}
MIRING = {"abah_joget": 3.0, "bunda_tidur": -3.0, "berlima": -2.0, "nenek_foto": 0.0, "ayam_foto": 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", default=str(Path(__file__).resolve().parent / "aset"))
    ap.add_argument("--kerja", default="/tmp/stiker_wa_3")
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--hanya", default=None)
    ap.add_argument("--frame", default=None, type=int)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    kerja = Path(a.kerja)
    kerja.mkdir(parents=True, exist_ok=True)
    for nama in (a.hanya.split(",") if a.hanya else STIKER):
        daftar = [a.frame] if a.frame is not None else range(FRAME[nama])
        for i in daftar:
            FUNGSI[nama](kerja, a.mutu, keluar, i)
        if nama == "arga_mangap":
            stiker_potong(keluar / "arga_mangap_foto.png").save(keluar / "arga_mangap.png")
        elif FRAME[nama] == 1:
            stiker_foto(keluar / f"{nama}_foto.png", miring=MIRING[nama]).save(keluar / f"{nama}.png")
        else:
            for i in daftar:
                stiker_foto(keluar / f"{nama}_foto_{i}.png", miring=MIRING[nama]).save(keluar / f"{nama}_{i}.png")


if __name__ == "__main__":
    main()
