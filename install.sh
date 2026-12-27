#!/usr/bin/env bash
# Linux and macOS. Remove with: ./install.sh --uninstall
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$DATA/studybots"
DESKTOP="$DATA/applications/studybots.desktop"
BIN="$HOME/.local/bin/studybots"

if [ "$1" = "--uninstall" ]; then
  rm -rf "$DEST" "$DESKTOP" "$BIN" "$HOME/.studybots_tutorial_done"
  echo "Removed, including your lists and logins."
  exit 0
fi

python3 -c 'import tkinter, venv' 2>/dev/null || {
  echo "Install Python 3 with Tk first (Debian/Ubuntu: sudo apt install python3-tk python3-venv)."
  exit 1
}
mkdir -p "$DEST/memory" "$DEST/zeeguu" "$DEST/fluentu" "$DEST/kwt" "$(dirname "$BIN")"
cp "$SRC/main.py" "$SRC/tutorial.py" "$SRC/hubupdate.py" "$SRC/icon.png" "$DEST/"
cp -R "$SRC/memory/src" "$DEST/memory/"
cp -R "$SRC/zeeguu/src" "$DEST/zeeguu/"
cp -R "$SRC/fluentu/src" "$DEST/fluentu/"
cp -R "$SRC/kwt/src" "$DEST/kwt/"
python3 -m venv "$DEST/.venv"
"$DEST/.venv/bin/python" -m pip install --quiet selenium wordfreq
"$DEST/.venv/bin/python" "$DEST/main.py" --setup

printf '#!/usr/bin/env bash\nexec "%s" "%s" "$@"\n' "$DEST/.venv/bin/python" "$DEST/main.py" > "$BIN"
chmod +x "$BIN"
if [ "$(uname -s)" = "Linux" ]; then
  mkdir -p "$(dirname "$DESKTOP")"
  printf '[Desktop Entry]\nType=Application\nName=Study Bots\nExec="%s"\nIcon=%s\nCategories=Education;\n' "$BIN" "$DEST/icon.png" > "$DESKTOP"
fi
echo "Done. Run: $BIN"
