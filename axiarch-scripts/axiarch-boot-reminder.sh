#!/usr/bin/env bash
# =============================================================================
# Axiarch Boot Reminder Hook (UserPromptSubmit / additionalContext emitter)
# https://github.com/hiroyuki-miyauchi/axiarch
#
# Outputs a JSON payload conforming to Claude Code's hookSpecificOutput.additionalContext
# spec (https://code.claude.com/docs/en/hooks). The reminder is injected directly
# into Claude's context instead of being splashed in transcript / Plan-mode UI.
#
# Beyond the static AXIARCH BOOT message, this script performs lightweight
# project-state checks and APPENDS violation flags to the reminder when found,
# enabling the AI to self-correct on the next turn (warning, not hard-block).
#
#   Check A  task.md missing load history                       → flag appended
#   Check B  core/010_project_lessons_log.md domain ≥3 unsorted  → flag appended
#   Check C  core/010 lesson dated >180 days (stale)            → flag appended (v1.6.0+)
#   Check D  Task boundary detection — current prompt domain    → flag + TTL bypass (v1.8.0+)
#            ≠ domains in process docs (task.md / implementation_plan.md / walkthrough.md)
#
# v1.6.0+ TWO-STAGE OUTPUT (token-cost optimisation):
#   - First fire (or after TTL expires)            → FULL reminder + timestamp
#   - Subsequent fires within TTL + no violations  → SHORT-CIRCUIT [AXIARCH REMINDER]
#   - Any violation detected (A/B/C/D)             → forced FULL reminder (TTL ignored)
#
# v1.8.0+ TASK BOUNDARY DETECTION (Check D):
#   - Reads current user prompt from stdin (Claude Code passes JSON payload)
#   - Extracts domain keywords (security/architecture/ui_design/api/performance/etc.)
#   - Compares against the AXIARCH current-task mandatory trio (task.md / implementation_plan.md
#     / walkthrough.md) — shared keyword matching, not just the load-history table
#   - On mismatch: LOAD REVIEW + force full reminder (override TTL short-circuit)
#   - Addresses the "AI judges 'same session, no re-load needed' and misses a relevant rule" issue
#     identified by adopter feedback. Provides a heuristic scope-change hint, not proof of a violation.
#   - Reading all 3 process docs avoids false positives where the plan / walkthrough
#     already contains the prompt's domain context (these files are kept
#     up-to-date by the AI; trusting all 3 mirrors the AI's actual working state).
#
#   TTL: ${AXIARCH_REMINDER_TTL_SECONDS:-1800}  (default 30 min, 0 disables short-circuit)
#   State file: ${TMPDIR:-/tmp}/axiarch-reminder-{project_hash}.timestamp
#   Stale lesson threshold: ${AXIARCH_LESSON_STALE_DAYS:-180}  (0 disables Check C)
#   Task boundary detection: ${AXIARCH_TASK_BOUNDARY_DETECT:-1}  (0 disables Check D)
#
#   Shorter repeated context; total-token savings depend on the actual workload.
#
# Python 3 and the distributed axiarch_hook.py / axiarch_scope.py helpers are required; no jq needed.
# =============================================================================

set -uo pipefail

# Keep child Python paths and stdio UTF-8, independent of inherited locale settings.
# This affects this script and its children only; raw malformed input stays invalid.
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8

# -----------------------------------------------------------------------------
# Read hook input from stdin (Claude Code passes JSON payload for UserPromptSubmit)
# Format (per https://code.claude.com/docs/en/hooks):
#   {"prompt": "...", "session_id": "...", "transcript_path": "...", "cwd": "..."}
# Read the supplied pipe through EOF; interactive stdin is left untouched.
# -----------------------------------------------------------------------------
INPUT=""
INPUT_WARNING=""

# Pin helper paths to the invoking project's scripts directory so a payload
# switching PROJECT_DIR to another checkout cannot execute untrusted scripts
# there, while preserving missing-helper detection for the invoking project.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-}"
if [[ -z "${PROJECT_DIR}" || ! -d "${PROJECT_DIR}" ]]; then
  PROJECT_DIR="$(dirname "${SCRIPT_DIR}")"
