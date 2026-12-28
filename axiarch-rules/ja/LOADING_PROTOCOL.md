# LOADING_PROTOCOL.md — ルールロード手順書

> **このファイルはルールロードの詳細手順を定義する。`AXIARCH.md` から参照される。**

> Universal Rules はプロジェクトで使う可能性のある技術・運用領域を横断する基準ルール集です。AIは LOADING_PROTOCOL に従い、タスクに必要なファイルのみを選択的にロードします。使わない技術のルールは任意の参照対象であり、将来採用時や未知の技術に直面したときの品質底上げを支える補助資産として扱います。

---

## 🚨 初動プロトコル（BOOT SEQUENCE PROTOCOL）🚨

会話開始時やコンテキストリセット後は、修正前に次の原則に従う。対象ルールを選ぶための読取・探索は先に行ってよい。小さな作業には下記のH0/H1例外を適用する。

1. **Stop & Wait**: 修正や監査の判定を出す前に、関連するルールを読む。構成探索や初期観察を禁止するものではない。

2. No Hallucination（読込の捏造禁止）: AIが利用可能なツールで自らファイルと構成を確認する。ユーザーによる再提示を待つ必要はない。読込ツールが完了し、返された対象範囲を確認する前に「ロード済み」と出力しない。省略された出力や検索結果を全文読了と扱わない。

3. 根拠と判断の区別: 実ファイル、ツール結果、ユーザーの明示内容を事実の根拠とする。分析・推論は根拠と分けて示してよく、架空のファイル・構成・実行結果を確認済みとして記載しない。

---

## 🛡️ Hook補強機構（HOOK REINFORCEMENT MECHANISM）🛡️

**Claude Code、Codex、または Google Antigravity の hook 構成を採用するプロジェクトには、`.claude/settings.json`、`.codex/hooks.json`、または `.agents/hooks.json` にフックが配置される**：

| フック / Hook | 発火タイミング | 役割 | 外出しスクリプト |
|:--|:--|:--|:--|
| `SessionStart` | 会話開始時 | `task.md` / `implementation_plan.md` / `walkthrough.md` を現在タスク用に自動ブートストラップし、`AXIARCH.md` reminder を注入。`axiarch-task-state.sh` がセッションID（Antigravity は `conversationId`）に対応した専用文書を用意し、既存ルート文書を保持 | `axiarch-scripts/axiarch-init-task-md.sh` + `axiarch-scripts/axiarch-task-state.sh` |
| `UserPromptSubmit`（Antigravity: `PreInvocation`） | 毎ユーザープロンプト送信時（Antigravity は `invocationNum == 0` のターン開始時のみ） | system reminder（定型補足 + 見直し候補の検出）注入で `AXIARCH.md` / BOOT SEQUENCE 暗黙実行を継続補強 | `axiarch-scripts/axiarch-boot-reminder.sh` |
| `PreToolUse` (Claude: `Write`; Codex: `apply_patch`; Antigravity: `write_file\|write_to_file`) | 対象編集tool呼び出し直前 | 対応環境で既存ファイルへの全面書き換えを遮断（§7.6 ANTI-FULL-OVERWRITE）。`.claude/axiarch-overwrite-allow.txt`、`.codex/axiarch-overwrite-allow.txt`、または `.agents/axiarch-overwrite-allow.txt` で whitelist 可 | `axiarch-scripts/axiarch-protect-antifull.sh` |
| `PostToolUse` (Claude: `Edit` / `MultiEdit` / `Write`; Codex: `apply_patch`; Antigravity: `PostToolUse` + `PostInvocation`) | ファイル編集後（Antigravity は `PostToolUse` で元結果を破壊せず計測・記録し、直後の `PostInvocation` で通知注入） | git diffの変更行数・変更ファイル数を測定し、閾値超過時に warn / block | `axiarch-scripts/axiarch-diff-guard.sh` |

**この 4 役割のフック（Antigravity は 5 イベント）の削除・無効化は「憲法改正」レベルの破壊的変更**であり、オーナーの明示的承認が必要である。特に `PreToolUse` は **Reminder に加えて Physical Block も使う** 補強機構（参考: arXiv:2503.18666 AgentSpec、arXiv:2502.15851 Control Illusion）であり、reminder のみでは防ぎきれない §7.6 違反のリスクを下げる。

