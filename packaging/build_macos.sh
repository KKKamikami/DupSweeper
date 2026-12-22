#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export HOMEBREW_NO_AUTO_UPDATE=1
export HOMEBREW_NO_INSTALL_CLEANUP=1
command -v brew >/dev/null || { echo 'Homebrew required for FFmpeg and FFprobe when building'; exit 1; }
command -v python3 >/dev/null || { echo 'Python 3.11+ required when building'; exit 1; }
command -v ffmpeg >/dev/null || brew install ffmpeg
command -v ffprobe >/dev/null || brew install ffmpeg
python3 -m pip install --disable-pip-version-check -r requirements-build.txt
python3 -m PyInstaller --noconfirm --clean --windowed --onedir \
  --name DupSweeper \
  --icon assets/dupsweeper.icns \
  --add-binary "$(command -v ffmpeg):." \
  --add-binary "$(command -v ffprobe):." \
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
