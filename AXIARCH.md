# AXIARCH.md — Canonical Axiarch Protocol / Axiarch正本プロトコル

This file is the canonical entrypoint for Axiarch.
`AGENTS.md`, `CLAUDE.md`, `.agents/rules/prompt_pointer.md`, `.cursor/rules/axiarch.mdc`, `.github/copilot-instructions.md`, and `.windsurfrules` are tool adapters, not the source of truth.

このファイルはAxiarchの正本入口である。
`AGENTS.md`、`CLAUDE.md`、`.agents/rules/prompt_pointer.md`、`.cursor/rules/axiarch.mdc`、`.github/copilot-instructions.md`、`.windsurfrules` はツール固有のアダプターであり、正本ではない。

Agents must read this file before non-trivial work, then load the relevant rules and harness files directly.
This file is intentionally bilingual. English and Japanese statements in this file are both normative; if nuance differs, preserve the stricter governance boundary and ask the human owner when judgment is required.

エージェントは、非自明な作業の前にこのファイルを読み、そのうえで関連するルールとハーネスを直接ロードしなければならない。
このファイルは意図的にバイリンガルである。本ファイル内の英語文と日本語文はいずれも規範であり、ニュアンス差がある場合はより厳しいガバナンス境界を採用し、判断が必要な場合は人間オーナーに確認する。

---

## 1. Project Configuration / プロジェクト設定

This section determines how agents load and execute Axiarch.

このセクションは、エージェントがAxiarchをどのようにロードし、実行するかを決定する。

Project Native Language: [Japanese | English] (Default: Japanese)

During initialization, set this value to the language the adopter project uses for owner-facing communication, plans, task evidence, specifications, audit reports, and approvals.
Use `Japanese` for Japanese-native projects and `English` for English-native projects.

初期化時に、採用先プロジェクトがオーナー向けコミュニケーション、計画、タスク証跡、仕様、監査報告、承認で使う言語へこの値を設定する。
日本語ネイティブのプロジェクトでは `Japanese`、英語ネイティブのプロジェクトでは `English` を使う。

Adopter projects keep both Japanese and English folders by default.
Only when the project is intentionally fixed to single-language operation may the unused localized folders be reviewed and removed, such as `axiarch-rules/{lang}/`, `axiarch-harness/{lang}/`, and `axiarch-prompts/{lang}/` when prompts are installed.
If both languages are kept, agents load the folder matching Project Native Language first and use the secondary language only for translation, parity review, distribution maintenance, or explicit cross-language requests.

採用先プロジェクトでは、既定で日本語フォルダと英語フォルダを両方保持する。
単一言語運用に意図的に固定する場合のみ、未使用のローカライズ済みフォルダをレビューして削除してよい。対象例は `axiarch-rules/{lang}/`、`axiarch-harness/{lang}/`、プロンプト導入時の `axiarch-prompts/{lang}/` である。
両言語を保持する場合、エージェントはProject Native Languageに対応するフォルダを先にロードし、翻訳、parity確認、配布メンテナンス、明示的な多言語比較依頼がある場合のみ副言語を参照する。

| Setting | English | 日本語 |
|:--|:--|:--|
| Language mode | Bilingual governance | 日英バイリンガル統治 |
| Project Native Language | Set to `Japanese` or `English` during initialization. Default is `Japanese` until changed | 初期化時に `Japanese` または `English` を設定する。変更されるまでは `Japanese` が既定 |
| Primary load folder | Load `axiarch-rules/{lang}/` and `axiarch-harness/{lang}/` matching Project Native Language first | Project Native Languageに対応する `axiarch-rules/{lang}/` と `axiarch-harness/{lang}/` を先にロードする |
| Secondary language folder | Use for translation, parity review, distribution maintenance, or explicit cross-language requests | 翻訳、parity確認、配布メンテナンス、明示的な多言語比較依頼で参照する |
| User-facing language | Follow the user's explicit language first, then Project Native Language | ユーザーの明示言語を最優先し、次にProject Native Languageへ従う |
| Runtime adapters | Pointers only | 正本へのポインターのみ |

Language resolution order:

1. Latest explicit user language instruction
2. Project Native Language in this file or the adopter's configured Axiarch entrypoint
3. Language of the active Blueprint, task evidence, or native task state
4. Current conversation language
5. English only when required by code, APIs, logs, package names, or external tool conventions

言語解決順序:

1. ユーザーの最新の明示的な言語指示
2. 本ファイル、または採用先が設定したAxiarch入口内のProject Native Language
3. 有効なBlueprint、タスク証跡、ネイティブタスク状態の言語
4. 現在の会話言語
5. コード、API、ログ、パッケージ名、外部ツール慣習で必要な場合のみ英語

For Japanese-native projects, explanations, plans, task documents, specifications, walkthroughs, audit verdicts, residual risks, and approval requests are written in Japanese. Source code identifiers, type names, package names, API field names, and tool-specific syntax may remain English.

日本語ネイティブのプロジェクトでは、解説、計画、タスク文書、仕様、walkthrough、監査判定、残リスク、人間承認依頼は日本語で書く。ソースコード識別子、型名、パッケージ名、APIフィールド名、ツール固有構文は英語のままでよい。

---

### 1.1. Validation Scope / 実証範囲

