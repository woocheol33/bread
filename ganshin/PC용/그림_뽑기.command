#!/bin/bash
# 더블클릭하면 아직 안 뽑은 그림을 뽑거나, 고화질로 다시 뽑는다. 애플 실리콘(M1 이상) 맥, macOS 13 이상.
cd "$(dirname "$0")" || exit 1
HERE="$PWD"; BASE="$HOME/.ai-ganshin-env"; ENVD="$HOME/.ai-ganshin-blender"; TOOL="$HERE/도구/blender/ganshin"; [ -d "$TOOL" ] || TOOL="$HERE/../../blender/ganshin"
say_end() { echo; echo "$1"; [ -t 0 ] && read -r -p "엔터를 누르면 창이 닫힙니다."; exit "${2:-0}"; }
EP="$1"; Q="$2"
[ -n "$EP" ] || read -r -p "몇 편을 뽑을까요? (1~4, 그냥 엔터 = 3): " EP; EP="${EP:-3}"
case "$EP" in 1|2|3|4) ;; *) say_end "1, 2, 3, 4 중에서 골라 주세요." 1;; esac
[ -n "$Q" ] || read -r -p "1 = 빠진 그림만 뽑기, 2 = 전부 고화질로 다시 뽑기(아주 오래 걸림) (그냥 엔터 = 1): " Q
if [ "$Q" = 2 ]; then Q=hq; else Q=; fi
if [ "$(uname)" = Darwin ]; then
  [ "$(uname -m)" = arm64 ] || say_end "이 기능은 애플 실리콘(M1 이상) 맥에서만 됩니다. 목소리 넣기는 인텔 맥에서도 됩니다." 1
  [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 13 ] || say_end "macOS 13 이상이 필요합니다." 1
fi
PY="$(command -v python3)" || say_end "파이썬이 없습니다. 터미널에 xcode-select --install 을 입력해 설치한 뒤 다시 더블클릭하세요." 1
if [ ! -f "$ENVD/ok" ]; then
  echo "처음 한 번만 블렌더를 설치합니다 (약 300MB, 몇 분)..."
  { [ -x "$BASE/bin/python" ] || "$PY" -m venv "$BASE"; } && "$BASE/bin/python" -m pip install -q uv && "$BASE/bin/python" -m uv venv -q --clear --python 3.13 "$ENVD" && "$BASE/bin/python" -m uv pip install -q --python "$ENVD/bin/python" bpy==5.3.1 numpy pillow imageio-ffmpeg || say_end "설치에 실패했습니다. 인터넷 연결을 확인하고 다시 더블클릭하세요." 1
  ln -sf "$("$ENVD/bin/python" -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" "$ENVD/bin/ffmpeg"; touch "$ENVD/ok"
fi
export PATH="$ENVD/bin:$PATH"; AWAKE=; command -v caffeinate >/dev/null && AWAKE="caffeinate -i"
echo "그림을 뽑습니다. 창을 닫거나 꺼도 다음에 이어서 합니다. 충전기를 꽂고 뚜껑은 열어 두세요."
$AWAKE "$ENVD/bin/python" "$TOOL/render_local.py" "$EP" "$HERE/${EP}편" $Q || say_end "끝까지 못 했습니다. 위에 나온 글을 확인해 주세요." 1
say_end "이제 ${EP}편_만들기.command 를 더블클릭하세요."
