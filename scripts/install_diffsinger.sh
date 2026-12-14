#!/usr/bin/env bash
# Install local DiffSinger ONNX Chinese singing voice synthesis environment for Re:changge.
#
# Usage:
#   sh scripts/install_diffsinger.sh
#   sh scripts/install_diffsinger.sh --voicebank-zip /path/to/zh_diffsinger_vb.zip
#   sh scripts/install_diffsinger.sh --hf-repo <org/repo> --voicebank-name <name>

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="${VENV_DIR:-${REPO_ROOT}/venv}"
DIFFSINGER_HOME="${DIFFSINGER_HOME:-${HOME}/.local/share/diffsinger}"
SITE_REQ_FILE="${REPO_ROOT}/requirements.txt"
REQ_FILE="${REPO_ROOT}/requirements-svs.txt"

VOICEBANK_ZIP=""
HF_REPO=""
VOICEBANK_NAME=""
PYTHON_BIN=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --venv)
      VENV_DIR="$2"
      shift 2
      ;;
    --python)
      PYTHON_BIN="$2"
      shift 2
      ;;
    --voicebank-zip)
      VOICEBANK_ZIP="$2"
      shift 2
      ;;
    --hf-repo)
      HF_REPO="$2"
      shift 2
      ;;
    --voicebank-name)
      VOICEBANK_NAME="$2"
      shift 2
      ;;
    -h|--help)
      sed -n '2,9p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

# 1. Pick a Python interpreter with prebuilt onnxruntime wheels (cp311–cp314)
if [ -z "$PYTHON_BIN" ]; then
  for candidate in python3.14 python3.13 python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  done
fi

if [ -z "$PYTHON_BIN" ]; then
  echo "Error: Python 3.11–3.14 not found (onnxruntime does not yet provide cp315 wheels)." >&2
  echo "Please install Python 3.13 or 3.14 (e.g. brew install python@3.13)." >&2
  exit 1
fi

echo "==> [1/4] Using shared virtualenv: ${VENV_DIR}"

NEEDS_RECREATE=0
if [ -d "${VENV_DIR}" ]; then
  VENV_PY_VER="$("${VENV_DIR}/bin/python" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || echo "")"
  case "${VENV_PY_VER}" in
    3.11|3.12|3.13|3.14)
      echo "    Reusing existing venv (Python ${VENV_PY_VER})"
      ;;
    *)
      echo "    Existing venv uses Python ${VENV_PY_VER:-unknown} (no onnxruntime wheel); recreating with ${PYTHON_BIN}..."
      rm -rf "${VENV_DIR}"
      NEEDS_RECREATE=1
      ;;
  esac
else
  NEEDS_RECREATE=1
fi

if [ "${NEEDS_RECREATE}" -eq 1 ]; then
  echo "    Creating venv with ${PYTHON_BIN} ($("${PYTHON_BIN}" --version))"
  if command -v uv >/dev/null 2>&1; then
    uv venv "${VENV_DIR}" --python "${PYTHON_BIN}"
  else
    "${PYTHON_BIN}" -m venv "${VENV_DIR}"
  fi
fi

echo "==> [2/4] Installing site & DiffSinger ONNX dependencies into ${VENV_DIR}..."
if command -v uv >/dev/null 2>&1; then
  uv pip install --python "${VENV_DIR}/bin/python" -r "${SITE_REQ_FILE}" -r "${REQ_FILE}"
else
  "${VENV_DIR}/bin/python" -m pip install --upgrade pip
  "${VENV_DIR}/bin/python" -m pip install -r "${SITE_REQ_FILE}" -r "${REQ_FILE}"
fi

echo "==> [3/4] Preparing local model directories under ${DIFFSINGER_HOME}"
mkdir -p "${DIFFSINGER_HOME}/voicebanks" "${DIFFSINGER_HOME}/vocoders"

if [ -n "${VOICEBANK_ZIP}" ]; then
  vb_name="${VOICEBANK_NAME:-$(basename "${VOICEBANK_ZIP}" .zip)}"
  target_dir="${DIFFSINGER_HOME}/voicebanks/${vb_name}"
  mkdir -p "${target_dir}"
  if [[ "${VOICEBANK_ZIP}" =~ ^https?:// ]]; then
    tmp_zip="$(mktemp -t diffsinger_vb.XXXXXX.zip)"
    echo "    Downloading voicebank from ${VOICEBANK_ZIP}..."
    curl -fL "${VOICEBANK_ZIP}" -o "${tmp_zip}"
    unzip -o -q "${tmp_zip}" -d "${target_dir}"
    rm -f "${tmp_zip}"
  else
    echo "    Extracting ${VOICEBANK_ZIP} -> ${target_dir}"
    unzip -o -q "${VOICEBANK_ZIP}" -d "${target_dir}"
  fi
  echo "    Installed voicebank: ${target_dir}"
fi

if [ -n "${HF_REPO}" ]; then
  vb_name="${VOICEBANK_NAME:-$(basename "${HF_REPO}")}"
  target_dir="${DIFFSINGER_HOME}/voicebanks/${vb_name}"
  echo "    Downloading Hugging Face repo ${HF_REPO} -> ${target_dir}"
  "${VENV_DIR}/bin/python" -c "
from huggingface_hub import snapshot_download
snapshot_download(repo_id='${HF_REPO}', local_dir='${target_dir}')
"
  echo "    Installed HF voicebank: ${target_dir}"
fi

echo "==> [4/4] Verifying runtime environment..."
"${VENV_DIR}/bin/python" -c "
import onnxruntime as ort
import pypinyin
import soundfile
import yaml

print('  onnxruntime:', ort.__version__)
print('  providers:  ', ort.get_available_providers())
print('  pypinyin:   ', pypinyin.__version__, '-> 美哉中華 =', ' '.join(pypinyin.lazy_pinyin('美哉中華')))
"

for tool in tmd ffmpeg; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "  ${tool}:        $(command -v "$tool")"
  else
    echo "  WARNING: '${tool}' not found in PATH."
  fi
done

cat <<EOF

Done! DiffSinger ONNX Python environment is ready.

Next steps to install a Chinese voicebank & vocoder (if not passed above):
  1. Vocoder (NSF-HiFiGAN ONNX):
     https://github.com/openvpi/vocoders/releases
     Extract into: ${DIFFSINGER_HOME}/vocoders/
  2. OpenUtau-compatible Chinese DiffSinger ONNX voicebank (.zip):
     Re-run with:
       sh scripts/install_diffsinger.sh --voicebank-zip /path/to/voicebank.zip
     Or from Hugging Face:
       sh scripts/install_diffsinger.sh --hf-repo <org/repo> --voicebank-name <name>

Activate environment manually if needed:
  source "${VENV_DIR}/bin/activate"
EOF
