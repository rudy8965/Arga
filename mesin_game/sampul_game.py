"""Sampul video mesin game: gambar dari adegan.sampul() (render.mjs --sampul) + judul huruf tebal scripts/sampul_tebal.py.
Pakai: python mesin_game/sampul_game.py <folder_sampul> <keluar.jpg>"""
import json, subprocess, sys
from pathlib import Path
AKAR = Path(__file__).resolve().parents[1]
d = Path(sys.argv[1]); j = json.loads((d / "judul.json").read_text())
subprocess.run([sys.executable, str(AKAR / "scripts" / "sampul_tebal.py"), "--utama", str(d / "sampul.png"), "--tokoh", str(d / "sampul_tokoh.png"),
                "--bagian", j.get("bagian", ""), "--baris1", j.get("baris1", ""), "--baris2", j.get("baris2", ""), "--kecil", j.get("kecil", ""),
                "--keluar", sys.argv[2]], check=True)
