#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
py=${PYTHON:-python3}
if ! command -v "$py" >/dev/null || ! command -v gcc >/dev/null || ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null || ! command -v curl >/dev/null || ! "$py" -c 'import venv,ensurepip,ctypes; ctypes.CDLL("libcairo.so.2"); ctypes.CDLL("libsndfile.so.1")' 2>/dev/null; then
  command -v apt-get >/dev/null || { echo "Install Linux dependencies listed in film/STUDIO.md" >&2; exit 1; }
  admin=()
  if (( EUID != 0 )); then admin=(sudo); fi
  "${admin[@]}" apt-get update
  "${admin[@]}" apt-get install -y python3 python3-venv gcc libc6-dev ffmpeg libcairo2 libsndfile1 ca-certificates curl
fi
"$py" -c 'import sys; assert sys.version_info >= (3,10), "Use Python 3.12"'
ffmpeg -encoders 2>/dev/null | grep -w libx264 >/dev/null
"$py" -m venv .venv
source .venv/bin/activate
python -m pip install --disable-pip-version-check -r film/requirements.txt
models=${KOKORO_DIR:-$root/.models}
mkdir -p "$models"
models=$(cd "$models" && pwd)
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
fetch_model() (
  file=$models/$1
  if [[ -f "$file" ]]; then
    echo "$2  $file" | sha256sum -c - || { echo "Move mismatched $file aside and retry." >&2; exit 1; }
    exit 0
  fi
  tmp=$(mktemp "$models/.download.XXXXXX")
  trap 'rm -f "$tmp"' EXIT
  curl -fsSL --retry 3 --connect-timeout 30 "$base/$1" -o "$tmp"
  echo "$2  $tmp" | sha256sum -c -
  mv "$tmp" "$file"
)
fetch_model kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
fetch_model voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
python -m unittest discover -s film
python film/build.py 003 check
(
  scratch=$(mktemp -d)
  trap 'rm -rf "$scratch"' EXIT
  cp film/studio/policy.json "$scratch"
  cd "$scratch"
  mkdir vo
  echo '[{"text":"The Seraphim."}]' > lines.json
  python "$root/film/studio/voice.py" "$models"
  test -s vo/l0.wav
)
printf 'Ready. Run source .venv/bin/activate and python film/build.py 003 video --models %q\n' "$models"
