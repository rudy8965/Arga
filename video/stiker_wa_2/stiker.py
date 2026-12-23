"""Foto dan stiker untuk layar HP di "Mukaku Jadi Stiker WA" Bagian 2, dirender dari adegan kecil yang baru
(bukan potongan video, tidak mengambil stiker bagian 1).

  melongo        Arga dan Kak Nayla melongo kena flash di ambang pintu dapur (foto utuh, lalu dipotong jadi stiker
                 bertepi putih "Kaget, Bos.")
  abah_teras     Abah ketiduran di kursi rotan teras belakang, mulut mangap, toples cupang di pangkuan, lampu teras
                 menyala, jemuran di belakang bergoyang (4 frame berulang)
  abah_joget     Abah joget sendirian di depan kipas angin berdiri, peci dan kemeja tertiup (6 frame berulang)
  abah_nangis    Abah menangis memeluk bantal di depan TV, cahaya biru TV, tisu menumpuk, ujung centong kayu di
                 pojok kiri bawah foto (3 frame: air mata menetes)

Foto Abah dirender utuh (berlatar), lalu dijadikan stiker foto: sudut membulat, tepi putih tebal, bayangan tipis.
Pakai: python -m video.stiker_wa_2.stiker --keluar video/stiker_wa_2/aset [--mutu akhir] [--hanya melongo,...]
Hasilnya disimpan di repo (aset/), jadi render video tidak perlu membuatnya lagi.
"""
import argparse
import math
import random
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
from video.stiker_wa_2 import tekstur as TX, benda as BD                      # noqa: E402

EW.EMOSI.setdefault("tidur_mangap", ("tutup", "biasa", "kaget", -0.1))
EW.EMOSI.setdefault("melongo", ("kaget", "naik", "kaget", 1.0))
EW.EMOSI.setdefault("nangis", ("sedih", "sedih", "gelombang", 0.7))
EW.EMOSI.setdefault("joget", ("senang", "naik", "tawa", 0.6))

STIKER = ["melongo", "abah_teras", "abah_joget", "abah_nangis"]
FRAME = {"melongo": 1, "abah_teras": 4, "abah_joget": 6, "abah_nangis": int(__import__("os").environ.get("NANGIS_N", 3))}


def _adegan(mutu, ukuran=(900, 900), transparan=False):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.render.resolution_x, sc.render.resolution_y = ukuran
    sc.cycles.samples = 40 if mutu == "akhir" else 12
    CL.atur(sc)
    sc.render.film_transparent = transparan
    sc.render.image_settings.color_mode = "RGBA" if transparan else "RGB"
    sc.frame_start, sc.frame_end = 1, 8
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.3)
    return sc, kol, kol_tg


def _ekspresi(t, emosi, folder, lirik=None):
    WH.pasang(t, folder)
    bpy.context.view_layer.update()
    e = EW.Ekspresi(t, 1, 8, acak=1)
    e.emosi(1, emosi, durasi=1)
    if lirik:
        e.lirik(1, *lirik, durasi=1)
    e.tanam()
    return e


def _mulut_besar(t, k=1.6):
    mx, my, mz = t.titik_mulut
    for ob in t.wajah_hidup["mulut"].values():
        p = ob.location.copy()
        ob.scale = (ob.scale[0] * k, ob.scale[1], ob.scale[2] * k)
        ob.location.x = mx + (p.x - mx) * k
        ob.location.z = mz + (p.z - mz) * k


def _lengan(t, sisi, x=0.0, y=0.0, z=0.0):
    t.bahu[sisi].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


def _duduk(t, tinggi, condong=0.0, tunduk=0.0, toleh=0.0, miring=0.0):
    """Pose duduk lewat alat gerak yang sama dengan video (pinggul turun, paha ke depan, betis menggantung)."""
    g = GH.Gerak(t, 1, 8, acak=2, diam=0.0, napas=0.0)
    s = SH.Siku(g)
    j = JH.Jalan(g)
    d = GP.DudukTinggi(g, j, tinggi_kursi=tinggi, duduk_awal=True, ayun_kaki=0)
    g.condong(1, maju=condong, durasi=1)
    g.toleh(1, toleh, tunduk=tunduk, durasi=1)
    if miring:
        g.miring(1, miring, durasi=1)
    s.tanam([j, d])
    return g


