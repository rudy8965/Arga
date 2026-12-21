"""Sampul "Surat di Saku Seragam": ilustrasi dari kamera sampul sendiri (bukan potongan adegan).
Dari balik bahu Bunda yang memegang surat: Abah di tengah, kaku dan berkeringat, mulut terkatup.
Anak-anak tidak ikut di sampul supaya dua tokoh utama terlihat jelas. Tokoh diberi garis tepi putih tipis bercahaya,
label BAGIAN dan judul putih-kuning Oswald Bold (gaya video Arga).

Pakai (dari akar repo):
  python -m video.surat_seragam.sampul [--mutu akhir] [--sampel 64] [--keluar build/surat_seragam/sampul.png]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))
FONT = AKAR / "font" / "Oswald-Bold.woff"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
JUDUL = {"bagian": "BAGIAN 1", "baris1": "SURAT CINTA DI SAKU ABAH,", "baris2": "TAPI BUKAN UNTUK BUNDA?",
         "kecil": "Surat di Saku Seragam"}


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def garis_cahaya(im, alpha):
    """Garis putih tipis di sekeliling tokoh (dari alpha tokoh) dengan cahaya lembut."""
    w, h = im.size
    tebal = max(2, w // 300)
    a = alpha.convert("L")
    luar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    garis = np.clip(np.asarray(luar, np.float32) - np.asarray(a, np.float32), 0, 255) / 255.0
    cahaya = Image.fromarray((garis * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(tebal * 3))
    cah = np.asarray(cahaya, np.float32)[..., None] / 255.0 * 1.6
    g = garis[..., None]
    x = np.asarray(im.convert("RGB"), np.float32) / 255.0
    x = x + (1 - x) * np.clip(cah, 0, 1) * 0.85
    x = x * (1 - g) + g
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))


def tulis(im, judul):
    w, h = im.size
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.52) / 0.48)
        gr.putpixel((0, y), int(230 * t ** 1.3))
    im = Image.composite(Image.new("RGB", (w, h), GELAP), im, gr.resize((w, h)))
    d = ImageDraw.Draw(im)
    tepi = int(w * 0.08)
    lebar = w - 2 * tepi
    f1 = _pas(d, judul["baris1"], lebar, int(w * 0.12))
    f2 = _pas(d, judul["baris2"], lebar, int(w * 0.12))
    fl = ImageFont.truetype(str(FONT), int(w * 0.055))
    fk = ImageFont.truetype(str(FONT), int(w * 0.045))
    garis = max(3, int(w * 0.006))
    y = int(h * 0.68)
    lb = d.textlength(judul["bagian"], font=fl)
    px, py = int(w * 0.035), int(w * 0.014)
    tl = fl.size + py * 2
    x0 = (w - lb) / 2 - px
    d.rounded_rectangle((x0, y, x0 + lb + px * 2, y + tl), radius=tl // 2, fill=KUNING)
    d.text(((w - lb) / 2, y + py - fl.size * 0.05), judul["bagian"], font=fl, fill=GELAP)
    y += tl + int(h * 0.018)
    for teks, f, warna in ((judul["baris1"], f1, (255, 255, 255)), (judul["baris2"], f2, KUNING)):
        lt = d.textlength(teks, font=f)
        d.text(((w - lt) / 2, y), teks, font=f, fill=warna, stroke_width=garis, stroke_fill=GELAP)
        y += int(f.size * 1.3)
    y += int(h * 0.008)
    lk = d.textlength(judul["kecil"], font=fk)
    d.text(((w - lk) / 2, y), judul["kecil"], font=fk, fill=(255, 255, 255), stroke_width=2, stroke_fill=GELAP)
    return im


def kamera_sampul(sc, A, maju_kiri=1.0, jarak=1.0, lensa=38):
    """Kamera di depan-samping Abah: wajah Abah tiga perempat di kiri depan, Bunda dan surat di belakang kanan."""
    import bpy
    from mathutils import Vector
    from arga import render as R
    f = A.S("28b") + 20
    sc.frame_set(f)
    bpy.context.view_layer.update()

    def muka(nama):
        """Titik wajah: tengah kotak kepala, digeser ke muka depan."""
        k = bpy.data.objects[f"{nama}_kepala"]
        maju = (k.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        bentuk = bpy.data.objects.get(f"{nama}_kepala_bentuk")
        if bentuk is not None:
            sudut8 = [bentuk.matrix_world @ Vector(c) for c in bentuk.bound_box]
            tengah = sum(sudut8, Vector()) / 8
            dalam = max((c - tengah).dot(maju) for c in sudut8)
            return tengah + maju * dalam - Vector((0, 0, 0.05)), maju
        return k.matrix_world.translation + maju * 0.3 + Vector((0, 0, 0.3)), maju

    # sampul hanya Abah dan Bunda: anak-anak disembunyikan supaya tidak menutupi
    sembunyi = set()
    for ob in sc.objects:
        if ob.name.startswith(("arga_", "nayla_")):
            sembunyi.add(ob)
            sembunyi.update(ob.children_recursive)
    for ob in sembunyi:
        ob.animation_data_clear()   # ekspresi menyalakan alis/mata lewat kunci hide_render; dimatikan untuk sampul
        ob.hide_render = True
        ob.hide_viewport = True
    bpy.context.view_layer.update()
    ma, _ = muka("abah")
    mb, _ = muka("bunda")
    # dari balik bahu Bunda: kerudung dan surat di depan (buram), Abah yang kaku berkeringat di tengah.
    # Cari sudut yang wajah Abahnya tampak dan bingkainya tidak tertutup benda lain (sinar seperti kamera video).
    d = ma - mb
    d.z = 0
    d.normalize()
    dg = bpy.context.evaluated_depsgraph_get()

    def tampak(cam, p, nama):
        arah_ = (p - cam)
        L = arah_.length
        arah_.normalize()
        o = cam.copy()
        for _ in range(6):
            hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, arah_, distance=L + 0.05 - (o - cam).length)
            if not hit:
                return True
            if any(k in ob.name.lower() for k in A.ABAIKAN_SINAR):
                o = loc + arah_ * 0.002
                continue
            return ob.name.startswith(nama + "_")
        return True

    pilih = None
    for putar_deg in (25, -25, 40, -40, 15, -15, 55, -55, 0, 32, -32, 48, -48, 8, -8):
        r = A.math.radians(putar_deg)
        bel = Vector((-d.x * A.math.cos(r) + d.y * A.math.sin(r), -d.x * A.math.sin(r) - d.y * A.math.cos(r), 0))
        for jj in (jarak, jarak + 0.2, jarak + 0.4, jarak + 0.6, jarak + 0.9):
            for nz in (0.15, 0.3, 0.0, -0.15):
                cam = mb + bel * jj + Vector((0, 0, nz))
                sas = ma + Vector((0, 0, -0.12))
                if not A._di_dalam(cam, "rumah"):
                    continue
                ok, _ = A.nilai_bingkai(sc, cam, sas, lensa, 0.45, ("bunda", "abah", "arga", "nayla"))
                if not ok or not tampak(cam, ma, "abah"):
                    continue
                sinar = A.sinar_bingkai(sc, cam, sas, lensa)
                kena_b = sum(1 for x in sinar if x[3] and x[3].startswith("bunda_"))
                kena_s = sum(1 for x in sinar if x[3] and x[3].startswith("surat_bunda_pintu"))
                kena_a = sum(1 for x in sinar if x[3] and x[3].startswith(("arga_", "nayla_")))
                print("  calon", putar_deg, jj, nz, "bunda", kena_b, "surat", kena_s, "anak", kena_a)
                if 4 <= kena_b <= 10 and kena_a <= 3:
                    pilih = (cam, sas, putar_deg, jj, nz)
                    break
            if pilih:
                break
        if pilih:
            break
    if pilih is None:
        sys.exit("tidak ada sudut sampul yang bersih")
    cam, sas = pilih[0], pilih[1]
    print("[sampul] putar", pilih[2], "jarak", pilih[3], "naik", pilih[4])
    k = R.Kamera("k_sampul", tuple(cam), tuple(sas), lensa=lensa, fstop=2.8)
    fok = bpy.data.objects.new("sampul_fokus", None)
    sc.collection.objects.link(fok)
    fok.location = ma
    k.ob.data.dof.focus_object = fok
    print(f"[sampul] wajah abah {tuple(round(x, 2) for x in ma)} bunda {tuple(round(x, 2) for x in mb)} kamera {tuple(round(x, 2) for x in cam)}")
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--sampel", type=int, default=64)
    ap.add_argument("--sudut", type=float, default=1.0, help="1 = dari balik bahu kiri Bunda, -1 = kanan")
    ap.add_argument("--jarak", type=float, default=1.0)
    ap.add_argument("--lensa", type=float, default=38)
    ap.add_argument("--blend", default=None, help="muat adegan dari .blend (cepat) atau simpan ke sini setelah dibangun")
    ap.add_argument("--coba", action="store_true", help="render cepat tanpa topeng dan judul, untuk mencoba kamera")
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()

    import bpy
    from video.surat_seragam import adegan as A
    kerja = AKAR / "build" / "surat_seragam"
    if a.blend and Path(a.blend).exists():
        bpy.ops.wm.open_mainfile(filepath=a.blend)
        sc = bpy.context.scene
    else:
        sc = A.bangun(kerja / "aset", a.mutu)
        if a.blend:
            bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    sc.cycles.samples = a.sampel
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    kam = kamera_sampul(sc, A, a.sudut, a.jarak, a.lensa)
    sc.camera = kam.ob
    keluar = Path(a.keluar) if a.keluar else kerja / "sampul.png"
    keluar.parent.mkdir(parents=True, exist_ok=True)

    # 1) ilustrasi utuh
    sc.render.filepath = str(keluar)
    if a.coba:
        sc.render.resolution_percentage = 40
    bpy.ops.render.render(write_still=True)
    if a.coba:
        print("coba:", keluar)
        return
    # 2) topeng tokoh: benda lain jadi holdout, latar transparan, garis tepi dimatikan
    nama_tokoh = ("arga", "bunda", "abah", "nayla")
    simpan = {}
    for ob in sc.objects:
        if ob.type not in {"MESH", "CURVE"}:
            continue
        tokoh = any(ob.name.lower().startswith(n + "_") for n in nama_tokoh)
        simpan[ob.name] = ob.is_holdout
        ob.is_holdout = not tokoh
    sc.render.film_transparent = True
    sc.render.use_freestyle = False
    sc.cycles.samples = 8
    topeng = keluar.with_name(keluar.stem + "_topeng.png")
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(topeng)
    bpy.ops.render.render(write_still=True)
    for n, v in simpan.items():
        sc.objects[n].is_holdout = v

    im = Image.open(keluar).convert("RGB")
    alpha = Image.open(topeng).split()[-1].point(lambda v: 255 if v > 110 else 0)
    im = garis_cahaya(im, alpha)
    im.save(keluar.with_name(keluar.stem + "_tanpa_judul.png"))
    im = tulis(im, JUDUL)
    im.save(keluar)
    topeng.unlink()
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
