"""Sampul "Mukaku Jadi Stiker WA" Bagian 3 (Tamat): ilustrasi khusus dari kamera dan pose khusus, bukan potongan adegan.

Sabtu pagi di halaman rumah limasan Nenek: Nenek di depan tersenyum lebar mengangkat HP lama berhuruf besar yang
layarnya menampilkan stiker Abah joget dan Arga mangap, Arga memeluk Nenek dari samping, Abah, Bunda dan Kak Nayla di
belakang, karung beras berpita di kaki Nenek, ayam jago di pagar. Tokoh diberi garis tepi putih tipis bercahaya.
Judul memakai huruf Special Elite: label BAGIAN 3/3 TAMAT di pil kuning, PEMAKAI MUKAKU (putih) dan TERNYATA NENEK
(kuning) bergaris gelap, judul seri kecil.

Pakai: python -m video.stiker_wa_3.sampul --keluar sampul.png [--mutu akhir]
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

from arga import render as R, bahan as M                                      # noqa: E402
from arga import gerak_halus as GH, siku_halus as SH, cahaya_lembut as CL    # noqa: E402
from arga import ekspresi_wajah as EW, gerak_lanjut as GL                    # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                    # noqa: E402
from video.stiker_wa_3 import latar as LT, benda as BD, tekstur as TX, layar as LY, nenek as NK  # noqa: E402

FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 3/3 TAMAT", "baris1": "PEMAKAI MUKAKU", "baris2": "TERNYATA NENEK", "kecil": "Mukaku Jadi Stiker WA"}
UKURAN = (1080, 1920)


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def _layar_sampul(path):
    """Layar HP Nenek di sampul: dua stiker besar bertumpuk (Abah joget, Arga mangap) di obrolan grup."""
    w, h = LY.UK
    im = LY._latar_chat(80)
    st1 = LY.stiker("abah_joget", 520, 2)
    st2 = LY.tulis_caption(LY.stiker("arga_mangap", 520, 0), "Otw, Bos.", 1.0, 0.14)
    im.paste(st1, (100, 220), st1)
    im.paste(st2, (100, 800), st2)
    LY._bilah(im, "Mbah Uti", jam="08.30")
    im.save(path)
    return path


def _pose(t, acak, toleh=0.0, tunduk=0.0, miring=0.0, condong=0.0, samping=0.0, raih=()):
    g = GH.Gerak(t, 1, 40, acak=acak, diam=0.0, napas=0.0)
    s = SH.Siku(g)
    g.toleh(1, toleh, tunduk=tunduk, durasi=2)
    if miring:
        g.miring(1, miring, durasi=2)
    g.condong(1, maju=condong, samping=samping, durasi=2)
    for sisi, titik in raih:
        s.raih(2, sisi, titik, datang=3, tahan=60, pergi=None)
    s.tanam([])
    return g


def _bangun(kerja, mutu):
    sc = R.kosongkan()
    R.atur(sc, mutu, 30, garis=False)
    sc.render.resolution_x, sc.render.resolution_y = UKURAN
    sc.render.resolution_percentage = int(__import__("os").environ.get("SAMPUL_PERSEN", 100))
    sc.cycles.samples = 64 if mutu == "akhir" else 16
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, 40
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#a8cdf0", 0.8)
    tx = TX.semua(kerja / "tekstur")
    N = LT.rumah_nenek(kol, kol_tg, tx)
    for o in [N["langit_malam"]] + list(N["langit_malam"].children_recursive):
        o.hide_render = True
    N["bohlam"].data.energy = 0.0
    LT.matahari(kol_tg)
    kol_t = bpy.data.collections.new("tokoh")
    kol_tt = bpy.data.collections.new("tokoh_hiasan")
    sc.collection.children.link(kol_t)
    sc.collection.children.link(kol_tt)
    kel = KC.buat(kerja, kol_t, kol_tt, ("bunda", "abah", "arga", "nayla"))
    nk = NK.buat(kerja, kol_t, kol_tt, tx)
    x0, y0 = LT.NX, -3.6
    letak = {"nenek": (x0, y0, 0), "arga": (x0 - 0.5, y0 + 0.05, 10), "abah": (x0 - 1.2, y0 + 0.85, 14), "bunda": (x0 + 0.28, y0 + 1.15, -4),
             "nayla": (x0 + 1.15, y0 + 0.55, -18)}
    for n, (x, y, r) in letak.items():
        t = nk if n == "nenek" else kel[n]
        t.taruh(x, y, 0, math.radians(r), NK.SKALA if n == "nenek" else KC.SKALA[n])
        WH.pasang(t, kerja, NK.WAJAH if n == "nenek" else None)
        CL.bayang_kontak(t, kol_tt, kuat=0.5)
    NK.pasang_keriput(nk, kerja)
    bpy.context.view_layer.update()
    TITIK_HP = Vector((x0 + 0.56, y0 - 0.55, 1.0))
    _pose(nk, 2, toleh=-8, tunduk=-6, miring=6, condong=6, raih=[("R", TITIK_HP)])
    _pose(kel["arga"], 3, toleh=-10, tunduk=-4, miring=-10, samping=6, raih=[("L", GL.titik(nk, "badan", (0.1, 0.2, 0.35)))])
    _pose(kel["abah"], 4, toleh=-12, tunduk=-6, miring=-4, raih=[("R", GL.titik(kel["abah"], "badan", (0.3, -0.5, 1.1)))])
    _pose(kel["bunda"], 5, toleh=6, tunduk=-4, miring=6)
    _pose(kel["nayla"], 6, toleh=12, tunduk=-4, miring=8, raih=[("L", GL.titik(kel["nayla"], "kepala", (-0.42, -0.2, 0.55)))])
    for i, (n, t) in enumerate(list(kel.items()) + [("nenek", nk)]):
        e = EW.Ekspresi(t, 1, 40, acak=i)
        e.emosi(1, {"nenek": "tawa", "arga": "tawa", "abah": "senang"}.get(n, "senang"), durasi=1)
        e.tanam()
    sc.frame_set(30)
    hp, layar = BD.hp("hp_nenek_sampul", kol_tt, kol_tt, warna="#d8d0bc", lebar=0.12, tinggi=0.24, tebal=0.02, lama=True)
    hp.location = TITIK_HP + Vector((0.0, -0.03, 0.15))
    hp.rotation_euler = (0, 0, math.radians(-12))
    hp.scale = (2.2, 2.2, 2.2)
    layar.data.materials.clear()
    layar.data.materials.append(M.gambar("hp_sampul_layar", _layar_sampul(kerja / "layar_sampul.png"), 0.3, emisi=1.2))
    BD.karung_beras("karung_sampul", kol_t, tx, (x0 + 1.55, y0 + 0.2, 0), putar=-28, skala=1.0)
    R.lampu_bidang("sampul_isi", (x0 + 0.5, y0 - 3.0, 2.0), (x0, y0, 1.1), "#fff2e0", watt=220, ukuran=2.0, koleksi=kol_tg)
    cam = R.Kamera("k_sampul", (x0 + 0.15, y0 - 3.9, 2.05), (x0 + 0.05, y0 + 0.4, 0.95), lensa=24, fstop=5.6)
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
    ap.add_argument("--kerja", default=str(AKAR / "build" / "stiker_wa_3_sampul"))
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