def _render(sc, cam, path, frame=2):
    sc.camera = cam.ob
    sc.frame_set(frame)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _ruang(kol, kol_tg, tx, dinding="#f0dcc0", lantai="ubin_krem"):
    B.lantai("stk_lantai", 8, 8, (0, 1.5, 0), (8, 8), M.gambar("stk_lantai_b", tx[lantai], 0.3), kol)
    B.kotak("stk_dinding", (8, 0.1, 3.0), (0, 2.6, 1.5), 0.0, bahan=M.polos("stk_dinding_b", dinding, 0.9), koleksi=kol)


# ------------------------------------------------------------------ adegan foto
def melongo(folder, mutu, keluar, i=0):
    """Arga dan Kak Nayla melongo di ambang pintu dapur, wajah terang kena flash, dapur di belakang."""
    sc, kol, kol_tg = _adegan(mutu, (720, 960))
    tx = TX.semua(folder / "tekstur")
    kel = KC.buat(folder, kol, kol_tg, ("arga", "nayla"))
    for k, (n, t) in enumerate(kel.items()):
        t.taruh(-0.36 + k * 0.72, 0, 0, 0, KC.SKALA[n])
        t.kepala.rotation_euler = (math.radians(-6), math.radians(4 if k else -4), math.radians(10 if k == 0 else -10))
        _ekspresi(t, "melongo", folder)
        _mulut_besar(t, 1.5)
    _lengan(kel["nayla"], "L", -95, 0, 25)         # tangan terangkat menahan silau
    _lengan(kel["arga"], "R", -35, 0, -12)
    hijau = M.polos("stk_kusen_b", "#2f5a46", 0.45)
    cat = M.polos("stk_cat_b", "#f0dcc0", 0.9)
    for s in (-1, 1):
        B.kotak(f"stk_dinding_{s}", (1.4, 0.12, 2.7), (s * 1.42, 0.55, 1.35), 0.0, bahan=cat, koleksi=kol)
        B.kotak(f"stk_kusen_{s}", (0.06, 0.16, 2.05), (s * 0.72, 0.55, 1.025), 0.01, bahan=hijau, koleksi=kol)
    B.kotak("stk_kusen_atas", (1.5, 0.16, 0.06), (0, 0.55, 2.07), 0.01, bahan=hijau, koleksi=kol)
    B.kotak("stk_atas", (1.5, 0.12, 0.6), (0, 0.55, 2.4), 0.0, bahan=cat, koleksi=kol)
    B.kotak_uv("stk_dapur", (3.4, 0.1, 2.7), (0, 2.9, 1.35), M.gambar("stk_keramik", tx["keramik_dapur"], 0.3), None, kol)
    B.lantai("stk_lantai", 5, 6, (0, 1.4, 0), (4, 5), M.gambar("stk_lantai_b", tx["lantai_dapur"], 0.3), kol)
    BD.bohlam_gantung("stk_bohlam", kol, kol_tg, (0.1, 1.9, 2.15), panjang_kabel=0.4, watt=50)
    # kilat flash dari depan: terang putih kebiruan, bayangan keras di dinding belakang
    R.lampu_titik("stk_flash", (0.05, -1.6, 1.3), "#f4f8ff", watt=170, jari=0.03, koleksi=kol_tg)
    CL.pasang_lampu((0, 0, 0.8), (0.0, -1.0), 0.5, koleksi=kol_tg)
    cam = R.Kamera("k_stiker", (0.0, -2.0, 1.35), (0.0, 0.0, 1.12), lensa=32, fstop=5)
    _render(sc, cam, keluar)
    # versi tanpa latar untuk stiker
    for ob in sc.objects:
        if ob.name.startswith("stk_") and ob.type == "MESH":
            ob.hide_render = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    _render(sc, cam, Path(str(keluar).replace(".png", "_potong.png")))


