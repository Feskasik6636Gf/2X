#!/usr/bin/env bash
# Richtet alles ein und prueft es. Mehrfach startbar. Danach: python3 = $TW_PY
set -u
HIER="$(cd "$(dirname "$0")" && pwd)"; PY="${TW_PY:-python3}"
PAKETE="opencv-python-headless scipy skia-python numba soundfile OpenEXR fonttools brotli faster-whisper"
sudo_() { if [ "$(id -u)" = 0 ]; then "$@"; elif command -v sudo >/dev/null; then sudo "$@"; else echo "Kein root: $*"; return 1; fi; }
command -v ffmpeg >/dev/null || { sudo_ apt-get update -qq; sudo_ apt-get install -y -qq ffmpeg; }
ldconfig -p 2>/dev/null | grep -q libEGL.so.1 && ldconfig -p | grep -q libOpenGL.so.0 || { sudo_ apt-get update -qq; sudo_ apt-get install -y -qq libegl1 libgl1 libopengl0 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1; }
probe() { "$1" - <<'P' 2>&1
import bpy, cv2, scipy, skia, numba, soundfile, OpenEXR, fontTools, faster_whisper
print('OK bpy', bpy.app.version_string)
P
}
if ! probe "$PY" | grep -q '^OK'; then
  if ! "$PY" -m pip install -q --break-system-packages bpy==5.3.1 $PAKETE 2>/tmp/tw_pip.log && ! "$PY" -m pip install -q bpy==5.3.1 $PAKETE 2>>/tmp/tw_pip.log; then
    echo "bpy passt nicht zu $($PY --version). Baue eigene Umgebung mit Python 3.13 ..."      # das Blender-Modul gibt es je Version nur fuer EIN Python
    "$PY" -m pip install -q --break-system-packages uv 2>/dev/null || "$PY" -m pip install -q uv
    V="${TW_VENV:-$HOME/.tintenwelt}"; "$PY" -m uv venv -q --python 3.13 "$V" && "$PY" -m uv pip install -q --python "$V/bin/python" bpy==5.3.1 $PAKETE && PY="$V/bin/python"
  fi
fi
R="$(probe "$PY")"; echo "$R" | tail -1
echo "$R" | grep -q '^OK' || { echo "FEHLER, siehe /tmp/tw_pip.log"; tail -5 /tmp/tw_pip.log 2>/dev/null; exit 1; }
cd "$HIER/.." && "$PY" - <<'P'
import sys; sys.path[:0] = ['engine', 'assets']
import numpy as np, puppe, bewegung, requisiten, einblendung, tiere, komposition
from bewegung import Spieler
q = Spieler(puppe.figur('teen'), 0, 0, 20); f, p, m, x, y, h = q.stand(1.)
im = puppe.bild(200, 260, lambda g: puppe.zeichne(g, f, p, m, 1., -1), '#cfc4b4', 60, cx=100, by=240).toarray(); assert im.std() > 20
print('OK Figuren')
P
[ "$PY" = python3 ] || echo "WICHTIG: ab jetzt statt python3 immer: $PY"
