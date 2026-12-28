#!/usr/bin/env bash
# =============================================================================
# Axiarch Diff Guard (PostToolUse / PostInvocation hook)
# https://github.com/hiroyuki-miyauchi/axiarch
#
# Measures the current git diff after file-editing tools run. When the working
# tree becomes larger than the configured threshold, the hook can warn the agent
# or request a pause through the runtime. It cannot undo an edit already applied.
#
# Hook contract:
#   - Claude/Codex (PostToolUse): additionalContext (exit 0) or decision:block (exit 2)
#   - Antigravity (PostToolUse + PostInvocation): PostToolUse returns {} while
#     staging a session notice; PostInvocation emits injectSteps (exit 0, with
#     terminationBehavior:"terminate" in block mode)
#
# Environment:
#   AXIARCH_DIFF_GUARD_MODE=warn|block|off   default: warn
#   AXIARCH_DIFF_GUARD_MAX_LINES=400         added + deleted lines
#   AXIARCH_DIFF_GUARD_MAX_FILES=20          changed + untracked files
#   AXIARCH_DIFF_GUARD_INCLUDE_UNTRACKED=1   include untracked file counts
#   AXIARCH_DIFF_GUARD_ALLOW=1               bypass once for intentional bulk work
# =============================================================================

set -uo pipefail

# Keep child Python paths and stdio UTF-8, independent of inherited locale settings.
# This affects this script and its children only; raw malformed input stays invalid.
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
# Never inherit internal bridge variables from caller environments.
unset AXIARCH_DIFF_CLEAR_NOTICE AXIARCH_DIFF_INPUT_ERROR AXIARCH_DIFF_HOOK_FORMAT \
  AXIARCH_DIFF_HOOK_EVENT AXIARCH_DIFF_HOOK_SESSION AXIARCH_DIFF_SESSION_INVALID \
  AXIARCH_DIFF_STEP_IDX AXIARCH_DIFF_INITIAL_NUM_STEPS

MODE="${AXIARCH_DIFF_GUARD_MODE:-warn}"
if [[ "${MODE}" == "off" || "${AXIARCH_DIFF_GUARD_ALLOW:-}" == "1" ]]; then
  if [[ "${AXIARCH_HOOK_AGENT:-}" == "antigravity" ]]; then
    printf '{}\n'
  fi
  exit 0
fi

SCRIPT_DIR_RAW="$(dirname "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "${SCRIPT_DIR_RAW}" && pwd)"
if ! command -v python3 >/dev/null 2>&1 \
  || [[ -L "${SCRIPT_DIR_RAW}" ]] \
  || [[ ! -f "${SCRIPT_DIR}/axiarch_diff.py" || -L "${SCRIPT_DIR}/axiarch_diff.py" ]] \
  || [[ ! -f "${SCRIPT_DIR}/axiarch_hook.py" || -L "${SCRIPT_DIR}/axiarch_hook.py" ]] \
  || [[ ! -f "${SCRIPT_DIR}/axiarch_state.py" || -L "${SCRIPT_DIR}/axiarch_state.py" ]]; then
  REASON='[DIFF GUARD UNASSESSED] Python 3 / axiarch-scripts/axiarch_diff.py unavailable. 差分は未確認です。'
  if [[ "${AXIARCH_HOOK_AGENT:-}" == "antigravity" ]]; then
    RAW_INPUT=""
    if [[ ! -t 0 ]]; then
      RAW_INPUT=$(head -c 65536 2>/dev/null || true)
    fi
    POST_INV_RE='"hookEventName"[[:space:]]*:[[:space:]]*"PostInvocation"'
    TOOL_CALL_RE='"toolCall"[[:space:]]*:'
    if [[ "${AXIARCH_HOOK_EVENT:-}" == "PostInvocation" || ( -z "${AXIARCH_HOOK_EVENT:-}" && "${RAW_INPUT}" =~ ${POST_INV_RE} && ! "${RAW_INPUT}" =~ ${TOOL_CALL_RE} ) ]]; then
      if [[ "${MODE}" == "block" ]]; then
        printf '{"injectSteps":[{"systemMessage":{"systemMessage":"%s"}},{"errorMessage":{"userMessage":"%s"}}],"terminationBehavior":"terminate"}\n' "${REASON}" "${REASON}"
      else
        printf '{"injectSteps":[{"systemMessage":{"systemMessage":"%s"}}]}\n' "${REASON}"
      fi
    else
      printf '{}\n'
    fi
    printf '[axiarch:diff-guard] %s\n' "${REASON}" >&2
    exit 0
  fi
  if [[ "${MODE}" == "block" ]]; then
    printf '{"decision":"block","reason":"%s"}\n' "${REASON}"
    exit 2
  fi
  printf '{"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":"%s"}}\n' "${REASON}"
  exit 0
