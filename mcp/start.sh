#!/bin/sh
# Starts the voiceover MCP server. It needs only the Python standard library.
# Prefers uv (also needed for Piper), so no system Python is required.
HERE="$(cd "$(dirname "$0")" && pwd)"
SERVER="$HERE/voiceover_server.py"

for UV in "$(command -v uv 2>/dev/null)" "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv" /opt/homebrew/bin/uv /usr/local/bin/uv; do
  if [ -n "$UV" ] && [ -x "$UV" ]; then
    exec "$UV" run --quiet --no-project --python 3.12 "$SERVER"
  fi
done

for PY in python3 /usr/bin/python3; do
  if command -v "$PY" >/dev/null 2>&1; then
    exec "$PY" "$SERVER"
  fi
done

echo "voiceover: neither uv nor python3 was found. Install uv: https://docs.astral.sh/uv/" >&2
exit 1