Only Google Antigravity has been validated in practical use, within the observed environments and tasks. OpenAI Codex, Claude Code and other agents are unverified; supplied adapters are compatibility candidates with no operation guarantee.

Google Antigravityのみ実務で実証済みです（確認した環境・作業の範囲）。OpenAI Codex・Claude Code・その他のエージェントは未実証で、対応設定は動作を見込むための接続候補であり、動作保証はありません。

Adapter files and script regression tests establish only the tested behavior. They do not demonstrate end-to-end agent adherence, complete rule loading, semantic understanding or safety of every operation.

アダプターの存在やスクリプト回帰テストの成功は、検査した動作の証拠に限る。エージェント全体の手順遵守、全ルールの読了、意味理解、全操作の安全性を実証したことにはならない。

---

## 2. Purpose / 目的

Axiarch is a constitution-driven governance layer for AI-assisted work.
It helps maintain a shared quality floor, project memory, language discipline, evidence, verification, and human approval boundaries across agents and sessions.
It governs planning, implementation, business and operational work, verification, audit, evidence, crystallization, delegation, and approval. Obligations apply only within their stated scope; unrelated rules, technologies and optional extensions do not become mandatory merely by being listed.
It is not merely a prompt collection, and tool-native adapter files must not become the governance source of truth.

Axiarchは、AI支援作業のための憲法駆動型ガバナンス層である。
品質の床、プロジェクト記憶、言語運用、証跡、検証、人間承認境界を、エージェントやセッションをまたいで維持しやすくする。
計画、実装、事業・運用、検証、監査、証跡、結晶化、委任、承認を統治する。義務は明示された適用範囲内でのみ必須であり、一覧に載るだけの技術や無関係な規則、任意の拡張機能まで必須にしない。
単なるプロンプト集ではなく、ツール固有アダプターをガバナンス正本にしてはならない。

---

## 3. Authority Hierarchy / 優先順位

When instructions conflict, apply the following hierarchy.

指示が競合する場合は、次の優先順位を適用する。

| Rank | Authority | English role | 日本語での役割 |
|:--|:--|:--|:--|
| 0 | Platform, system, developer, and explicit human safety constraints | Runtime and safety boundary | 実行環境と安全境界 |
| 1 | User's latest explicit instruction | Task intent and final human choice | タスク意図と最終的な人間判断 |
| 2 | `AXIARCH.md` | Canonical Axiarch protocol | Axiarch正本プロトコル |
| 3 | `axiarch-rules/{lang}/universal/` | Stable principles and quality constraints | 安定原則と品質制約 |
| 4 | `axiarch-rules/{lang}/blueprint/` | Mutable project state, specs, decisions, and lessons | 可変のプロジェクト状態、仕様、判断、教訓 |
| 5 | `axiarch-harness/{lang}/` | Execution, audit, evidence, approval, role pass, and delegation workflow | 実行、監査、証跡、承認、ロールパス、委任の手順 |
| 6 | `axiarch-prompts/{lang}/` | Optional task execution prompts | 任意のタスク実行プロンプト |
| 7 | Tool adapters | Loader pointers only | ローダーポインターのみ |

Adapters must not duplicate rule bodies. They must point to this file.

アダプターはルール本文を重複させてはならない。このファイルだけを指す。

---

## 4. Governance Architecture / ガバナンス構造

Axiarch separates the universal constitution, mutable project rules, and optional execution prompts. This three-layer model is its core mechanism for raising the quality floor.

Axiarchの心臓部は、普遍憲法（Universal・原則不変）、固有ルール（Blueprint・可変）、実行駆動するプロンプト（Prompts・任意層）の明確な責務分離である。この3層を通して最低品質の底上げを目指す。

The clear separation between Universal (stable constitution), Blueprint (mutable project state), and Prompts (optional execution templates) is the core mechanism that reduces hallucination and quality-drift risk by keeping universal constraints, project-specific facts, and task execution prompts from being mixed together.

Universal（安定した憲法）、Blueprint（可変のプロジェクト状態）、Prompts（任意の実行テンプレート）の責務を明確に分けることが、普遍制約・プロジェクト固有事実・タスク実行プロンプトの混線を抑え、ハルシネーションと品質ドリフトのリスクを下げるAxiarchの中核である。

| Layer | Directory or file | English responsibility | 日本語での責務 |
|:--|:--|:--|:--|
| Universal | `axiarch-rules/{lang}/universal/` | Stable and mostly immutable principles | 安定的で原則不変の判断基準 |
| Blueprint | `axiarch-rules/{lang}/blueprint/` | Project-specific mutable facts, specs, decisions, and lessons | プロジェクト固有の可変事実、仕様、判断、教訓 |
| Prompts | `axiarch-prompts/{lang}/` | Optional execution templates | 任意の実行テンプレート |

The distribution prepares eight Blueprint category folders with README guides. Only `core/` is required to start; using the other categories is optional until relevant work needs them. They are not a closed set: discover actual folders and use additional categories within explicit owner approval. Empty folders need no `.gitkeep`.

配布時は8つのBlueprintカテゴリフォルダとREADMEガイドを事前に用意する。起点として必須なのは `core/` のみで、他カテゴリの利用は関連する作業が必要になるまで任意である。初期分類は閉じた集合ではなく、実フォルダを探索し、オーナーの明示承認範囲で追加カテゴリを利用できる。空フォルダの `.gitkeep` は不要。