fi
TRUSTED_SCRIPTS_DIR="${PROJECT_DIR}/axiarch-scripts"
HOOK_HELPER="${TRUSTED_SCRIPTS_DIR}/axiarch_hook.py"
OUTPUT_FORMAT="claude"
if [[ "${AXIARCH_HOOK_AGENT:-}" == "antigravity" ]]; then
  OUTPUT_FORMAT="antigravity"
fi
if ! command -v python3 >/dev/null 2>&1 \
  || [[ ! -d "$TRUSTED_SCRIPTS_DIR" || -L "$TRUSTED_SCRIPTS_DIR" ]] \
  || [[ ! -f "$HOOK_HELPER" || -L "$HOOK_HELPER" ]] \
  || [[ ! -f "${TRUSTED_SCRIPTS_DIR}/axiarch_state.py" || -L "${TRUSTED_SCRIPTS_DIR}/axiarch_state.py" ]]; then
  if [[ "$OUTPUT_FORMAT" == "antigravity" ]]; then
    printf '%s\n' '{"injectSteps":[{"systemMessage":{"systemMessage":"[HOOK INPUT WARNING] Python 3 or Axiarch helpers unavailable; state was not inspected. / Python 3または補助ファイルがないため状態を検査していません。"}}]}'
  else
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"[HOOK INPUT WARNING] Python 3 or Axiarch helpers unavailable; state was not inspected. / Python 3または補助ファイルがないため状態を検査していません。"}}'
  fi
  exit 0
fi
if [[ ! -t 0 ]] && ! INPUT=$(python3 "$HOOK_HELPER" normalize); then
  INPUT_WARNING=" [HOOK INPUT WARNING] Invalid raw JSON; input was not inspected. / 不正なJSON入力は検査できていません。"
fi
if [[ -z "$INPUT_WARNING" ]]; then
  if DETECTED_FORMAT=$(printf '%s' "$INPUT" | python3 "$HOOK_HELPER" detect-format); then
    OUTPUT_FORMAT="$DETECTED_FORMAT"
  else
    INPUT_WARNING=" [HOOK INPUT WARNING] Invalid or conflicting hook payload format; input was not inspected. / フック入力形式が不正または競合しているため検査していません。"
  fi
  if [[ -z "$INPUT_WARNING" && "$OUTPUT_FORMAT" == "antigravity" ]]; then
    if GATE_DECISION=$(printf '%s' "$INPUT" | python3 "$HOOK_HELPER" invocation-gate); then
      if [[ "$GATE_DECISION" == "skip" ]]; then
        printf '{}\n'
        exit 0
      fi
    else
      INPUT_WARNING=" [HOOK INPUT WARNING] Invalid Antigravity invocationNum; full reminder emitted. / invocationNumが不正なため完全な補足を表示します。"
    fi
  fi
  if [[ -z "$INPUT_WARNING" ]]; then
    if ACTIVE_PROJECT=$(printf '%s' "$INPUT" | python3 "$HOOK_HELPER" project --project "$PROJECT_DIR"); then
      PROJECT_DIR="${ACTIVE_PROJECT%.}"
    else
      if ! printf '%s\n' '[HOOK INPUT WARNING] Working project unresolved; no other checkout was inspected. / 作業先を特定できず、別の作業コピーは検査していません。' |
        python3 "$HOOK_HELPER" emit --event UserPromptSubmit --format "$OUTPUT_FORMAT"; then
        if [[ "$OUTPUT_FORMAT" == "antigravity" ]]; then
          printf '%s\n' '{"injectSteps":[{"systemMessage":{"systemMessage":"[HOOK INPUT WARNING] Working project unresolved; no other checkout was inspected. / 作業先を特定できず、別の作業コピーは検査していません。"}}]}'
        else
          printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"[HOOK INPUT WARNING] Working project unresolved; no other checkout was inspected. / 作業先を特定できず、別の作業コピーは検査していません。"}}'
        fi
      fi
      exit 0
    fi
  fi
fi

