#!/bin/bash
# Rebuilds the gitignored Phoneverse studio in a fresh container (safe to re-run: skips what exists).
#   bash phoneverse_3d_studio/tools/setup_studio.sh            # everything
#   bash phoneverse_3d_studio/tools/setup_studio.sh rbx        # only the Rocketbox characters + mocap clips
# What it makes (all gitignored):
#   phoneverse_3d_studio/.venv          Blender 5.0.1 as a Python module (bpy), pillow, numpy<2  -> render/*.py
#   phoneverse_3d_studio/.venv_kokoro   Kokoro TTS (torch CPU)                                   -> audio/make_audio.py
#   phoneverse_3d_studio/.venv_cb       Chatterbox TTS + faster-whisper                          -> audio/chatterbox_lines.py, check_lines.py
#   phoneverse_3d_studio/assets/rbx     Rocketbox characters (fbx + textures) and mocap clips    -> render/rig.py
# Network: needs download.pytorch.org + download-r2.pytorch.org allowed; run the voice scripts with
#   HF_HUB_DISABLE_XET=1 (the Xet CAS host is blocked; plain LFS via cdn-lfs.hf.co works).
# Add a new character with:  RBX_EXTRA="Female_Adult_05:facial Male_Adult_02:" bash .../setup_studio.sh rbx
set -e
export PATH="/root/.local/bin:$PATH"
ST="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ST"
ONLY="${1:-all}"

if [ "$ONLY" = all ]; then
  [ -x .venv/bin/python ] || uv venv -q -p 3.11 .venv
  uv pip install -q -p .venv "bpy==5.0.1" pillow "numpy<2"
  [ -x .venv_kokoro/bin/python ] || uv venv -q -p 3.12 .venv_kokoro
  uv pip install -q -p .venv_kokoro torch --index-url https://download.pytorch.org/whl/cpu
  uv pip install -q -p .venv_kokoro kokoro soundfile numpy scipy
  # Kokoro's phonemizer needs spaCy's English model; on its own it tries a pip install that fails in a uv venv
  uv pip install -q -p .venv_kokoro "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
  [ -x .venv_cb/bin/python ] || uv venv -q -p 3.11 .venv_cb
  uv pip install -q -p .venv_cb chatterbox-tts faster-whisper soundfile "setuptools<81"  # perth needs pkg_resources
  command -v ffmpeg > /dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
  # the sound-effect mixers (drafts/*/audio/sfx_*.py) run on the system python3
  python3 -c "import scipy, soundfile" 2> /dev/null || python3 -m pip install -q scipy soundfile
fi

# ---- Rocketbox (MIT licence): characters used by Parts 1-3. ":facial" = the version with face blendshapes (talking cast).
CHARS="Female_Adult_01:facial Female_Adult_15:facial Female_Adult_04:facial Male_Adult_03:facial Male_Adult_07:facial Male_Adult_18:facial Male_Adult_05:facial
       Female_Adult_02: Female_Adult_08: Female_Adult_12: Female_Adult_17: Male_Adult_01: Male_Adult_06: Male_Adult_09: Male_Adult_16: ${RBX_EXTRA:-}"
ANIMS="xy/f_walk_neutral xy/f_walk_neutral_01 xy/f_walk_stroll_01 xy/f_walk_fast_01 xy/m_walk_neutral xy/m_walk_cool_01 xy/m_walk_fast_01
       xy/m_walk_stroll_01 xy/m_run_fast_01 xy/m_run_neutral static/f_idle_nervous_01 static/f_idle_nervous_02 static/f_idle_breathe_01
       static/f_idle_neutral_01 static/f_idle_look_around_01 static/f_gestic_talk_excited_01 static/m_gestic_talk_excited_01
       static/m_idle_neutral_01 static/m_idle_breathe_01 static/m_idle_look_around_01 static/m_cell_phone_talk_01
       static/m_sit_chair_idle_neutral_01 xyz/f_gestic_talk_angry_02 xyz/f_idle_angry_02"
RAW=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master
LFS=https://media.githubusercontent.com/media/microsoft/Microsoft-Rocketbox/master
get() {   # get <repo path> <local file>: raw first, the LFS host if raw hands back a pointer file
  [ -s "$2" ] && return 0; mkdir -p "$(dirname "$2")"
  curl -sSfL -o "$2" "$RAW/$1" || true
  if [ ! -s "$2" ] || head -c 40 "$2" | grep -q "git-lfs"; then curl -sSfL -o "$2" "$LFS/$1"; fi
}
TREE=$(mktemp -d)   # blobless clone = file names only, so we know each character's texture names
git clone -q --filter=blob:none --no-checkout --depth 1 https://github.com/microsoft/Microsoft-Rocketbox "$TREE/rbx"
for A in $CHARS; do
  N=${A%%:*}; F=${A##*:}; T=$([ "$F" = facial ] && echo _facial || echo ""); D=Assets/Avatars/Adults/$N
  get "$D/Export/$N$T.fbx" "assets/rbx/$N/$N$T.fbx"
  for t in $(git -C "$TREE/rbx" ls-tree --name-only HEAD "$D/Textures/" | sed 's|.*/||'); do get "$D/Textures/$t" "assets/rbx/$N/tex/$t"; done
  echo "ok $N$T"
done
for a in $ANIMS; do d=${a%%/*}; n=${a##*/}; get "Assets/Animations/all_animations_max_motextr_$d/$n.max.fbx" "assets/rbx/anim/$n.fbx"; done
rm -rf "$TREE"
echo "studio ready: $(ls assets/rbx | wc -l) asset folders, $(ls assets/rbx/anim | wc -l) mocap clips"
