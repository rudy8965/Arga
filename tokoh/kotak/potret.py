"""Potret studio satu tokoh: python3 potret.py -- <nama> keluaran.png   (SAMPEL, PERSEN, EKSPRESI)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import tokoh_kotak as TK
nama, out = sys.argv[-2], sys.argv[-1]
r = TK.buat(nama, putar={"arga": -14, "nayla": 14, "bunda": 12, "abah": -12}.get(nama, 10 if hash(nama) % 2 else -10))
r.wajah(os.environ.get("EKSPRESI", "netral"))
TK.studio()
sc = bpy.context.scene
tinggi = (TK.SH + TK.LH + TK.H + 0.06 + TK.HH + 0.15) * r.skala
jarak = 5.1 * max(r.skala, 0.8)
bpy.ops.object.camera_add(location=(0, -jarak, tinggi * 0.5 - 0.02), rotation=(math.radians(90), 0, 0)); sc.camera = bpy.context.object
sc.camera.data.lens = 50
TK.atur_render(persen=int(os.environ.get("PERSEN", "70")), sampel=int(os.environ.get("SAMPEL", "16")))
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("OK", out)