def abah_teras(folder, mutu, keluar, i=0):
    """Abah ketiduran di kursi rotan teras belakang, kepala mendongak, mulut mangap, toples cupang di pangkuan."""
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    kel = KC.buat(folder, kol, kol_tg, ("abah",))
    t = kel["abah"]
    kursi = BD.kursi_rotan("stk_kursi", kol, tx, (0, 0.14, 0), putar=0)
    kursi.scale = (1.5, 1.3, 1.08)
    t.taruh(0, 0.02, 0.0, 0, KC.SKALA["abah"])
    _duduk(t, 0.48, condong=-14, tunduk=-26, miring=10)          # bersandar, kepala mendongak miring
    _lengan(t, "L", -30, 0, 16)
    _lengan(t, "R", -30, 0, -16)
    _ekspresi(t, "tidur_mangap", folder)
    _mulut_besar(t, 2.2)
    bpy.context.view_layer.update()
    badan = t.badan.matrix_world.translation
    tp, ikan, sirip = BD.toples_cupang("stk_toples", kol, kol_tg, (badan.x, badan.y - 0.42, badan.z - 0.05), "#2f66e8", jari=0.12, acak=3)
    ikan.rotation_euler = (0, 0, 0.4 + i * 0.5)
    # teras: lantai semen, dinding belakang rumah, jemuran, lampu teras bohlam menyala, pot
    B.lantai("stk_lantai", 8, 8, (0, 1.0, 0), (5, 5), M.polos("stk_semen_b", "#bab3a5", 0.9), kol)
    B.kotak("stk_dinding", (6, 0.1, 3.0), (0, 1.9, 1.5), 0.0, bahan=M.polos("stk_dinding_b", "#dfe6d4", 0.9), koleksi=kol)
    kain = BD.jemuran("stk_jemuran", kol, tx, (0.5, 1.1, 0), panjang=2.4)
    for k, ob in enumerate(kain):
        ob.rotation_euler = (0.18 * math.sin(i * math.pi / 2 + k), 0, 0)
    B.bola("stk_bohlam_teras", 0.05, (-0.9, 1.8, 2.15), (1, 1, 1.2), M.cahaya("stk_bohlam_teras_b", "#fff2cc", 20), None, kol_tg, seg=14)
    R.lampu_titik("stk_teras_cahaya", (-0.9, 1.7, 2.1), "#ffd9a0", watt=120, jari=0.05, koleksi=kol_tg)
    for k, x in enumerate((1.4, 1.75)):
        B.silinder(f"stk_pot_{k}", 0.13, 0.25, (x, 1.5, 0.125), jari_atas=0.16, bahan=M.polos("stk_pot_b", "#c06a3c", 0.7), koleksi=kol)
        B.bola(f"stk_tanaman_{k}", 0.22, (x, 1.5, 0.45), (1, 1, 0.9), M.polos("stk_tanaman_b", "#4f8f4a", 0.7), None, kol, seg=16)
    R.lampu_bidang("stk_senja", (2.5, -1.0, 2.5), (0, 0.5, 0.6), "#ff9e70", watt=160, ukuran=2.5, koleksi=kol_tg)
    CL.pasang_lampu((0, 0, 0.6), (-0.5, 1.0), 0.45, koleksi=kol_tg)
    w = t.kepala.matrix_world.translation
    cam = R.Kamera("k_stiker", (0.45, -1.9, 1.35), (0.05, 0.25, w.z - 0.35), lensa=30, fstop=6)
    _render(sc, cam, keluar)


def abah_joget(folder, mutu, keluar, i=0):
    """Abah joget sendirian di depan kipas angin berdiri: tangan bergantian ke atas, pinggul bergoyang."""
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    _ruang(kol, kol_tg, tx, "#f0dcc0")
    kel = KC.buat(folder, kol, kol_tg, ("abah",))
    t = kel["abah"]
    fase = i * 2 * math.pi / 6
    t.taruh(-0.25 + 0.05 * math.sin(fase), 0.3, 0, math.radians(-15), KC.SKALA["abah"])
    t.akar.rotation_euler = (0, math.radians(6 * math.sin(fase)), math.radians(-15 + 10 * math.sin(fase)))
    t.kepala.rotation_euler = (math.radians(-6), math.radians(10 * math.sin(fase + 1)), math.radians(8 * math.cos(fase)))
    _lengan(t, "L", -150 + 30 * math.sin(fase), 0, -20 + 10 * math.cos(fase))
    _lengan(t, "R", -30 - 30 * math.sin(fase), 0, 30)
    _ekspresi(t, "joget", folder)
    akar, poros = BD.kipas_berdiri("stk_kipas", kol, (0.75, -0.3, 0), putar=-140)
    poros.rotation_euler = (0, fase * 1.7, 0)
    # kalender dinding, lampu langit-langit menyala, gorden pintu
    B.bidang("stk_kalender", 0.36, 0.52, (-1.1, 2.54, 1.6), (math.pi / 2, 0, 0), M.gambar("stk_kalender_b", tx["kalender"], 0.7), None, kol)
    B.silinder("stk_lampu_plafon", 0.18, 0.06, (0.0, 0.8, 2.75), bahan=M.cahaya("stk_lampu_plafon_b", "#fff6e0", 12), koleksi=kol_tg, seg=32)
    R.lampu_titik("stk_plafon_cahaya", (0.0, 0.8, 2.6), "#ffe9c0", watt=160, jari=0.15, koleksi=kol_tg)
    for k in range(5):
        ob = B.kotak(f"stk_angin_{k}", (0.3, 0.004, 0.012), (0.35 - k * 0.08, -0.1 + k * 0.08, 1.05 + (k % 3) * 0.12), 0.002,
                     bahan=M.cahaya("stk_angin_b", "#ffffff", 2.0), koleksi=kol_tg)
        ob.rotation_euler = (0, 0, math.radians(140))
    CL.pasang_lampu((0, 0.3, 0.6), (0.6, -1.0), 0.5, koleksi=kol_tg)
    cam = R.Kamera("k_stiker", (0.2, -2.15, 1.3), (0.05, 0.3, 0.98), lensa=30, fstop=6)
    _render(sc, cam, keluar)


