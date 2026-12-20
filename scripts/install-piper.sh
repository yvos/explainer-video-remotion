#!/bin/sh
# Installs Piper (free, offline text-to-speech) and the Dutch test voices Alex and Pim.
# Usage: install-piper.sh <data-dir>
# Safe to run again: it skips what is already there.
set -eu

DATA="${1:-${CLAUDE_PLUGIN_DATA:-$HOME/.local/share/explainer-video-remotion}}"
PIPER="$DATA/piper"
VOICES="alex pim"

UV="$(command -v uv 2>/dev/null || true)"
[ -z "$UV" ] && [ -x "$HOME/.local/bin/uv" ] && UV="$HOME/.local/bin/uv"
if [ -z "$UV" ]; then
  echo "uv is missing. Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
  exit 2
fi

mkdir -p "$PIPER/voices"

# Python 3.12, not the newest Python: Piper's onnxruntime has no wheels for the newest versions yet.
if [ ! -x "$PIPER/.venv/bin/python" ]; then
  "$UV" venv --quiet --python 3.12 "$PIPER/.venv"
fi
if ! "$PIPER/.venv/bin/python" -c "import piper" 2>/dev/null; then
  "$UV" pip install --quiet --python "$PIPER/.venv/bin/python" piper-tts
fi

for V in $VOICES; do
  NAME="nl_NL-$V-medium"
  if [ ! -f "$PIPER/voices/$NAME.onnx" ]; then
    "$PIPER/.venv/bin/python" -m piper.download_voices --download-dir "$PIPER/voices" "$NAME"
  fi
done

echo "Piper ready in $PIPER (voices: $VOICES)"
