#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export HOMEBREW_NO_AUTO_UPDATE=1
export HOMEBREW_NO_INSTALL_CLEANUP=1
command -v python3 >/dev/null || { echo 'Python 3.11+ required when building'; exit 1; }

ARCH="$(uname -m)"
echo "Building DupSweeper for macOS ($ARCH)"

BIN_DIR="$(pwd)/build-tools-mac"
mkdir -p "$BIN_DIR"

fetch_static_ffmpeg() {
  echo "Fetching prebuilt static FFmpeg/FFprobe via static-ffmpeg (PyPI)..."
  python3 -m pip install --disable-pip-version-check -q static-ffmpeg
  local paths
  paths="$(python3 -c "import contextlib, sys, static_ffmpeg.run as r
with contextlib.redirect_stdout(sys.stderr):
    f, p = r.get_or_fetch_platform_executables_else_raise()
print(f)
print(p)")"
  FFMPEG_BIN="$(printf '%s\n' "$paths" | sed -n '1p')"
  FFPROBE_BIN="$(printf '%s\n' "$paths" | sed -n '2p')"
  chmod +x "$FFMPEG_BIN" "$FFPROBE_BIN"
}

if command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; then
  FFMPEG_BIN="$(command -v ffmpeg)"
  FFPROBE_BIN="$(command -v ffprobe)"
elif [ "$ARCH" = "x86_64" ]; then
  # Avoid Homebrew compiling FFmpeg from source on Intel runners (can exceed 25m).
  fetch_static_ffmpeg
else
  command -v brew >/dev/null || { echo 'Homebrew required for FFmpeg and FFprobe when building on Apple Silicon'; exit 1; }
  brew install ffmpeg
  FFMPEG_BIN="$(command -v ffmpeg)"
  FFPROBE_BIN="$(command -v ffprobe)"
fi

echo "Using ffmpeg:  $FFMPEG_BIN"
echo "Using ffprobe: $FFPROBE_BIN"
"$FFMPEG_BIN" -version | head -n 1 || true

python3 -m pip install --disable-pip-version-check -r requirements-build.txt
python3 -m PyInstaller --noconfirm --clean --windowed --onedir \
  --name DupSweeper \
  --icon assets/dupsweeper.icns \
  --add-binary "${FFMPEG_BIN}:." \
  --add-binary "${FFPROBE_BIN}:." \
  --collect-all PIL \
  --hidden-import dupsweeper_engine \
  --hidden-import dupsweeper_history \
  --hidden-import dupsweeper_i18n \
  --hidden-import dupsweeper_en \
  --hidden-import dupsweeper_glass \
  dupsweeper.py
test -x dist/DupSweeper.app/Contents/MacOS/DupSweeper || { echo 'Build failed: missing DupSweeper executable'; exit 1; }
codesign --force --deep --sign - dist/DupSweeper.app
# Keep the .app resource fork/permissions intact in a portable ZIP.
mkdir -p release
rm -f release/DupSweeper_macOS.zip
ditto -c -k --sequesterRsrc --keepParent dist/DupSweeper.app release/DupSweeper_macOS.zip
echo 'Done: release/DupSweeper_macOS.zip'