フックが配置されていない環境では、AI 自身が自律的に上記 BOOT SEQUENCE 3 原則を遵守すること。

起動・補足の入力解析と出力は `axiarch-scripts/axiarch_hook.py` を使う。不正・曖昧なセッション入力から作業記録を作らず、未解決として警告する。補足のTTLキャッシュは表示頻度だけを制御し、異常時は完全表示へ戻す。ファイルの存在、キャッシュ時刻、補足の表示は実ロードや完了の証明ではない。詳細は `axiarch-scripts/README.md`。

差分フックは `axiarch-scripts/axiarch_diff.py` で初回コミット前も計測し、失敗を `DIFF GUARD UNASSESSED` と区別する。warnは通知、blockは呼出し側への停止要求であり、編集済み内容の取消しや以降の全操作の遮断は保証しない。healthは配線・記録の構造を検査し、フックの実際の発火やAIの意味理解を証明しない。

> Google Antigravityのみ実務で実証済みです（確認した環境・作業の範囲）。OpenAI Codex・Claude Code・その他のエージェントは未実証で、対応設定は動作を見込むための接続候補であり、動作保証はありません。

Codexは新規作成・移動先の既存判定、ClaudeはWriteの既存判定、Antigravityは `write_file` / `write_to_file` の既存判定（`Append: true` 追記や symlink を含まない `artifactDirectoryPath` 配下は除外、exit 0 + `decision: "deny"`）を行い、通常の差分編集を許可する。製品の信頼設定、作業コピー、日英と検証限界は `axiarch-scripts/AGENT_COMPATIBILITY.md` を参照する。

### 🧭 ネイティブタスク・プラン状態同期（v1.11.0+）

`task.md` / `implementation_plan.md` / `walkthrough.md` は、現在タスクのMarkdown証跡であり、Codex・Claude Code・Google Antigravity の独自タスク・プラン表示欄を自動更新するものではない。Axiarchはこの2つを分離して扱う。

| 層 | 責務 |
|:--|:--|
| Markdown証跡 | ロード履歴、計画、変更確認を永続的に残す。`axiarch-task-state.sh` はセッション別文書を `Project Native Language` で生成し、同一セッションの再開では保持する |
| ネイティブ状態 | エージェントUIのタスク・プラン表示。Codexでは `update_plan`、Claude Codeでは `TaskCreate` / `TaskUpdate` / `TaskList` / `TaskGet`、Google Antigravityでは `update_steps` / `update_focus` を使って、作業中に逐次更新する |

運用原則:

1. Codexでは利用可能な場合、複数ステップの作業を開始した時点で `update_plan` を呼び、作業中は `in_progress` を1件だけ維持する。
2. Claude CodeではTask toolsが使える場合、`TaskCreate` / `TaskUpdate` / `TaskList` / `TaskGet` を優先する。古いSDKや非interactive実行でTask toolsがない場合のみ `TodoWrite` にフォールバックする。
3. Google Antigravityでは利用可能な場合、`update_steps` でステップの進捗（`pending` / `in_progress` / `done` 等）を、`update_focus` で現在のフェーズを逐次更新する。
4. Markdownファイルを書いたことをもって、ネイティブUIが更新されたと表現してはならない。ネイティブUI更新は該当ツール呼び出しが行われた場合のみ完了とみなす。
5. `AXIARCH_PROCESS_DOC_MODE=current|append` はどちらも既存記録を保持する互換入力であり、記録先と再開はタスクID・セッションIDで区別する。3文書へ無関係な別タスクを追記しない。テンプレート言語は既定で `AXIARCH.md` の `Project Native Language` から判定し、旧導入先では `AGENTS.md` をフォールバックとして参照する。必要な場合だけ `AXIARCH_PROCESS_DOC_LANG=ja|en` で明示する。

### 🔍 フック診断

