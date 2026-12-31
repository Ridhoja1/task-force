#!/usr/bin/env sh
# Zero-dependency POSIX installer for task-force (spec-ops C2 doctrine).
# Supports macOS and Linux across Antigravity (agy), Claude Code, Codex, OpenCode, and Cursor.
# For inspection-first installs, clone a pinned tag and run: sh install.sh --dry-run
set -eu

TARGET="auto"
TAG="v0.3.5"
HOME_DIR="${HOME}"
DRY_RUN=0
ASSUME_YES=0
UNINSTALL=0

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target|-t) TARGET="$2"; shift 2 ;;
    --tag) TAG="$2"; shift 2 ;;
    --home) HOME_DIR="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --yes|-y) ASSUME_YES=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    --help|-h)
      echo "Usage: sh install.sh [--target auto|all|agy|claude|codex|opencode|cursor] [--tag v0.3.5] [--dry-run] [--yes] [--uninstall]"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

dest_for() {
  case "$1" in
    agy)      echo "${HOME_DIR}/.gemini/config/plugins/task-force" ;;
    claude)   echo "${HOME_DIR}/.claude/skills/spec-ops" ;;
    codex)    echo "${HOME_DIR}/.codex/skills/spec-ops" ;;
    opencode) echo "${HOME_DIR}/.config/opencode/skills/spec-ops" ;;
    cursor)   echo "${HOME_DIR}/.cursor/skills/spec-ops" ;;
    *) echo "Unsupported target: $1" >&2; exit 2 ;;
  esac
}

detect_for() {
  case "$1" in
    agy)      echo "${HOME_DIR}/.gemini/config" ;;
    claude)   echo "${HOME_DIR}/.claude" ;;
    codex)    echo "${HOME_DIR}/.codex" ;;
    opencode) echo "${HOME_DIR}/.config/opencode" ;;
    cursor)   echo "${HOME_DIR}/.cursor" ;;
  esac
}

SELECTED=""
if [ "${TARGET}" = "all" ]; then
  SELECTED="agy claude codex opencode cursor"
elif [ "${TARGET}" = "auto" ]; then
  for k in agy claude codex opencode cursor; do
    if [ -d "$(detect_for "$k")" ]; then
      SELECTED="${SELECTED} ${k}"
    fi
  done
  if [ -z "${SELECTED}" ]; then
    SELECTED="agy"
  fi
else
  SELECTED="$(printf '%s' "${TARGET}" | tr ',' ' ')"
fi

ACTION="INSTALL"
[ "${UNINSTALL}" -eq 1 ] && ACTION="UNINSTALL"
DRY_LABEL=""
[ "${DRY_RUN}" -eq 1 ] && DRY_LABEL=" DRY-RUN"
echo "task-force ${TAG} (${ACTION}${DRY_LABEL})"
for k in ${SELECTED}; do
  echo "  [${k}] -> $(dest_for "$k")"
done

if [ "${DRY_RUN}" -eq 0 ] && [ "${ASSUME_YES}" -eq 0 ] && [ -t 0 ]; then
  printf "Proceed with these paths? [Y/n] "
  read -r ANS || ANS=""
  case "${ANS}" in
    ""|y|Y|yes|YES) ;;
    *) echo "Canceled. Zero files modified."; exit 0 ;;
  esac
fi

if [ "${UNINSTALL}" -eq 1 ]; then
  for k in ${SELECTED}; do
    DEST="$(dest_for "$k")"
    if [ -d "${DEST}" ]; then
      if [ "${DRY_RUN}" -eq 0 ]; then
        rm -rf "${DEST}"
        echo "  Removed: ${DEST}"
      else
        echo "  [DRY-RUN] Would remove: ${DEST}"
      fi
    else
      echo "  Already absent: ${DEST}"
    fi
  done
  exit 0
fi

TMP_DIR=""
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd || pwd)"
if [ -f "${SCRIPT_DIR}/plugin.json" ]; then
  SRC_ROOT="${SCRIPT_DIR}"
else
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${TMP_DIR}"' EXIT
  URL="https://github.com/Ridhoja1/task-force/archive/refs/tags/${TAG}.tar.gz"
  echo "[FETCH] Downloading pinned release ${TAG} from ${URL} ..."
  curl -fsSL "${URL}" -o "${TMP_DIR}/tf.tar.gz"
  tar -xzf "${TMP_DIR}/tf.tar.gz" -C "${TMP_DIR}"
  SRC_ROOT="$(find "${TMP_DIR}" -maxdepth 2 -name plugin.json -exec dirname {} \; | head -n 1)"
  if [ -z "${SRC_ROOT}" ]; then
    echo "Error: plugin.json not found in archive" >&2
    exit 1
  fi
fi

copy_file() {
  if [ "${DRY_RUN}" -eq 0 ]; then
    mkdir -p "$(dirname "$2")"
    cp "$1" "$2"
  fi
}

for k in ${SELECTED}; do
  DEST="$(dest_for "$k")"
  if [ "${k}" = "agy" ]; then
    for rel in plugin.json hooks.json .antigravity-plugin/marketplace.json rules/AGENTS.md \
               hooks/ipb_map.py hooks/bingo_watchdog.py hooks/roe_gate.py \
               assets/logo.svg assets/logo-light.svg assets/logo-dark.svg \
               agents/alpha.md agents/bravo.md agents/charlie.md agents/delta.md agents/echo.md \
               agents/foxtrot.md agents/golf.md agents/hotel.md agents/india.md agents/juliet.md; do
      [ -f "${SRC_ROOT}/${rel}" ] && copy_file "${SRC_ROOT}/${rel}" "${DEST}/${rel}"
    done
    if [ "${DRY_RUN}" -eq 0 ]; then
      mkdir -p "${DEST}/skills"
      cp -R "${SRC_ROOT}/skills/spec-ops" "${DEST}/skills/"
      find "${DEST}" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    fi
  else
    if [ "${DRY_RUN}" -eq 0 ]; then
      mkdir -p "$(dirname "${DEST}")"
      rm -rf "${DEST}"
      cp -R "${SRC_ROOT}/skills/spec-ops" "${DEST}"
      find "${DEST}" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    fi
  fi
  if [ "${DRY_RUN}" -eq 0 ]; then
    echo "  Installed -> ${DEST}"
  else
    echo "  [DRY-RUN] Would install -> ${DEST}"
  fi
done

if [ "${DRY_RUN}" -eq 0 ] && command -v agy >/dev/null 2>&1; then
  for k in ${SELECTED}; do
    if [ "${k}" = "agy" ]; then
      agy plugin validate --strict "$(dest_for agy)" >/dev/null 2>&1 && echo "  [OK] agy plugin validate --strict passed." || true
    fi
  done
fi
