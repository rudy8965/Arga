"""Sampul "Mukaku Jadi Stiker WA" Bagian 2: ilustrasi khusus dari kamera dan pose khusus, bukan potongan adegan.

Dapur menjelang magrib, dari dalam dapur ke arah pintu: Bunda berdiri di depan dengan senyum licik, tangan kanan
mengangkat centong kayu, tangan kiri mengacungkan HP bersarung bunga yang layarnya menampilkan "Ratu Dapur 1978"
peringkat satu. Mahkota "Raja Stiker" melayang di atas kepalanya. Di ambang pintu, Abah melongo dengan HP retak
jatuh di depan kakinya, Arga dan Kak Nayla mengintip dari kiri dan kanannya. Tokoh diberi garis tepi putih tipis
bercahaya. Judul memakai huruf Special Elite: label BAGIAN 2/3 di pil kuning, LAWAN ABAH (putih) dan TERNYATA BUNDA
(kuning) bergaris gelap, judul seri kecil.

Pakai: python -m video.stiker_wa_2.sampul --keluar sampul.png [--mutu akhir]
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
from arga import ekspresi_wajah as EW, jalan_halus as JH, gerak_lanjut as GL  # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                    # noqa: E402
from video.stiker_wa_2 import latar as LT, benda as BD, tekstur as TX, layar as LY  # noqa: E402

FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 2/3", "baris1": "LAWAN ABAH", "baris2": "TERNYATA BUNDA", "kecil": "Mukaku Jadi Stiker WA"}
UKURAN = (1080, 1920)


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def _papan_peringkat(path):
    """Papan peringkat kecil untuk sampul: Ratu Dapur 1978 di urutan satu, Raja Stiker 1975 turun ke dua."""
    w, h = 900, 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 50, fill=(255, 255, 255, 245), outline=(200, 40, 50, 255), width=14)
    d.rounded_rectangle((0, 0, w - 1, 120), 50, fill=(200, 40, 50, 255))
    d.rectangle((0, 70, w - 1, 120), fill=(200, 40, 50, 255))
    f = ImageFont.truetype(str(LY.F_TEBAL), 64)
    d.text((w / 2, 62), "PERINGKAT LOMBA", font=f, fill=(255, 255, 255), anchor="mm")
    for i, (nama, n, ikon) in enumerate((("Ratu Dapur 1978", "3.050", "c"), ("Raja Stiker 1975", "3.000", "m"))):
        y = 180 + i * 190
        d.rounded_rectangle((40, y, w - 40, y + 160), 30, fill=(255, 246, 214) if i == 0 else (240, 240, 240))
        d.text((100, y + 80), str(i + 1), font=ImageFont.truetype(str(LY.F_TEBAL), 90), fill=(250, 180, 20) if i == 0 else (130, 130, 130),
               anchor="mm")
        if ikon == "c":
            LY._celemek(d, 210, y + 82, 46)
        else:
            LY._mahkota(d, 210, y + 85, 46)
        d.text((280, y + 60), nama, font=ImageFont.truetype(str(LY.F_TEBAL), 56), fill=(30, 30, 30), anchor="lm")
        d.text((280, y + 120), f"Dipakai {n} kali", font=ImageFont.truetype(str(LY.F_SEDANG), 38), fill=(110, 110, 110), anchor="lm")
    im.save(path)
    return path


def _mahkota_gambar(path):
    im = Image.new("RGBA", (600, 480), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    LY._mahkota(d, 300, 260, 220)
    f = ImageFont.truetype(str(LY.F_TEBAL), 54)
    d.rounded_rectangle((60, 380, 540, 470), 40, fill=(200, 40, 50))
    d.text((300, 425), "RAJA STIKER", font=f, fill=(255, 255, 255), anchor="mm")
    im.save(path)
    return path


def _bangun(kerja, mutu):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.render.resolution_x, sc.render.resolution_y = UKURAN
    sc.render.resolution_percentage = int(__import__("os").environ.get("SAMPUL_PERSEN", 100))
    sc.cycles.samples = 64 if mutu == "akhir" else 16
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, 12
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe0c8", 0.2)
    tx = TX.semua(kerja / "tekstur")
    L = LT.rumah(kol, kol_tg, tx)
    kol_t = bpy.data.collections.new("tokoh")
    kol_tt = bpy.data.collections.new("tokoh_hiasan")
    sc.collection.children.link(kol_t)
    sc.collection.children.link(kol_tt)
    kel = KC.buat(kerja, kol_t, kol_tt, ("bunda", "abah", "arga", "nayla"))
    bunda, abah, arga, nayla = kel["bunda"], kel["abah"], kel["arga"], kel["nayla"]
    bunda.taruh(2.95, -0.4, 0, math.radians(94), KC.SKALA["bunda"])
    abah.taruh(1.72, 0.85, 0, math.radians(90), KC.SKALA["abah"])
    arga.taruh(1.3, 0.24, 0, math.radians(100), KC.SKALA["arga"])
    nayla.taruh(1.28, 1.36, 0, math.radians(84), KC.SKALA["nayla"])
    for t in kel.values():
        WH.pasang(t, kerja)
        CL.bayang_kontak(t, kol_tt, kuat=0.5)
    gb = GH.Gerak(bunda, 1, 12, acak=2, diam=0.0, napas=0.0)
    sb = SH.Siku(gb)
    gb.toleh(1, -6, tunduk=-4, durasi=2)
    gb.miring(1, 8, durasi=2)
    TITIK_CENTONG = Vector((3.3, -0.02, 1.36))
    TITIK_HP = Vector((3.58, -0.5, 0.8))
    sb.raih(2, "L", lambda f: TITIK_CENTONG, datang=3, pergi=None)
    sb.raih(2, "R", lambda f: TITIK_HP, datang=3, pergi=None)
    sb.tanam([])
    ga = GH.Gerak(abah, 1, 12, acak=3, diam=0.0, napas=0.0)
    sa = SH.Siku(ga)
    ga.condong(1, maju=-8, durasi=2)
    ga.toleh(1, 0, tunduk=-6, durasi=2)
    sa.raih(2, "L", GL.titik(abah, "kepala", (0.34, -0.25, 0.1)), datang=3, pergi=None)
    sa.raih(2, "R", GL.titik(abah, "badan", (-0.12, -0.42, 0.3)), datang=3, pergi=None)
    sa.tanam([])
    for n, t, tl, smp in (("arga", arga, -14, -10), ("nayla", nayla, 14, 10)):
        g = GH.Gerak(t, 1, 12, acak=5, diam=0.0, napas=0.0)
        g.toleh(1, tl, tunduk=-4, durasi=2)
        g.condong(1, maju=8, samping=smp, durasi=2)
        s = SH.Siku(g)
        s.raih(2, "R" if n == "arga" else "L", GL.titik(t, "kepala", (0.0, -0.4, 0.05)), datang=3, pergi=None)
        s.tanam([])
    bpy.context.view_layer.update()
    for i, (n, t) in enumerate(kel.items()):
        e = EW.Ekspresi(t, 1, 12, acak=i)
        e.emosi(1, {"bunda": "curiga", "abah": "kaget"}.get(n, "kaget"), durasi=1)
        if n == "abah":
            e.alis(1, 1.0, durasi=1)
        if n == "bunda":
            e.alis(1, 0.8, durasi=1)
            e.lirik(1, 0.4, 0.0, durasi=1)
        e.tanam()
    sc.frame_set(8)
    # centong di tangan kanan, HP bersarung bunga di tangan kiri (layar ke penonton)
    ct = BD.centong("centong_sampul", kol_tt)
    ct.scale = (1.5, 1.5, 1.5)
    tg = bpy.data.objects["bunda_tangan_R"].matrix_world.translation
    ct.location = TITIK_CENTONG + Vector((0.0, 0.0, 0.16))
    ct.rotation_euler = (math.radians(-12), 0, math.radians(90))
    hp, layar, _ = BD.hp("hp_bunda_sampul", kol_tt, kol_tt, sarung_tx=tx["sarung_bunga"])
    tl = bpy.data.objects["bunda_tangan_L"].matrix_world.translation
    hp.location = TITIK_HP + Vector((0.03, 0.0, 0.16))
    hp.rotation_euler = (0, math.radians(-8), math.radians(98))
    hp.scale = (1.5, 1.5, 1.5)
    p = kerja / "layar_sampul.png"
    LY.layar_kunci_bunda(notif=3.0).save(p)
    layar.data.materials.clear()
    layar.data.materials.append(M.gambar("hp_sampul_layar", p, 0.3, emisi=1.2))
    # HP retak Abah jatuh di lantai depan kakinya
    hpa, layara, _ = BD.hp("hp_abah_sampul", kol, kol_tg, warna="#262a30", retak=True)
    hpa.location = (1.95, 0.9, 0.012)
    hpa.rotation_euler = (math.radians(90), 0, math.radians(30))
    # mahkota melayang di atas kepala Bunda, papan peringkat di kanan atas
    bm = M.gambar("mahkota_sampul_b", _mahkota_gambar(kerja / "mahkota_sampul.png"), 0.5, alpha=True, emisi=0.5)
    mk = B.bidang("mahkota_sampul", 0.5, 0.4, (2.95, -0.42, 2.0), (0, 0, math.radians(90 + 8)), bm, None, kol_tg)
    mk.visible_shadow = False
    bp = M.gambar("papan_sampul_b", _papan_peringkat(kerja / "papan_sampul.png"), 0.5, alpha=True, emisi=0.45)
    pp = B.bidang("papan_sampul", 0.9, 0.56, (2.15, 1.38, 2.05), (0, 0, math.radians(90 - 14)), bp, None, kol_tg)
    pp.visible_shadow = False
    for i in range(8):
        a = i * 0.9
        B.bola(f"kilau_{i}", 0.008 + (i % 3) * 0.004, (2.93, -0.72 + 0.6 * (i / 7), 1.78 + 0.3 * abs(math.sin(a))), (1, 1, 1),
               M.cahaya("kilau_b", "#fff2b0", 8), None, kol_tg, seg=10)
    R.lampu_bidang("sampul_kunci", (4.2, -0.6, 2.2), (2.7, 0.4, 1.0), "#ffe2b8", watt=95, ukuran=1.6, koleksi=kol_tg)
    cam = R.Kamera("k_sampul", (4.85, -0.08, 1.36), (2.2, 0.25, 1.12), lensa=18, fstop=5.6)
    cam.ob.data.dof.focus_distance = 2.2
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
    ap.add_argument("--kerja", default=str(AKAR / "build" / "stiker_wa_2_sampul"))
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
