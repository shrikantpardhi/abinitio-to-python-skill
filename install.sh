#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/shrikantpardhi/abinitio-to-python-skill.git"
SKILL_NAME="abinitio-to-python"
TARGET="all"   # copilot | devin | antigravity | all
SCOPE="user"   # user | project

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="${2:-all}"; shift 2 ;;
    --scope)  SCOPE="${2:-user}"; shift 2 ;;
    -h|--help)
      echo "Usage: install.sh [--target copilot|devin|antigravity|all] [--scope user|project]"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

TMP_DIR=""
cleanup() { [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]] && rm -rf "$TMP_DIR"; }
trap cleanup EXIT

if [[ -d ".github/skills/${SKILL_NAME}" ]]; then
  SRC_ROOT="."
else
  TMP_DIR="$(mktemp -d)"
  git clone --depth 1 "$REPO_URL" "$TMP_DIR/repo" >/dev/null 2>&1
  SRC_ROOT="$TMP_DIR/repo"
fi

copy_skill() {
  local dest="$1"
  mkdir -p "$dest"
  if [[ "$(cd "${SRC_ROOT}/.github/skills/${SKILL_NAME}" && pwd)" == "$(cd "$dest" && pwd)" ]]; then
    echo "Skill already in place -> $dest"
    return
  fi
  cp -R "${SRC_ROOT}/.github/skills/${SKILL_NAME}/." "$dest/"
  echo "Installed skill -> $dest"
}

if [[ "$TARGET" == "copilot" || "$TARGET" == "all" ]]; then
  if [[ "$SCOPE" == "project" ]]; then
    copy_skill ".github/skills/${SKILL_NAME}"
  else
    copy_skill "${HOME}/.copilot/skills/${SKILL_NAME}"
  fi
fi

if [[ "$TARGET" == "devin" || "$TARGET" == "all" ]]; then
  if [[ "$SCOPE" == "project" ]]; then
    copy_skill ".agents/skills/${SKILL_NAME}"
    mkdir -p ".devin"
    cp "${SRC_ROOT}/.devin/abinitio-migration.md" ".devin/abinitio-migration.md"
  else
    copy_skill "${HOME}/.agents/skills/${SKILL_NAME}"
  fi
fi

if [[ "$TARGET" == "antigravity" || "$TARGET" == "all" ]]; then
  PLUGIN_DIR="${HOME}/.gemini/config/plugins/${SKILL_NAME}"
  mkdir -p "${PLUGIN_DIR}/rules" "${PLUGIN_DIR}/skills/${SKILL_NAME}"
  cp -R "${SRC_ROOT}/.github/skills/${SKILL_NAME}/." "${PLUGIN_DIR}/skills/${SKILL_NAME}/"
  cat > "${PLUGIN_DIR}/plugin.json" <<'EOF'
{
  "name": "abinitio-to-python",
  "displayName": "Ab Initio to Python Migration",
  "version": "1.0.0",
  "description": "Analyze Ab Initio artifacts (.ksh, .sh, .cfg, .dat, .graph, .mp, .xfr, .dml, .lkp), generate full migration documentation, redesign flows into YAML specs, and build Polars/PyArrow jobs for OpenShift & CI/CD."
}
EOF
  cp "${SRC_ROOT}/.github/copilot-instructions.md" "${PLUGIN_DIR}/rules/AGENTS.md"
  echo "Installed Antigravity plugin -> ${PLUGIN_DIR}"
fi

echo "Done! Restart or open a new agent session to use '${SKILL_NAME}'."