# -----------------------------------------------------------------------------
# Static base reminder (bilingual; kept in this script, referenced from
# the configured hooks in .claude/settings.json or .codex/hooks.json before externalization)
# -----------------------------------------------------------------------------
read -r -d '' CORE_REMINDER <<'EOF' || true
[AXIARCH BOOT] This project uses Axiarch governance; this hook supplies a reminder, not proof of reading. Before non-trivial changes or verdicts, the AI must load and apply AXIARCH.md (canonical protocol) and the axiarch-rules/{lang}/LOADING_PROTOCOL.md BOOT SEQUENCE. Tool adapters such as AGENTS.md point to AXIARCH.md and are not separate rule sources. Follow the latest explicit user language instruction, then the Project Native Language declared in AXIARCH.md and is applied to every heading, summary, label, list, table, and bullet in the response; when that language is Japanese, emitting English headings, summaries, labels, or section titles is a protocol violation (code, APIs, logs, paths stay in their required language). For H2+, record actual paths and read ranges in the session task.md after reading. H0 needs no durable record; H1 needs only a short record. A missing recognizable row is a review hint, not proof of missing reads. task.md / implementation_plan.md / walkthrough.md are current-task Markdown evidence, not native task/plan UI state. When available, Codex must also update_plan, Claude Code must also use TaskCreate / TaskUpdate / TaskList / TaskGet (with TodoWrite only as an older-runtime fallback), and Google Antigravity must also use update_steps / update_focus. For non-trivial tasks (H2+), the Execution Harness in axiarch-harness/ is mandatory: run role passes, produce an audit verdict and an evidence packet, and apply the human approval gate in axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md; pause only if required approval is missing; read-only subagent delegation is not a human approval gate by itself, and named read-only workflows such as Deep Security Scan include their required worker fanout when explicitly requested; final judgment stays with the main agent. When creating or updating lessons, follow axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md Steps 1–6, including count and age triggers and index updates. H0 read-only work needs no lesson cleanup. / 本プロジェクトは axiarch ガバナンスを採用しています。非自明な修正や判定の前に、AI は AXIARCH.md（正本プロトコル）と axiarch-rules/{lang}/LOADING_PROTOCOL.md の BOOT SEQUENCE を読み込んで適用する必要があります。AGENTS.md などのツールアダプターは AXIARCH.md への入口であり、別のルール正本ではありません。ユーザーの明示言語指定を最優先し、それ以外では応答言語は AXIARCH.md で宣言された Project Native Language に従い、応答中のすべての見出し・要約・ラベル・箇条書き・表に適用されます。その言語が日本語の場合、英語の見出し・要約・ラベル・節タイトルを出すことはプロトコル違反です（コード・API・ログ・パスは必要な言語のまま）。H2以上では実際に読んだパスと範囲をセッションのtask.mdへ記録します。H0は永続記録不要、H1は短い記録で足ります。履歴行の未検出は見直し候補であり、未読の証明ではありません。task.md / implementation_plan.md / walkthrough.md は現在タスク用のMarkdown証跡であり、ネイティブなタスク・プランUI状態ではありません。対応ランタイムでは Codex は update_plan、Claude Code は TaskCreate / TaskUpdate / TaskList / TaskGet（TodoWrite は古いランタイム向けのフォールバックに限定）、Google Antigravity は update_steps / update_focus も併用します。非自明なタスク（H2 以上）では axiarch-harness/ の Execution Harness が必須です。ロールパスを実行し、監査判定と証跡パケットを出し、axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.mdの人間承認ゲートを適用し、必要な承認がない場合だけ停止してください。読み取り専用のサブエージェント委任はそれ自体では人間承認ゲートではありません。Deep Security Scan などの名前付き読み取り専用 workflow が明示された場合、必要な worker fanout はその要求に含まれます。最終判断はメインエージェントが保持します。教訓を作成・更新するときは axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md のStep 1–6（件数・経過日、索引更新を含む）に従います。H0の読取だけに教訓整理は要求しません。
EOF

