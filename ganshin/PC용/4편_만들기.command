#!/bin/bash
# 더블클릭하면 1편 완성 영상이 만들어진다. 다른 편은 이 파일을 복사해 이름의 숫자만 바꾸면 된다.
cd "$(dirname "$0")" || exit 1
EP="$(basename "$0" | tr -dc '0-9' | cut -c1)"; HERE="$PWD"; ENVD="$HOME/.ai-ganshin-env"
say_end() { echo; echo "$1"; [ -t 0 ] && read -r -p "엔터를 누르면 창이 닫힙니다."; exit "${2:-0}"; }
PY="$(command -v python3)" || say_end "파이썬이 없습니다. 터미널에 xcode-select --install 을 입력해 설치한 뒤 다시 더블클릭하세요." 1
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 9))' || say_end "파이썬 3.9 이상이 필요합니다. python.org 에서 새 버전을 설치하세요." 1
if [ ! -f "$ENVD/ok" ]; then
  echo "처음 한 번만 준비물을 설치합니다 (1~2분)..."
  "$PY" -m venv "$ENVD" && "$ENVD/bin/pip" install -q --upgrade pip && "$ENVD/bin/pip" install -q numpy pillow imageio-ffmpeg || say_end "설치에 실패했습니다. 인터넷 연결을 확인하고 다시 더블클릭하세요." 1
  ln -sf "$("$ENVD/bin/python" -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" "$ENVD/bin/ffmpeg"; touch "$ENVD/ok"
fi
export PATH="$ENVD/bin:$PATH" EP
CLIPS="$HERE/${EP}편/컷"; VOICE="$HERE/${EP}편/목소리_여기에"; OUT="$HERE/${EP}편/${EP}편_완성.mp4"
ls "$CLIPS"/*.mp4 >/dev/null 2>&1 || say_end "${EP}편 컷 영상이 없습니다: $CLIPS" 1
V=(); if [ -n "$(find "$VOICE" -maxdepth 1 -type f \( -iname '*.wav' -o -iname '*.mp3' -o -iname '*.m4a' -o -iname '*.aac' -o -iname '*.flac' \) | head -1)" ]; then V=("$VOICE"); echo "목소리를 넣어서 만듭니다."; else echo "목소리 파일이 없어서 임시 소리로 만듭니다."; fi
echo "만드는 중입니다. 몇 분 걸립니다..."
TOOL="$HERE/도구/blender/ganshin"; [ -d "$TOOL" ] || TOOL="$HERE/../../blender/ganshin"
cd "$TOOL" && "$ENVD/bin/python" v2_nreel.py "$CLIPS" "$OUT" ${V[@]+"${V[@]}"} || say_end "실패했습니다. 위에 나온 글을 그대로 클로드에게 보여 주세요." 1
[ "$(uname)" = Darwin ] && open "$OUT"
say_end "완성: $OUT"