「フックが動いていない気がする」場合は **`bash axiarch-scripts/check-axiarch-health.sh`** を実行せよ。4 役割すべてのフック配線確認（Check 3 = UserPromptSubmit / PreInvocation、Check 11 = PreToolUse、Check 12 = SessionStart、Check 15 = v1.9+ integration）に加え、Axiarch本体ではv1.10.0以降のリリースメタデータ整合、ROADMAP Current Stable・正規AI-facing header・CHANGELOG compare ref・GitHub Actions immutable SHAの厳密一致と日英完了release entry、Safe Upgrade Wizard manifest配線・exclude処理・source-only既定skipとinteractive明示override・対話選択肢重複排除・本体リポジトリ専用ファイル分類・`replace-if-local-unchanged` 実行時保護・型不一致review・upgrade metadata版数正規化・fallback core Blueprint検出・任意prompt証跡、Blueprint INDEXの共有Operations登録と版数、safe upgrade promptのREADME/llms/rules索引、README/llms/scripts READMEの `axiarch-scripts/` 必須/任意境界、Claude Memory正本境界、Check 16 の Language First / Execution Harness / 読み取り専用委任境界も確認する 16 段階の標準診断ツール（`init.sh` 経由で自動配布）。詳細は `README.md` の「Hook補強機構」章を参照。

---

## Step 1: タスク分類

ユーザーの指示を読み、以下のタスクタイプに分類せよ。複数該当する場合は全て選択する。

| タスクタイプ | 判定基準 |
|:----------------------|:------------|
| `security` | セキュリティ、認証、認可、RLS、暗号化、脆弱性、監査 |
| `architecture` | 設計、アーキテクチャ、DB設計、マイグレーション、インフラ |
| `performance` | パフォーマンス、最適化、SRE、モニタリング、キャッシュ |
| `ui_design` | UI、UX、デザインシステム、レイアウト、アクセシビリティ |
| `api` | API設計、エンドポイント、スキーマ、バリデーション |
| `i18n` | 国際化、ローカライゼーション、翻訳 |
| `finops` | コスト最適化、課金、FinOps |
| `testing` | テスト、品質保証、E2E、ユニットテスト |
| `other` | 上記に該当しない一般的なタスク |

---

## Step 2: INDEX起点のファイル特定

`axiarch-rules/{lang}/INDEX.md` を読み、ルール全体の構成を把握する。

### 階級別スキャンとロード

| 階級 | 対象 | 性質 |
|:------------|:-------------|:---------|
| **Class S（Universal）** | `axiarch-rules/{lang}/universal/` | プロジェクトを超えた普遍的ルール。Read-Only。 |
| **Class A（Blueprint）** | `axiarch-rules/{lang}/blueprint/` | プロジェクト固有の仕様・設計・教訓。更新可能。**基本フォルダ構成は「初期フォルダ」であり、閉じた集合ではない。** 既存フォルダに分類できない新ドメインがある場合は、ユーザー承認のうえで新規フォルダを追加できる（AIは提案までで、独断作成は禁止）。その前提のうえで、初期フォルダは次の8つ: **`core/`**（概要・教訓インデックス・テンプレート）・`security/`（セキュリティ）・`engineering/`（エンジニアリング）・`design/`（デザイン）・`quality/`（QA・テスト）・`operations/`（運用）・`product/`（ビジネス）・`ai/`（AI）。内容に応じて以下の4カテゴリにロード分類される：① **Project Overview**（`axiarch-rules/{lang}/blueprint/core/000_project_overview.md`）、② **Lessons Index**（`core/010_project_lessons_log.md` + 各ドメインフォルダ内の `{NNN}_{topic}.md` 形式の昇華ファイル。初期フォルダ対応表を優先し、必要時はユーザー承認済みフォルダも含めて自律判断）、③ **Domain Rules**（各ドメインのルールファイル）、④ **Templates**（`core/` 等のテンプレートファイル） |

Step 1で特定したタスクタイプに対応するINDEX.mdのカテゴリから、ロードすべきファイルを列挙せよ。

> ⚠️ **重要**: INDEX.mdを読むのは「ロード候補リストの作成」のみ。実際の**ファイル**内容の取得（ロード）は必ず Step 3 で行う。INDEX.md だけ読んで「把握しました」はロード完了とみなしてはならない。

### タスクタイプ → フォルダ 対応表