# v1.6.0+ short-circuit reminder (used after TTL window when no review hints)
read -r -d '' SHORT_REMINDER <<'EOF' || true
[AXIARCH REMINDER] axiarch governance applies to this project. Continue applying AXIARCH.md / axiarch-rules/{lang}/LOADING_PROTOCOL.md. Follow the latest explicit user language instruction, then respond in the Project Native Language declared in AXIARCH.md — every heading, summary, label, list, table, and bullet (code, APIs, logs, paths excepted); when it is Japanese, English headings/labels are a protocol violation. For non-trivial tasks (H2+), apply the Execution Harness (axiarch-harness/): role passes, audit verdict, evidence packet, and apply the human approval gate in axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md; pause only if required approval is missing. Read-only subagent delegation is not a human approval gate; explicit Deep Security Scan requests include required read-only fanout. Keep native task/plan state in sync when available. Full reminder reappears on TTL expiry, review hints, or new session. / axiarch ガバナンスは本プロジェクトに適用されます。AXIARCH.md / axiarch-rules/{lang}/LOADING_PROTOCOL.md の適用を継続。ユーザーの明示言語指定を最優先し、それ以外では応答は AXIARCH.md の Project Native Language で行い、すべての見出し・要約・ラベル・箇条書き・表に適用する（コード・API・ログ・パスは例外）。日本語の場合、英語の見出し・ラベルはプロトコル違反です。非自明なタスク（H2 以上）では axiarch-harness/ の Execution Harness（ロールパス・監査判定・証跡パケット・人間承認ゲート）を適用し、axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.mdに従って必要な承認がない操作の前で停止してください。読み取り専用のサブエージェント委任は人間承認ゲートではありません。明示された Deep Security Scan は必要な読み取り専用 fanout を含みます。利用可能ならネイティブなタスク・プラン状態も同期してください。TTL 期限切れ・見直し候補・新規 session 時に full reminder が再表示されます。
EOF

VIOLATIONS=""
VIOLATIONS="${VIOLATIONS}${INPUT_WARNING}"
SESSION_INVALID=false
if [[ -n "$INPUT_WARNING" ]]; then
  SESSION_ID=""
  SESSION_INVALID=true
elif ! SESSION_ID=$(printf '%s' "$INPUT" | python3 "$HOOK_HELPER" session); then
  VIOLATIONS="${VIOLATIONS} [HOOK INPUT WARNING] Invalid hook identity; see stderr. Session unresolved. / 入力が不正なためセッションを特定していません。"
  SESSION_ID=""
  SESSION_INVALID=true
fi
# On Antigravity turn start (invocationNum == 0), clear any stale pending diff notice
# left over from an interrupted/cancelled previous turn without touching unsafe links.
if [[ "$OUTPUT_FORMAT" == "antigravity" ]] && ! "${SESSION_INVALID}" && [[ -f "${TRUSTED_SCRIPTS_DIR}/axiarch_diff.py" && ! -L "${TRUSTED_SCRIPTS_DIR}/axiarch_diff.py" ]]; then
  AXIARCH_DIFF_CLEAR_NOTICE=1 \
  AXIARCH_DIFF_HOOK_FORMAT="antigravity" \
  AXIARCH_DIFF_HOOK_SESSION="${SESSION_ID}" \
  CLAUDE_PROJECT_DIR="${PROJECT_DIR}" \
    python3 "${TRUSTED_SCRIPTS_DIR}/axiarch_diff.py" >/dev/null 2>&1 || true
fi
DOC_DIR=""
if [[ -n "${SESSION_ID}" ]]; then
  if [[ ! -f "${TRUSTED_SCRIPTS_DIR}/axiarch-task-state.sh" || -L "${TRUSTED_SCRIPTS_DIR}/axiarch-task-state.sh" ]]; then
    VIOLATIONS+=" [TASK STATE WARNING] axiarch-task-state.sh is unavailable or unsafe; session context unresolved. / 補助スクリプトが無効なためセッション記録先を確認できません。"
  elif RESOLVED_DOC_DIR=$(bash "${TRUSTED_SCRIPTS_DIR}/axiarch-task-state.sh" --project "${PROJECT_DIR}" --mode path --session "${SESSION_ID}" 2>/dev/null); then
    DOC_DIR="${RESOLVED_DOC_DIR}"
  elif [[ -e "${PROJECT_DIR}/.axiarch/sessions/${SESSION_ID}" || -L "${PROJECT_DIR}/.axiarch/sessions/${SESSION_ID}" ]]; then
    # An absent new session is normal for H0; damaged existing records are not
    # silently downgraded to that case. Do not echo stored JSON/parser details.
    VIOLATIONS+=" [TASK STATE WARNING] Existing session context could not be resolved. Inspect its binding and shared task state before reusing that evidence; existing records were not changed. H0 needs no task-record repair gate. / 既存セッションの記録先を確認できません。この証拠を再利用する前にbindingと共有タスク状態を確認してください。既存記録は変更していません。H0の読取に記録修復を必須としません。"
  fi