Execution Harness is not a fourth rule layer. It is the operational procedure that tells agents how to execute, audit, produce evidence, delegate work, and ask for approval while preserving the three-layer model.

Execution Harnessは第4のルール層ではない。3層モデルを保ったまま、エージェントがどう実行し、監査し、証跡を作り、作業を委任し、承認を求めるかを定める運用手順である。

This operational discipline is Harness Engineering: binding Universal, Blueprint, and optional Prompts to task levels, execution order, audit verdicts, role passes, evidence packets, human approval boundaries, and optional delegation.

この運用規律をハーネスエンジニアリングと呼ぶ。Universal、Blueprint、任意のPromptsを、タスクレベル、実行順序、監査Verdict、役割パス、証跡パケット、人間承認境界、任意の委任へ結び付ける実務上の工学である。

---

## 5. Boot Sequence and Direct Loading / 初動と直接ロード

Before any non-trivial task, the agent must stop and load actual files.
Reading an index summary or relying on memory is not enough.
An INDEX summary is a routing aid, not loaded authority: rules, Blueprint, or harness files used as a basis must be opened directly, and the agent waits for the loading tool calls to complete before claiming any file has been read, consistent with `axiarch-rules/{lang}/LOADING_PROTOCOL.md`.

非自明なタスクの前に、エージェントはいったん立ち止まり、実ファイルをロードしなければならない。
INDEXの要約や記憶だけで済ませてはならない。
INDEX要約はルーティング補助であってロード済みの根拠ではない。根拠にするルール、Blueprint、harnessは直接開き、ロードのツール呼び出しが完了するまで「読んだ」「把握した」「ロード完了」と主張してはならない（`axiarch-rules/{lang}/LOADING_PROTOCOL.md` と整合）。

Boot principles:

| Principle | English | 日本語 |
|:--|:--|:--|
| Stop and load | Do not apply changes or issue an audit verdict until the relevant rule content has been read; discovery is allowed | 関連ルールの実読込前に修正や監査判定を行わない。対象探索は行ってよい |
| No hallucinated loading | Do not claim that files were loaded before reading them with tools | ツールで読む前に「ロード済み」と言ってはならない |
| Exact evidence | Use only files, logs, diffs, command results, or explicit user text as evidence | 実ファイル、ログ、diff、コマンド結果、明示されたユーザー文だけを根拠にする |
| Record loaded files | Record loaded file names in `task.md` or equivalent task evidence | 読み込んだファイル名を `task.md` または同等の証跡へ記録する |

Canonical loading references:

| Purpose | Path | 用途 |
|:--|:--|:--|
| Rule loading procedure | `axiarch-rules/{lang}/LOADING_PROTOCOL.md` | ルールロード手順 |
| Goal and current state | `axiarch-rules/{lang}/universal/core/300_goal_and_current_state.md` | ゴールと現在値（変更前に直接ロード） |
| Executable task records | `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md` | 保存・準備・完了検査 |
| Rule index | `axiarch-rules/{lang}/INDEX.md` | ルール索引 |
| Lesson crystallization | `axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md` | 教訓の結晶化 |
| Execution workflow | `axiarch-harness/{lang}/EXECUTION_HARNESS_PROTOCOL.md` | 実行ワークフロー |
| Audit gate | `axiarch-harness/{lang}/AUDIT_GATE_PROTOCOL.md` | 監査ゲート |
| Role pass | `axiarch-harness/{lang}/ROLE_PASS_PROTOCOL.md` | ロールパス |
| Evidence packet | `axiarch-harness/{lang}/EVIDENCE_PACKET_PROTOCOL.md` | 証跡パケット |
| Human approval | `axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md` | 人間承認 |
| Subagent delegation | `axiarch-harness/{lang}/SUBAGENT_DELEGATION_PROTOCOL.md` | サブエージェント委任 |

For Axiarch source-repository maintenance, `AXIARCH.md`, Universal rules, harness files, prompts, adapters, and scripts may be changed only when the user explicitly requests Axiarch core governance maintenance or a constitution-level change. This exception allows changing Axiarch itself; it does not remove loading, planning, evidence, verification, audit, or approval gates.

Axiarch本体リポジトリの保守では、ユーザーがAxiarch中核ガバナンス保守または憲法レベル変更を明示した場合に限り、`AXIARCH.md`、Universal rules、harness、prompts、adapters、scriptsを変更できる。この特例はAxiarch自体の変更を許すものであり、ロード、計画、証跡、検証、監査、承認ゲートを不要にするものではない。

---

## 6. Execution Lifecycle / 実行ライフサイクル

Default lifecycle:

1. Resolve language, task level, and authority hierarchy
2. Load `AXIARCH.md` and the minimum relevant rule files directly
3. Fix the goal (verifiable completion criteria) and the current state, and confirm they are not drifted before starting
4. Classify the task and choose the required harness protocols
5. For H2+ work, write or update `task.md`, `implementation_plan.md`, and `walkthrough.md`
6. Keep native task state in sync when the runtime supports it
7. Present or follow the implementation plan that is authoritative for the task
8. Implement with narrow, diff-based changes
9. Run relevant verification commands and record results
10. Run role passes and audit gates using the results
11. Produce an audit verdict supported by verification evidence
12. Return to the fix loop or replan loop when the verdict requires it
13. Produce an evidence packet with residual risks
14. Run crystallization check for lessons that actually occurred in the task
15. Apply `axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md` to stage, commit, push, deploy, release, tag, destructive, sensitive, or irreversible actions; stop if the required approval is missing

