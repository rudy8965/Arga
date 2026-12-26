"""Contoh: keempat tokoh keluarga_baru berjajar di depan toko, lalu Arga dari dekat. python3 scripts/contoh_keluarga_baru.py"""
"""Contoh still gaya Kacaurus (di luar repo): tokoh baru bersudut, wajah mata besar, baju bertekstur,
cahaya sore hangat AgX, latar padat bertekstur, kamera sejajar mata setengah badan."""
import sys, os, math, random, time
from pathlib import Path
repo = str(Path(__file__).resolve().parents[1]); K = Path(repo) / "build" / "contoh_keluarga_baru"; K.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, repo); sys.path.insert(0, repo + "/scripts"); os.chdir(repo)
import bpy
from PIL import Image, ImageDraw, ImageFilter
from arga import render as R, bahan as M, bentuk as B, prop_tulisan as PT
from arga.tokoh import Tokoh
import hamparan as H
r = math.radians
K.mkdir(parents=True, exist_ok=True)
rnd = random.Random(7)

# ---------- tekstur buatan sendiri
def noise(im, kuat=18, blur=1.0, seed=1):
    rr = random.Random(seed); px = im.load(); w, h = im.size
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            g = rr.randint(-kuat, kuat)
            c = px[x, y]; v = tuple(max(0, min(255, c[i] + g)) for i in range(3))
            for dx in (0, 1):
                for dy in (0, 1):
                    if x+dx < w and y+dy < h: px[x+dx, y+dy] = v
    return im.filter(ImageFilter.GaussianBlur(blur))

def simpan(nama, im):
    p = K / f"{nama}.png"; im.save(p); return p

