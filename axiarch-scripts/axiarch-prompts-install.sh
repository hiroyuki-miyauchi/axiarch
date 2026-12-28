#!/usr/bin/env bash
# Optional Claude Code command / Antigravity skill adapter. Runtime behavior is not agent-validated.
# Requires Python 3; reads installed canonical prompts in the target project.
set -euo pipefail

# Keep child Python paths and stdio UTF-8, independent of inherited locale settings.
# This affects this script and its children only; raw malformed input stays invalid.
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for arg in "$@"; do
  if [[ "$arg" == "--help" || "$arg" == "-h" ]]; then
    cat <<'USAGE'
Usage: bash axiarch-scripts/axiarch-prompts-install.sh [options]
  --target DIR   Adopter project (default: current directory)
  --lang LANG    ja|en|auto (default: detect installed AXIARCH.md)
  --agent NAME   claude|antigravity|all (default: claude)
                 claude      -> .claude/commands/axiarch-*.md
                 antigravity -> .agents/skills/axiarch-*/SKILL.md
                 all         -> both adapters
  --source DIR   Compatibility input; canonical prompts must already be in target
  --clean        Remove only unmodified generated commands/skills
  --dry-run      Preview without changing files

Optional .claude/commands and .agents/skills adapter; generation does not validate agent execution.
Requires Python 3. Custom, edited or legacy commands/skills are preserved for review.
USAGE
    exit 0
  fi
done
exec python3 "${SCRIPT_DIR}/axiarch_setup.py" prompts "$@"