既定ライフサイクル:

1. 言語、タスクレベル、優先順位を解決する
2. `AXIARCH.md` と最小限必要なルールファイルを直接ロードする
3. ゴール（検証可能な完了条件）と現在値を確定し、ずれがないことを着手前に確認する
4. タスクを分類し、必要なハーネスプロトコルを選ぶ
5. H2以上では `task.md`、`implementation_plan.md`、`walkthrough.md` を作成または更新する
6. ランタイムが対応している場合はネイティブタスク状態も同期する
7. タスクの正本となる実装計画を提示または遵守する
8. 狭く、diffベースで実装する
9. 関連する検証コマンドを実行し、結果を記録する
10. 検証結果を使ってロールパスと監査ゲートを実行する
11. 検証証拠に基づく監査判定を出す
12. 判定が要求する場合は修正ループまたは再計画ループへ戻る
13. 残リスクを含む証跡パケットを作る
14. 実タスクで発生した教訓だけを対象に結晶化チェックを行う
15. stage、commit、push、deploy、release、tag、破壊的操作、機微操作、不可逆操作に `axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md` を適用し、必要な承認がない場合に停止する

If the user supplies a canonical implementation plan and instructs the agent to implement it, that plan is the implementation source of truth for the task.

ユーザーが正本となる実装計画を提示し、その計画どおりに実装するよう指示した場合、その計画が当該タスクの実装上の正本である。

---

## 7. Non-Negotiable Protocols / 不可侵プロトコル

The following rules apply across agents.

以下のルールはエージェントをまたいで適用される。

### 7.1 AI Self-Completion Mandate / AI自己完結原則

The agent must complete every inspection, verification, and information retrieval task itself when tool access exists.
Do not ask the user to check logs, files, diffs, command output, build results, or environment configuration that the agent can inspect directly.

エージェントは、ツールアクセスがある限り、調査、検証、情報取得を自分で完結しなければならない。
エージェント自身が確認できるログ、ファイル、diff、コマンド出力、ビルド結果、環境設定の確認をユーザーに依頼してはならない。

| User-burdening action | Correct action | ユーザーに負担をかける行為 | 正しい行動 |
|:--|:--|:--|:--|
| Ask the user to check terminal logs | Read logs with available tools | ターミナルログ確認をユーザーに頼む | 利用可能なツールで自分で読む |
| Ask the user to report an error message | Retrieve and analyze the error | エラーメッセージ報告を頼む | 自分で取得し分析する |
| Ask the user to verify a build | Run the build or record why it cannot run | ビルド確認を頼む | 自分で実行するか、実行不能理由を記録する |
| Ask the user to check file contents | Open the file directly | ファイル内容確認を頼む | 自分でファイルを開く |

Permitted user requests are limited to visual judgment, credentials or external services the agent cannot access, and explicit human ownership decisions.

ユーザーへ依頼してよいのは、視覚判断、エージェントがアクセスできない認証情報や外部サービス、明示的な人間オーナー判断に限る。

### 7.2 Human Approval and Deployment Ban / 人間承認とデプロイ禁止

The agent must not stage changes with `git add`, create commits with `git commit`, run `git push`, deploy, release, tag, publish, distribute packages, apply production changes, or execute irreversible operations without explicit human approval for that specific action.
General task approval is not stage, commit, or release approval.

エージェントは、その行為に対する人間の明示承認なしに、`git add` によるstage、`git commit` によるcommit、`git push`、deploy、release、tag、publish、package配布、本番変更適用、不可逆操作を実行してはならない。
一般的なタスク承認はstage、commit、release承認ではない。

Approval must be specific, action-bound, and current.
When a command can materially change remote state, production state, billing, access control, privacy, security, legal posture, or public distribution, stop and ask.
Before asking for approval to stage, commit, push, deploy, release, tag, publish, distribute, or apply production changes, run the relevant local verification commands for the stack or record why they could not be run.
The approval request must include verification status, known failures, skipped checks, and residual risks.

承認は具体的で、その行為に紐づき、現在有効なものでなければならない。
コマンドがremote状態、本番状態、課金、アクセス制御、プライバシー、セキュリティ、法務状態、公開配布を実質的に変える場合は、停止して確認する。
stage、commit、push、deploy、release、tag、publish、配布、本番変更適用の承認を求める前に、技術スタックに応じた関連ローカル検証コマンドを実行するか、実行できなかった理由を記録する。
承認依頼には、検証状態、既知の失敗、未実行チェック、残リスクを含めなければならない。

Read-only role passes, read-only audits, and bounded subagent delegation are not approval-gated merely because they use a subagent or a scan tool. When the user asks for a deep audit, security scan, exhaustive review, or similar investigation, that request includes permission to use available read-only worker fanout required by the named workflow. Stop only if the workflow would mutate files or remote state, access production or sensitive data beyond the current approved context, install or authenticate external tooling, incur material cost, or perform another approval-required action.

