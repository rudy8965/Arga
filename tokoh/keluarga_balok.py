"""Keluarga Arga versi balok bersudut (gaya mainan balok seperti Kacaurus, 26 Des 2026).

Tokoh baru, tidak mengubah tokoh lama. Ciri:
- kepala tinggi, badan gempal, tangan besar berbentuk sarung tangan balok;
- permukaan bersudut (shading datar) seperti mainan balok, bukan plastik mulus;
- kulit cokelat beragam per tokoh;
- mata hitam besar berkilau, alis tebal (tetap punya semua keadaan mata/mulut untuk animasi);
- baju bertekstur (lipatan, motif, sedikit kusam) dan pakaian baru, bukan baju lama.

Pakai sama dengan keluarga.buat(): kembalikan dict nama -> Tokoh.
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from arga import bahan as M
from arga.tokoh import Tokoh

SKALA = {"abah": 1.34, "bunda": 1.28, "nayla": 1.22, "arga": 1.22}


# ---------------------------------------------------------------- tekstur baju
def _bising(im, kuat=12, blur=1.0, benih=1):
    rnd = random.Random(benih)
    lap = Image.effect_noise(im.size, kuat * 3).convert("L")
    gelap = Image.new("RGB", im.size, (0, 0, 0))
    im = Image.composite(im, Image.blend(im, gelap, 0.06), lap)
    for _ in range(8):  # bercak kusam tipis
        d = ImageDraw.Draw(im)
        x, y = rnd.randint(0, im.width), rnd.randint(0, im.height)
        c = im.getpixel((min(x, im.width - 1), min(y, im.height - 1)))
        d.ellipse([x, y, x + rnd.randint(20, 70), y + rnd.randint(14, 50)], fill=tuple(int(v * 0.96) for v in c))
    return im.filter(ImageFilter.GaussianBlur(blur))


def _lipatan(im, benih=2, n=10):
    rnd = random.Random(benih); d = ImageDraw.Draw(im); w, h = im.size
    for _ in range(n):
        y = rnd.randint(0, h); c = im.getpixel((w // 2, min(y, h - 1)))
        d.arc([rnd.randint(-120, w // 3), y, rnd.randint(w // 2, w + 120), y + rnd.randint(60, 140)],
              200, 340, fill=tuple(int(v * 0.88) for v in c), width=4)
    return im


def _kotak(a, b, c, uk=64, n=512):
    im = Image.new("RGB", (n, n), a); d = ImageDraw.Draw(im)
    for i in range(0, n, uk):
        d.rectangle([i, 0, i + uk // 3, n], fill=b); d.rectangle([0, i, n, i + uk // 3], fill=b)
        d.rectangle([i + uk // 2, 0, i + uk // 2 + 4, n], fill=c); d.rectangle([0, i + uk // 2, n, i + uk // 2 + 4], fill=c)
    return im


def _garis(a, b, tebal=40, n=512, tegak=False):
    im = Image.new("RGB", (n, n), a); d = ImageDraw.Draw(im)
    for i in range(0, n, tebal * 2):
        d.rectangle([i, 0, i + tebal, n] if tegak else [0, i, n, i + tebal], fill=b)
    return im


def _bunga(dasar, warna, n=512, benih=3):
    rnd = random.Random(benih); im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y, r = rnd.randint(0, n), rnd.randint(0, n), rnd.randint(10, 22)
        c = rnd.choice(warna)
        for k in range(5):
            import math
            a = k * 1.2566
            d.ellipse([x + r * math.cos(a) - r * 0.6, y + r * math.sin(a) - r * 0.6, x + r * math.cos(a) + r * 0.6, y + r * math.sin(a) + r * 0.6], fill=c)
        d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=(250, 226, 120))
    return im


def _sablon(dasar, teks, warna, n=512):
    im = Image.new("RGB", (n, n), dasar); d = ImageDraw.Draw(im)
    from PIL import ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[1] / "font" / "Oswald-Bold.woff"), 80)
    lb = d.textlength(teks, font=f)
    d.text(((n - lb) / 2, n * 0.34), teks, font=f, fill=warna)
    return im


def _koko(dasar, n=512):
    im = _lipatan(Image.new("RGB", (n, n), dasar), 6, 5); d = ImageDraw.Draw(im)
    gelap = tuple(int(v * 0.8) for v in dasar)
    # gambar membungkus badan: lebar 1 bagian = keliling, jadi kancing dan saku dibuat kecil
    d.rectangle([n * 0.485, 0, n * 0.515, n * 0.6], outline=gelap, width=3)
    for k in range(4):
        y = n * (0.06 + k * 0.12); d.ellipse([n * 0.493, y, n * 0.507, y + n * 0.022], fill=(150, 130, 100))
    d.rectangle([n * 0.55, n * 0.22, n * 0.6, n * 0.32], outline=gelap, width=3)
    return im


def _jahitan(im):
    """Garis jahitan dan panel seperti baju tokoh Kacaurus: sisi kiri-kanan, keliman bawah, lengkung dada."""
    d = ImageDraw.Draw(im); n = im.width
    c = im.getpixel((n // 2, n // 2)); gelap = tuple(int(v * 0.62) for v in c[:3])
    for x in (n * 0.25, n * 0.75):
        d.line([(x, 0), (x, n)], fill=gelap, width=4)
    d.line([(0, n * 0.93), (n, n * 0.93)], fill=gelap, width=4)
    for s_ in (-1, 1):
        cx = n * 0.5 + s_ * n * 0.09
        d.arc([cx - n * 0.09, n * 0.18, cx + n * 0.09, n * 0.42], 20 if s_ > 0 else 70, 110 if s_ > 0 else 160, fill=gelap, width=3)
    d.arc([n * 0.36, n * 0.55, n * 0.64, n * 0.75], 200, 340, fill=gelap, width=3)
    return im


def tekstur(folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    resep = {
        "flanel_arga": lambda: _kotak((168, 52, 44), (110, 30, 28), (230, 200, 120), uk=48),
        "kaos_arga": lambda: _lipatan(_sablon((92, 104, 118), "SANTUY", (238, 196, 80)), 4),
        "celana_arga": lambda: _lipatan(Image.new("RGB", (512, 512), (120, 100, 70)), 5),
        "koko_abah": lambda: _koko((226, 220, 200)),
        "sarung_abah": lambda: _kotak((90, 40, 46), (54, 22, 28), (200, 170, 120)),
        "daster_bunda": lambda: _lipatan(_bunga((48, 102, 120), [(236, 120, 140), (250, 200, 210), (255, 255, 255)]), 7),
        "kerudung_bunda": lambda: Image.new("RGB", (512, 512), (196, 150, 70)),
        "kaos_nayla": lambda: _lipatan(_garis((230, 230, 222), (200, 70, 80), 26), 8),
        "rok_nayla": lambda: _lipatan(Image.new("RGB", (512, 512), (70, 86, 130)), 9),
    }
    hasil = {}
    for i, (k, f) in enumerate(resep.items()):
        p = folder / f"{k}.png"
        im = _bising(f().convert("RGB"), benih=i + 10)
        if k in ("kaos_arga", "koko_abah", "daster_bunda", "kaos_nayla"):
            im = _jahitan(im)
        im.save(p)
        hasil[k] = p
    return hasil


# ---------------------------------------------------------------- rambut, aksesori
def _rambut_arga(t):
    """Rambut tebal bergumpal acak: massa dasar membulat ditambah gumpalan di tepi (gaya acuan Kacaurus kedua)."""
    import random
    m = M.polos("arga_b_rambut", "#15100f", kasar=0.55); kw, kd, kh = t.ukuran_kepala; a = kh + 0.02
    t.bagian("rambut", (kw * 1.14, kd * 1.12, 0.3), (0, 0.01, a + 0.0), m, tumpul=0.12)
    t.bagian("rambut_bel", (kw * 1.08, 0.16, kh * 0.55), (0, kd / 2 - 0.02, a - kh * 0.24), m, tumpul=0.07)
    for s_ in (-1, 1):
        t.bagian(f"rambut_sisi_{s_}", (0.08, kd * 0.85, 0.3), (s_ * (kw / 2 + 0.02), 0.03, a - 0.1), m, tumpul=0.035)
    rnd = random.Random(7)
    # puncak sedikit bergelombang: gumpalan pipih yang sebagian besar tenggelam di massa dasar
    for k in range(6):
        x = rnd.uniform(-kw * 0.4, kw * 0.4); y = rnd.uniform(-kd * 0.35, kd * 0.35)
        t.bulat(f"gumpal_{k}", 0.15, (x, y, a + 0.07), m, skala=(1.0, 1.0, 0.45))
    # tepi depan dan sisi bergerigi: jumput rambut meruncing ke bawah, panjang tak sama
    jum = [(x, -kd / 2 - 0.02, 0.0) for x in [-kw * 0.5 + kw * k / 7 for k in range(8)]]
    jum += [(sx * (kw / 2 + 0.03), y, sx) for sx in (-1, 1) for y in (-kd * 0.3, 0.0, kd * 0.3)]
    for i, (x, y, sx) in enumerate(jum):
        pj = rnd.uniform(0.1, 0.17)
        ob = t.bagian(f"jumput_{i}", (0.13, 0.11, pj), (x, y, a - 0.06 - pj * 0.3), m, tumpul=0.025, lancip=0.45)
        ob.rotation_euler = (3.14159 + (0.25 if sx == 0 else 0), (0.3 * sx), rnd.uniform(-0.25, 0.25))


def _peci_abah(t):
    m = M.polos("abah_b_peci", "#191617", kasar=0.5); kw, kd, kh = t.ukuran_kepala
    t.bagian("peci", (kw * 0.84, kd * 0.84, 0.17), (0, 0, kh + 0.08), m, tumpul=0.05)
    t.bagian("peci_lis", (kw * 0.86, kd * 0.86, 0.03), (0, 0, kh + 0.005), M.polos("abah_b_emas", "#b08a36", 0.4), tumpul=0.01)
    u = M.polos("abah_b_uban", "#cfc9c0", kasar=0.6)
    t.bagian("uban", (kw * 1.03, kd * 0.6, 0.12), (0, 0.1, kh - 0.06), u, tumpul=0.02)
    # kumis tepat di atas mulut (mulut di 0,72 tinggi gambar wajah)
    zm = kh / 2 + 0.02 - (0.74 - 0.5) * kw * 0.98
    for s_ in (-1, 1):
        ob = t.bagian(f"kumis_{s_}", (0.1, 0.03, 0.045), (s_ * 0.045, -kd / 2 - 0.014, zm + 0.045), u, tumpul=0.02)
        ob.rotation_euler = (0, s_ * 0.3, 0)


def _kerudung_bunda(tx):
    def f(t):
        m = M.gambar("bunda_b_kerudung", tx["kerudung_bunda"], kasar=0.8); kw, kd, kh = t.ukuran_kepala
        t.bagian("kerudung_atas", (kw * 1.1, kd * 1.1, 0.13), (0, 0, kh + 0.05), m, tumpul=0.04)
        t.bagian("kerudung_bel", (kw * 1.1, 0.13, kh), (0, kd / 2 + 0.01, kh * 0.52), m, tumpul=0.03)
        for s in (-1, 1):
            t.bagian(f"kerudung_sisi_{s}", (0.07, kd * 1.05, kh * 0.92), (s * (kw / 2 + 0.03), 0, kh * 0.52), m, tumpul=0.02)
        t.bagian("kerudung_dada", (t.ukuran_badan[0] * 1.02, t.ukuran_badan[1] * 1.1, 0.2),
                 (0, 0, t.ukuran_badan[2] - 0.05), m, tumpul=0.04, induk=t.badan)
    return f


def _rambut_nayla(t):
    m = M.polos("nayla_b_rambut", "#221816", kasar=0.6); kw, kd, kh = t.ukuran_kepala; a = kh + 0.02
    t.bagian("rambut", (kw * 1.07, kd * 1.07, 0.17), (0, 0, a - 0.02), m, tumpul=0.08)
    t.bagian("poni", (kw * 0.95, 0.1, 0.14), (0, -kd / 2 + 0.02, a - 0.1), m, tumpul=0.02)
    t.bagian("rambut_bel", (kw * 1.07, 0.16, kh * 0.95), (0, kd / 2 - 0.02, a - kh * 0.45), m, tumpul=0.07)
    for s in (-1, 1):
        t.bagian(f"rambut_sisi_{s}", (0.09, kd * 0.9, kh * 0.85), (s * (kw / 2 + 0.02), 0.03, a - kh * 0.42), m, tumpul=0.04)
    t.bagian("jepit", (0.13, 0.04, 0.045), (kw * 0.28, -kd / 2 - 0.03, a - 0.06), M.polos("nayla_b_jepit", "#3fb6a8", 0.3), tumpul=0.012)


# ---------------------------------------------------------------- tambahan badan
def _kerah(t, warna):
    bw, bd, bh = t.ukuran_badan
    m = M.polos(f"{t.nama}_b_kerah", warna, kasar=0.7)
    for s in (-1, 1):
        ob = t.bagian(f"kerah_{s}", (bw * 0.26, 0.04, 0.12), (s * bw * 0.13, -bd / 2 - 0.012, bh - 0.02), m, tumpul=0.01, induk=t.badan)
        ob.rotation_euler = (0, s * 0.35, 0)


def _kerah_kemeja(t, warna):
    """Kerah lipat di kiri-kanan leher seperti kemeja tokoh Kacaurus."""
    bw, bd, bh = t.ukuran_badan
    m = M.polos(f"{t.nama}_b_kerah", warna, kasar=0.7)
    for s_ in (-1, 1):
        ob = t.bagian(f"kerah_lipat_{s_}", (0.15, 0.025, 0.13), (s_ * 0.085, -bd * 0.36, bh + 0.0), m, tumpul=0.012, induk=t.badan)
        ob.rotation_euler = (0.25, 0, s_ * -0.55)
        ob.scale = (1, 1, 1)
    t.bagian("kerah_belakang", (bw * 0.36, 0.06, 0.07), (0, bd * 0.06, bh + 0.05), m, tumpul=0.015, induk=t.badan)


def _leher_kaos(t, warna):
    bw, bd, bh = t.ukuran_badan
    t.bagian("leher_kaos", (bw * 0.36, bd * 0.42, 0.04), (0, -0.01, bh + 0.045), M.polos(f"{t.nama}_b_lk", warna, 0.7), tumpul=0.015, induk=t.badan)


def _anggota_bulat(t):
    """Lengan, tangan dan kaki membulat tebal seperti mainan Kacaurus (permukaan tetap bersegi)."""
    from arga import bentuk as B
    bw, bd, bh = t.ukuran_badan
    panjang = t.spek.get("lengan_panjang", False)
    for kode, bahu in t.bahu.items():
        for ob in list(bahu.children):
            ob.hide_render = True; ob.hide_viewport = True
        sisi = -1 if kode == "L" else 1
        # bahu membulat di atas lengan, lengan sedikit terbuka menjauhi perut
        B.bola(f"{t.nama}_bahu_bulat_{kode}", 0.12, (0, 0, 0.01), (1.0, 1.0, 0.85), t.bahan_baju, bahu, t.kol, seg=10)
        bahu.rotation_euler = (0, -sisi * 0.12, 0)
        B.silinder(f"{t.nama}_lengan_atas_{kode}", 0.1, 0.36 if panjang else 0.2, (0, 0, -0.15 if panjang else -0.07),
                   jari_atas=0.11, bahan=t.bahan_baju, induk=bahu, koleksi=t.kol, seg=12)
        if not panjang:
            B.silinder(f"{t.nama}_lengan_bawah_{kode}", 0.078, 0.16, (0, 0, -0.23), bahan=t.bahan_kulit, induk=bahu, koleksi=t.kol, seg=10)
        B.bola(f"{t.nama}_kepal_{kode}", 0.105, (0, -0.01, -0.37), (1.05, 0.95, 1.15), t.bahan_kulit, bahu, t.kol, seg=12)
        B.bola(f"{t.nama}_jempol_b_{kode}", 0.045, (-sisi * 0.085, -0.06, -0.33), (1, 1, 1.25), t.bahan_kulit, bahu, t.kol, seg=8)
    if not t.spek.get("sarung"):
        tk = t.spek.get("tinggi_kaki", 0.3)
        for ob in list(t.pinggul.children):
            if any(k in ob.name for k in ("_paha_", "_betis_")):
                ob.hide_render = True; ob.hide_viewport = True
        for sisi in (-1, 1):
            B.silinder(f"{t.nama}_kaki_{sisi}", bw * 0.17, tk * 0.85, (sisi * bw * 0.22, 0, -tk * 0.45),
                       bahan=t.bahan_celana, induk=t.pinggul, koleksi=t.kol, seg=12)


def _tong(nama, r_bawah, r_atas, tinggi, lokasi, bahan, induk, kol, skala_y=0.7, seg=12, tumpul=0.07):
    """Badan berbentuk tong bersegi (bawah lebar, atas mengecil) dengan UV untuk tekstur baju."""
    import bpy, bmesh
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r_bawah, radius2=r_atas,
                          depth=tinggi, calc_uvs=True)
    me = bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nama, me); kol.objects.link(ob)
    # bagian tengah gambar baju (u=0,5) menghadap depan (-Y)
    ob.location = lokasi; ob.rotation_euler = (0, 0, 1.5708); ob.scale = (skala_y, 1, 1); ob.parent = induk
    me.materials.append(bahan)
    m = ob.modifiers.new("bulat", "BEVEL"); m.width = tumpul; m.segments = 2; m.limit_method = "ANGLE"
    return ob


def _badan_tong(t):
    """Ganti badan kotak dengan badan tong: perut bulat lebar, bahu mengecil, seperti mainan Kacaurus."""
    import bpy
    bw, bd, bh = t.ukuran_badan
    tk = t.spek.get("tinggi_kaki", 0.3)
    dada = bpy.data.objects.get(f"{t.nama}_dada")
    dada.hide_render = True; dada.hide_viewport = True
    rb, ra = bw * 0.56, bw * 0.4
    _tong(f"{t.nama}_tong", rb, ra, bh + 0.06, (0, 0, bh / 2 + 0.02), t.bahan_baju, t.badan, t.kol, skala_y=bd / bw)
    sar = bpy.data.objects.get(f"{t.nama}_sarung")
    if sar is not None:
        sar.hide_render = True; sar.hide_viewport = True
        _tong(f"{t.nama}_sarung_tong", rb * 0.96, rb * 1.0, tk + 0.1, (0, 0, -tk / 2 + 0.04), t.bahan_celana, t.pinggul, t.kol,
              skala_y=bd / bw, tumpul=0.05)
    for kode, bahu in t.bahu.items():
        sisi = -1 if kode == "L" else 1
        bahu.location = (sisi * (ra + 0.07), 0, bh - 0.08)


def _bulatkan_badan(t):
    import bpy
    for ob in bpy.data.objects:
        if ob.name in (f"{t.nama}_dada", f"{t.nama}_sarung"):
            m = ob.modifiers.new("bulat", "BEVEL"); m.width = 0.09; m.segments = 3; m.limit_method = "ANGLE"


def _bersudut(t):
    """Sekarang kebalikannya: semua permukaan tokoh dihaluskan (permintaan Xb 26 Des: jangan kotak lagi)."""
    import bpy
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(t.nama + "_"):
            # kepala dan rambut tetap bersudut seperti contoh Kacaurus; badan dan pakaian halus
            datar = False
            for p in ob.data.polygons:
                p.use_smooth = not datar


def _wajah(jarak=0.15, rx=0.04, ry=0.07, tebal=0.014, **lain):
    d = {"jarak": jarak, "y": 0.53, "rx": rx, "ry": ry, "alis": (52, 34, 26, 255), "tebal_alis": tebal, "warna_mata": (46, 28, 22, 255),
         "y_mulut": 0.72, "lebar_mulut": 0.05, "miring_alis": 0.012, "lebar_mulut": 0.07, "pipi": (226, 104, 90, 120)}
    d.update(lain)
    return d


# ---------------------------------------------------------------- tubuh pahatan utuh
SIKU_SANTAI = 0.22  # siku sedikit menekuk saat diam, seperti tokoh Kacaurus


def tekuk_siku(t, kode, derajat):
    """Tekuk siku (positif = lengan bawah ke depan)."""
    import math
    t.siku[kode].rotation_euler = (SIKU_SANTAI + math.radians(derajat), 0, 0)


def tekuk_lutut(t, sisi, derajat, angkat_paha=0.0):
    """Tekuk lutut (positif = betis ke belakang) dan angkat paha ke depan."""
    import math
    t.paha[sisi].rotation_euler = (-math.radians(angkat_paha), 0, 0)
    t.lutut[sisi].rotation_euler = (math.radians(derajat), 0, 0)
    t.mata_kaki[sisi].rotation_euler = (-math.radians(derajat - angkat_paha), 0, 0)


def _lathe(nama, cincin, bahan, induk, kol, seg=16, eks=2.6, lokasi=(0, 0, 0), celah=0, tutup=True, lipit=0.0, n_lipit=12):
    """Bentuk bulat bersegi dari cincin (z, rx, ry, geser_y), bawah ke atas. Penampang superelips:
    eks 2 = bulat, makin besar makin kotak. UV: u keliling (u=0,5 di depan), v tinggi."""
    import math, bpy, bmesh
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    n = len(cincin); ring = []
    for (z, rx, ry, oy) in cincin:
        r = []
        for j in range(seg):
            a = math.pi / 2 + 2 * math.pi * j / seg
            c, s_ = math.cos(a), math.sin(a)
            k = 1.0 + (lipit * (1 if j % 2 else -1) if lipit else 0.0)
            x = k * rx * math.copysign(abs(c) ** (2 / eks), c)
            y = oy + k * ry * math.copysign(abs(s_) ** (2 / eks), s_)
            r.append(bm.verts.new((x, y, z)))
        ring.append(r)
    for i in range(n - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            if celah and abs((j + 0.5) / seg - 0.5) * seg < celah / 2:
                continue  # bagian depan terbuka
            f = bm.faces.new((ring[i][j], ring[i][j2], ring[i + 1][j2], ring[i + 1][j]))
            u0, u1 = j / seg, (j + 1) / seg
            v0, v1 = i / (n - 1), (i + 1) / (n - 1)
            for lp, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                lp[uv].uv = (u, v)
    for idx, arah in (((0, -1), (n - 1, 1)) if tutup else ()):
        z, rx, ry, oy = cincin[idx]
        c = bm.verts.new((0, oy, z + arah * min(rx, ry) * 0.12))
        for j in range(seg):
            j2 = (j + 1) % seg
            vs = (ring[idx][j2], ring[idx][j], c) if arah < 0 else (ring[idx][j], ring[idx][j2], c)
            f = bm.faces.new(vs)
            for lp in f.loops:
                lp[uv].uv = (0.5, 0.0 if arah < 0 else 1.0)
    me = bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(nama, me); kol.objects.link(ob)
    ob.location = lokasi; ob.parent = induk
    me.materials.append(bahan)
    return ob


PROFIL_BADAN = [  # (tinggi 0..1, lebar, tebal, perut maju)
    (0.0, 0.50, 0.46, 0.0), (0.15, 0.55, 0.52, -0.02), (0.35, 0.57, 0.55, -0.035), (0.55, 0.545, 0.5, -0.02),
    (0.74, 0.49, 0.45, 0.0), (0.87, 0.41, 0.39, 0.01), (0.95, 0.29, 0.29, 0.01), (1.0, 0.15, 0.16, 0.01)]


# tegap seperti contoh Kacaurus dari Xb (26 Des): bahu lebar bulat, dada tegak, sedikit mengecil ke pinggang
PROFIL_TEGAP = [(0.0, 0.47, 0.42, 0.0), (0.2, 0.49, 0.44, 0.0), (0.45, 0.53, 0.47, -0.01), (0.68, 0.58, 0.49, -0.015),
                (0.82, 0.61, 0.48, -0.01), (0.91, 0.58, 0.44, 0.0), (0.97, 0.46, 0.36, 0.0), (1.0, 0.28, 0.24, 0.0)]
# Abah: perut tetap ada, bahu lebih lebar
PROFIL_PERUT = [(0.0, 0.5, 0.46, 0.0), (0.15, 0.55, 0.52, -0.02), (0.35, 0.57, 0.55, -0.035), (0.55, 0.555, 0.5, -0.02),
                (0.74, 0.55, 0.46, 0.0), (0.87, 0.55, 0.43, 0.01), (0.95, 0.47, 0.37, 0.01), (1.0, 0.26, 0.24, 0.01)]
# badan manusia pada umumnya (permintaan Xb 26 Des 22.40): pinggul, pinggang, dada, bahu, pangkal leher
PROFIL_PRIA = [(0.0, 0.44, 0.4, 0.0), (0.15, 0.43, 0.38, 0.0), (0.35, 0.4, 0.36, 0.0), (0.55, 0.45, 0.41, -0.005),
               (0.72, 0.5, 0.44, -0.01), (0.85, 0.53, 0.42, 0.0), (0.93, 0.5, 0.37, 0.0), (0.98, 0.36, 0.3, 0.0), (1.0, 0.18, 0.18, 0.0)]
PROFIL_WANITA = [(0.0, 0.48, 0.42, 0.0), (0.15, 0.46, 0.4, 0.0), (0.38, 0.39, 0.35, 0.0), (0.58, 0.43, 0.42, -0.015),
                 (0.72, 0.45, 0.43, -0.02), (0.85, 0.46, 0.4, 0.0), (0.93, 0.43, 0.36, 0.0), (0.98, 0.32, 0.28, 0.0), (1.0, 0.17, 0.17, 0.0)]
PROFIL_BAPAK = [(0.0, 0.47, 0.46, 0.0), (0.15, 0.5, 0.52, -0.02), (0.35, 0.52, 0.56, -0.04), (0.55, 0.5, 0.5, -0.02),
                (0.72, 0.5, 0.45, 0.0), (0.85, 0.52, 0.42, 0.0), (0.93, 0.48, 0.37, 0.0), (0.98, 0.35, 0.3, 0.0), (1.0, 0.18, 0.18, 0.0)]
PROFIL_TOKOH = {"arga": PROFIL_TEGAP, "nayla": PROFIL_TEGAP, "bunda": PROFIL_TEGAP, "abah": PROFIL_PERUT}


def _profil(t):
    return PROFIL_TOKOH.get(t.nama, PROFIL_BADAN)


def _lebar_badan(t_, bw, profil=PROFIL_BADAN):
    for (a, la, _, _), (b, lb, _, _) in zip(profil, profil[1:]):
        if a <= t_ <= b:
            return bw * (la + (lb - la) * (t_ - a) / (b - a))
    return bw * 0.15


def _sembunyikan(t, nama_bagian):
    import bpy
    for ob in bpy.data.objects:
        bagian = ob.name[len(t.nama):] if ob.name.startswith(t.nama + "_") else ""
        if bagian and any(bagian == k or (k.endswith("_") and bagian.startswith(k)) for k in nama_bagian):
            ob.hide_render = True; ob.hide_viewport = True


def _pahatan_tangan(t, kuat=0.03, skala=0.18):
    """Permukaan tidak rata seperti dipahat tangan: dibagi halus lalu digeser pelan dengan derau besar."""
    import bpy
    tex = bpy.data.textures.get("pahatan_tangan") or bpy.data.textures.new("pahatan_tangan", "CLOUDS")
    tex.noise_scale = skala; tex.noise_depth = 1
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith(t.nama + "_") or ob.hide_render:
            continue
        if any(k in ob.name for k in ("wajah", "mata", "mulut", "alis", "pipi", "buku_jari", "tali_", "kancing", "saku")):
            continue
        if not any(k in ob.name for k in ("_pahat", "_tubuh", "_lengan", "_hasta", "_kepala_lukis", "_bola", "_ibujari", "_sarung", "_lapis", "_rambut", "_kerudung", "_manset")):
            continue
        sub = ob.modifiers.new("halus", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
        d = ob.modifiers.new("pahatan", "DISPLACE"); d.texture = tex; d.texture_coords = "GLOBAL"
        d.strength = kuat * (0.5 if "kepala" in ob.name else 1.0); d.mid_level = 0.5


def _pahat_tubuh(t):
    import bpy
    bw, bd, bh = t.ukuran_badan
    tk = t.spek.get("tinggi_kaki", 0.3)
    tebal = bd / bw
    _sembunyikan(t, ("_dada", "_sarung", "_celana_atas", "_paha_", "_betis_", "_lengan_baju_", "_lengan_",
                     "_tangan_", "_jempol_"))
    H = bh + 0.06
    P = _profil(t)
    _lathe(f"{t.nama}_tubuh", [(0.02 + H * z, bw * w, bw * d * tebal * 1.3, oy) for z, w, d, oy in P],
           t.bahan_baju, t.badan, t.kol, seg=32, eks=2.25)
    # bawah: sarung/rok berhenti di atas mata kaki, kaki dan alas kaki tetap terlihat
    _sembunyikan(t, ("_sepatu_",))
    ujung_bawah = {"bunda": -tk * 0.66, "abah": -tk * 0.55, "nayla": -tk * 0.45}.get(t.nama, -0.02)
    if t.spek.get("sarung"):
        _lathe(f"{t.nama}_sarung_pahat", [(ujung_bawah, bw * 0.54, bw * 0.5 * tebal * 1.3, 0), (ujung_bawah * 0.5, bw * 0.52, bw * 0.49 * tebal * 1.3, -0.01),
                                          (0.04, bw * 0.5, bw * 0.47 * tebal * 1.3, 0)], t.bahan_celana, t.pinggul, t.kol, seg=32, eks=2.25)
    else:
        _lathe(f"{t.nama}_pinggul_pahat", [(-0.08, bw * 0.48, bw * 0.44 * tebal * 1.3, 0), (0.04, bw * 0.5, bw * 0.46 * tebal * 1.3, 0)],
               t.bahan_celana, t.pinggul, t.kol, seg=32, eks=2.25)
    bahan_kaki = t.bahan_celana if not t.spek.get("sarung") else t.bahan_kulit
    alas = M.polos(f"{t.nama}_b_alas", {"arga": "#2b2a2e", "nayla": "#efece4", "abah": "#e8e2d4", "bunda": "#f1c6d6"}.get(t.nama, "#4a3326"), kasar=0.6)
    tali = M.polos(f"{t.nama}_b_tali", {"abah": "#2f6aa8", "bunda": "#c2477a"}.get(t.nama, "#d9d4c6"), kasar=0.5)
    from arga import bentuk as B_
    t.paha, t.lutut, t.mata_kaki = {}, {}, {}
    pj_paha = tk * 0.5
    for sisi in (-1, 1):
        x = sisi * bw * 0.25
        paha = B_.kosong(f"{t.nama}_sendi_paha_{sisi}", (x, 0, -0.02), t.pinggul, t.kol)
        lutut = B_.kosong(f"{t.nama}_sendi_lutut_{sisi}", (0, 0, -pj_paha), paha, t.kol)
        mk = B_.kosong(f"{t.nama}_sendi_mata_kaki_{sisi}", (0, 0, -(tk - 0.02 - pj_paha) + 0.0), lutut, t.kol)
        t.paha[sisi], t.lutut[sisi], t.mata_kaki[sisi] = paha, lutut, mk
        _lathe(f"{t.nama}_paha_pahat_{sisi}", [(-pj_paha, 0.125, 0.125, 0), (-pj_paha * 0.5, 0.135, 0.135, 0), (0.0, 0.142, 0.142, 0)],
               bahan_kaki, paha, t.kol, seg=24, eks=2.0)
        B_.bola(f"{t.nama}_lutut_bola_{sisi}", 0.128, (0, 0, 0), (1, 1, 1), bahan_kaki, lutut, t.kol, seg=20)
        bawah = tk - 0.02 - pj_paha
        _lathe(f"{t.nama}_betis_pahat_{sisi}", [(-bawah + 0.05, 0.13, 0.13, 0), (-bawah * 0.5, 0.122, 0.124, 0), (0.0, 0.126, 0.126, 0)],
               bahan_kaki, lutut, t.kol, seg=24, eks=2.0)
        if t.nama in ("arga", "nayla"):  # sepatu membulat
            _lathe(f"{t.nama}_sepatu_pahat_{sisi}", [(-0.03, 0.16, 0.22, -0.06), (0.06, 0.165, 0.215, -0.05), (0.13, 0.15, 0.17, -0.02), (0.17, 0.13, 0.13, 0)],
                   alas, mk, t.kol, seg=20, eks=2.3)
        else:  # sandal jepit: telapak di atas alas tipis dengan tali V
            _lathe(f"{t.nama}_telapak_pahat_{sisi}", [(-0.02, 0.11, 0.16, -0.05), (0.05, 0.11, 0.15, -0.04), (0.07, 0.1, 0.1, 0)],
                   t.bahan_kulit, mk, t.kol, seg=20, eks=2.3)
            B_.kotak(f"{t.nama}_sandal_{sisi}", (0.28, 0.4, 0.045), (0, -0.07, -0.035), 0.015, 3, bahan=alas, induk=mk, koleksi=t.kol)
            for k, sx in enumerate((-1, 1)):
                ob = B_.kotak(f"{t.nama}_tali_{sisi}_{k}", (0.15, 0.035, 0.035), (sx * 0.055, -0.15, 0.02), 0.01, 3, bahan=tali, induk=mk, koleksi=t.kol)
                ob.rotation_euler = (0, 0, sx * 0.6)
    # lengan menyatu dari bahu: lengan baju, lengan bawah, tangan sarung tangan + jempol
    panjang = t.spek.get("lengan_panjang", False)
    t.siku, t.pergelangan = {}, {}
    zb = 0.02 + H * 0.84
    for kode, bahu in t.bahu.items():
        sisi = -1 if kode == "L" else 1
        bahu.location = (sisi * (_lebar_badan(0.84, bw, P) + 0.06), 0, zb)
        bahu.rotation_euler = (0, -sisi * 0.1, 0)
        from arga import bentuk as B_
        atas, hasta, kepal = 0.3, 0.22, 0.3
        siku = B_.kosong(f"{t.nama}_sendi_siku_{kode}", (0, 0, -atas), bahu, t.kol)
        siku.rotation_euler = (SIKU_SANTAI, 0, 0)
        tangan = B_.kosong(f"{t.nama}_sendi_tangan_{kode}", (0, 0, -hasta), siku, t.kol)
        t.siku[kode], t.pergelangan[kode] = siku, tangan
        bahan_lengan = t.bahan_lapis if getattr(t, "bahan_lapis", None) else t.bahan_baju
        if panjang:
            _lathe(f"{t.nama}_lengan_pahat_{kode}", [(-atas, 0.12, 0.118, 0), (-0.15, 0.135, 0.132, 0), (0.0, 0.145, 0.14, 0), (0.07, 0.09, 0.09, 0)],
                   bahan_lengan, bahu, t.kol, seg=20, eks=2.0)
        else:
            _lathe(f"{t.nama}_lengan_pahat_{kode}", [(-0.16, 0.14, 0.137, 0), (-0.08, 0.145, 0.14, 0), (0.0, 0.148, 0.143, 0), (0.07, 0.09, 0.09, 0)],
                   bahan_lengan, bahu, t.kol, seg=20, eks=2.0)
            _lathe(f"{t.nama}_lengan_kulit_{kode}", [(-atas, 0.112, 0.11, 0), (-0.22, 0.117, 0.114, 0), (-0.13, 0.12, 0.118, 0)],
                   t.bahan_kulit, bahu, t.kol, seg=20, eks=2.0)
        B_.bola(f"{t.nama}_siku_bola_{kode}", 0.115, (0, 0, 0), (1, 1, 1), bahan_lengan if panjang else t.bahan_kulit, siku, t.kol, seg=20)
        _lathe(f"{t.nama}_hasta_{kode}", [(-hasta, 0.1, 0.098, 0), (-hasta * 0.5, 0.108, 0.105, 0), (0.0, 0.114, 0.11, 0)],
               bahan_lengan if panjang else t.bahan_kulit, siku, t.kol, seg=20, eks=2.0)
        if panjang:
            _lathe(f"{t.nama}_manset_{kode}", [(-hasta - 0.01, 0.108, 0.106, 0), (-hasta + 0.03, 0.112, 0.11, 0)], bahan_lengan, siku, t.kol, seg=20, eks=2.0)
        # kepalan bulat besar seperti sarung tangan, ibu jari menempel di depan
        _lathe(f"{t.nama}_tangan_pahat_{kode}", [(-kepal, 0.065, 0.06, 0), (-kepal * 0.85, 0.16, 0.135, 0), (-kepal * 0.5, 0.185, 0.15, -0.006),
                                                 (-kepal * 0.18, 0.17, 0.14, 0), (0.0, 0.11, 0.1, 0)], t.bahan_kulit, tangan, t.kol, seg=24, eks=2.1)
        _lathe(f"{t.nama}_ibujari_{kode}", [(-0.08, 0.055, 0.055, 0), (0.0, 0.07, 0.07, 0), (0.07, 0.055, 0.055, 0)], t.bahan_kulit, tangan, t.kol,
               seg=12, eks=2.0, lokasi=(-sisi * 0.15, -0.08, -0.1))
    _pahatan_tangan(t)
    # leher terlihat di antara kerah dan kepala
    _lathe(f"{t.nama}_leher_pahat", [(0.02 + H - 0.04, 0.085, 0.08, 0), (0.02 + H + 0.06, 0.078, 0.075, 0)], t.bahan_kulit, t.badan, t.kol, seg=20, eks=2.0)
    H2 = [(0.02 + H * z, bw * w * 1.06, bw * d * tebal * 1.3 * 1.08, oy) for z, w, d, oy in P[:-1]]
    if getattr(t, "bahan_lapis", None) is not None:
        _lathe(f"{t.nama}_lapis_luar", H2, t.bahan_lapis, t.badan, t.kol, seg=24, eks=2.4, celah=6, tutup=False)
    if t.nama == "bunda":
        _sembunyikan(t, ("_kerudung_dada", "_kerudung_atas", "_kerudung_bel", "_kerudung_sisi_"))
        kw, kd, kh = t.ukuran_kepala
        _lathe("bunda_kerudung_tudung", [(kh - 0.02, kw * 0.6, kd * 0.6, 0.01), (kh + 0.05, kw * 0.55, kd * 0.56, 0.01), (kh + 0.1, kw * 0.38, kd * 0.4, 0.01),
                                         (kh + 0.12, kw * 0.1, kd * 0.1, 0.01)], bpy.data.materials.get("bunda_b_kerudung"), t.kepala, t.kol, seg=24, eks=2.6)
        _lathe("bunda_kerudung_sisi", [(-0.06, kw * 0.6, kd * 0.6, 0.02), (kh * 0.5, kw * 0.62, kd * 0.6, 0.015), (kh - 0.0, kw * 0.6, kd * 0.6, 0.01)],
               bpy.data.materials.get("bunda_b_kerudung"), t.kepala, t.kol, seg=24, eks=2.6, celah=9, tutup=False)
        mk = bpy.data.materials.get("bunda_b_kerudung")
        _lathe("bunda_kerudung_jatuh", [(bh - 0.2, bw * 0.56, bw * 0.52 * tebal * 1.3, -0.01), (bh - 0.06, bw * 0.48, bw * 0.45 * tebal * 1.3, 0),
                                        (bh + 0.06, bw * 0.3, bw * 0.3 * tebal * 1.3, 0.01)], mk, t.badan, t.kol, seg=24, eks=2.2)
    # kerah kemeja (Abah) di pangkal leher
    if t.nama == "abah":
        m = M.polos(f"{t.nama}_b_kerah", "#cfc7ad", kasar=0.7)
        ry = bw * P[-2][2] * tebal * 1.3
        for s_ in (-1, 1):
            ob = t.bagian(f"kerah_lipat_{s_}", (0.14, 0.025, 0.12), (s_ * 0.08, -ry * 0.75, bh - 0.0), m, tumpul=0.012, induk=t.badan)
            ob.rotation_euler = (0.45, 0, s_ * -0.5)



# ---------------------------------------------------------------- detail halus
def _tekstur_halus(mat, skala=180.0, kuat=0.18):
    """Bump halus (serat kain / pori kulit) supaya permukaan tidak terlihat plastik."""
    if mat is None or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or bsdf.inputs["Normal"].is_linked:
        return
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = kuat
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _titik_depan(t, z_rel):
    """Titik di permukaan depan badan pada tinggi relatif z_rel (0..1)."""
    bw, bd, bh = t.ukuran_badan
    H = bh + 0.06; tebal = bd / bw
    P = _profil(t)
    for (a, _, da, oa), (b, _, db, ob_) in zip(P, P[1:]):
        if a <= z_rel <= b:
            f = (z_rel - a) / (b - a); d = da + (db - da) * f; o = oa + (ob_ - oa) * f
            return 0.02 + H * z_rel, o - bw * d * tebal * 1.3
    return 0.02 + H * z_rel, -bw * 0.2


def _detail_baju(t):
    from arga import bentuk as B
    bw, bd, bh = t.ukuran_badan
    tk = t.spek.get("tinggi_kaki", 0.3)
    tebal = bd / bw
    if t.nama == "abah":
        kancing = M.polos("abah_b_kancing", "#8a7458", kasar=0.4, kilap=0.2)
        for i, zr in enumerate((0.88, 0.78, 0.68, 0.58)):
            z, y = _titik_depan(t, zr)
            B.bola(f"abah_kancing_{i}", 0.018, (0, y - 0.004, z), (1, 0.5, 1), kancing, t.badan, t.kol, seg=10)
        z, y = _titik_depan(t, 0.72)
        saku = M.polos("abah_b_saku", "#d6cfb8", kasar=0.8)
        B.kotak("abah_saku", (0.13, 0.015, 0.14), (bw * 0.2, y + 0.03, z), 0.01, 2, bahan=saku, induk=t.badan, koleksi=t.kol)
        # gulungan sarung di pinggang
        _lathe("abah_gulungan_sarung", [(-0.01, bw * 0.53, bw * 0.5 * tebal * 1.3, -0.01), (0.03, bw * 0.55, bw * 0.52 * tebal * 1.3, -0.015),
                                        (0.07, bw * 0.52, bw * 0.49 * tebal * 1.3, -0.01)], t.bahan_celana, t.pinggul, t.kol, seg=32, eks=2.25)
    if t.nama == "arga":
        flanel = t.bahan_lapis
        for s_ in (-1, 1):  # kerah kemeja flanel terbuka
            z, y = _titik_depan(t, 0.9)
            ob = B.kotak(f"arga_kerah_flanel_{s_}", (0.16, 0.025, 0.13), (s_ * 0.13, y + 0.02, z), 0.01, 2, bahan=flanel, induk=t.badan, koleksi=t.kol)
            ob.rotation_euler = (0.35, 0, s_ * -0.45)
            z2, y2 = _titik_depan(t, 0.7)
            B.kotak(f"arga_saku_flanel_{s_}", (0.12, 0.012, 0.11), (s_ * bw * 0.36, y2 + 0.05, z2), 0.008, 2, bahan=flanel, induk=t.badan, koleksi=t.kol)
        ikat = M.polos("arga_b_ikat", "#3a2a20", kasar=0.5)
        _lathe("arga_ikat_pinggang", [(-0.01, bw * 0.5, bw * 0.46 * tebal * 1.3, 0), (0.03, bw * 0.5, bw * 0.46 * tebal * 1.3, 0)], ikat, t.pinggul, t.kol, seg=32, eks=2.25)
        B.kotak("arga_gesper", (0.07, 0.02, 0.045), (0, -bw * 0.46 * tebal * 1.3 - 0.01, 0.01), 0.005, 2,
                bahan=M.polos("arga_b_gesper", "#c9b27a", kasar=0.2, kilap=0.6), induk=t.pinggul, koleksi=t.kol)
    if t.nama == "nayla":
        _sembunyikan(t, ("_sarung_pahat",))
        _lathe("nayla_rok_lipit", [(-tk * 0.45, bw * 0.6, bw * 0.56 * tebal * 1.3, 0), (-tk * 0.2, bw * 0.56, bw * 0.52 * tebal * 1.3, 0),
                                   (0.04, bw * 0.5, bw * 0.47 * tebal * 1.3, 0)], t.bahan_celana, t.pinggul, t.kol, seg=28, eks=2.2, lipit=0.04)
    if t.nama == "bunda":
        renda = M.polos("bunda_b_renda", "#f2e9dc", kasar=0.8)
        ub = -tk * 0.66
        _lathe("bunda_renda", [(ub - 0.02, bw * 0.57, bw * 0.53 * tebal * 1.3, 0), (ub + 0.04, bw * 0.55, bw * 0.51 * tebal * 1.3, 0)],
               renda, t.pinggul, t.kol, seg=28, eks=2.4, lipit=0.05, tutup=False)
    # kerutan lengan baju dan bahan: tekstur halus di semua kain dan kulit
    import bpy
    for m in bpy.data.materials:
        if m.name.startswith(t.nama + "_b_") or m.name.startswith(t.nama + "_kulit") or m.name.startswith("bunda_kerudung"):
            _tekstur_halus(m, skala=60.0 if "kulit" in m.name else 220.0, kuat=0.06 if "kulit" in m.name else 0.22)


def _detail_rambut(t):
    kw, kd, kh = t.ukuran_kepala
    if t.nama == "nayla":
        m = bpy_mat("nayla_b_rambut")
        for i, x in enumerate((-0.18, -0.06, 0.06, 0.18)):
            ob = t.bagian(f"poni_helai_{i}", (0.11, 0.05, 0.16), (x, -kd / 2 + 0.0, kh - 0.07), m, tumpul=0.015, lancip=0.6)
            ob.rotation_euler = (0.15, 0, x * 0.6)


def bpy_mat(nama):
    import bpy
    return bpy.data.materials.get(nama)

def buat(folder, kol, kol_tg, siapa=("arga", "bunda", "abah", "nayla")):
    folder = Path(folder)
    tx = tekstur(folder / "tekstur_balok")
    g = lambda k: (lambda t: M.gambar(f"{t.nama}_b_{k}", tx[k], kasar=0.85))
    spek = {
        "arga": {"kulit": "#b8763e", "lancip_kepala": 0.95, "tumpul_kepala": 0.17, "kepala": (0.6, 0.52, 0.58), "badan": (0.66, 0.44, 0.8), "lancip_badan": 0.8, "tinggi_kaki": 0.6,
                 "baju": g("kaos_arga"), "celana": g("celana_arga"), "sepatu": "#2b2a2e", "rambut": _rambut_arga,
                 "wajah": _wajah()},
        "bunda": {"kulit": "#c58552", "lancip_kepala": 0.95, "tumpul_kepala": 0.17, "kepala": (0.56, 0.49, 0.52), "badan": (0.68, 0.46, 0.76), "lancip_badan": 0.78, "tinggi_kaki": 0.5,
                  "sarung": True, "lengan_panjang": True, "baju": g("daster_bunda"), "celana": g("daster_bunda"),
                  "sepatu": "#6b4a36", "rambut": _kerudung_bunda(tx),
                  "wajah": _wajah(rx=0.042, ry=0.07, tebal=0.011, bulu_mata=True, lebar_mulut=0.04)},
        "abah": {"kulit": "#9c5f33", "lancip_kepala": 0.95, "tumpul_kepala": 0.17, "kepala": (0.62, 0.53, 0.56), "badan": (0.78, 0.54, 0.84), "lancip_badan": 0.74,
                 "tinggi_kaki": 0.5, "sarung": True, "lengan_panjang": True, "baju": g("koko_abah"), "celana": g("sarung_abah"),
                 "sepatu": "#3a2a20", "rambut": _peci_abah, "wajah": _wajah(rx=0.038, ry=0.062, tebal=0.018, keriput=True)},
        "nayla": {"kulit": "#c07c45", "lancip_kepala": 0.95, "tumpul_kepala": 0.17, "kepala": (0.56, 0.49, 0.52), "badan": (0.62, 0.42, 0.74), "lancip_badan": 0.8, "tinggi_kaki": 0.55,
                  "sarung": True, "baju": g("kaos_nayla"), "celana": g("rok_nayla"), "sepatu": "#efece4",
                  "rambut": _rambut_nayla, "wajah": _wajah(rx=0.043, ry=0.072, tebal=0.011, bulu_mata=True, lebar_mulut=0.04)},
    }
    hasil = {}
    for n in siapa:
        t = Tokoh(n, spek[n], folder / "wajah_balok", kol, kol_tg)
        if n == "arga":
            t.bahan_lapis = M.gambar("arga_b_flanel", tx["flanel_arga"], kasar=0.85)
        elif n == "abah":
            t.bahan_lapis = None
        _pahat_tubuh(t)
        _detail_baju(t)
        _detail_rambut(t)
        _bersudut(t)
        hasil[n] = t
    return hasil
