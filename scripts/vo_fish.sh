#!/usr/bin/env bash
# Voice over dengan Fish Audio S2-Pro (fishaudio/fish-speech), dijalankan di GitHub Actions (CPU).
# Pakai: scripts/vo_fish.sh <video> <folder fish-speech> "<seed1 seed2 ...>"
# Seluruh naskah dibacakan sekali jalan supaya suaranya sama dari awal sampai akhir.
# Lisensi model Fish Audio: gratis hanya untuk pemakaian non-komersial.
set -euo pipefail
VIDEO="$1"; FS="$2"; SEEDS="${3:-1 2 3}"
AKAR="$(cd "$(dirname "$0")/.." && pwd)"
KELUAR="$AKAR/build/$VIDEO/vo/fish"
mkdir -p "$KELUAR"
TEKS="$(grep -v '^#' "$AKAR/video/$VIDEO/naskah.txt" | sed '/^\s*$/d' | tr '\n' ' ' | sed 's/ *$//')"
echo "Teks: $TEKS"
cd "$FS"
python fish_speech/models/text2semantic/inference.py --help > /tmp/bantuan_t2s.txt 2>&1 || true
python fish_speech/models/dac/inference.py --help > /tmp/bantuan_dac.txt 2>&1 || true
cat /tmp/bantuan_t2s.txt /tmp/bantuan_dac.txt
ada() { grep -q -- "$2" "$1"; }
for s in $SEEDS; do
  rm -f codes_*.npy fake.wav
  ARG=(--text "$TEKS")
  ada /tmp/bantuan_t2s.txt "--checkpoint-path" && ARG+=(--checkpoint-path checkpoints/s2-pro)
  ada /tmp/bantuan_t2s.txt "--device" && ARG+=(--device cpu)
  ada /tmp/bantuan_t2s.txt "--seed" && ARG+=(--seed "$s")
  mulai=$(date +%s)
  python fish_speech/models/text2semantic/inference.py "${ARG[@]}"
  KODE=$(ls -t codes_*.npy | head -1)
  DARG=(-i "$KODE")
  ada /tmp/bantuan_dac.txt "--checkpoint-path" && DARG+=(--checkpoint-path checkpoints/s2-pro/codec.pth)
  ada /tmp/bantuan_dac.txt "--device" && DARG+=(--device cpu)
  python fish_speech/models/dac/inference.py "${DARG[@]}"
  HASIL=$(ls -t fake.wav *.wav 2>/dev/null | head -1)
  cp "$HASIL" "$KELUAR/seed$s.wav"
  echo "seed $s selesai dalam $(( $(date +%s) - mulai )) detik"
done
ls -la "$KELUAR"
