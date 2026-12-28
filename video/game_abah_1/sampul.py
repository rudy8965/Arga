"""Sampul "Aku Terjebak di Game Buatan Abah" Bagian 1: ilustrasi khusus (kamera dan pose sendiri), bukan potongan adegan.

Dunia game ungu dengan lava menyala di bawah: Arga melompat di tengah dengan tangan terangkat, Kak Nayla dan Bunda
berpegangan panik di balok kiri-kanan, Abah nyengir di belakang memegang kepala. Tiga hati merah di atas tiap tokoh.
Kamera rendah dari depan, lensa lebar. Tokoh diberi garis tepi putih tipis bercahaya. Judul huruf Special Elite:
label BAGIAN 1/3 di pil kuning, AKU TERJEBAK DI (putih) GAME BUATAN ABAH (kuning), keterangan kecil.

Pakai: python -m video.game_abah_1.sampul --keluar sampul.png [--mutu akhir]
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

from video.game_abah_1 import adegan as AD, waktu as W     # noqa: E402

R = math.radians
FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 10, 24)
JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "AKU TERJEBAK DI", "baris2": "GAME BUATAN ABAH", "kecil": "Nyawaku tinggal 3"}
UKURAN = (1080, 1920)

# (lokasi kaki, putar, lengan kiri/kanan (maju, samping, siku), kepala (x, z, y), badan (x, z), kaki, ekspresi, mulut)
POSE = {
    "arga": ((0.0, 0.0, 1.0), -5, ((40, 75, 25), (40, 75, 25)), (-6, 0, 0), (-8, 0), (45, -15), "kaget", "a"),
    "bunda": ((-1.75, 0.7, 0.5), 25, ((70, -14, 25), (70, -14, 25)), (5, 18, -5), (10, 0), (0, 0), "kaget", "o"),
    "nayla": ((1.45, 0.5, 0.55), -25, ((40, 30, 40), (110, 10, 30)), (-5, -20, 6), (8, 0), (0, 0), "kaget", "buka"),
    "abah": ((2.75, 1.9, 0.6), -20, ((130, 0, 120), (130, 0, 120)), (-8, 15, 6), (0, 0), (0, 0), "senang", None),
}


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def _lepas_animasi(ob):
    for o in [ob] + list(ob.children_recursive):
        if o.animation_data:
            o.animation_data_clear()


def _pose(r, p):
    loc, putar, lengan, kep, badan, kaki, _, _ = p
    sk = r.root.scale.z
    r.root.location = loc
    r.root.rotation_euler = (0, 0, R(putar))
    r.pinggul.location = (0, 0, 1.0)
    r.pinggul.rotation_euler = (0, 0, 0)
    r.atas.rotation_euler = (R(badan[0]), 0, R(badan[1]))
    r.atas.scale = (1, 1, 1)
    for s in (0, 1):
        sx = -1 if s == 0 else 1
        maju, samping, siku = lengan[s]
        r.bahu[s].rotation_euler = (R(-maju), sx * R(-4) + R(samping) * (-sx), 0)
        r.siku[s].rotation_euler = (R(-siku), 0, 0)
        r.kaki[s].rotation_euler = (R(-kaki[s]), 0, 0)
    r.kepala.rotation_euler = (R(kep[0]), R(kep[2]), R(kep[1]))
    del sk


def _bangun(kerja, mutu):
    sc = AD.bangun(kerja, mutu)
    f = W.S["1"][0] + 40                       # dunia game dengan lava, semua tokoh tampil dan tiga hati
    sc.frame_set(f)
    T, CAM = AD.REF["T"], AD.REF["CAM"]
    for n, r in T.items():
        _lepas_animasi(r.root)
        _pose(r, POSE[n])
        r.wajah(POSE[n][6], False, POSE[n][7])
    for h in sum(AD.REF["HATI"].values(), []):
        _lepas_animasi(h)
        h.scale = (1.15, 1.15, 1.15)
    CAM.animation_data_clear()
    if CAM.data.animation_data:
        CAM.data.animation_data_clear()
    pos, sas = Vector((0.4, -6.6, 1.2)), Vector((0.4, 1.0, 2.15))
    CAM.location = pos
    CAM.rotation_euler = (sas - pos).to_track_quat("-Z", "Y").to_euler()
    CAM.data.lens = 22
    sc.cycles.samples = 48 if mutu == "akhir" else 12
    sc.render.resolution_percentage = 100 if mutu == "akhir" else 50
    sc.render.filepath = ""
    return sc, f, T


def _render(sc, path):
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _cahaya_tepi(utama, topeng, tebal=7):
    """Garis tepi putih tipis bercahaya di sekeliling tokoh, dari topeng alpha render tokoh saja."""
    a = topeng.split()[-1]
    besar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    pendar = besar.filter(ImageFilter.GaussianBlur(tebal * 1.6))
    tepi = ImageChops.subtract(besar, a)
    lapis = Image.new("RGB", utama.size, (255, 255, 255))
    hasil = Image.composite(lapis, utama, pendar.point(lambda v: int(v * 0.45)))
    hasil = Image.composite(lapis, hasil, tepi.filter(ImageFilter.GaussianBlur(1.2)))
    return Image.composite(utama, hasil, a)


def _teks(im):
    w, h = im.size
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.58) / 0.42)
        gr.putpixel((0, y), int(225 * t ** 1.3))
    im = Image.composite(Image.new("RGB", (w, h), GELAP), im, gr.resize((w, h)))
    d = ImageDraw.Draw(im, "RGBA")
    tepi = int(w * 0.06)
    lebar = w - 2 * tepi
    f1 = _pas(d, JUDUL["baris1"], lebar, int(w * 0.12))
    f2 = _pas(d, JUDUL["baris2"], lebar, int(w * 0.13))
    fl = ImageFont.truetype(str(FONT), int(w * 0.055))
    fk = ImageFont.truetype(str(FONT), int(w * 0.05))
    garis = max(3, int(w * 0.006))
    y = int(h * 0.72)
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
    d.text(((w - lk) / 2, y), JUDUL["kecil"], font=fk, fill=(255, 120, 120), stroke_width=2, stroke_fill=GELAP)
    return im


def _render_semua(kerja, mutu):
    sc, f, T = _bangun(kerja, mutu)
    sc.frame_set(f)
    _render(sc, kerja / "utama.png")
    milik = set()
    for r in T.values():
        milik |= {o.name for o in [r.root] + list(r.root.children_recursive)}
    for ob in sc.objects:
        if ob.name not in milik and ob.type not in ("LIGHT", "CAMERA") and not ob.hide_render:
            ob.is_holdout = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    _render(sc, kerja / "tokoh.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--kerja", default=str(AKAR / "build" / "game_abah_1_sampul"))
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
