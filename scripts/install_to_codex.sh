#!/usr/bin/env bash
# hybrid-cinema-video-skill v2.0 — Codex One-Click Installer & Environment Health Check
# Usage:
#   bash scripts/install_to_codex.sh              # Install/link into ~/.agents/skills + run 4-item check
#   bash scripts/install_to_codex.sh --check-only # Run 4-item environment health check only
set -euo pipefail

SKILL_NAME="hybrid-cinema-video-skill"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_BASE="${CODEX_SKILLS_DIR:-$HOME/.agents/skills}"
TARGET_DIR="${TARGET_BASE}/${SKILL_NAME}"
CHECK_ONLY=false

if [ "${1:-}" = "--check-only" ]; then
  CHECK_ONLY=true
fi

echo "============================================================"
echo "  Hybrid Cinema Video Skill v2.0 · Codex Setup & Health Check"
echo "============================================================"

if [ "$CHECK_ONLY" = false ]; then
  mkdir -p "$TARGET_BASE"
  if [ "$REPO_DIR" = "$TARGET_DIR" ]; then
    echo "[INSTALL] Already located in ${TARGET_DIR}"
  elif [ -L "$TARGET_DIR" ] || [ -d "$TARGET_DIR" ]; then
    rm -rf "$TARGET_DIR"
    ln -s "$REPO_DIR" "$TARGET_DIR"
    echo "[INSTALL] Linked ${REPO_DIR} -> ${TARGET_DIR}"
  else
    ln -s "$REPO_DIR" "$TARGET_DIR"
    echo "[INSTALL] Linked ${REPO_DIR} -> ${TARGET_DIR}"
  fi
fi

PASS=0
FAIL=0

check_ok() { echo "  [PASS] $1"; PASS=$((PASS + 1)); }
check_fail() { echo "  [MISS] $1 -> Fix: $2"; FAIL=$((FAIL + 1)); }

echo ""
echo "[CHECK] 4-Item Production Dependency Audit:"

# 1. Node.js >= 18
if command -v node >/dev/null 2>&1; then
  NODE_VER="$(node -v)"
  NODE_MAJOR="$(echo "$NODE_VER" | sed -E 's/^v([0-9]+).*/\1/')"
  if [ "${NODE_MAJOR:-0}" -ge 18 ]; then
    check_ok "Node.js ${NODE_VER} (>= 18)"
  else
    check_fail "Node.js ${NODE_VER} too old" "Install Node.js >= 18 LTS"
  fi
else
  check_fail "Node.js not found" "Install Node.js >= 18 LTS (e.g. brew install node)"
fi

# 2. Native Remotion chrome-headless-shell
HEADLESS_FOUND=""
for candidate in \
  "${REMOTION_HEADLESS_SHELL:-}" \
  "$HOME/.cache/remotion" \
  "$REPO_DIR/node_modules/.remotion/chrome-headless-shell" \
  "$(dirname "$REPO_DIR")/.remotion/chrome-headless-shell"; do
  if [ -n "$candidate" ] && [ -e "$candidate" ]; then
    HEADLESS_FOUND="$candidate"
    break
  fi
done
if [ -n "$HEADLESS_FOUND" ]; then
  check_ok "Remotion native chrome-headless-shell ready"
else
  check_fail "Remotion chrome-headless-shell not cached yet" "Run: npx remotion browser ensure"
fi

# 3. ffmpeg + Python 3 (numpy / cv2)
if command -v ffmpeg >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1; then
  FF_VER="$(ffmpeg -version 2>/dev/null | head -n 1 | awk '{print $3}')"
  PY_VER="$(python3 --version 2>/dev/null | awk '{print $2}')"
  if python3 -c "import numpy, cv2" >/dev/null 2>&1; then
    check_ok "ffmpeg ${FF_VER} + Python ${PY_VER} (numpy, opencv)"
  else
    check_fail "Python ${PY_VER} missing numpy or opencv-python" "Run: pip3 install numpy opencv-python"
  fi
else
  check_fail "ffmpeg or python3 missing" "Run: brew install ffmpeg python3"
fi

# 4. TTS Voice Environment Check (never prints any secret values)
TTS_OK=false
if [ -n "${VOLC_ARK_API_KEY:-}" ] || [ -n "${FISH_API_KEY:-}" ] || [ -n "${TTS_API_KEY:-}" ]; then
  TTS_OK=true
elif [ -f "${TTS_ENV_FILE:-.env}" ] && grep -qE "^(VOLC_ARK_API_KEY|FISH_API_KEY|TTS_API_KEY)=.+" "${TTS_ENV_FILE:-.env}"; then
  TTS_OK=true
fi
if [ "$TTS_OK" = true ]; then
  check_ok "TTS voice API environment variable configured"
else
  check_ok "TTS env not exported in shell (set VOLC_ARK_API_KEY or pass --env-file before voicing)"
fi

echo ""
echo "Summary: ${PASS}/4 checks ready, ${FAIL} action(s) needed."
if [ "$CHECK_ONLY" = false ]; then
  echo "Restart your Codex session to auto-discover '${SKILL_NAME}'."
fi
exit $((FAIL > 0 ? 1 : 0))