fi

# -----------------------------------------------------------------------------
# Check A: task.md missing load history
# -----------------------------------------------------------------------------
if [[ -n "${DOC_DIR}" && -L "${DOC_DIR}/task.md" ]]; then
  VIOLATIONS="${VIOLATIONS} [TASK STATE WARNING] Session task.md is a symlink; refusing to follow symlink. / セッションのtask.mdがシンボリックリンクのため読み込みを拒否しました。"
elif [[ -n "${DOC_DIR}" && -f "${DOC_DIR}/task.md" ]]; then
  if ! grep -qE '^\|[^|]*(AXIARCH\.md|INDEX\.md|LOADING_PROTOCOL\.md)[^|]*\|' "${DOC_DIR}/task.md" 2>/dev/null; then
    VIOLATIONS="${VIOLATIONS} [LOAD REVIEW] No recognizable load-history row found in this session. For H2+ read the applicable files before recording them; H0 does not require task records. / このセッションのロード履歴行を確認できません。H2以上は必要な実ファイルを読んでから記録し、H0の読み取りには記録作成を要求しません。"
  fi
fi
# Note: task.md absence is allowed (created on first task per AXIARCH current-task protocol).

# -----------------------------------------------------------------------------
# Check B: Crystallization threshold breach (3+ unsorted per domain)
# Check C: Stale lesson detection (date >180 days, v1.6.0+)
# -----------------------------------------------------------------------------
# Check every installed language and only actual lesson entries; quoted/fenced templates are ignored.
LESSON_REPORT=""
if [[ ! -f "${TRUSTED_SCRIPTS_DIR}/axiarch_inspect.py" || -L "${TRUSTED_SCRIPTS_DIR}/axiarch_inspect.py" ]]; then
  VIOLATIONS="${VIOLATIONS} [LESSON REVIEW] axiarch_inspect.py is unavailable or unsafe; lesson logs were not inspected. / 教訓検査スクリプトが無効なため教訓ログを確認していません。"
elif ! LESSON_REPORT=$(python3 "${TRUSTED_SCRIPTS_DIR}/axiarch_inspect.py" --project "${PROJECT_DIR}" --mode lessons 2>&1); then
  VIOLATIONS="${VIOLATIONS} [LESSON REVIEW] ${LESSON_REPORT}. Read axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md Step 5. / 指摘の実ファイルを確認し、教訓の分類・昇華を見直してください。"
fi