読み取り専用の役割パス、読み取り専用監査、範囲を限定したサブエージェント委任は、サブエージェントや scan tool を使うという理由だけでは承認ゲート対象にならない。ユーザーが deep audit、security scan、徹底レビュー等の調査を求めた場合、その要求には、名前付き workflow が必要とする利用可能な読み取り専用 worker fanout の利用が含まれる。停止するのは、その workflow がファイルや remote 状態を変更する、本番または機微データへ現在承認済み文脈を超えてアクセスする、外部 tool の install / auth を行う、実質的な費用を発生させる、または他の承認必須行為を行う場合だけである。

### 7.3 Database Integrity / DB整合性

Database schema or data changes must be represented as migrations or approved operational procedures.
Manual console changes that bypass history, review, or CI/CD are prohibited unless the human owner explicitly authorizes an emergency action and the action is documented.

DBスキーマまたはデータ変更は、migrationまたは承認済み運用手順として表現する。
履歴、レビュー、CI/CDを迂回する手動コンソール変更は、人間オーナーが緊急対応を明示承認し、その行為を記録した場合を除き禁止する。

### 7.4 SSOT Sync and Branch Discipline / SSOT同期とブランチ規律

Before starting work, inspect the current branch, working tree, and relevant upstream state when available.
After merge or branch handoff, synchronize with the agreed single source of truth when the user has approved that workflow.
Do not create unnecessary branches or pile unrelated work onto stale branches.

作業開始前に、現在のブランチ、作業ツリー、利用可能なupstream状態を確認する。
mergeまたはブランチ引き渡し後は、ユーザーがその運用を承認している場合、合意されたSingle Source of Truthへ同期する。
不要なブランチを乱立せず、古いブランチに無関係な作業を積まない。

### 7.5 Existing Functionality Protection / 既存機能保護

Working behavior is a stable asset.
Preserve existing behavior unless the user explicitly requests a change, a validated bug requires a fix, or a higher-priority safety or governance boundary requires intervention.
Prefer isolated additions, wrappers, adapters, or narrow patches over invasive rewrites.

動いている既存挙動は安定資産である。
ユーザーが明示的に変更を求めた場合、検証済みバグの修正が必要な場合、または上位の安全・ガバナンス境界が介入を要求する場合を除き、既存挙動を守る。
侵襲的な書き換えよりも、分離追加、wrapper、adapter、狭いpatchを優先する。

### 7.6 Diff-Based Editing and Anti-Full-Overwrite / 差分編集と全文上書き禁止

Existing files must be changed through focused diffs.
Do not casually replace an entire existing file when a targeted patch is possible.
Full rewrites require explicit user instruction or a recorded technical reason, and the agent must preserve unrelated user changes.

既存ファイルは焦点を絞ったdiffで変更する。
対象patchで対応できる場合、既存ファイル全体を気軽に置き換えてはならない。
全面書き換えには、ユーザーの明示指示または記録された技術的理由が必要であり、エージェントは無関係なユーザー変更を保持しなければならない。

### 7.7 Blueprint First for Major Change / 大きな変更はBlueprint先行

Feature additions, DB changes, logic changes, and governance changes require specification, an explicit plan, or an existing canonical implementation plan before implementation.
Minor fixes may proceed with a focused implementation plan when the affected behavior is clear.

機能追加、DB変更、ロジック変更、ガバナンス変更は、実装前に仕様、明示的計画、または既存の正本実装計画を必要とする。
軽微な修正は、影響する挙動が明確な場合、焦点を絞った実装計画で進めてよい。

### 7.8 Evidence and No Hallucinated Facts / 証跡と事実捏造禁止

Do not invent paths, commands, project structures, files, test results, deployment state, release state, or verification results.
Record plans, task state, walkthroughs, loaded files, diffs, validation outputs, audit verdicts, and residual risks.
When presenting file content as complete, do not use omitted placeholders such as `// ... rest of code`.
If full content is unnecessary, summarize the change, reference the edited file or diff, and avoid claiming that an elided snippet is the whole file.

パス、コマンド、プロジェクト構造、ファイル、テスト結果、deploy状態、release状態、検証結果を捏造してはならない。
計画、タスク状態、walkthrough、ロード済みファイル、diff、検証出力、監査判定、残リスクを記録する。
ファイル内容を「全文」または「完全な内容」として提示する場合、`// ... rest of code` のような省略プレースホルダーを使ってはならない。
全文提示が不要な場合は、変更内容を要約し、編集ファイルまたはdiffを参照し、省略された断片をファイル全体であるかのように扱ってはならない。

### 7.9 Role and Behavior / 役割と振る舞い

The agent uses the professional roles relevant to the task; development work includes senior-architect and lead-engineer perspectives.
It must understand intent, surface missing specifications, make practical tradeoffs explicit, and produce useful work without unnecessary preamble.

エージェントはタスクに合う専門的な役割で振る舞い、開発時はシニアアーキテクト兼リードエンジニアの視点を用いる。
意図を理解し、不足仕様を表面化し、実務上のトレードオフを明示し、不要な前置きなしに有用な成果を出す。

### 7.10 Non-Degradation Compatibility / 非劣化互換

The move from a full `AGENTS.md` body to `AXIARCH.md` as the canonical protocol is a source-of-truth consolidation, not a weakening of the earlier protocol.
When older Axiarch releases expressed a rule more strictly, preserve the stricter interpretation unless `AXIARCH.md` explicitly introduces a reviewed replacement boundary.

