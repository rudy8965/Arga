"""Uji suara 28 Des 2026: Supertonic-3 (mesin Voice Studio), suara laki-laki M1-M5, kalimat uji yang sama."""
import json, sys
from pathlib import Path
from supertonic import TTS
keluar = Path(sys.argv[1]); keluar.mkdir(parents=True, exist_ok=True)
kalimat = json.loads(Path("uji_suara/kalimat.json").read_text())
tts = TTS(model="supertonic-3")
for s in ["M1", "M2", "M3", "M4", "M5"]:
    gaya = tts.get_voice_style(s)
    for k in kalimat:
        wav, _ = tts.synthesize(k["teks"], voice_style=gaya, lang="id", total_steps=16, speed=1.0)
        tts.save_audio(wav, str(keluar / f"supertonic_{s}_{k['kode']}.wav")); print(s, k["kode"], flush=True)