# -----------------------------------------------------------------------------
# Check D (v1.8.0+): Task boundary detection
# Compares current prompt keywords with all three resolved session documents.
# New-topic hints or unavailable inspection bypass TTL shortening; neither
# keyword matches nor stored text prove actual reading or semantic task coverage.
#
# Built-in JA/EN aliases live in axiarch_scope.py. AXIARCH_TASK_DOMAIN_KEYWORDS
# remains an optional POSIX ERE override; invalid expressions are unassessed.
# Stable English labels include:
#   security / rls / auth / authn / authz / encryption / vulnerability
#   architecture / migration / schema / refactor / restructure
#   performance / optimization / cache / latency
#   ui_design / ux / accessibility / a11y / layout
#   api / endpoint / rest / graphql / contract
#   i18n / localization / translation
#   finops / cost / billing
#   testing / qa / e2e / unit
#   deploy / release / push / pr / commit / merge / tag
# -----------------------------------------------------------------------------
if [[ "${AXIARCH_TASK_BOUNDARY_DETECT:-1}" == "1" ]] && [[ -n "${INPUT}" ]]; then
  # Match documented JA/EN aliases and preserve optional POSIX ERE overrides.
  # Pass a session only after its binding resolved; never borrow root evidence.
  SCOPE_ARGS=(--project "$PROJECT_DIR")
  [[ -n "$DOC_DIR" ]] && SCOPE_ARGS+=(--session "$SESSION_ID")
  if [[ ! -f "${TRUSTED_SCRIPTS_DIR}/axiarch_scope.py" || -L "${TRUSTED_SCRIPTS_DIR}/axiarch_scope.py" ]]; then
    VIOLATIONS+=" [SCOPE REVIEW UNASSESSED] axiarch_scope.py is unavailable or unsafe. Scope keywords were not confirmed. / 話題の補助検査スクリプトが無効なため確認していません。"
  elif SCOPE_REPORT=$(printf '%s' "$INPUT" | python3 "${TRUSTED_SCRIPTS_DIR}/axiarch_scope.py" "${SCOPE_ARGS[@]}" 2>&1); then
    VIOLATIONS+="${SCOPE_REPORT}"
  else
    VIOLATIONS+=" [SCOPE REVIEW UNASSESSED] ${SCOPE_REPORT}. Scope keywords were not confirmed; inspect the helper, custom expression and session documents. / 話題の補助検査は未確認です。補助ファイル・独自設定・セッション文書を確認してください。"
  fi
fi

# -----------------------------------------------------------------------------
# v1.6.0+ Two-stage output: TTL state management
# -----------------------------------------------------------------------------
TTL_SECONDS="${AXIARCH_REMINDER_TTL_SECONDS:-1800}"  # default 30 min, 0 disables short-circuit
CACHE_ARGS=()
[[ -n "$VIOLATIONS" ]] && CACHE_ARGS=(--force-full)
USE_SHORT=$(python3 "$HOOK_HELPER" cache --project "$PROJECT_DIR" --session "$SESSION_ID" --ttl "$TTL_SECONDS" "${CACHE_ARGS[@]+"${CACHE_ARGS[@]}"}") || USE_SHORT=false

# -----------------------------------------------------------------------------
# Compose final reminder
# -----------------------------------------------------------------------------
if "${USE_SHORT}"; then
  FULL_REMINDER="${SHORT_REMINDER}"
else
  if [[ -n "${VIOLATIONS}" ]]; then
    FULL_REMINDER="${CORE_REMINDER}${VIOLATIONS}"
  else
    FULL_REMINDER="${CORE_REMINDER}"
  fi
fi
DOC_CONTEXT="${DOC_DIR:-unresolved (legacy root documents are shared references, not current session evidence)}"
FULL_REMINDER="${FULL_REMINDER} [TASK CONTEXT] docs=${DOC_CONTEXT}; goal/current-state authority: axiarch-rules/{lang}/universal/core/300_goal_and_current_state.md; executable evidence contract: axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md. Structure health is not task completion or semantic proof. Domain keyword flags are review hints; do not demand irrelevant rules or user checks. / 記録先=${DOC_CONTEXT}。未解決の場合、ルート文書を現在セッションの記録として扱いません。core/300を直接参照。構造healthは完了・意味理解の証明ではありません。キーワード検知は見直し候補であり、不要なロードやユーザーへの確認を要求しません。"

# -----------------------------------------------------------------------------
# JSON-encode the reminder, including every JSON control character.
# -----------------------------------------------------------------------------
if ! printf '%s' "$FULL_REMINDER" | python3 "$HOOK_HELPER" emit --event UserPromptSubmit --format "$OUTPUT_FORMAT"; then
  if [[ "$OUTPUT_FORMAT" == "antigravity" ]]; then
    printf '%s\n' '{"injectSteps":[{"systemMessage":{"systemMessage":"[HOOK INPUT WARNING] Context encoding failed; state was not confirmed. / 補足の生成に失敗し、状態を確認済みとは扱えません。"}}]}'
  else
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"[HOOK INPUT WARNING] Context encoding failed; state was not confirmed. / 補足の生成に失敗し、状態を確認済みとは扱えません。"}}'
  fi
fi