def abah_nangis(folder, mutu, keluar, i=0):
    """Abah menangis memeluk bantal di sofa, wajah biru kena cahaya TV, tisu menumpuk, ujung centong di pojok."""
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    _ruang(kol, kol_tg, tx, "#e9d4b8")
    kel = KC.buat(folder, kol, kol_tg, ("abah",))
    t = kel["abah"]
    t.taruh(0.0, 0.45, 0, 0, KC.SKALA["abah"])
    _duduk(t, 0.42, condong=6, tunduk=6, miring=-8)
    _lengan(t, "L", -65, 0, 38)
    _lengan(t, "R", -65, 0, -38)
    _ekspresi(t, "nangis", folder, lirik=(0.0, 0.4))
    bpy.context.view_layer.update()
    kw, kd, kh = t.ukuran_kepala
    s = KC.SKALA["abah"]
    badan = t.badan.matrix_world.translation
    BD.bantal("stk_bantal", kol, tx, (badan.x, badan.y - 0.36, badan.z + 0.3), ukuran=(0.55, 0.22, 0.48))
    B.kotak("stk_sofa", (2.6, 0.9, 0.42), (0.0, 0.75, 0.21), 0.08, bahan=M.gambar("stk_sofa_b", tx["kain_sofa"], 0.9, ulang=(3, 3)), koleksi=kol)
    B.kotak("stk_sofa_sandaran", (2.6, 0.25, 1.1), (0.0, 1.3, 0.55), 0.1, bahan=M.gambar("stk_sofa_b2", tx["kain_sofa"], 0.9, ulang=(3, 3)), koleksi=kol)
    air = M.polos("stk_air_b", "#8fd3ff", 0.1)
    air.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = M.warna("#b8e6ff")
    air.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.7
    for sisi in (-1, 1):
        for k in range(3):
            ob = B.bola(f"stk_air_{sisi}_{k}", 0.026, (0, 0, 0), (0.7, 0.4, 1.6), air, t.kepala, kol_tg, seg=12)
            ob.location = (sisi * kw * 0.17, -kd / 2 - 0.03, kh * (0.4 - k * 0.12))
        tetes = B.bola(f"stk_tetes_{sisi}", 0.03, (0, 0, 0), (1, 1, 1.4), air, t.kepala, kol_tg, seg=12)
        tetes.location = (sisi * kw * 0.22, -kd / 2 - 0.08, kh * (0.05 - 0.12 * i))
    rnd = random.Random(6)
    for k in range(9):        # gumpalan tisu di lantai dan sofa
        B.bola(f"stk_tisu_{k}", 0.06, (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.4, 0.3), 0.05 if k % 2 else 0.53), (1, 1, 0.8),
               M.polos("stk_tisu_b", "#fbfbf8", 0.9), None, kol, seg=10)
    BD.tisu("stk_kotak_tisu", kol, (0.8, 0.55, 0.5))
    # cahaya biru TV dari depan kiri (TV di luar foto)
    R.lampu_bidang("stk_tv", (-0.5, -1.2, 1.05), (0.0, 0.4, 1.0), "#6fa4ff", watt=300, ukuran=0.6, koleksi=kol_tg)
    CL.pasang_lampu((0, 0.4, 0.6), (0.5, -1.0), 0.25, koleksi=kol_tg)
    # ujung centong kayu masuk dari pojok kiri bawah (dipegang pemotret)
    ct = BD.centong("stk_centong", kol)
    arah = Vector((0.55, 0.45, 0.5)).normalized()           # kepala centong menjulur ke dalam foto
    ct.rotation_euler = (-arah).to_track_quat("Z", "Y").to_euler()
    ct.scale = (1.2, 1.2, 1.2)
    ct.location = Vector((-0.2, -1.4, 0.93)) - arah * 0.16
    cam = R.Kamera("k_stiker", (0.05, -1.95, 1.2), (0.0, 0.4, 0.98), lensa=30, fstop=6)
    _render(sc, cam, keluar)