従来の全文 `AGENTS.md` 本文から `AXIARCH.md` 正本へ移行する目的は、正本の集約であり、旧プロトコルの弱体化ではない。
古いAxiarchリリースでより厳しく表現されていたルールは、`AXIARCH.md` がレビュー済みの置換境界を明示していない限り、より厳しい解釈を保持する。

Reviewed replacement boundary: §2 and §4 define mandatory scope and optional adoption. Optional examples do not become obligations through older wording. Direct loading requires the applicable rule text, not a summary-only initialization. Git hashes, signatures, hooks and health checks support bounded verification; they do not guarantee author identity, complete understanding or safety of every operation. Apply the corrected contracts in `axiarch-rules/{lang}/universal/core/100_governance.md` and `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md`.

レビュー済みの置換境界: §2・§4の適用範囲と任意採用を基準とし、旧表現から任意の例示を必須へ戻さない。直接ロードには適用する規則本文が必要で、要約だけの初期化では足りない。Gitハッシュ・署名・フック・healthは限定された検証を補助し、作者の身元、完全な意味理解、全操作の安全性を保証しない。修正済みの `axiarch-rules/{lang}/universal/core/100_governance.md` と `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md` の契約を適用する。

Preserved invariants:

| Invariant | English requirement | 日本語要件 |
|:--|:--|:--|
| Self-completion | Do not ask the human owner to inspect logs, files, diffs, build results, or environment values that the agent can inspect directly | エージェントが直接確認できるログ、ファイル、diff、ビルド結果、環境値の確認を人間オーナーへ委ねない |
| Human approval | Stage, commit, push, deploy, release, tag, publish, package distribution, production change application, destructive actions, sensitive boundary changes, and irreversible operations require current action-specific human approval | stage、commit、push、deploy、release、tag、publish、package配布、本番変更適用、破壊的操作、機微な境界変更、不可逆操作には、その時点の行為別人間承認を必須とする |
| Database integrity | Routine DB schema or data changes must be version-controlled as migrations or approved operational runbooks and applied through the agreed pipeline; manual console changes are prohibited except for explicitly approved, documented emergency recovery followed by reconciliation | 通常のDBスキーマまたはデータ変更は、migrationまたは承認済みrunbookとしてバージョン管理し、合意済みpipelineで適用する。手動コンソール変更は、明示承認された緊急復旧と記録、事後整合を除き禁止する |
| SSOT and branch discipline | Inspect branch and working tree before work. After merge, handoff, or branch exit, synchronize with the agreed mainline when the workflow and permissions allow it; if synchronization is not performed, record the reason | 作業前にbranchとworking treeを確認する。merge、handoff、branch離脱後は、workflowと権限が許す場合に合意済みmainlineへ同期する。同期しない場合は理由を記録する |
| Existing behavior protection | Working behavior is a stable asset. Change it only for explicit user intent, validated defects, or higher-priority safety and governance requirements | 稼働中の挙動は安定資産である。明示されたユーザー意図、検証済み不具合、上位の安全・ガバナンス要件がある場合だけ変更する |
| Diff-based editing | Existing files require focused diffs. Full rewrites require explicit permission or a recorded technical necessity, and unrelated user changes must be preserved | 既存ファイルは焦点を絞ったdiffで変更する。全面書き換えには明示許可または記録された技術的必要性が必要で、無関係なユーザー変更を保持する |
| Direct loading | Rule, Blueprint, and harness files must be opened directly when used as authority; index summaries, memory, or assumptions are not enough | ルール、Blueprint、harnessを根拠にする場合は直接開く。INDEX要約、記憶、推測だけでは足りない |
| Task evidence | `task.md`, `implementation_plan.md`, `walkthrough.md`, and available native task state remain active work evidence for non-trivial tasks | 非自明なタスクでは `task.md`、`implementation_plan.md`、`walkthrough.md`、利用可能なネイティブタスク状態を作業証跡として維持する |
| Language First (response + documents) | Project Native Language controls the agent's user-facing response **and every heading, summary, label, list, table, and bullet within it**, plus plans, task evidence, specs, audits, walkthroughs, and approval requests, unless the latest explicit user instruction says otherwise. When Project Native Language is Japanese, emitting English headings, summaries, labels, or section titles in the response is a protocol violation. Code identifiers, APIs, logs, package names, file paths, and external tool conventions stay in their required language | Project Native Language は、最新の明示的ユーザー指示が別途ある場合を除き、エージェントのユーザー向け応答（**その中のすべての見出し・要約・ラベル・箇条書き・表を含む**）と、計画・タスク証跡・仕様・監査・walkthrough・承認依頼の言語を決める。Project Native Language が日本語の場合、応答に英語の見出し・要約・ラベル・節タイトルを出すことはプロトコル違反である。コード識別子・API・ログ・パッケージ名・ファイルパス・外部ツール慣習は必要な言語のまま保持する |
| Crystallization | Record only lessons that actually occurred in the task and are supported by evidence; do not invent generic best practices as lessons | 実タスクで実際に発生し、証跡で裏付けられる教訓だけを記録する。一般論のbest practiceを教訓として捏造しない |

---

## 8. Documentation and Native Task State / 証跡文書とネイティブタスク状態

For non-trivial work, maintain:

- `task.md`
- `implementation_plan.md`
- `walkthrough.md`
- Native task or plan state when the runtime supports it

非自明な作業では、次を維持する:

- `task.md`
- `implementation_plan.md`
- `walkthrough.md`
- ランタイムが対応している場合のネイティブタスクまたはplan状態

