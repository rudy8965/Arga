"""Uji suara LEMAS-TTS (CC BY 4.0, bahasa Indonesia) di CPU. Suaranya mengikuti rekaman acuan demo bawaan model."""
import json, subprocess, sys, time
from pathlib import Path
LEMAS = Path(sys.argv[1]); keluar = Path(sys.argv[2]).resolve(); keluar.mkdir(parents=True, exist_ok=True)
kal = json.loads((Path(__file__).parent / "kalimat.json").read_text())
acuan = [["demo_es", "pretrained_models/demos/lemas_tts_test/es.wav", "Te voy a dar un tip que le copié a John Rockefeller, uno de los empresarios más picudos de la historia. "],
         ["demo_pt", "pretrained_models/demos/lemas_tts_test/pt.wav", "Nova, dia 25 desse mês vai rolar operação the last Frontier. "]]
for nama, wav, teks in acuan:
    for k in kal:
        t0 = time.time()
        r = subprocess.run([sys.executable, "-m", "lemas_tts.scripts.tts_multilingual", "--model", "multilingual_grl",
            "--ckpt_file", "pretrained_models/ckpts/multilingual_grl/multilingual_grl.safetensors",
            "--vocab_file", "pretrained_models/data/multilingual_grl/vocab.txt", "--frontend", "phone", "--use_ema",
            "--ref_audio", wav, "--ref_text", teks, "--text", k["teks"], "--output_wave", str(keluar / f"lemas_{nama}_{k['kode']}.wav"),
            "--nfe_step", "32", "--cfg_strength", "5.0", "--sway_sampling_coef", "3.0", "--ref_ratio", "1.0", "--separate_langs",
            "--speed", "1.0", "--seed", "7"], cwd=LEMAS, capture_output=True, text=True)
        print(nama, k["kode"], r.returncode, f"{time.time() - t0:.0f} dtk", r.stderr[-800:] if r.returncode else "", flush=True)