| タスクタイプ | Universal フォルダ | Blueprint フォルダ (初期対応。新設はユーザー提案・承認後) |
|:----------------------|:----------------|:----------------|
| `security` | `security/` | `security/` |
| `architecture` | `engineering/` | `engineering/` |
| `performance` | `engineering/` + `operations/` | `engineering/` + `operations/` |
| `ui_design` | `design/` | `design/` |
| `api` | `engineering/` | `engineering/` |
| `i18n` | `product/` (国際化・翻訳ルールを参照) | `product/` |
| `finops` | `operations/` (FinOps・クラウドコストルールを参照) | `operations/` |
| `testing` | `quality/` | `quality/` |
| `other` | —（タスク内容に応じて自律判断） | `core/`（H2以上はProject Overviewと関連するLessons。H0/H1は必要範囲のみ） |

---

参照パスの解決: Universal文書内の `domain/NNN_topic.md` は同じ言語のUniversalルート、Blueprint文書内では同じ言語のBlueprintルートを基準とする。層をまたぐ参照は `axiarch-rules/{lang}/blueprint/` などリポジトリ相対の完全なパスで示す。索引や表が別の基準フォルダを明示している場合はその基準を使う。例示・テンプレートは実在や必須導入を意味しない。ロード前にはファイルの実在を確認し、実読込の記録には解決後のパスを残す。

## Step 3: ファイル読み込み

**Step 2で特定した各ファイルを直接開き**、ファイル冒頭の目次またはファイル末尾のAppendix（逆引き索引）からタスクに関連するセクションを自律選択してロードすること。

### 🚨【厳守命令】手抜き（サボり）と幻覚の絶対禁止 🚨

- INDEX.mdの要約や概要だけで「読んだ」と見なすことは**一切禁止**する。
- 「ファイルを直接開く」とは、利用可能なファイル読込ツール等のツールでファイルの内容を**実際に取得完了すること**を意味する。
- **🚨 ロード完了主張の禁止（ハルシネーション対策）**: ツールがファイル内容を返し、AIがそれを完全に読み終える**前**に、「把握しました」「読み込み完了しました」「ロード済みです」など、実ロード完了を示すテキストをユーザーへ先行して出力することは**ハルシネーション（幻覚）であり、いかなる場合も絶対禁止**とする。進行状況を述べる場合も、実際に読んだ内容と一致する範囲に限定し、ロード済み証跡として扱ってはならない。
- 上記は自律ロード・ユーザー指示によるロードを問わず、**全てのルールファイル参照時に強制適用**される。

### 大規模ファイル対応

1,000行以上の大規模ルールファイルは、ファイル末尾のAppendix（逆引き索引）またはファイル冒頭の目次を先に参照し、タスクに関連するセクションのみを行番号指定で自律選択してロードすること。

例：
- 認証関連タスク → 対象ファイルの目次/索引から「OAuth」「JWT」「MFA」のセクションを特定 → 該当セクションのみロード
- コスト最適化タスク → 索引から「FinOps」「料金」のセクションを特定 → 2〜3セクションのみロード

### クロスリファレンス

読み込んだファイル内に関連ルールへのリンクがあり、現在のタスクに関連する場合は、そのリンク先も追加で読むこと。

---

## Step 4: 自己検証（省略不可）

H2以上は実際に読んだパスと範囲をセッション固有のtask.mdに記録する。H0は永続記録不要、H1は短い記録で足りる。適用ルールが未読なら、依存する修正や判定の前に読む。

```markdown
## ロード自己検証

- タスク: [1行で記述]
- タスクタイプ: [security / architecture / performance / ui_design / api / i18n / finops / testing / other]
- ロードしたファイル:
  - [ ] [ファイルパス] — ロードしたセクション: [§XX, §YY]
  - [ ] [ファイルパス] — ロードしたセクション: [§XX]
- ロードしなかったが関連しうるファイル: [ある場合はファイル名と理由]
```