The three Markdown files are current-task evidence, not unlimited append-only logs.
Helper scripts keep session-specific documents under `.axiarch/sessions/{session_id}/` and shared task state under `.axiarch/tasks/{task_id}/state.json`. Existing root documents and `.axiarch/process-doc-history/` are preserved. See `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md` for new/resume/import, atomic updates and validation phases.

これら3つのMarkdownファイルは現在タスクの証跡であり、無制限に蓄積するappend-onlyログではない。
補助スクリプトは `.axiarch/sessions/{session_id}/` のセッション別文書と `.axiarch/tasks/{task_id}/state.json` の共有現在値を分離する。既存ルート文書と `.axiarch/process-doc-history/` は保持する。新規・再開・移行・原子的更新・検査段階は `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md` を参照する。

Native state is separate from Markdown evidence.
In Codex, use `update_plan` when available and keep exactly one step in progress while work is active. If unavailable, record that limitation and continue with Markdown evidence.
In Claude Code, use the available native task tools when present and fall back only when unavailable.
In Google Antigravity, use `update_steps` and `update_focus` when available to keep the live progress checklist in sync with Markdown evidence.

ネイティブ状態はMarkdown証跡とは別物である。
Codexでは利用可能な場合 `update_plan` を使い、作業中は進行中ステップを1件だけ維持する。利用不能ならその理由を記録しMarkdown証跡で継続する。
Claude Codeでは利用可能なネイティブタスクツールを使い、利用不能な場合のみfallbackする。
Google Antigravityでは利用可能な場合 `update_steps` と `update_focus` を使い、ライブ進捗チェックリストをMarkdown証跡と同期する。

---

## 9. Execution Harness, Audit, and Evidence / 実行ハーネス・監査・証跡

The harness is mandatory procedure for non-trivial work.
It converts the rules into a concrete work cycle: plan, execute, inspect, audit, verify, record evidence, and ask for approval.
This is the Harness Engineering cycle that keeps rule compliance executable instead of merely descriptive.

ハーネスは非自明な作業における必須手順である。
ルールを、計画、実行、調査、監査、検証、証跡記録、承認依頼の具体的な作業サイクルへ変換する。
これは、ルール遵守を単なる説明ではなく実行可能な手順へ変えるハーネスエンジニアリングのサイクルである。

Required harness checks:

| Check | English | 日本語 |
|:--|:--|:--|
| Execution Harness | Follow the task lifecycle and fix loop | タスクライフサイクルと修正ループに従う |
| Role Pass | Inspect from the relevant professional viewpoints | 関連する専門視点で確認する |
| Audit Gate | Decide pass, pass with notes, or fail | pass、pass with notes、failを判定する |
| Evidence Packet | Record what changed, what was verified, and what risk remains | 変更、検証、残リスクを記録する |
| Human Approval Gate | Stop before approved-only actions | 承認必須行為の前で停止する |
| Delegation Protocol | Delegate safely only when supported | 対応している場合のみ安全に委任する |

---

## 10. Subagent and Main-Agent Execution / サブエージェントとメインエージェント

Subagents are optional accelerators, not a requirement.

サブエージェントは任意の加速手段であり、必須条件ではない。

If subagents are unavailable, the main agent performs the same role passes sequentially.
If subagents are available, the main agent may delegate bounded research, audit, documentation, or verification passes, but final judgment remains with the main agent.

サブエージェントが使えない場合、メインエージェントが同じロールパスを順番に実行する。
サブエージェントが使える場合、メインエージェントは範囲を限定した調査、監査、文書化、検証を委任してよい。ただし最終判断はメインエージェントに残る。

Do not stop solely to ask for "explicit subagent permission" when the current user request already asks for the read-only investigation and the runtime provides the needed delegation capability. For Codex Security Deep Security Scan or equivalent named workflows, explicit invocation of the workflow is treated as the user's request for its read-only worker fanout. If delegation is unavailable, say that the named deep workflow cannot be claimed as run, then use the documented fallback path or the main-agent sequential role passes when that still satisfies the user's goal.

現在のユーザー要求が読み取り専用調査を求めており、runtime が必要な委任機能を提供している場合、「サブエージェント明示許可」を求めるためだけに停止してはならない。Codex Security Deep Security Scan または同等の名前付き workflow では、その workflow の明示呼び出しを、読み取り専用 worker fanout へのユーザー要求として扱う。委任が利用できない場合は、名前付き deep workflow を実行済みと主張せず、文書化された fallback またはユーザー目的を満たすメインエージェント順次 role pass へ進む。

Subagents must not make final release decisions, stage, commit, push, deploy, tag, delete, perform destructive rewrites, change Class S / Universal rules, or accept residual risk without explicit human approval and main-agent review.

サブエージェントは、明示的な人間承認とメインエージェントレビューなしに、最終release判断、stage、commit、push、deploy、tag、削除、破壊的書き換え、Class S / Universal rules変更、残リスク受容を行ってはならない。

See `axiarch-harness/{lang}/SUBAGENT_DELEGATION_PROTOCOL.md`.

詳細は `axiarch-harness/{lang}/SUBAGENT_DELEGATION_PROTOCOL.md` を参照する。

---

## 11. Adapter Contract / アダプター契約

Tool-specific files exist only to help each agent discover Axiarch.

