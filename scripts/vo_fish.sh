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
# Semua keluaran ikut disimpan, supaya catatannya bisa dibaca dari cabang hasil-suara.
exec > >(tee -a "$KELUAR/catatan_seed_${SEEDS// /_}.txt") 2>&1
free -h; nproc
TEKS="$(grep -v '^#' "$AKAR/video/$VIDEO/naskah.txt" | sed '/^\s*$/d' | tr '\n' ' ' | sed 's/ *$//')"
echo "Teks: $TEKS"
cd "$FS"
python fish_speech/models/text2semantic/inference.py --help > /tmp/bantuan_t2s.txt 2>&1 || true
python fish_speech/models/dac/inference.py --help > /tmp/bantuan_dac.txt 2>&1 || true
cat /tmp/bantuan_t2s.txt /tmp/bantuan_dac.txt
ada() { grep -q -- "$2" "$1"; }
for s in $SEEDS; do
  rm -f codes_*.npy fake.wav
  touch /tmp/penanda_$s
  ARG=(--text "$TEKS")
  ada /tmp/bantuan_t2s.txt "--checkpoint-path" && ARG+=(--checkpoint-path checkpoints/s2-pro)
  ada /tmp/bantuan_t2s.txt "--device" && ARG+=(--device cpu)
  ada /tmp/bantuan_t2s.txt "--seed" && ARG+=(--seed "$s")
  mulai=$(date +%s)
  python fish_speech/models/text2semantic/inference.py "${ARG[@]}"
  KODE=$(find . -name 'codes_*.npy' -newer /tmp/penanda_$s -printf "%T@ %p\n" 2>/dev/null | sort -n | tail -1 | cut -d" " -f2- || true)
  echo "kode: $KODE"
  [ -n "$KODE" ] || { echo "file codes_*.npy tidak ditemukan"; find . -newer /tmp/penanda_$s -type f | head -50; exit 1; }
  DARG=(-i "$KODE")
  ada /tmp/bantuan_dac.txt "--checkpoint-path" && DARG+=(--checkpoint-path checkpoints/s2-pro/codec.pth)
  ada /tmp/bantuan_dac.txt "--device" && DARG+=(--device cpu)
  ada /tmp/bantuan_dac.txt "--output-path" && DARG+=(-o "$PWD/suara_seed$s.wav")
  python fish_speech/models/dac/inference.py "${DARG[@]}"
  HASIL=""
  [ -f "suara_seed$s.wav" ] && HASIL="suara_seed$s.wav"
  [ -n "$HASIL" ] || HASIL=$(find . -name '*.wav' -newer /tmp/penanda_$s -not -path './checkpoints/*' -printf "%T@ %p\n" 2>/dev/null | sort -n | tail -1 | cut -d" " -f2- || true)
  echo "wav: $HASIL"
  [ -n "$HASIL" ] || { echo "file wav tidak ditemukan"; find . -newer /tmp/penanda_$s -type f | head -50; exit 1; }
  cp "$HASIL" "$KELUAR/seed$s.wav"
  echo "seed $s selesai dalam $(( $(date +%s) - mulai )) detik"
done
ls -la "$KELUAR"