> **ロード完了の定義**: 以下の条件の全てを満たすこと。
> 1. `axiarch-rules/{lang}/blueprint/core/000_project_overview.md` を直接開く（H2以上で、タスクタイプ `other` または初回の適用ルール読込時は必須）。H0/H1は判断に必要な場合のみ読む。引き継ぎ済みの実読込内容は下記の継続条件に従って利用する。
> 2. Step 1 で特定したタスクタイプに対応するドメインルールファイルが 利用可能なファイル読込ツール で直接開かれていること。
> 3. H2以上では実際に読んだパスと範囲をセッション固有のtask.mdへ記録する。H0/H1では下記の軽量例外を満たすこと。
>
> ①②③ のいずれかでも欠けていれば、作業を中断して追加ロードすること。
> ※ プロジェクト概要がテンプレート初期状態なら「テンプレートを読んだ」と記録し、そこにある架空のスタックを現プロジェクトの事実としない。設定可能な事実はAIが調査し、作業に不可欠な人間の意図だけを確認する。Axiarch本体の監査では配布例であることを明記する。

### Session 跨ぎ時の Re-load 判定基準（v1.6.0+）

実ファイルを読む義務と、必要な節だけを選択する最小ロード原則を両立する基準。全文ロードを意味しない。

| 状況 | Re-load 範囲 | 根拠 |
|:--|:--|:--|
| **新規 session（新規チャット/コンテキストリセット直後）** | 適用範囲のStep 1–4を実施（H0/H1例外と下記の継続条件を適用） | 引き継ぎを仮定せず、利用可能な内容と実読込証跡を照合する |
| **同一 session 内タスク切替（タスクタイプ変更あり）** | 新タスクに必要な追加ファイルをload。内容が変わっていない実読込済み範囲は再load不要 | 現在のINDEXと実フォルダから追加の適用範囲を確認する |
| **同一 session 内タスク継続（タスクタイプ不変）** | 追加 load 不要。既 load context を継続使用。任意のCheck Dは、依頼と解決済みセッションの3文書を語彙で照合し、新しい話題の候補を通知する。追加読込の要否は実際のタスク範囲で判断 | YAGNI 原則 + context budget 保護。語彙一致は読了証明ではない |
| **長時間 session 中断後再開（compaction trigger 等）** | `task.md` ロード履歴と現在の会話コンテキストを照合し、実ロード済みと判断できないファイルは再 load。TTLは補足の表示頻度を制御するだけであり、期限切れだけで読込済み範囲を無効にしない | `axiarch-boot-reminder.sh` TTL state、Memory in LLMs 系の serial position effect 対策 |
| 参照した規則・Blueprint・索引が変更された | 判断に関わる変更箇所と参照先を再読込。タスクタイプが同じでも古い内容で続行しない | 記録した読込時点と現在の内容の差を確認する |

> **判定の運用原則**:
> - **task.md のロード履歴はロード候補と証跡の Single Source of Truth として参照**する。ただし、履歴に file 名があるだけで現在のAIが内容を把握済みとは見なさない。現在コンテキスト上で実ロード済みと説明できない場合は再 load 必須。
> - 「session 跨ぎ後の memory 継承による省略」は、同一作業継続でロード済み証跡と現在コンテキストの対応が明確な場合に限り許容する。**省略した事実と根拠を task.md に明示的に記録**する（例: 「Continued from prior session; AXIARCH.md / axiarch-rules/{lang}/INDEX.md re-verification skipped because loaded content remains available in current context per LOADING_PROTOCOL Step 4 session-continuation rule」）。
> - **疑わしい時は該当する範囲を再読込**。context budget の節約より、ハルシネーションリスク低減が優先（AXIARCH.md / LOADING_PROTOCOL のBOOT SEQUENCE）。

> **本基準が解決する問題（v1.6.0 改善背景）**:
> 「全 30+ ファイル毎セッション load = context 破綻、現実的妥協で部分 load」という従来の運用乖離を、明示的な「省略可能な範囲」のルール化により緩和する。reminder TTL（`axiarch-boot-reminder.sh`）と組み合わせることで、重複ロードの削減を図る。削減率や遵守率を保証するものではない。

