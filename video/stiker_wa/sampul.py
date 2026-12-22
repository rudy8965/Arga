"""Sampul "Mukaku Jadi Stiker WA" Bagian 1: ilustrasi khusus dari kamera dan pose khusus, bukan potongan adegan.

Ruang tengah sore: Abah duduk di sofa hijau "TKP", tertawa lebar sambil mengacungkan HP berlayar retak ke depan.
Di atasnya melayang stiker raksasa muka Arga tidur mangap ("Otw, Bos."). Di tepi kanan depan, Arga dan Kak Nayla
mengintip dengan wajah kaget. Tokoh diberi garis tepi putih tipis bercahaya. Judul bergaya sampul video Arga
sebelumnya: Oswald Bold, label BAGIAN 1/3 di pil kuning, baris putih lalu kuning bergaris gelap, judul seri kecil.

Pakai: python -m video.stiker_wa.sampul --keluar sampul.png [--mutu akhir]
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

from arga import render as R, bentuk as B, bahan as M                        # noqa: E402
from arga import gerak_halus as GH, siku_halus as SH, cahaya_lembut as CL    # noqa: E402
from arga import ekspresi_wajah as EW, gerak_perbaikan as GP, jalan_halus as JH, gerak_lanjut as GL  # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                    # noqa: E402
from video.stiker_wa import latar as LT, benda as BD, tekstur as TX, layar as LY  # noqa: E402

FONT = AKAR / "font" / "Oswald-Bold.woff"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "MUKAKU JADI STIKER,", "baris2": "UDAH DIPAKE 3.000 KALI", "kecil": "Mukaku Jadi Stiker WA"}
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
    sc.render.resolution_x, sc.render.resolution_y = UKURAN
    sc.render.resolution_percentage = int(__import__("os").environ.get("SAMPUL_PERSEN", 100))   # uji cepat
    sc.cycles.samples = 64 if mutu == "akhir" else 16
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, 12
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.22)
    tx = TX.semua(kerja / "tekstur")
    L = LT.rumah(kol, kol_tg, tx)
    kol_t = bpy.data.collections.new("tokoh")
    kol_tt = bpy.data.collections.new("tokoh_hiasan")
    sc.collection.children.link(kol_t)
    sc.collection.children.link(kol_tt)
    kel = KC.buat(kerja, kol_t, kol_tt, ("abah", "arga", "nayla"))
    abah, arga, nayla = kel["abah"], kel["arga"], kel["nayla"]
    sx, sy = L["sofa_titik"][1]
    abah.taruh(sx + 0.06, sy, 0, math.radians(90), KC.SKALA["abah"])
    arga.taruh(sx + 1.6, sy + 0.55, 0, math.radians(68), KC.SKALA["arga"])       # mengintip di tepi kanan, menghadap penonton
    nayla.taruh(sx + 1.3, sy - 0.78, 0, math.radians(112), KC.SKALA["nayla"])    # mengintip di tepi kiri
    for t in kel.values():
        WH.pasang(t, kerja)
        CL.bayang_kontak(t, kol_tt, kuat=0.5)
    ga = GH.Gerak(abah, 1, 12, acak=2, diam=0.0, napas=0.0)
    sa = SH.Siku(ga)
    ja = JH.Jalan(ga)
    da = GP.DudukTinggi(ga, ja, tinggi_kursi=LT.SOFA_DUDUK_Z - 0.04, duduk_awal=False, ayun_kaki=0)
    da.duduk(1, durasi=2)
    ga.condong(1, maju=-10, durasi=2)
    ga.toleh(1, -8, tunduk=-10, durasi=2)
    ga.miring(1, 6, durasi=2)
    sa.raih(2, "R", GL.titik(abah, "badan", (0.05, -0.7, 0.9)), datang=3, pergi=None)
    sa.raih(2, "L", GL.titik(abah, "badan", (0.2, -0.3, 0.1)), datang=3, pergi=None)
    sa.tanam([ja, da])
    gs = {}
    for n, t, tl, cd in (("arga", arga, 0, 6), ("nayla", nayla, 0, 8)):
        g = GH.Gerak(t, 1, 12, acak=5, diam=0.0, napas=0.0)
        g.toleh(1, tl, tunduk=-4, durasi=2)
        g.condong(1, maju=cd, samping=6, durasi=2)
        s = SH.Siku(g)
        s.raih(2, "L", GL.titik(t, "kepala", (0.32, -0.25, 0.1)), datang=3, pergi=None)   # tangan di pipi, kaget
        s.raih(2, "R", GL.titik(t, "kepala", (-0.32, -0.25, 0.1)), datang=3, pergi=None)
        s.tanam([])
        gs[n] = g
    bpy.context.view_layer.update()
    E = {}
    for i, (n, t) in enumerate(kel.items()):
        e = EW.Ekspresi(t, 1, 12, acak=i)
        e.emosi(1, "tawa" if n == "abah" else "kaget", durasi=1)
        if n != "abah":
            e.lirik(1, 0.6, 0.0, durasi=1)
        e.tanam()
    sc.frame_set(8)
    # HP Abah berlayar retak, punggung HP (kamera) ke arah penonton
    hp, layar = BD.hp("hp_abah_sampul", kol, kol_tg, sarung="#2a2a2a", lebar=0.13, tinggi=0.27, tebal=0.014, retak=True)
    tg = bpy.data.objects["abah_tangan_R"].matrix_world.translation
    hp.location = tg + Vector((0.05, 0.0, 0.14))
    hp.rotation_euler = (0, 0, math.radians(-90))
    layar.data.materials.clear()
    layar.data.materials.append(M.cahaya("hp_sampul_layar", "#cfe8ff", 2.0))
    # stiker raksasa melayang di atas Abah
    p = kerja / "stiker_sampul.png"
    LY.tulis_caption(LY.stiker("arga_tidur", 900), "Otw, Bos.").save(p)
    bst = M.gambar("stiker_raksasa_b", p, 0.5, alpha=True, emisi=0.35)
    st = B.bidang("stiker_raksasa", 0.9, 0.9, (sx + 0.45, sy + 0.05, 2.22), (0, 0, 0), bst, None, kol_tg)
    st.rotation_euler = (math.radians(4), math.radians(-8), math.radians(90 + 8))
    st.visible_shadow = False
    for i in range(10):
        a = i * 0.63
        B.bola(f"kilau_{i}", 0.02 + (i % 3) * 0.01, (sx + 0.3, sy - 0.85 + 1.5 * (i / 9), 1.85 + 0.75 * abs(math.sin(a))), (1, 1, 1),
               M.cahaya("kilau_b", "#fff2b0", 8), None, kol_tg, seg=10)
    R.lampu_bidang("sampul_kunci", (sx + 2.2, sy - 1.3, 2.3), (sx, sy, 1.0), "#ffe2b8", watt=160, ukuran=1.6, koleksi=kol_tg)
    cam = R.Kamera("k_sampul", (sx + 3.35, sy - 0.05, 1.45), (sx + 0.2, sy + 0.12, 1.35), lensa=30, fstop=4.0)
    cam.ob.data.dof.focus_distance = 3.1
    cam.ob.data.dof.focus_object = None
    sc.camera = cam.ob
    return sc, [kol_t, kol_tt]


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
    tepi = int(w * 0.07)
    lebar = w - 2 * tepi
    f1 = _pas(d, JUDUL["baris1"], lebar, int(w * 0.12))
    f2 = _pas(d, JUDUL["baris2"], lebar, int(w * 0.1))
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
    sc.frame_set(8)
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
    for n, v in simpan.items():
        sc.objects[n].is_holdout = v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--kerja", default=str(AKAR / "build" / "stiker_wa_sampul"))
    ap.add_argument("--dari-render", action="store_true", help="pakai utama.png dan tokoh.png yang sudah ada, hanya tulis ulang judul")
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
