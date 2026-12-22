"""Gambar stiker dan foto untuk layar HP di "Mukaku Jadi Stiker WA" Bagian 1, dirender dari adegan kecil yang baru
(bukan potongan video). Tiap stiker = tokoh dalam pose lucu, latar transparan, lalu diberi tepi putih tebal dan
bayangan tipis seperti stiker chat.

  arga_tidur      Arga ketiduran di sofa: pipi nempel di bantal kotak-kotak, mulut mangap
  nayla_nangis    Kak Nayla menangis memeluk bantal, air mata mengalir (nonton drama)
  bunda_tidur     Bunda ketiduran duduk sambil masih memegang centong
  rt_kepeleset    Pak RT (tokoh baru, hanya di stiker) kepeleset di got, sarung dan sandal terbang
  foto_melongo    foto dari kamera HP Abah: Arga dan Kak Nayla melongo di pintu dapur (bukan stiker, tanpa tepi)

Pakai: python -m video.stiker_wa.stiker --keluar video/stiker_wa/aset [--mutu akhir] [--hanya arga_tidur,...]
Hasilnya disimpan di repo (aset/), jadi render video tidak perlu membuatnya lagi.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageFilter, ImageChops

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from arga import render as R, bentuk as B, bahan as M, cahaya_lembut as CL   # noqa: E402
from arga import ekspresi_wajah as EW                                         # noqa: E402
from arga.tokoh import Tokoh                                                  # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                     # noqa: E402
from video.stiker_wa import tekstur as TX, benda as BD                        # noqa: E402

# emosi tambahan khusus stiker (ditambahkan ke daftar emosi saat berjalan, file ekspresi_wajah tidak diubah)
EW.EMOSI.setdefault("tidur_mangap", ("tutup", "biasa", "kaget", -0.1))
EW.EMOSI.setdefault("tidur", ("tutup", "biasa", "diam", -0.1))
EW.EMOSI.setdefault("nangis", ("sedih", "sedih", "gelombang", 0.6))
EW.EMOSI.setdefault("kepeleset", ("kaget", "naik", "kaget", 1.0))
EW.EMOSI.setdefault("melongo", ("kaget", "naik", "kaget", 0.9))

STIKER = ["arga_tidur", "nayla_nangis", "bunda_tidur", "rt_kepeleset", "foto_melongo"]


def _adegan(mutu, ukuran=(900, 900), transparan=True):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.render.resolution_x, sc.render.resolution_y = ukuran
    sc.cycles.samples = 48 if mutu == "akhir" else 16
    CL.atur(sc)
    sc.render.film_transparent = transparan
    sc.render.image_settings.color_mode = "RGBA" if transparan else "RGB"
    sc.frame_start, sc.frame_end = 1, 3
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.35)
    return sc, kol, kol_tg


def _ekspresi(t, emosi, folder, lirik=None):
    WH.pasang(t, folder)
    bpy.context.view_layer.update()
    e = EW.Ekspresi(t, 1, 3, acak=1)
    e.emosi(1, emosi, durasi=1)
    if lirik:
        e.lirik(1, *lirik, durasi=1)
    e.tanam()
    return e


def _mulut_besar(t, k=1.6):
    """Mulut dibesarkan k kali di sekitar titik mulut (hanya untuk stiker, supaya mangap terlihat jelas)."""
    mx, my, mz = t.titik_mulut
    for ob in t.wajah_hidup["mulut"].values():
        p = ob.location.copy()
        ob.scale = (ob.scale[0] * k, ob.scale[1], ob.scale[2] * k)
        ob.location.x = mx + (p.x - mx) * k
        ob.location.z = mz + (p.z - mz) * k


def _lengan(t, sisi, x=0.0, y=0.0, z=0.0):
    t.bahu[sisi].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


def _render(sc, cam, path):
    sc.camera = cam.ob
    sc.frame_set(2)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _lampu(pusat, arah=(0.6, -1.0), kuat=1.0, kol=None):
    CL.pasang_lampu(pusat, arah_jendela=arah, tinggi=1.8, kuat=kuat, koleksi=kol)


# ------------------------------------------------------------------ adegan stiker
def arga_tidur(folder, mutu, keluar):
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    kel = KC.buat(folder, kol, kol_tg, ("arga",))
    t = kel["arga"]
    t.taruh(0, 0, 0, 0, KC.SKALA["arga"])
    # berbaring miring: tubuh diputar 90 derajat ke samping, kepala di atas bantal
    t.akar.rotation_euler = (0, math.radians(-90), 0)
    t.akar.location = (0.0, 0.0, 0.62)
    t.kepala.rotation_euler = (math.radians(-6), math.radians(4), math.radians(-8))
    _lengan(t, "L", 0, 0, 0)
    _lengan(t, "R", -30, 0, 0)
    _ekspresi(t, "tidur_mangap", folder)
    _mulut_besar(t, 2.3)
    bpy.context.view_layer.update()
    kw, kd, kh = t.ukuran_kepala
    s = KC.SKALA["arga"]
    pusat = t.kepala.matrix_world @ Vector((0, 0, kh / 2))
    bawah = pusat.z - kw * s / 2
    # bantal kotak-kotak di bawah pipi (pipi sedikit tenggelam), dudukan sofa hijau di bawahnya
    BD.bantal("stk_bantal", kol, tx, (pusat.x - 0.05, pusat.y + 0.05, bawah - 0.04), putar=(0, 0, 0), ukuran=(0.95, 0.6, 0.16))
    B.kotak("stk_sofa", (2.4, 1.0, 0.3), (pusat.x + 0.4, pusat.y + 0.1, bawah - 0.27), 0.08,
            bahan=M.gambar("stk_sofa_b", tx["kain_sofa"], 0.85, ulang=(3, 3)), koleksi=kol)
    # air liur kecil di sudut mulut
    B.bola("stk_liur", 0.012, (0, 0, 0), (0.7, 0.5, 1.5), M.kaca("stk_liur_b", "#e8f6ff", 0.02), t.kepala, kol_tg, seg=10).location = (
        kw * 0.12, -kd / 2 - 0.02, kh * 0.22)
    bpy.context.view_layer.update()
    w = pusat
    _lampu((w.x, w.y, w.z - 0.4), (0.5, -1.0), 0.8, kol_tg)
    cam = R.Kamera("k_stiker", (w.x + 0.05, w.y - 1.45, w.z + 0.3), (w.x + 0.02, w.y, w.z - 0.08), lensa=50, fstop=8)
    _render(sc, cam, keluar)


def nayla_nangis(folder, mutu, keluar):
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    kel = KC.buat(folder, kol, kol_tg, ("nayla",))
    t = kel["nayla"]
    t.taruh(0, 0, 0, 0, KC.SKALA["nayla"])
    t.kepala.rotation_euler = (math.radians(-8), 0, math.radians(10))
    _lengan(t, "L", -62, 0, 34)
    _lengan(t, "R", -62, 0, -34)
    _ekspresi(t, "nangis", folder, lirik=(0.0, 0.5))
    bpy.context.view_layer.update()
    kw, kd, kh = t.ukuran_kepala
    badan = t.badan.matrix_world.translation
    BD.bantal("stk_bantal_n", kol, tx, (badan.x, badan.y - 0.3, badan.z + 0.42), putar=(0, 0, 0), ukuran=(0.5, 0.2, 0.42))
    # air mata: aliran biru muda di kedua pipi, tetesan, dan ingus kecil
    air = M.polos("stk_air_b", "#8fd3ff", 0.1)
    air.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = M.warna("#b8e6ff")
    air.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    for sisi in (-1, 1):
        for i in range(3):
            ob = B.bola(f"stk_air_{sisi}_{i}", 0.025, (0, 0, 0), (0.7, 0.4, 1.6), air, t.kepala, kol_tg, seg=12)
            ob.location = (sisi * kw * 0.15, -kd / 2 - 0.03, kh * (0.4 - i * 0.12))
        tetes = B.bola(f"stk_tetes_{sisi}", 0.028, (0, 0, 0), (1, 1, 1.4), air, t.kepala, kol_tg, seg=12)
        tetes.location = (sisi * kw * 0.2, -kd / 2 - 0.1, kh * -0.05)
    B.bola("stk_ingus", 0.02, (0, 0, 0), (1, 0.6, 1.4), M.kaca("stk_ingus_b", "#e8fff0", 0.05), t.kepala, kol_tg, seg=10).location = (
        0.0, -kd / 2 - 0.03, kh * 0.33)
    bpy.context.view_layer.update()
    w = t.kepala.matrix_world @ Vector((0, 0, kh * 0.3))
    _lampu((w.x, w.y, w.z - 0.6), (0.3, -1.0), 0.8, kol_tg)
    # cahaya kebiruan layar TV dari depan
    R.lampu_bidang("stk_tv", (w.x - 0.2, w.y - 1.2, w.z - 0.1), tuple(w), "#9cc4ff", watt=40, ukuran=0.6, koleksi=kol_tg)
    cam = R.Kamera("k_stiker", (w.x + 0.1, w.y - 1.7, w.z + 0.1), (w.x, w.y, w.z - 0.22), lensa=50, fstop=8)
    _render(sc, cam, keluar)


def bunda_tidur(folder, mutu, keluar):
    sc, kol, kol_tg = _adegan(mutu)
    kel = KC.buat(folder, kol, kol_tg, ("bunda",))
    t = kel["bunda"]
    t.taruh(0, 0, 0, 0, KC.SKALA["bunda"])
    t.kepala.rotation_euler = (math.radians(-14), math.radians(-22), math.radians(-6))
    t.badan.rotation_euler = (math.radians(-4), math.radians(-5), 0)
    _lengan(t, "R", -100, 0, -20)
    _lengan(t, "L", -20, 0, -6)
    _ekspresi(t, "tidur", folder)
    bpy.context.view_layer.update()
    tangan = bpy.data.objects["bunda_tangan_R"].matrix_world.translation
    ct = BD.centong("stk_centong", kol)
    # centong tegak di genggaman, kepala centong di atas (dipegang terbalik saat tertidur)
    ct.location = (tangan.x, tangan.y - 0.06, tangan.z + 0.08)
    ct.rotation_euler = (0, math.radians(180 + 18), 0)
    ct.scale = (1.8, 1.8, 1.8)
    B.bola("stk_nasi", 0.05, (0, 0, -0.13), (1.1, 0.6, 0.7), M.polos("stk_nasi_b", "#fbfaf4", 0.7), ct, kol, seg=12)
    # gelembung tidur "Z" kecil dari bola-bola putih
    kw, kd, kh = t.ukuran_kepala
    w = t.kepala.matrix_world @ Vector((0, 0, kh * 0.5))
    for i in range(3):
        B.bola(f"stk_gelembung_{i}", 0.03 + i * 0.015, (w.x - 0.3 - i * 0.1, w.y - 0.1, w.z + 0.2 + i * 0.14), (1, 1, 1),
               M.polos("stk_gelembung_b", "#e8f4ff", 0.2), None, kol_tg, seg=14)
    _lampu((w.x, w.y, w.z - 0.6), (0.6, -1.0), 0.8, kol_tg)
    cam = R.Kamera("k_stiker", (w.x - 0.05, w.y - 1.9, w.z + 0.05), (w.x - 0.04, w.y, w.z - 0.3), lensa=50, fstop=8)
    _render(sc, cam, keluar)


def pak_rt(folder, kol, kol_tg, tx):
    """Pak RT: tokoh baru (hanya di stiker): peci hitam, kemeja koko krem, sarung kotak hijau-biru, kumis tebal."""
    def rambut(t):
        kw, kd, kh = t.ukuran_kepala
        hitam = M.polos("rt_peci_b", "#181614", 0.6)
        t.bagian("peci", (kw * 0.92, kd * 0.9, 0.16), (0, 0.01, kh + 0.06), hitam, tumpul=0.03)
        t.bagian("rambut_samping", (kw * 1.04, kd * 0.7, 0.12), (0, 0.06, kh - 0.05), M.polos("rt_rambut_b", "#3a3530", 0.8), tumpul=0.04)
        t.bagian("kumis", (kw * 0.38, 0.05, 0.05), (0, -kd / 2 - 0.02, kh * 0.34), M.polos("rt_kumis_b", "#2a2420", 0.8), tumpul=0.02)
    spek = {
        "kulit": "#c98450",
        "kepala": (0.58, 0.5, 0.5),
        "badan": (0.54, 0.34, 0.44),
        "tinggi_kaki": 0.32,
        "sarung": True,
        "baju": "#efe2c4",
        "celana": lambda t: M.gambar("rt_sarung_b", tx["sarung"], 0.8, ulang=(2, 2)),
        "sepatu": "#5a3a22",
        "rambut": rambut,
        "wajah": {"jarak": 0.16, "y": 0.47, "rx": 0.034, "ry": 0.048, "alis": (30, 26, 22, 255), "tebal_alis": 0.02,
                  "y_mulut": 0.7, "lebar_mulut": 0.05, "pipi": (226, 110, 90, 120)},
    }
    return Tokoh("pak_rt", spek, folder / "wajah_pak_rt", kol, kol_tg)


def rt_kepeleset(folder, mutu, keluar):
    sc, kol, kol_tg = _adegan(mutu)
    tx = TX.semua(folder / "tekstur")
    t = pak_rt(folder, kol, kol_tg, tx)
    t.taruh(0, 0, 0, 0, 1.3)
    t.akar.rotation_euler = (math.radians(-28), math.radians(32), 0)
    t.akar.location = (0.15, 0.1, 0.22)
    _lengan(t, "L", -150, 0, -40)
    _lengan(t, "R", -120, 0, 55)
    t.kepala.rotation_euler = (math.radians(10), 0, math.radians(-8))
    from arga import gerak as GA
    GA.ekspresi(t, 1, mata="kaget", mulut="o")
    GA.terapkan(t)
    # got beton dan air yang memercik, sandal terbang
    beton = M.polos("stk_got_b", "#a7a29a", 0.85)
    for s in (-1, 1):
        B.kotak(f"stk_got_{s}", (1.6, 0.12, 0.3), (0, 0.1 + s * 0.3, 0.0), 0.02, bahan=beton, koleksi=kol)
    B.kotak("stk_got_air", (1.6, 0.48, 0.05), (0, 0.1, -0.05), 0.01, bahan=M.polos("stk_got_air_b", "#4d6a5a", 0.1, 0.4), koleksi=kol)
    B.kotak("stk_jalan", (2.4, 1.2, 0.1), (0, -0.7, 0.1), 0.01, bahan=M.polos("stk_jalan_b", "#8f8a84", 0.9), koleksi=kol)
    percik = M.polos("stk_percik_b", "#cfeeff", 0.15)
    import random
    rnd = random.Random(4)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.2, 0.55)
        B.bola(f"stk_percik_{i}", rnd.uniform(0.02, 0.045), (math.cos(a) * r, 0.0 + math.sin(a) * 0.15, 0.1 + rnd.uniform(0.05, 0.5)),
               (1, 1, 1.4), percik, None, kol_tg, seg=10)
    for i, (x, z, r) in enumerate(((0.55, 1.6, 40), (-0.6, 1.45, -25))):
        ob = B.kotak(f"stk_sandal_{i}", (0.1, 0.24, 0.025), (x, -0.1, z), 0.01, bahan=M.polos("stk_sandal_b", "#2f6fd0", 0.6), koleksi=kol)
        ob.rotation_euler = (math.radians(r), math.radians(r * 0.6), math.radians(r))
    bpy.context.view_layer.update()
    w = Vector((0, 0, 0.95))
    _lampu((0, 0, 0.5), (0.5, -1.0), 0.9, kol_tg)
    cam = R.Kamera("k_stiker", (0.5, -3.2, 1.25), (0.0, 0.0, 0.72), lensa=40, fstop=8)
    _render(sc, cam, keluar)


def foto_melongo(folder, mutu, keluar):
    """Foto dari HP Abah: Arga dan Kak Nayla melongo berdampingan di pintu dapur (bukan stiker)."""
    sc, kol, kol_tg = _adegan(mutu, (720, 1280), transparan=False)
    tx = TX.semua(folder / "tekstur")
    kel = KC.buat(folder, kol, kol_tg, ("arga", "nayla"))
    for i, (n, t) in enumerate(kel.items()):
        t.taruh(-0.36 + i * 0.72, 0, 0, 0, KC.SKALA[n])
        t.kepala.rotation_euler = (math.radians(4), 0, math.radians(8 if i == 0 else -8))
        _ekspresi(t, "melongo", folder)
    _lengan(kel["nayla"], "R", -60, 0, 20)
    # pintu dapur di belakang: kusen cokelat, tirai merah, dinding keramik, bohlam terang
    cat = M.polos("ft_cat", "#e9d7b4", 0.9)
    for s in (-1, 1):
        B.kotak(f"ft_dinding_{s}", (1.2, 0.1, 2.6), (s * 1.3, 0.6, 1.3), 0.0, bahan=cat, koleksi=kol)
        B.kotak(f"ft_kusen_{s}", (0.06, 0.16, 2.1), (s * 0.72, 0.58, 1.05), 0.01, bahan=M.polos("ft_kusen_b", "#7a4e30", 0.5), koleksi=kol)
    B.kotak("ft_atas", (1.5, 0.1, 0.5), (0, 0.6, 2.35), 0.0, bahan=cat, koleksi=kol)
    B.kotak_uv("ft_dapur", (3.0, 0.1, 2.6), (0, 2.6, 1.3), M.gambar("ft_keramik", tx["keramik_dapur"], 0.3), None, kol)
    B.lantai("ft_lantai", 4, 4, (0, 1.0, 0), (3, 3), M.gambar("ft_lantai_b", tx["teraso"], 0.3), kol)
    for i in range(6):
        B.kotak(f"ft_tirai_{i}", (0.15, 0.02, 0.5), (-0.6 + i * 0.24, 0.6, 1.82), 0.01, bahan=M.polos("ft_tirai_b", "#c9573d", 0.9), koleksi=kol)
    BD.bohlam_gantung("ft_bohlam", kol, kol_tg, (0.0, 1.8, 2.1), panjang_kabel=0.4, watt=60)
    _lampu((0, 0, 0.8), (0.0, -1.0), 0.9, kol_tg)
    cam = R.Kamera("k_stiker", (0.0, -2.4, 1.35), (0.0, 0.0, 1.05), lensa=26, fstop=4)
    _render(sc, cam, keluar)


# ------------------------------------------------------------------ tepi stiker
def jadikan_stiker(path, ukuran=600, tebal=0.035):
    """Potong ke isi gambar, beri tepi putih tebal yang membulat dan bayangan tipis abu-abu."""
    im = Image.open(path).convert("RGBA")
    a = im.split()[3]
    kotak = a.point(lambda v: 255 if v > 20 else 0).getbbox()
    im = im.crop(kotak)
    w, h = im.size
    s = ukuran * 0.86 / max(w, h)
    im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    kanvas = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    ox, oy = (ukuran - im.size[0]) // 2, (ukuran - im.size[1]) // 2
    isi = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    isi.paste(im, (ox, oy), im)
    a = isi.split()[3].point(lambda v: 255 if v > 30 else 0)
    r = max(3, int(ukuran * tebal))
    tepi = a.filter(ImageFilter.MaxFilter(r * 2 + 1)).filter(ImageFilter.GaussianBlur(r * 0.35)).point(lambda v: 255 if v > 110 else 0)
    bayang = tepi.filter(ImageFilter.GaussianBlur(r * 0.5))
    hasil = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    gelap = Image.new("RGBA", (ukuran, ukuran), (40, 40, 40, 110))
    hasil.paste(gelap, (int(r * 0.25), int(r * 0.4)), bayang)
    hasil.paste(Image.new("RGBA", (ukuran, ukuran), (255, 255, 255, 255)), (0, 0), tepi)
    hasil = Image.alpha_composite(hasil, isi)
    hasil.save(path)
    return path


FUNGSI = {"arga_tidur": arga_tidur, "nayla_nangis": nayla_nangis, "bunda_tidur": bunda_tidur, "rt_kepeleset": rt_kepeleset,
          "foto_melongo": foto_melongo}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", default=str(AKAR / "video" / "stiker_wa" / "aset"))
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--hanya", default=None)
    ap.add_argument("--kerja", default=str(AKAR / "build" / "stiker_wa_aset"))
    a = ap.parse_args()
    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    kerja = Path(a.kerja)
    for n in (a.hanya.split(",") if a.hanya else STIKER):
        p = keluar / f"{n}.png"
        FUNGSI[n](kerja, a.mutu, p)
        if n != "foto_melongo":
            jadikan_stiker(p)
        print("selesai:", p, flush=True)


if __name__ == "__main__":
    main()