def kayu(nama, dasar, lebar_papan=64, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for x in range(0, n, lebar_papan):
        g = rnd.randint(-22, 22); c = tuple(max(0, min(255, v + g)) for v in dasar)
        d.rectangle([x, 0, x + lebar_papan, n], fill=c)
        for k in range(14):
            yy = rnd.randint(0, n); d.line([(x + 4, yy), (x + lebar_papan - 4, yy + rnd.randint(-6, 6))], fill=tuple(int(v*0.82) for v in c), width=2)
        d.line([(x, 0), (x, n)], fill=tuple(int(v*0.55) for v in dasar), width=5)
    return simpan(nama, noise(im, 12, 0.8, 3))

def seng(nama, dasar, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for y in range(0, n, 24):
        d.rectangle([0, y, n, y + 8], fill=tuple(int(v*0.78) for v in dasar))
        d.rectangle([0, y + 9, n, y + 12], fill=tuple(min(255, int(v*1.12)) for v in dasar))
    for k in range(40):
        x, y = rnd.randint(0, n), rnd.randint(0, n); d.ellipse([x, y, x + rnd.randint(8, 40), y + rnd.randint(30, 90)], fill=tuple(int(v*0.86) for v in dasar))
    return simpan(nama, noise(im, 10, 1.5, 4))

def beton(nama, dasar, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for k in range(6):
        d.line([(0, k*n//6), (n, k*n//6)], fill=tuple(int(v*0.8) for v in dasar), width=3)
    return simpan(nama, noise(im, 20, 1.2, 5))

def kotak_kotak(nama, a, b, c, n=512, uk=64):
    im = Image.new("RGB", (n, n), a); d = ImageDraw.Draw(im)
    for i in range(0, n, uk):
        d.rectangle([i, 0, i + uk // 3, n], fill=b); d.rectangle([0, i, n, i + uk // 3], fill=b)
        d.rectangle([i + uk // 2, 0, i + uk // 2 + 4, n], fill=c); d.rectangle([0, i + uk // 2, n, i + uk // 2 + 4], fill=c)
    return simpan(nama, noise(im, 10, 1.0, 6))

def rompi(nama, dasar, garis, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for y in (int(n*0.35), int(n*0.62)):
        d.rectangle([0, y, n, y + 34], fill=(200, 200, 196)); d.rectangle([0, y + 10, n, y + 22], fill=(232, 232, 226))
    for x in (int(n*0.3), int(n*0.7)):
        d.rectangle([x, 0, x + 30, n], fill=garis)
    for k in range(30):  # kusam
        x, y = rnd.randint(0, n), rnd.randint(0, n); d.ellipse([x, y, x + 50, y + 30], fill=tuple(int(v*0.9) for v in dasar))
    return simpan(nama, noise(im, 14, 1.2, 7))

def kaos(nama, dasar, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for k in range(10):  # lipatan
        y = rnd.randint(0, n); d.arc([rnd.randint(-100, 200), y, rnd.randint(300, 600), y + 120], 200, 340, fill=tuple(int(v*0.82) for v in dasar), width=6)
    return simpan(nama, noise(im, 12, 1.4, 8))

# ---------- wajah gaya mata besar hitam berkilau
def wajah(nama, kulit, alis=(30, 22, 18), kumis=None, keriput=False, senyum=True, mata_y=0.5):
    n = 1024; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        cx, cy = n/2 + sx*0.2*n, mata_y*n
        d.ellipse([cx-0.075*n, cy-0.105*n, cx+0.075*n, cy+0.105*n], fill=(22, 16, 14, 255))
        d.ellipse([cx-0.04*n, cy-0.075*n, cx+0.01*n, cy-0.02*n], fill=(255, 255, 255, 255))
        d.ellipse([cx+0.012*n, cy+0.02*n, cx+0.028*n, cy+0.036*n], fill=(255, 255, 255, 220))
        # alis tebal miring
        d.line([(cx - 0.075*n, cy - 0.15*n), (cx + 0.08*n, cy - 0.175*n)] if sx < 0 else [(cx - 0.08*n, cy - 0.175*n), (cx + 0.085*n, cy - 0.15*n)], fill=alis + (255,), width=int(0.04*n))
        d.ellipse([cx-0.07*n, cy+0.09*n, cx+0.07*n, cy+0.14*n], fill=(230, 104, 90, 110))
        if keriput:
            d.arc([cx-0.06*n, cy+0.05*n, cx+0.06*n, cy+0.11*n], 20, 160, fill=(90, 50, 30, 160), width=5)
    my = 0.74*n
    if senyum:
        d.chord([n/2-0.1*n, my-0.05*n, n/2+0.1*n, my+0.07*n], 0, 180, fill=(120, 30, 30, 255))
        d.rectangle([n/2-0.07*n, my+0.005*n, n/2+0.07*n, my+0.025*n], fill=(250, 250, 245, 255))
    else:
        d.arc([n/2-0.07*n, my-0.0*n, n/2+0.07*n, my+0.06*n], 200, 340, fill=(60, 30, 24, 255), width=14)
    if kumis:
        d.polygon([(n/2-0.15*n, my-0.02*n), (n/2-0.08*n, my-0.1*n), (n/2, my-0.07*n), (n/2+0.08*n, my-0.1*n), (n/2+0.15*n, my-0.02*n), (n/2, my-0.045*n)], fill=kumis + (255,))
    return simpan(f"wajah_{nama}", im)

# ---------- adegan
sc = R.kosongkan(); R.atur(sc, "akhir", 24, garis=True)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 70; sc.cycles.samples = 48
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except Exception: pass
sc.view_settings.exposure = 0.8
kol = bpy.data.collections.new("benda"); sc.collection.children.link(kol)
kol_tg = bpy.data.collections.new("hiasan"); sc.collection.children.link(kol_tg)

w = bpy.data.worlds.new("langit"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.62, 0.78, 1); bg.inputs[1].default_value = 0.8

def gm(nama, p, ulang=None, kasar=0.75):
    return M.gambar(nama, p, kasar=kasar, ulang=ulang)

B.kotak("jalan", (16, 10, 0.1), (0, 2.0, -0.05), 0.0, bahan=gm("aspal", beton("aspal", (88, 86, 90)), (6, 4), 0.9), koleksi=kol)
B.kotak("trotoar", (16, 1.4, 0.16), (0, 4.4, 0.03), 0.02, bahan=gm("trotoar", beton("trotoar", (176, 166, 150)), (8, 1)), koleksi=kol)
# deretan toko: dinding kayu, rolling door, kanopi seng
for i, (x, warna) in enumerate([(-3.6, (150, 104, 66)), (0.0, (178, 132, 84)), (3.6, (126, 92, 62))]):
    B.kotak(f"toko_{i}", (3.5, 2.0, 3.2), (x, 6.2, 1.6), 0.03, bahan=gm(f"kayu_{i}", kayu(f"kayu_{i}", warna), (3, 2)), koleksi=kol)
    B.kotak(f"rolling_{i}", (2.0, 0.06, 2.0), (x - 0.4, 5.17, 1.05), 0.01, bahan=gm(f"seng_{i}", seng(f"rolling_{i}", (150, 156, 160)), (1, 2), 0.45), koleksi=kol)
    ob = B.kotak(f"kanopi_{i}", (3.6, 1.3, 0.05), (x, 4.75, 2.75), 0.01, bahan=gm(f"kanopi_{i}", seng(f"kanopi_{i}", (120, 136, 118)), (3, 1), 0.4), koleksi=kol)
    ob.rotation_euler = (r(-14), 0, 0)
    B.bola(f"lampu_{i}", 0.07, (x + 0.9, 4.75, 2.55), bahan=M.cahaya(f"bohlam_{i}", "#ffcf8a", 12), koleksi=kol_tg)
    R.lampu_titik(f"lampu_t_{i}", (x + 0.9, 4.6, 2.5), "#ffbe78", watt=45, jari=0.06, koleksi=kol_tg)
PT.papan("papan_toko", "WARUNG BU INAH\nSedia gas & beras", K / "prop", kol, lokasi=(0.0, 5.15, 2.35), lebar=2.0, tinggi=0.5)
PT.papan("papan_rt", "RT 07", K / "prop", kol, lokasi=(2.2, 4.5, 1.9), lebar=0.5, tinggi=0.28, warna_papan="#2f5fa6", cat="#ffffff", kayu=False)
B.silinder("tiang_rt", 0.03, 1.8, (2.2, 4.52, 0.9), bahan=M.polos("tiang", "#3a3a3a"), koleksi=kol)
for j in range(4):  # pot tanaman
    x = -5 + j * 2.6
    B.silinder(f"pot_{j}", 0.18, 0.3, (x, 4.6, 0.26), bahan=M.polos(f"pot_{j}", "#a4522f", kasar=0.8), koleksi=kol)
    for k in range(5):
        ob = B.kotak(f"daun_{j}_{k}", (0.06, 0.02, 0.4), (x + rnd.uniform(-0.08, 0.08), 4.6, 0.55), 0.01, bahan=M.polos("daun", "#3f7d3a", kasar=0.6), koleksi=kol)
        ob.rotation_euler = (r(rnd.uniform(-30, 30)), r(rnd.uniform(-30, 30)), 0)
# motor sederhana
mtr = M.polos("motor", "#b02a2a", kasar=0.3, kilap=0.4); hitam = M.polos("ban", "#1b1b1d", kasar=0.8)
B.kotak("motor_badan", (0.4, 1.3, 0.45), (-2.2, 4.0, 0.62), 0.08, bahan=mtr, koleksi=kol)
for yy in (3.5, 4.5):
    ob = B.silinder(f"ban_{yy}", 0.26, 0.12, (-2.2, yy, 0.27), bahan=hitam, koleksi=kol); ob.rotation_euler = (0, r(90), 0)
B.kotak("jok", (0.36, 0.7, 0.1), (-2.2, 4.15, 0.9), 0.04, bahan=hitam, koleksi=kol)
for i, (x, c) in enumerate([(-4.0, "#c9b28a"), (0.2, "#d8c6a0"), (4.2, "#b9a27e")]):
    B.kotak(f"lantai2_{i}", (3.8, 1.8, 2.6), (x, 6.6, 4.5), 0.03, bahan=M.polos(f"tembok2_{i}", c, kasar=0.85), koleksi=kol)
    for j in range(3):
        B.kotak(f"jendela2_{i}_{j}", (0.6, 0.05, 0.8), (x - 1.1 + j * 1.1, 5.68, 4.5), 0.02, bahan=M.polos("kaca_j", "#3d4a58", kasar=0.2, kilap=0.4), koleksi=kol)
# meja etalase depan warung dengan toples & renceng
B.kotak("etalase", (1.6, 0.6, 0.95), (0.9, 4.9, 0.48), 0.02, bahan=gm("kayu_meja", kayu("kayu_meja", (110, 72, 42), 40), (1, 1)), koleksi=kol)
for j, c in enumerate(["#e8473c", "#f2b134", "#5fae55", "#3f7fc9", "#e88a3c"]):
    B.silinder(f"toples_{j}", 0.09, 0.26, (0.35 + j * 0.27, 4.85, 1.1), bahan=M.polos(f"toples_{j}", c, kasar=0.3, kilap=0.3), koleksi=kol)

sun = bpy.data.lights.new("matahari", "SUN"); sun.energy = 4.2; sun.color = (1.0, 0.7, 0.42); sun.angle = r(2)
so = bpy.data.objects.new("matahari", sun); kol_tg.objects.link(so); so.rotation_euler = (r(70), 0, r(-28))
isi = bpy.data.lights.new("isi_hangat", "AREA"); isi.energy = 260; isi.size = 4; isi.color = (1.0, 0.82, 0.62)
io = bpy.data.objects.new("isi_hangat", isi); kol_tg.objects.link(io); io.location = (0.3, -2.5, 2.6); io.rotation_euler = (r(65), 0, 0)

# ---------- keluarga Arga versi balok
from tokoh import keluarga_balok as KB
kol_t = bpy.data.collections.new("tokoh"); sc.collection.children.link(kol_t)
kol_tt = bpy.data.collections.new("tokoh_h"); sc.collection.children.link(kol_tt)
from tokoh import keluarga_baru as KL
T = KL.buat(K, kol_t, kol_tt)
R.garis_tepi(sc, kol_t, "#3a2418", 1.1)
def muka(t, mata, mulut):
    for k, ob in t.lapis_mata.items(): ob.hide_render = k != mata
    for k, ob in t.lapis_mulut.items(): ob.hide_render = k != mulut
muka(T["arga"], "buka", "buka"); muka(T["abah"], "buka", "senyum"); muka(T["bunda"], "buka", "senyum"); muka(T["nayla"], "senang", "lebar")
T["abah"].taruh(-0.95, 3.0, 0, r(14), KB.SKALA["abah"])
T["arga"].taruh(-0.15, 2.7, 0, r(-6), KB.SKALA["arga"])
T["nayla"].taruh(0.7, 2.9, 0, r(-14), KB.SKALA["nayla"])
T["bunda"].taruh(1.5, 3.15, 0, r(-22), KB.SKALA["bunda"])
T["arga"].kepala.rotation_euler = (r(-3), 0, r(10)); T["abah"].kepala.rotation_euler = (r(2), r(-3), r(-12))
T["nayla"].kepala.rotation_euler = (r(-2), r(4), r(8)); T["bunda"].kepala.rotation_euler = (r(3), 0, r(-6))
T["arga"].bahu["R"].rotation_euler = (r(-60), 0, r(8))
PT.kertas("formulir", "FORMULIR LOMBA\nNama: ARGA\nMasak: Nasi goreng", K / "prop", kol_t,
          lokasi=(0.0, -0.13, -0.08), rotasi=(r(64), r(4), 0), induk=bpy.data.objects["arga_sendi_tangan_R"], lebar=0.42, tinggi=0.3)
for n, x, rz in (("abah", -1.6, 12), ("bunda", -0.53, 5), ("arga", 0.53, -5), ("nayla", 1.6, -12)):
    T[n].taruh(x, 2.6, 0, r(rz), KB.SKALA[n]); T[n].kepala.rotation_euler = (r(-2), 0, r(-rz * 0.5))
T["arga"].bahu["R"].rotation_euler = (r(-35), -0.1, 0)
KB.tekuk_siku(T["arga"], "R", 75)
KB.tekuk_lutut(T["arga"], -1, 40, angkat_paha=28)
T["arga"].bahu["L"].rotation_euler = (r(20), 0.1, 0); KB.tekuk_siku(T["arga"], "L", 20)
T["nayla"].bahu["R"].rotation_euler = (r(-10), 0, r(-150)); KB.tekuk_siku(T["nayla"], "R", 60)
KB.tekuk_siku(T["bunda"], "L", 70); KB.tekuk_siku(T["bunda"], "R", 70)
T["abah"].bahu["L"].rotation_euler = (r(-25), 0.1, 0); KB.tekuk_siku(T["abah"], "L", 95)
for ob in bpy.data.objects:
    if ob.name.startswith("formulir"): ob.hide_render = True
cam = R.Kamera("kam_semua", (0.0, -4.0, 1.1), (0.0, 2.6, 1.05), 30, fstop=4.0); sc.camera = cam.ob
sc.render.filepath = str(K / "semua.png")
sc.render.filepath = str(K / "semua.png")
t0 = time.time(); bpy.ops.render.render(write_still=True); print("render semua", round(time.time() - t0), flush=True)
a = T["arga"].akar.location
cam2 = R.Kamera("kam_arga", (a.x + 0.25, a.y - 2.3, 1.35), (a.x, a.y, 1.15), 40, fstop=4.0); sc.camera = cam2.ob
sc.render.filepath = str(K / "arga_dekat.png")
t0 = time.time(); bpy.ops.render.render(write_still=True); print("render arga", round(time.time() - t0), flush=True)