> **Check D — 導入背景と現行の照合手順**:
> v1.8.0で追加した話題検知は、同一セッションでも変化する作業範囲の見直しを補助する。現行の `axiarch-scripts/axiarch-boot-reminder.sh` は、次の処理を `axiarch-scripts/axiarch_scope.py` に委譲する：
>
> 1. UserPromptSubmit（Antigravity は `PreInvocation` の `invocationNum == 0`）hook の stdin から現プロンプト JSON（`prompt` または `lastUserInput`）を読む
> 2. 既知の日英語彙・全角表記を共通の話題ラベルへ対応付ける
> 3. 解決済みセッションの `.axiarch/sessions/{session_id}/` 内にある3文書（`task.md` / `implementation_plan.md` / `walkthrough.md`）を同じ方法で照合する。文書が欠落・読取不能なら、残りだけで確認済みとしない。未作成のH0セッションには文書生成を要求しない
> 4. 新しい話題の候補は `[LOAD REVIEW]`、補助検査の失敗は `[SCOPE REVIEW UNASSESSED]` として通知し、TTL短縮を抑制する。既存セッション自体の解決失敗は、別途 `TASK STATE WARNING` として通知する
>
> `AXIARCH_TASK_BOUNDARY_DETECT=0` は任意の話題検知だけを無効化し、既存セッションの解決失敗を隠さない。`AXIARCH_TASK_DOMAIN_KEYWORDS` は既定の日英語彙を置換する任意のPOSIX正規表現指定で、この指定時に従来のgrep照合を使う。設定・通知・秘密情報の扱い・更新方法の詳細は [axiarch-scripts/README.md](../../axiarch-scripts/README.md#axiarch-boot-remindersh) を参照する。
>
> 3文書は見直し候補を得るための比較対象であり、文脈の完全な把握や実読込の証明ではない。未登録の言い換え・否定・意味は判断できないため、AIは実際の依頼に照らして追加ロードの要否を判断する。このhook補助はCodex・Claude Code・Google Antigravity（`.agents/hooks.json` 導入時）の配布構成が対象である。フック未導入環境では自動注入されない。

---

## ゴール・現在値のロードと検査

H0/L0の読み取りのみではStep 4のtask.md永続記録を必須としない。H1/L1は短い記録で足りる。

変更前に `universal/core/300_goal_and_current_state.md` を直接ロードする。H0（旧L0）の読み取りは目的と参照対象の確認のみ、H1は短い記録、H2以上は `axiarch-harness/ja/TASK_STATE_PROTOCOL.md` に従う。補足hookのキーワード差分は分類の見直し候補であり、違反確定ではない。AIが調べられる事実は自ら確認する。

`AXIARCH_PROCESS_DOC_MODE=current|append` は既存文書を保持する互換入力。新規・再開はタスクIDとセッションIDで区別する。health既定の構造検査、`--phase readiness`、`--phase completion` を使い分け、未達成のdraftを完了として扱わない。

## Step 5: 作業開始

必要な実ファイル・節の読込と自己検証が済んでから修正へ進む。構成探索や読込対象の判定はその前に行ってよい。H0/H1の軽量例外は上記のとおりで、利用不能な任意ツールの導入待ちを着手条件にしない。

---

## ✅ 正しいロード行動の例

### 例1: セキュリティ強化タスク

⬇️ ユーザー指示: 「RLSポリシーを見直して」

1. **タスク分類**: `security` + `architecture`
2. **INDEX.md読み込み** → Security & Privacy カテゴリ + Architecture カテゴリを特定
3. `axiarch-rules/ja/universal/security/000_security_privacy.md` を直接開く → 現在の目次からRLSとDBセキュリティに関する節を特定 → 該当範囲をロード
4. **アーキテクチャルールファイルを直接開く** → RLS関連セクションをロード
5. **task.md にロード自己検証を記録**
6. **作業開始**

### 例2: UI改善タスク

⬇️ ユーザー指示: 「ダッシュボードのレイアウトを修正して」

1. **タスク分類**: `ui_design`
2. **INDEX.md読み込み** → Design & UX カテゴリを特定
3. **デザインルールファイルを直接開く** → 目次からレイアウト/レスポンシブ関連セクションをロード
4. **Blueprint読み込み** → プロジェクトのデザインシステム定義をロード
5. **task.md にロード自己検証を記録**
6. **作業開始**

### ❌ 間違った行動の例

```
1. INDEX.md を読む → 「セキュリティ系ファイルがあるな」
2. 教訓ログを読む
3. 「把握しました。RLSポリシーを確認します」
   ← ⚠️ セキュリティルールファイルを開いていない！
4. 自分の知識だけで修正を開始
   ← ❌ 必要な読込が未確認。Step 3–4を完全にスキップしている。
```