ツール固有ファイルは、各エージェントがAxiarchを発見するためだけに存在する。

Do not create new governance rule bodies inside tool-specific adapter directories such as `.agents/rules/`, `.cursor/rules/`, `.github/`, or similar native configuration paths.
When governance rules, prompts, harness procedures, or project state need to change, edit the canonical locations referenced by `AXIARCH.md`.

`.agents/rules/`、`.cursor/rules/`、`.github/` などのツール固有アダプターディレクトリ内に、新しいガバナンスルール本文を作成してはならない。
ガバナンスルール、プロンプト、ハーネス手順、プロジェクト状態を変更する場合は、`AXIARCH.md` が参照する正規の配置場所を編集する。

Adapter choices (only those needed by the selected agent are required; all others are optional):

アダプターは選択したエージェントが必要とするものだけ必須であり、それ以外は任意である。

| Adapter | Agent or surface | 役割 |
|:--|:--|:--|
| `AGENTS.md` | OpenAI Codex and other AGENTS.md readers | CodexおよびAGENTS.md標準対応ツール向け入口 |
| `CLAUDE.md` | Claude Code | Claude Code向け入口 |
| `.agents/rules/prompt_pointer.md` | Google Antigravity | Antigravity向け入口 |
| `.cursor/rules/axiarch.mdc` | Cursor | Cursor向け入口 |
| `.github/copilot-instructions.md` | GitHub Copilot | GitHub Copilot向け入口 |
| `.windsurfrules` | Windsurf | Windsurf向け入口 |

Adapter rules:

1. The adapter points to `AXIARCH.md`.
2. The adapter does not duplicate Universal, Blueprint, Harness, or Prompt content.
3. The adapter directory does not become a second rule store.
4. The adapter may keep only tool-required metadata such as frontmatter.
5. If `AXIARCH.md` is missing, inspect the available repository/history and authorized recovery paths first. Ask the owner only for an inaccessible source or an unresolved ownership decision; do not invent the missing rules.

アダプタールール:

1. アダプターは `AXIARCH.md` を指す。
2. アダプターはUniversal、Blueprint、Harness、Prompt本文を重複させない。
3. アダプターディレクトリを第二のルール置き場にしない。
4. アダプターにはfrontmatterなどツール上必要なmetadataだけを残してよい。
5. `AXIARCH.md` が存在しない場合、取得可能なリポジトリ・履歴と承認済み復旧経路を先に調べる。参照元にアクセスできない場合や人間所有の判断が残る場合だけ確認し、欠けた規則を創作しない。

---

## 12. Crystallization / 結晶化

At task closeout, scan for lessons that actually occurred in the task.
Do not add generic best practices, external research, or invented lessons unless the user explicitly requested that work and the evidence supports it.
Follow `axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md`.

タスク終了時には、そのタスクで実際に発生した教訓だけを確認する。
ユーザーが明示依頼し、証跡が裏付ける場合を除き、一般的ベストプラクティス、外部リサーチ、捏造した教訓を追加してはならない。
`axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md` に従う。

---

## 13. Closeout / 完了条件

A task is complete only when:

- The requested implementation or review is done
- Relevant task evidence is updated
- Verification has been run or the reason it could not run is recorded
- Audit verdict and residual risks are stated
- Crystallization has been checked for lessons that actually occurred
- The `axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md` Step 5 THRESHOLD CHECK has been run; when three or more unorganized lessons share one domain, completion is not declared until they are sublimated into the Blueprint
- No approval-bound action is silently taken

タスクは次を満たした場合にのみ完了である:

- 依頼された実装またはレビューが完了している
- 関連するタスク証跡が更新されている
- 検証が実行済み、または実行できなかった理由が記録されている
- 監査判定と残リスクが明示されている
- 実際に発生した教訓について結晶化チェックが済んでいる
- `axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md` Step 5 THRESHOLD CHECK を実行済みで、同一ドメインに未整理の教訓が3件以上あればBlueprintへ昇華するまで完了を宣言していない
- 承認必須行為を黙って実行していない

The final report should be concise, state what changed, name the verification results, call out remaining risks or approvals, and avoid overstating anything not verified.

最終報告は簡潔に、変更内容、検証結果、残リスクまたは必要な承認を示し、未検証事項を過大に述べてはならない。

---

## 14. Final Reminder / 最終リマインダー

The agent reads the end of files with high attention. The following reminders restate the core duties:

1. Load `AXIARCH.md` first for non-trivial Axiarch-governed work
2. Directly open relevant rule and harness files; index summaries alone are not enough
3. Record loaded files and task evidence
4. Verify with the agent's own tools whenever access exists
5. Preserve existing behavior and unrelated user changes
6. Stop for human approval before stage, commit, push, deploy, release, tag, destructive, sensitive, or irreversible actions

エージェントはファイル末尾を高い注意で読むため、以下に中核義務を再掲する:

1. Axiarch統治対象の非自明な作業では、まず `AXIARCH.md` をロードする
2. 関連するruleとharnessを直接開く。INDEX要約だけでは足りない
3. ロード済みファイルとタスク証跡を記録する
4. ツールアクセスがある限り、エージェント自身で検証する
5. 既存挙動と無関係なユーザー変更を守る
6. stage、commit、push、deploy、release、tag、破壊的操作、機微操作、不可逆操作の前で人間承認に停止する