# ------------------------------------------------------------------ jadi stiker
def stiker_potong(path, ukuran=600, tebal=0.035):
    """Potong ke isi gambar (alpha), beri tepi putih tebal yang membulat dan bayangan tipis abu-abu."""
    im = Image.open(path).convert("RGBA")
    kotak = im.split()[3].point(lambda v: 255 if v > 20 else 0).getbbox()
    im = im.crop(kotak)
    w, h = im.size
    s = ukuran * 0.86 / max(w, h)
    im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    isi = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    isi.paste(im, ((ukuran - im.size[0]) // 2, (ukuran - im.size[1]) // 2), im)
    a = isi.split()[3].point(lambda v: 255 if v > 30 else 0)
    r = max(3, int(ukuran * tebal))
    tepi = a.filter(ImageFilter.MaxFilter(r * 2 + 1)).filter(ImageFilter.GaussianBlur(r * 0.35)).point(lambda v: 255 if v > 110 else 0)
    hasil = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    hasil.paste(Image.new("RGBA", (ukuran, ukuran), (40, 40, 40, 110)), (int(r * 0.25), int(r * 0.4)), tepi.filter(ImageFilter.GaussianBlur(r * 0.5)))
    hasil.paste(Image.new("RGBA", (ukuran, ukuran), (255, 255, 255, 255)), (0, 0), tepi)
    return Image.alpha_composite(hasil, isi)


def stiker_foto(path, ukuran=600, miring=0.0):
    """Foto persegi jadi stiker: sudut membulat, tepi putih tebal, bayangan tipis, sedikit miring."""
    im = Image.open(path).convert("RGB")
    s = int(ukuran * 0.8)
    im = im.resize((s, s), Image.LANCZOS)
    r = int(ukuran * 0.045)
    kanvas = Image.new("RGBA", (s + 2 * r, s + 2 * r), (0, 0, 0, 0))
    ImageDraw.Draw(kanvas).rounded_rectangle((0, 0, s + 2 * r - 1, s + 2 * r - 1), r * 2, fill=(255, 255, 255, 255))
    top = Image.new("L", (s, s), 0)
    ImageDraw.Draw(top).rounded_rectangle((0, 0, s - 1, s - 1), r, fill=255)
    kanvas.paste(im, (r, r), top)
    kanvas = kanvas.rotate(miring, expand=True, resample=Image.BICUBIC)
    hasil = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    ox, oy = (ukuran - kanvas.size[0]) // 2, (ukuran - kanvas.size[1]) // 2
    bayang = kanvas.split()[3].filter(ImageFilter.GaussianBlur(8))
    hasil.paste(Image.new("RGBA", kanvas.size, (40, 40, 40, 110)), (ox + 5, oy + 8), bayang)
    hasil.alpha_composite(kanvas, (max(0, ox), max(0, oy)))
    return hasil


FUNGSI = {"melongo": melongo, "abah_teras": abah_teras, "abah_joget": abah_joget, "abah_nangis": abah_nangis}
MIRING = {"abah_teras": -4.0, "abah_joget": 3.0, "abah_nangis": -2.5}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", default=str(AKAR / "video" / "stiker_wa_2" / "aset"))
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--hanya", default=None)
    ap.add_argument("--kerja", default=str(AKAR / "build" / "stiker_wa_2_aset"))
    a = ap.parse_args()
    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    kerja = Path(a.kerja)
    for n in (a.hanya.split(",") if a.hanya else STIKER):
        for i in range(FRAME[n]):
            foto = keluar / (f"{n}_foto.png" if FRAME[n] == 1 else f"{n}_foto_{i}.png")
            FUNGSI[n](kerja, a.mutu, foto, i)
            if n == "melongo":
                stiker_potong(Path(str(foto).replace(".png", "_potong.png"))).save(keluar / "melongo.png")
                Path(str(foto).replace(".png", "_potong.png")).unlink()
            else:
                stiker_foto(foto, miring=MIRING[n]).save(keluar / (f"{n}_{i}.png"))
            print("selesai:", foto, flush=True)


if __name__ == "__main__":
    main()
