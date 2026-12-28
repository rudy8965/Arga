#!/usr/bin/env bash
# Uji suara Higgs Audio v2 (Boson AI, 3B, lisensi komunitas: boleh komersial di bawah 100 ribu pengguna) bahasa Indonesia di CPU.
# Pakai: uji_suara/higgs_uji.sh <folder higgs-audio> <acuan|smart> <seed> <keluar>
set -uo pipefail
H="$1"; ACUAN="$2"; SEED="$3"; KELUAR="$(realpath -m "$4")"; mkdir -p "$KELUAR"
AKAR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$H"
python - "$AKAR/uji_suara/kalimat.json" > /tmp/kalimat.tsv <<'PY'
import json, sys
for k in json.load(open(sys.argv[1])): print(f"{k['kode']}\t{k['teks']}")
PY
while IFS=$'\t' read -r kode teks; do
  mulai=$(date +%s)
  ARG=(--model_path /tmp/higgs_model --audio_tokenizer /tmp/higgs_tok --transcript "$teks" --seed "$SEED" --device none --use_static_kv_cache 0 --temperature 0.3 --out_path "$KELUAR/higgs_${ACUAN}${SEED}_${kode}.wav")
  [ "$ACUAN" != "smart" ] && ARG+=(--ref_audio "$ACUAN")
  python examples/generation.py "${ARG[@]}" 2>&1 | tail -5
  echo "higgs $ACUAN $SEED $kode $(( $(date +%s) - mulai )) dtk"
done < /tmp/kalimat.tsv