fi
# Read the active checkout from the event: Claude's project environment can
# still point to its starting checkout after entering a worktree.
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(dirname "$SCRIPT_DIR")}"
INPUT=""
if [[ ! -t 0 ]]; then
  if ! INPUT=$(python3 "$SCRIPT_DIR/axiarch_hook.py" normalize); then
    export AXIARCH_DIFF_INPUT_ERROR=1
    export AXIARCH_DIFF_SESSION_INVALID=1
  fi
fi
HOOK_FORMAT="claude"
if [[ "${AXIARCH_HOOK_AGENT:-}" == "antigravity" ]]; then
  HOOK_FORMAT="antigravity"
fi
if [[ -n "${AXIARCH_HOOK_EVENT:-}" ]]; then
  export AXIARCH_DIFF_HOOK_EVENT="${AXIARCH_HOOK_EVENT}"
fi
if [[ -z "${AXIARCH_DIFF_INPUT_ERROR:-}" ]]; then
  if DETECTED_FORMAT=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" detect-format 2>/dev/null); then
    HOOK_FORMAT="$DETECTED_FORMAT"
  else
    export AXIARCH_DIFF_INPUT_ERROR=1
  fi
  if EVENT_NAME=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" event-name 2>/dev/null); then
    if [[ -n "$EVENT_NAME" ]]; then
      if [[ -n "${AXIARCH_HOOK_EVENT:-}" && "${AXIARCH_HOOK_EVENT}" != "$EVENT_NAME" ]]; then
        export AXIARCH_DIFF_INPUT_ERROR=1
      else
        export AXIARCH_DIFF_HOOK_EVENT="$EVENT_NAME"
      fi
    fi
  else
    export AXIARCH_DIFF_INPUT_ERROR=1
  fi
  if SESSION_ID=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" session 2>/dev/null); then
    export AXIARCH_DIFF_HOOK_SESSION="$SESSION_ID"
  else
    export AXIARCH_DIFF_INPUT_ERROR=1
    export AXIARCH_DIFF_SESSION_INVALID=1
  fi
  if STEP_IDX=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" step-idx 2>/dev/null); then
    export AXIARCH_DIFF_STEP_IDX="$STEP_IDX"
  else
    export AXIARCH_DIFF_INPUT_ERROR=1
  fi
  if INITIAL_STEPS=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" initial-num-steps 2>/dev/null); then
    export AXIARCH_DIFF_INITIAL_NUM_STEPS="$INITIAL_STEPS"
  else
    export AXIARCH_DIFF_INPUT_ERROR=1
  fi
fi
export AXIARCH_DIFF_HOOK_FORMAT="$HOOK_FORMAT"
if ACTIVE_PROJECT=$(printf '%s' "$INPUT" | python3 "$SCRIPT_DIR/axiarch_hook.py" project --project "$PROJECT_DIR"); then
  export CLAUDE_PROJECT_DIR="${ACTIVE_PROJECT%.}"
else
  export AXIARCH_DIFF_INPUT_ERROR=1
fi
exec python3 "${SCRIPT_DIR}/axiarch_diff.py"
