<div align="center">

# 🏰 Axiarch

## 憲法駆動型 AIエージェントガバナンスフレームワーク

## Constitution-Driven AI Agent Governance Framework

[![Release](https://img.shields.io/github/v/release/hiroyuki-miyauchi/axiarch?label=Version&color=brightgreen)](https://github.com/hiroyuki-miyauchi/axiarch/releases)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Rules](https://img.shields.io/badge/Universal_Rules-55_files-green.svg)](#-universal-rules-55-files--jaen)
[![Languages](https://img.shields.io/badge/Languages-🇯🇵_🇺🇸_Bilingual-orange.svg)](#-同梱内容--whats-included)
[![Production Validated](https://img.shields.io/badge/Production_Validated-Antigravity-green.svg)](#-aiエージェント互換性--ai-agent-compatibility) [![Extended](https://img.shields.io/badge/Extended-Pointer_Only_No_Guarantee-yellow.svg)](#-aiエージェント互換性--ai-agent-compatibility)

[日本語](#-axiarchアクシアークとは) ・ [English](#-what-is-axiarch-ax-ee-ark)

</div>

> 版数とタグ参照はこのソースの公開対象版を示します。未マージのリリース準備ブランチでは未公開の場合があります。導入前に [公開済みRelease](https://github.com/hiroyuki-miyauchi/axiarch/releases/latest) を確認してください。
> Version metadata and tag references identify this source's intended release. They may be unpublished on an unmerged release-preparation branch; check the published Release before installation.

> 安定版: `1.19.0`。以下の導入・更新例はこの版のタグを参照します。既存の導入先はdry-runで差分を確認し、固有状態を保持して更新してください。[v1.19.0の変更履歴](CHANGELOG.md#1190--2026-12-28)
> Stable release: `1.19.0`. Installation and upgrade examples below reference this version. Existing adopters should review a dry-run and preserve project-specific state when upgrading. [v1.19.0 changes](CHANGELOG.md#1190--2026-12-28)

---

## 🇯🇵 Axiarch（アクシアーク）とは

**Axiarch（アクシアーク）** は、**憲法駆動型の AIエージェントガバナンスフレームワーク（Constitution-Driven AI Agent Governance Framework）**です。
「普遍憲法（Universal・不変）」と「固有ルール（Blueprint・可変）」の明確な責務分離、さらにそれを実行駆動する「プロンプト（Prompts・任意層）」という **3層統合ガバナンス・アーキテクチャ** が Axiarch の中核です。v1.12.0系では `AXIARCH.md` を正本入口にし、`AGENTS.md` や各ツール固有ファイルは `AXIARCH.md` を読むための薄いアダプターとして扱います。AI支援開発におけるハルシネーションや品質ドリフト（退行）のリスクをこの構造によって軽減し、操縦者のスキルレベルに依存しすぎない形で、プロジェクト全体の最低品質（Quality Floor）を底上げすることを狙います。

v1.12.0では、これに加えて **ハーネスエンジニアリング（Harness Engineering）** を明示的に導入しました。これは第4のルール層ではなく、Universal / Blueprint / Prompts の3層を、実行、監査、役割パス、証跡、人間承認、サブエージェント委任まで落とし込むための運用工学です。つまり「何を守るべきか」だけでなく、「AIエージェントがどの順番で実行し、どこで止まり、何を証跡として残すか」まで標準化します。

> **AGENTS.md オープン標準との関係**: Axiarch は、広く普及した [`AGENTS.md`](https://agents.md/) 標準（多くのコーディングエージェントが読む共通フォーマット）と**競合せず共存**します。`AGENTS.md` / `CLAUDE.md` / `.cursor/rules` 等の各ツール固有ファイルは、いずれも正本 `AXIARCH.md` を指す**薄いアダプター**として配布されます。これは「同じルールを複数フォーマットで二重管理する」という採用先最大の摩擦を避けるための設計です。`AGENTS.md` を入口として読むエージェントは、そのアダプター経由で `AXIARCH.md`（3層 + ハーネス + 結晶化の正本）へ到達します。`AGENTS.md` 標準のディレクトリ階層オーバーライド（nearest-file）に相当するプロジェクト固有の差分は、Blueprint 層（可変）で表現します。

AxiarchはAIエージェントの品質の底上げを支えるガバナンス層です。AXIARCH.mdを正本とし、選択したエージェントのアダプターから参照します。Google Antigravityのみ実務で実証済みです（確認した環境・作業の範囲）。OpenAI Codex・Claude Code・その他のエージェントは未実証で、対応設定は動作を見込むための接続候補であり、動作保証はありません。

### 設計思想

- **プロンプト集ではありません。** **操縦者が変わっても最低品質の床（Quality Floor）を保ちやすくする**、多層ガバナンス設計です。
- **操縦者に依存しすぎない品質ベースライン。** シニアエンジニアが使っても初心者が使っても、同一の憲法基準を参照できる状態を作ります。
- **3層ガバナンス分離。** 「不変の憲法基準（Universal）」と「プロジェクトで成長する動的仕様（Blueprint）」の責務を分離し、AIの「コンテキスト忘却」や「ルール形骸化」のリスクを構造的に下げます。
- **ハーネスエンジニアリング。** ルールを読むだけで終わらせず、実行手順、監査ゲート、証跡、承認境界へ接続し、非対応ツールでもメインエージェントが同じパスを順番に実行できる状態にします。

### なぜ必要か

| ガバナンスなし | Axiarchあり |
|:-------------|:--------------------------|
| AIが「それっぽいが壊れている」コードを生成 | Bug / Warning低減ポリシーを憲法で基準化 |
| 品質が操縦者のスキルに過度に依存 | Universal Rulesが最低品質の床を設定 |
| 仕様なしの vibe coding | Blueprint First：コードより先に仕様を定義 |
| セッション間で知見が消失 | 教訓ログが知見をルールに結晶化 |
| AIがプロジェクト構造を幻覚で生成 | Boot Sequence Protocol：実ファイルを読んでから判断する |

### アーキテクチャ

```text
┌─────────────────────────────────────────────────────────────┐
│ 第1層: Universal (普遍憲法 / Immutable)                       │
│ ├─ AXIARCH.md (正本入口 / Canonical Protocol)                 │
│ ├─ AGENTS.md / CLAUDE.md / tool pointers (薄い入口)             │
│ └─ Universal Rules (55ファイル: 不変の普遍的基準)               │
├─────────────────────────────────────────────────────────────┤
│ 第2層: Blueprint (固有仕様 / Mutable)                         │
│ └─ プロジェクト概要、機能仕様、教訓ログ等の可変ルール                │
├─────────────────────────────────────────────────────────────┤
│ 第3層: Prompts (実行エンジン / Optional)                       │
│ └─ 監査・品質底上げタスク用の任意プロンプト・フレームワーク          │
├─────────────────────────────────────────────────────────────┤
│ Execution Harness (実行ハーネス)                              │
│ └─ ハーネスエンジニアリング: 実行、監査、証跡、人間承認、委任       │
├─────────────────────────────────────────────────────────────┤
│ 実行ドキュメント — タスク単位                           ← 生成   │
│ task.md, implementation_plan.md, walkthrough.md             │
├─────────────────────────────────────────────────────────────┤
│ フィードバックループ — 結晶化                           ← 継続的 │
│ 教訓 → ルール(第2層) → より良い教訓                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🇺🇸 What is Axiarch (AX-ee-ark)?

**Axiarch** is a **Constitution-Driven AI Agent Governance Framework**.
It is designed to help govern AI-assisted work and reduce the risk of quality drift, hallucinations, and uncontrolled AI behavior through a **Three-Layer Governance Architecture**: Layer 1 **Universal** (Immutable Constitution), Layer 2 **Blueprint** (Mutable Project State), and Layer 3 **Prompts** (Optional Execution Triggers).

v1.12.0 also introduces explicit **Harness Engineering**. This is not a fourth rule layer; it is the operational engineering that turns the three-layer model into execution, audit gates, role passes, evidence packets, human approval boundaries, and optional subagent delegation. In practice, it standardizes not only what agents must obey, but also the order of execution, where they must stop, and what evidence they must leave behind.

> **Relationship to the AGENTS.md open standard**: Axiarch **coexists with, rather than competes against,** the widely adopted [`AGENTS.md`](https://agents.md/) standard (the common format many coding agents read). Tool-native files such as `AGENTS.md` / `CLAUDE.md` / `.cursor/rules` are all distributed as **thin adapters** that point to the canonical `AXIARCH.md`. This avoids the biggest adopter friction — maintaining the same rules duplicated across multiple formats. An agent that reads `AGENTS.md` as its entrypoint reaches `AXIARCH.md` (the canonical source for the three layers + harness + crystallization) through that adapter. Project-specific deltas — analogous to the `AGENTS.md` standard's nearest-file directory override — are expressed in the mutable Blueprint layer.

Axiarch uses AXIARCH.md as its canonical protocol and provides optional agent adapters. Only Google Antigravity has been validated in practical use, within the observed environments and tasks. OpenAI Codex, Claude Code and other agents are unverified; supplied adapters are compatibility candidates with no operation guarantee.

### Core Design Philosophy

- **Not a prompt collection.** It is a **multi-layered governance architecture** that makes minimum quality standards easier to maintain with less dependence on operator skill.
- **Less operator-dependent quality baseline.** Whether a senior engineer or a beginner uses the AI, the constitution keeps the same standards visible and actionable.
- **Three-layer separation.** By decoupling "Immutable Universal standards" from "Mutable Blueprint states", Axiarch reduces the risk of context amnesia and rule atrophy.
- **Harness Engineering.** Axiarch connects rules to execution procedures, audit gates, evidence, and approval boundaries so the same path can be followed sequentially by the main agent even when subagents are unavailable.

### The Problem

| Without Governance | With Axiarch |
|:-------------------|:--------------------------|
| AI generates code that "looks right" but breaks silently | Constitution defines a bug/warning reduction policy as a quality standard |
| Quality depends heavily on the operator's skill | Universal Rules set a minimum quality floor |
| No structure for specs → vibe coding | Blueprint First: specs before code for major changes |
| Lessons learned are lost between sessions | Lessons Log crystallizes knowledge into rules |
| AI hallucinates project structure and rules | Boot Sequence Protocol: read actual rule files before acting |

### Architecture

```text
┌───────────────────────────────────────────────────────────────┐
│ Layer 1: Universal (Immutable Constitution)                   │
│ ├─ AXIARCH.md (Canonical Protocol)                            │
│ ├─ AGENTS.md / CLAUDE.md / tool pointers (thin adapters)       │
│ └─ Universal Rules (55 files / Immutable Universal Standards) │
├───────────────────────────────────────────────────────────────┤
│ Layer 2: Blueprint (Mutable Project State)                    │
│ └─ Project Overview, Feature Specs, Lessons Log               │
├───────────────────────────────────────────────────────────────┤
│ Layer 3: Prompts (Optional Execution Framework)               │
│ └─ Task-specific prompts for audit, QA, and upgrade execution │
├───────────────────────────────────────────────────────────────┤
│ Execution Harness                                             │
│ └─ Harness Engineering: execution, audit, evidence, approval  │
├───────────────────────────────────────────────────────────────┤
│ Execution Documents — Per-Task                       ← Gen.   │
│ task.md, implementation_plan.md, walkthrough.md               │
├───────────────────────────────────────────────────────────────┤
│ Feedback Loop — Crystallization                      ← Cont.  │
│ Lessons → Rules(Layer 2) → Better Lessons                     │
└───────────────────────────────────────────────────────────────┘
```

---

## 🔌 AIエージェント互換性 / AI Agent Compatibility

| 位置づけ / Role | Agent | Native Config | Canonical Entry |
|:----------------|:------|:--------------|:----------|
| 未実証・動作保証なし / Unverified compatibility candidate | **OpenAI Codex** | `AGENTS.md` adapter + `.codex/hooks.json` | `AXIARCH.md` |
| 未実証・動作保証なし / Unverified compatibility candidate | **Claude Code** | `CLAUDE.md` adapter + `.claude/settings.json` (4 hooks) | `AXIARCH.md` |
| ✅ **Production-Validated Primary** — 実運用で稼働確認済み / Production-validated primary | **Google Antigravity** | `.agents/rules/prompt_pointer.md` adapter + `.agents/hooks.json` | `AXIARCH.md` |
| ⚠️ **Extended Pointer Only** — 拡張ポインターのみ（未検証・動作保証なし） / Extended pointer only (unverified, no operation guarantee) | **Cursor** | `.cursor/rules/*.mdc` adapter | `AXIARCH.md` |
| ⚠️ **Extended Pointer Only** — 拡張ポインターのみ（未検証・動作保証なし） / Extended pointer only (unverified, no operation guarantee) | **GitHub Copilot** | `.github/copilot-instructions.md` adapter | `AXIARCH.md` |
| ⚠️ **Extended Pointer Only** — 拡張ポインターのみ（未検証・動作保証なし） / Extended pointer only (unverified, no operation guarantee) | **Windsurf** | `.windsurfrules` adapter | `AXIARCH.md` |
| ⚠️ **Unverified** — 未検証（動作保証なし） / Unverified (no operation guarantee) | **Aider / Zed / Other** | Various | `AXIARCH.md` |

> [!NOTE]
> **JA**: 各AIエージェントには**固有の設定ディレクトリ**があります（例: Cursorは `.cursor/rules/`、Copilotは `.github/copilot-instructions.md`）。Axiarchの正本は `AXIARCH.md` で、`AGENTS.md` や各ツール固有ファイルは `AXIARCH.md` を読むための薄いアダプターです。ツール固有のセットアップの代替ではありません。
>
> **EN**: Each AI agent has its **own native configuration directory** (e.g., `.cursor/rules/` for Cursor, `.github/copilot-instructions.md` for Copilot). The Axiarch source of truth is `AXIARCH.md`; `AGENTS.md` and tool-native files are thin adapters that point to it. They are NOT replacements for tool-specific setup.

> [!IMPORTANT]
> Google Antigravityのみ実務で実証済みです（確認した環境・作業の範囲）。OpenAI Codex・Claude Code・その他のエージェントは未実証で、対応設定は動作を見込むための接続候補であり、動作保証はありません。
>
> Only Google Antigravity has been validated in practical use, within the observed environments and tasks. OpenAI Codex, Claude Code and other agents are unverified; supplied adapters are compatibility candidates with no operation guarantee.

> [!TIP]
> **JA**: フォルダ名 `axiarch-rules/` は出自を反映していますが、ルールファイル自体は純粋なMarkdownであり、ツール固有の実行時依存はありません。
>
> **EN**: The folder name `axiarch-rules/` reflects its origin, but the rule files themselves are pure Markdown with no tool-specific runtime dependency.

### 🧭 Glob-Scoped Rules / パススコープ付きルール（v1.9.0）

Cursor など `globs:` を解釈する環境向けに、`.cursor/rules/axiarch.mdc` は `globs: "**/*"` を明示したリポジトリ全体の入口として扱います。Axiarchの正本入口は `AXIARCH.md` であり、詳細なルール本体は `AXIARCH.md` から `axiarch-rules/` をロードします。`.cursor/rules/` に個別ルールを増やしません。

将来の path-scoped rules は、Universalルール本文の先頭に次のような `paths:` frontmatter を追加する形を標準候補とします。これは対象ファイル種別ごとのロード優先度を示す補助情報であり、該当しないルールを禁止するものではありません。

```yaml
---
paths:
  - "src/**/*.{ts,tsx}"
  - "app/**/*.{ts,tsx}"
scope: "web-frontend"
---
```

For environments that understand `globs:`, `.cursor/rules/axiarch.mdc` acts as the repository-wide entrypoint with `globs: "**/*"`. `AXIARCH.md` remains the canonical entrypoint, and detailed rule bodies are loaded from `axiarch-rules/` through it. Do not create duplicated rule files under `.cursor/rules/`.

Future path-scoped rules may use `paths:` frontmatter on Universal rule files. This metadata is a loading hint for relevant file types, not a hard exclusion of other rules.

---

## 📦 同梱内容 / What's Included

### 🏛️ 最上位プロトコル / Top-Level Protocol

| File | JA | EN |
|:-----|:---|:---|
| `AXIARCH.md` | Axiarch正本入口。言語、優先順位、ロード、実行ハーネス、人間承認境界を定義 | Canonical Axiarch entrypoint for language, hierarchy, loading, execution harness, and approval boundaries |
| `AGENTS.md` | AGENTS標準を読む環境向けの薄いアダプター | Thin adapter for AGENTS.md readers |

### 🧩 Execution Harness / 実行ハーネス

Execution Harness は、v1.12.0で明示化したハーネスエンジニアリングの実装単位です。Universal / Blueprint / Prompts の3層を置き換えるものではなく、3層で定義した判断基準を、タスクレベル、実行順序、監査Verdict、証跡パケット、人間承認境界、任意のサブエージェント委任へ接続します。

The Execution Harness is the implementation unit for the Harness Engineering concept introduced in v1.12.0. It does not replace Universal, Blueprint, or Prompts; it connects those three layers to task levels, execution order, audit verdicts, evidence packets, human approval boundaries, and optional subagent delegation.

読み取り専用のサブエージェント委任は、それ自体では人間承認ゲートではありません。ユーザーが deep audit、security scan、徹底レビューなどを求めた場合、名前付き workflow が必要とする読み取り専用 worker fanout はその要求に含まれます。Codex Security Deep Security Scan などで委任機能が利用できない場合は、正式な Deep Security Scan を実行済みとは主張せず、通常 scan またはメインエージェント順次 role pass へフォールバックします。

Read-only subagent delegation is not a Human Approval Gate action by itself. When the user asks for a deep audit, security scan, exhaustive review, or similar investigation, the request includes the read-only worker fanout required by the named workflow. If delegation is unavailable for workflows such as Codex Security Deep Security Scan, agents must not claim the formal deep workflow ran; they should use the ordinary scan or main-agent sequential role-pass fallback.

| File | JA | EN |
|:-----|:---|:---|
| `axiarch-harness/{lang}/EXECUTION_HARNESS_PROTOCOL.md` | タスクレベルと実行ライフサイクル | Task levels and execution lifecycle |
| `axiarch-harness/{lang}/TASK_STATE_PROTOCOL.md` | セッション・タスク記録、証拠と検査段階 | Session/task records, evidence and validation phases |
| `axiarch-harness/{lang}/AUDIT_GATE_PROTOCOL.md` | 監査Verdictと修正ループ | Audit verdicts and fix loop |
| `axiarch-harness/{lang}/ROLE_PASS_PROTOCOL.md` | Planner / Implementer / Reviewer / QA / Docs / Release Safetyの役割パス | Planner / Implementer / Reviewer / QA / Docs / Release Safety role passes |
| `axiarch-harness/{lang}/EVIDENCE_PACKET_PROTOCOL.md` | 完了時の証跡パケット | Closeout evidence packet |
| `axiarch-harness/{lang}/HUMAN_APPROVAL_GATE.md` | stage、commit、push、deploy、DB適用などの人間承認境界 | Human approval boundary for stage, commit, push, deploy, DB apply, and related actions |
| `axiarch-harness/{lang}/SUBAGENT_DELEGATION_PROTOCOL.md` | サブエージェント任意利用、読み取り専用委任の承認境界、メインエージェント順次実行フォールバック | Optional subagent delegation, read-only delegation approval boundary, and main-agent sequential fallback |

### 📚 Universal Rules (55 files × JA/EN)

> Universal Rules はプロジェクトで使う可能性のある技術・運用領域を横断する基準ルール集です。AIは LOADING_PROTOCOL に従い、タスクに必要なファイルのみを選択的にロードします。使わない技術のルールは任意の参照対象であり、将来採用時や未知の技術に直面したときの品質底上げを支える補助資産として扱います。
>
> Universal Rules is a baseline governance rule library across technology and operational domains. The AI selectively loads only what each task requires, following LOADING_PROTOCOL. Rules for technologies your project does not currently use are optional reference assets that help raise the quality floor when those technologies become relevant.

| Category | Files | JA | EN |
|:---------|:------|:---|:---|
| Core & Mindset | 4 | 開発哲学、主要方針、**ゴールと現在値の起動時契約** | Development philosophy, primary directive, **goal & current-state boot contract** |
| Product & Business | 10 | プロダクト戦略、市場検証、GTM、収益、価格、グロース、ブランド、ASO、IR | Product strategy, market validation, GTM, revenue, pricing, growth, brand, ASO, IR |
| Design & UX | 1 | デザインシステム、A11y | Design system, accessibility |
| Engineering | 18 | コード品質(141§)、API、Supabase、**プログラミング言語ガバナンス**、Web、CMS、Flutter、Native、**React Native**、Firebase、AWS、**クラウド・アプリケーションプラットフォーム統治**、**Microsoft Azure**、**Git Workflow**、**バッチ・バックフィル・失敗計数**、**データ整合・リコンシリエーション**、**キャッシュ規律**、**データコントラクト** | Code quality (141§), API, Supabase, **programming language governance**, Web, CMS, Flutter, Native, **React Native**, Firebase, AWS, **cloud and application platform governance**, **Microsoft Azure**, **Git Workflow**, **batch/backfill & failure accounting**, **data reconciliation**, **caching discipline**, **data contracts** |
| AI & Data | 2 | AIエンジニアリング、データ分析 | AI Engineering, Data Analytics |
| Operations | 8 | 内部ツール、営業・BizDev、HR、CX、SRE、インシデント、**キャパシティ・スケール崖**、パートナーシップ | Internal tools, sales/BizDev, HR, CX, SRE, incident response, **capacity & scale cliffs**, partnerships |
| Security & Legal | 10 | セキュリティ、データガバナンス、OSSコンプライアンス、知的財産、認証・パスキー、OAuth/OIDC連携・SSO、ステップアップ・OTP、認可(ReBAC/Zanzibar)、非人間/ワークロード/AIエージェントID、MCPセキュリティ | Security, data governance, OSS compliance, IP, authentication & passkeys, OAuth/OIDC federation & SSO, step-up & OTP, authorization (ReBAC/Zanzibar), non-human/workload/AI-agent identity, MCP security |
| QA & FinOps | 2 | テスト戦略、クラウドFinOps | Test strategy, Cloud FinOps |
| Global & Governance | 3 | i18n、ガバナンス、言語プロトコル | i18n, governance, language protocol |

言語横断の採用・品質・チーム統制の正本。主要frontend／backend／mobile／infra言語、JVM／BEAM／関数型、長期運用資産、科学技術計算、accelerator／GPU、shader、eBPF、query／semantic／observability／infra DSL、公開library／SDK／packageのsource・binary・behavior互換性、consumer matrix、immutable配布、生成SDK、組織ownershipに加え、notebook／literate computational artifactのclean execution、rich output、production job、team引継ぎを、evaluator・権限・lineage・費用・effective artifact・exitまで統治: [日本語](axiarch-rules/ja/universal/engineering/320_programming_language_governance.md) / [English](axiarch-rules/en/universal/engineering/320_programming_language_governance.md)

React NativeのNew Architecture・両OS品質・OTA・企業チーム統制: [日本語](axiarch-rules/ja/universal/engineering/420_react_native.md) / [English](axiarch-rules/en/universal/engineering/420_react_native.md)

Vercel、Supabase、Firebase、Cloudflare、hyperscaler、enterprise／regional／sovereign cloud、AWS Amplify／Appwrite／Convex等のBaaSを、選定・共有責任・リリース・データ・SDK lifecycle・async event delivery・local／emulator fidelity・managed conformance・integration lifecycle・multi-service aggregate releaseに加え、capability manifest・trust surface・identity portability・service EOLまで統治: [日本語](axiarch-rules/ja/universal/engineering/520_cloud_application_platforms.md) / [English](axiarch-rules/en/universal/engineering/520_cloud_application_platforms.md)

Microsoft Azureのlanding zone、Microsoft Entra、Azure Policy、IaC、managed compute、SDK lifecycle、Azure Functionsのmanaged／Preview／Custom Handler・worker model・hosting plan、network、data、messaging、observability、DR、FinOps、企業チーム統制、退出: [日本語](axiarch-rules/ja/universal/engineering/530_azure_cloud.md) / [English](axiarch-rules/en/universal/engineering/530_azure_cloud.md)

### 📐 Blueprint (プロジェクト固有テンプレート / Project-Specific Templates)

| File | JA | EN |
|:-----|:---|:---|
| `core/000_project_overview.md` | プロジェクト概要テンプレート | Project overview template |
| `core/010_project_lessons_log.md` | 教訓ログ | Lessons log |
| `core/998_feature_spec_template.md` | **機能仕様テンプレート（Blueprint Firstの核）** — 受け入れ条件(Given/When/Then)を機能単位で必須化 | **Feature spec template (Blueprint First core)** — Acceptance Criteria (Given/When/Then) required per feature |
| `core/999_project_specific_template.md` | プロジェクト固有ルールテンプレート | Project-specific rule template |

### 🔧 基盤 / Infrastructure

| File | JA | EN |
|:-----|:---|:---|
| `axiarch-rules/{lang}/LOADING_PROTOCOL.md` | 5ステップのルールロード手順 | 5-step rule loading protocol |
| `axiarch-rules/{lang}/CRYSTALLIZATION_PROTOCOL.md` | 教訓の自動結晶化プロトコル | Lesson auto-crystallization protocol |
| `axiarch-rules/{lang}/INDEX.md` | 全ルールの詳細索引 | Detailed index of all rules |
| `axiarch-rules/{lang}/compliance_matrix.md` | 要件対照表 | Compliance matrix |

### 🎯 プロンプト集 / Prompt Library

> プロンプトは用途別フォルダ（`develop/`, `audit/`, `govern/`, `operate/`）に整理されています。
> Prompts are organized into role-based folders (`develop/`, `audit/`, `govern/`, `operate/`).

**🚀 develop/ — 開発・実行 / Development & Execution**

| File | JA | EN |
|:-----|:---|:---|
| `develop/feature_development.md` | 新機能実装・既存改修・バグ修正・憲法監査を網羅的に実行するプロンプト | Comprehensive prompt for new feature implementation, improvement, bug fixing, and compliance auditing |
| `develop/refactoring_audit.md` | 既存コードの動作を保ったまま構造・型安全・DRY原則を高い水準まで改善する非破壊的リファクタリング監査プロンプト | Non-destructive refactoring audit — elevate structure, type safety, and DRY principles without changing existing behavior |
| `develop/push_execute.md` | 品質ゲート・DB整合性確認・ブランチ戦略遵守を経たGit Push実行プロンプト | Quality gate, DB integrity check, branch strategy compliance, and Atomic Push execution |
| `develop/ci_fix.md` | CI/CD失敗時のエラー再現・根本原因分析・修正・ルール還元を一貫実行するプロンプト | CI/CD failure error reproduction, root cause analysis, fix, and rule feedback |
| `develop/safe_upgrade_execute.md` | 既存Axiarch採用プロジェクトをmanifestに基づいて選択アップグレードし、source-only既定skip・明示選択・対話選択肢重複排除を扱う実行プロンプト | Manifest-based selective upgrade execution prompt for existing Axiarch adopter projects, including source-only default skip with explicit selection and deduplicated interactive choices |

**🔍 audit/ — 品質・整合性監査 / Quality & Integrity Auditing**

| File | JA | EN |
|:-----|:---|:---|
| `audit/fullstack_qa_audit.md` | セキュリティ・プライバシーの継続改善を筆頭に実務で検証可能な品質観点6柱・優先度付き報告（Critical/High/Medium）・ROI提案・Domain Distributionによる知見還元を含む統合監査プロンプト | Full-Stack QA & Strategic audit — 6-Pillar operational quality review with priority reporting, ROI proposals, Domain Distribution knowledge feedback |
| `audit/api_architecture_audit.md` | API設計・DTO義務・ゼロトラスト・オムニチャネル対応を軸とした全方位構造監査プロンプト | Omni-directional structural audit — API design, DTO obligations, Zero Trust, and omnichannel readiness |
| `audit/data_integrity_audit.md` | JSON逃がし・Hybrid Sync・Split Brain・ハリボテ実装を検知するデータ整合性監査プロンプト | Data integrity audit — JSON dump detection, Hybrid Sync / Split Brain elimination, and facade detection |
| `audit/system_integrity_audit.md` | 型安全性・API/DB同期・ハリボテ検知・データマネタイズ戦略を軸としたシステム全体整合性監査プロンプト | System integrity audit — type safety, API/DB sync, facade detection, and data monetization readiness |
| `audit/deep_optimization_audit.md` | メディア/LCP/SSR最適化漏れの根本原因特定・改善を軸としたシステム全体の深層最適化監査プロンプト | Deep optimization audit — media/LCP/SSR gap root cause detection, improvement, and full-system integrity |

**⚖️ govern/ — コンプライアンス・ガバナンス / Compliance & Governance**

| File | JA | EN |
|:-----|:---|:---|
| `govern/compliance_inspector_audit.md` | Universal/Blueprint法への準拠状況を点検する8つの重大憲法違反フレームワークに基づく深層コンプライアンス監査プロンプト | Deep constitutional compliance audit — 8 Major Constitutional Violations framework |
| `govern/constitution_compliance_audit.md` | 7つの重大憲法違反（アーキテクチャ・収益化統合・型安全・最適化・ハリボテ・根本原因）を軸とした深層憲法遵守スキャンプロンプト | Constitutional compliance scan — 7 Major Violations framework |
| `govern/governance_auditor.md` | 8つの柱（Security/Business/Legal/AI/Architecture/保守性/UX/Performance）で行う全方位ガバナンス監査プロンプト | Holistic governance audit — 8-Pillar framework with structured report format |
| `govern/blueprint_governance_audit.md` | 開発知見をBlueprintルールに結晶化する網羅的監査プロンプト | Comprehensive audit prompt to crystallize development insights into Blueprint rules |
| `govern/localization_audit.md` | プロジェクト母語UIの網羅確認・LTV・AI/GEO・法務の全方位ローカリゼーション監査プロンプト | Localization audit — reducing lazy non-native UI text and reviewing native-language UI coverage |

**🛡️ operate/ — インシデント・参入 / Incident Response & Onboarding**

| File | JA | EN |
|:-----|:---|:---|
| `operate/onboarding_audit.md` | 新セッション/メンバー参加時にコードベースを深く理解しアーキテクチャ・地雷・最初のアクションを把握する参入監査プロンプト | Codebase onboarding audit — deeply understand architecture, landmines, and first actions |
| `operate/incident_response.md` | 本番障害のトリアージ・5 Whys根本原因分析・緊急修正・ポストモーテム・再発リスク低減ルール還元まで一貫実行するSRE専用プロンプト | SRE-focused prompt — triage, 5 Whys RCA, emergency fix, post-mortem, and recurrence-risk-reduction rule crystallization |


> [!TIP]
> **JA**: `axiarch-prompts/` はルールとは独立した**再利用可能なプロンプトテンプレート集**です。AIエージェントに特定の高品質タスクを実行させる際に使用します。
>
> **EN**: `axiarch-prompts/` is a **reusable prompt template library** independent of rules. Use them to instruct AI agents to execute specific high-quality tasks.

---

## ⚡ クイックスタート / Quick Start

> [!IMPORTANT]
> JA: 未公開の変更は確認済みのローカルソースから導入します。公開済みタグを使う場合は、同じタグの `init.sh` をファイルとして実行し、選択用の標準入力を確保してください。現行installerが必要とするPython補助ファイルのない旧sourceは適用前に停止します。古い導入先は再導入せず、Safe Upgradeで独自状態を保持して移行します。
>
> EN: Install unreleased changes from a reviewed local checkout. For a published tag, run the installer from that same tag as a file so stdin remains available for choices. The current installer stops before applying an older source without its required Python helpers. Existing adopters migrate through Safe Upgrade while retaining their project state.

### 必須ファイル一覧 / Required Files

> [!TIP]
> **JA**: 最小構成でプロジェクトにコピーする必須項目は `AXIARCH.md`、`AGENTS.md` アダプター、`axiarch-rules/`、`axiarch-harness/` です。安全な将来アップグレードまで考慮する場合は `axiarch-manifest.json` と `axiarch-scripts/axiarch-upgrade.sh` の導入を推奨します。Hook、追加ポインター、プロンプト、スクリプトは、使うエージェントや運用方針に応じた任意または条件付きファイルです。リポジトリ内のその他のファイル（`CHANGELOG.md`, `CONTRIBUTING.md` 等）は**このリポジトリ自体の管理用**であり、あなたのプロジェクトには不要です。
>
> **EN**: The minimal required setup copies `AXIARCH.md`, the `AGENTS.md` adapter, `axiarch-rules/`, and `axiarch-harness/`. For safe future upgrades, include `axiarch-manifest.json` and `axiarch-scripts/axiarch-upgrade.sh`. Hooks, additional pointer files, prompts, and scripts are optional or conditional depending on the agent and workflow you choose. Other files in this repository (`CHANGELOG.md`, `CONTRIBUTING.md`, etc.) are for **managing this repository itself** and are NOT needed in your project.
>
> **JA**: `init.sh` のエージェント選択は「今回どのアダプターやhookを配置するか」の指定であり、既存の別エージェント設定を削除する承認ではありません。既存の `.agents/`、`.cursor/`、`.claude/`、`.codex/`、Copilot、Windsurf 設定は、明示的に削除しない限り保存されます。
>
> **EN**: The `init.sh` agent choice selects which adapter or hook files to place for this setup; it is not approval to delete existing native configs for other agents. Existing `.agents/`, `.cursor/`, `.claude/`, `.codex/`, Copilot, and Windsurf configs are preserved unless explicitly removed.

| ファイル / File | 必須？ / Required? | 説明 / Description |
|:---------------|:-------------------|:-------------------|
| `AXIARCH.md` | ✅ **必須** / **Required** | Axiarch正本入口 / Canonical Axiarch entrypoint |
| `AGENTS.md` | AGENTS対応環境で選択 / Selected for AGENTS readers | AGENTS標準を読む環境向けの薄いアダプター / Thin adapter for AGENTS.md readers |
| `axiarch-rules/` | ✅ **必須** / **Required** | ルール本体（Universal + Blueprint） / Rule definitions |
| `axiarch-harness/` | ✅ **必須** / **Required** | ハーネスエンジニアリングの実装。実行、監査、証跡、人間承認、サブエージェント委任の手順 / Harness Engineering implementation for execution, audit, evidence, human approval, and delegation protocols |
| `axiarch-manifest.json` | 🔷 **任意（安全アップグレード推奨）** / **Optional (recommended for safe upgrades)** | Axiarch本体ファイル、Axiarch共有Blueprint、プロジェクト固有Blueprint、任意ファイル、本体リポジトリ専用ファイルの所有境界を定義するアップグレード用マニフェスト / Upgrade ownership manifest separating Axiarch-owned files, Axiarch-shared Blueprint rules, project-owned Blueprint state, optional files, and source-repository-only files |
| `.codex/hooks.json` | 🔶 **Codex hook利用時のみ** / **Codex hook use only** | Codex固有のhook設定。`init.sh` で自動コピー / Codex-specific hook config. Auto-copied by `init.sh` |
| `.agents/rules/prompt_pointer.md` | 🔶 **Antigravity のみ** / **Antigravity only** | Antigravity固有のポインター / Antigravity-specific pointer |
| `.agents/hooks.json` | 🔶 **Antigravity hook利用時のみ** / **Antigravity hook use only** | Antigravity固有のhook設定（SessionStart / PreInvocation / PreToolUse / PostToolUse + PostInvocation）。`init.sh` で自動コピー / Antigravity-specific hook config (`SessionStart` / `PreInvocation` / `PreToolUse` / `PostToolUse` + `PostInvocation`). Auto-copied by `init.sh` |
| `.cursor/rules/axiarch.mdc` | 🔶 **Cursor のみ** / **Cursor only** | Cursor固有のポインター。`init.sh` で自動コピー / Cursor-specific pointer. Auto-copied by `init.sh` |
| `.github/copilot-instructions.md` | 🔶 **Copilot のみ** / **Copilot only** | Copilot固有のポインター。`init.sh` で自動コピー / Copilot-specific pointer. Auto-copied by `init.sh` |
| `.windsurfrules` | 🔶 **Windsurf のみ** / **Windsurf only** | Windsurf固有のポインター。`init.sh` で自動コピー / Windsurf-specific pointer. Auto-copied by `init.sh` |
| `CLAUDE.md` | 🔶 **Claude Code のみ** / **Claude Code only** | Claude Code固有のポインター。`init.sh` で自動コピー / Claude Code-specific pointer. Auto-copied by `init.sh` |
| `.claude/settings.json` | 🔶 **Claude Code hook利用時のみ** / **Claude Code hook use only** | 4 hooks（SessionStart / UserPromptSubmit / PreToolUse(Write) / PostToolUse(Edit, MultiEdit, Write)）のhook設定。`init.sh` で自動コピー / Four-hook config (SessionStart / UserPromptSubmit / PreToolUse with Write matcher / PostToolUse for Edit, MultiEdit, Write). Auto-copied by `init.sh` |
| `.claude/memory/MEMORY.md` | 🔷 **Claude Code memory利用時のみ** / **Claude Code memory use only** | 任意のMemory Persistenceテンプレート。`AXIARCH.md` を正本境界として、実際に起きた再発リスク低減の教訓だけを短く記録 / Optional Memory Persistence template. Keeps `AXIARCH.md` as the canonical boundary and stores only short notes from actual repeated issues |
| `axiarch-scripts/` | 🔶 **Hook・診断・安全アップグレード利用時のみ必要** / **Required only for hooks, diagnostics, or safe upgrades** | 診断・ヘルスチェックスクリプト集 + UserPromptSubmit / PreToolUse / PostToolUse / SessionStart hook 外出しスクリプト群 + `axiarch-upgrade.sh`。Hookを有効にする場合、同梱診断を実行する場合、またはSafe Upgrade Wizardを使う場合に必要です。それ以外の最小運用では任意です（`check-axiarch-health.sh` で構造・記録の整合を **16 段階診断**（`--quiet` flag 対応、v1.11.0ではセッション別タスク記録、ネイティブタスク状態同期、v1.10.0+由来の本体リリース整合、Safe Upgrade Wizard manifest配線・exclude処理・source-only既定skipとinteractive明示override・対話選択肢重複排除・`replace-if-local-unchanged` 実行時保護・型不一致review・upgrade metadata版数正規化・fallback core Blueprint検出・任意prompt証跡、Blueprint INDEXの共有Operations登録と版数、safe upgrade promptのREADME/llms/rules索引、README/llms/scripts READMEの必須/任意境界、Claude Memory正本境界、中核ファイルのGit追跡状態も検査）、`axiarch-boot-reminder.sh` で動的違反検出 (Check A/B/C) + **TTL 二段階出力**（v1.6.0+、繰り返す補足を短縮） + **Check D Task Boundary Detection**（v1.8.0+）+ ネイティブタスク状態reminder、`axiarch-protect-antifull.sh` で §7.6 hook遮断、`axiarch-diff-guard.sh` で大きな差分の事後検出、`axiarch-init-task-md.sh` と `axiarch-task-state.sh` で3つの現在タスク文書を自動session bootstrap、`axiarch-upgrade.sh` でマニフェストベースの対話式アップグレード、`check-git-config-clean.sh` で `.git/config` 健全性チェック）。`init.sh` で自動コピー、**pre-commit hook installer 任意導入対応**（v1.6.0+）/ Diagnostic, hook, and safe-upgrade scripts. Required when hooks are enabled, when bundled diagnostics are run, or when the Safe Upgrade Wizard is used. Optional for minimal operation otherwise (`check-axiarch-health.sh` 16-stage structural diagnostics with `--quiet` plus v1.11.0 session-specific task records, native task-state sync, v1.10.0+ source-release parity, Safe Upgrade Wizard manifest wiring and exclude handling, source-only default skip with explicit interactive override, deduplicated interactive choices, `replace-if-local-unchanged` runtime protection, type-conflict review logging, upgrade metadata version normalization, fallback core Blueprint discovery, optional prompt evidence hashing, Blueprint INDEX shared Operations registration and version metadata, safe-upgrade prompt indexing across README, llms, and rules indexes, README/llms/scripts README required/optional boundary checks, Claude Memory canonical boundary, and source release-file Git tracking, `axiarch-boot-reminder.sh` dynamic violations (A/B/C) + two-stage TTL + Check D task-boundary detection + native task-state reminder, `axiarch-protect-antifull.sh` §7.6 hook block, `axiarch-diff-guard.sh` large-diff post-use detection, `axiarch-init-task-md.sh` and `axiarch-task-state.sh` current-task document session bootstrap, `axiarch-upgrade.sh` manifest-based upgrade wizard, `check-git-config-clean.sh` for `.git/config` integrity). Auto-copied by `init.sh` with optional pre-commit hook installer (v1.6.0+) |
| `axiarch-prompts/` | 🔷 **任意** / **Optional** | プロンプトテンプレート集 / Prompt template library |
| `init.sh` | 🔷 **任意（推奨）** / **Optional (Recommended)** | 対話式セットアップスクリプト。言語/エージェント選択、Project Native Language自動設定、ファイルコピー、次のステップを自動化 / Interactive setup script. Automates language/agent selection, Project Native Language configuration, file copy, and next-step guidance |
| `CHANGELOG.md` | ❌ 不要 / Not needed | リポジトリ管理用 / For this repo only |
| `CONTRIBUTING.md` | ❌ 不要 / Not needed | リポジトリ管理用 / For this repo only |
| `SECURITY.md` | ❌ 不要 / Not needed | リポジトリ管理用 / For this repo only |
| `CODE_OF_CONDUCT.md` | ❌ 不要 / Not needed | リポジトリ管理用 / For this repo only |
| `axiarch-rules/LICENSE` / `axiarch-rules/NOTICE` | 配布時に保持 / Retain with distribution | Axiarchのライセンス・帰属表示。採用先ルートの同名ファイルを置換しない / Axiarch license and attribution; do not replace adopter-root files |
| `.github/` | ❌ 不要 / Not needed | Issue/PRテンプレート。リポジトリ管理用 / Issue/PR templates. For this repo only |
| `.gitignore` | ❌ 不要 / Not needed | リポジトリ管理用 / For this repo only |

### 安全アップグレード / Safe Upgrade Wizard

> [!TIP]
> **JA**: 既存プロジェクトを更新する場合は、`git pull && init.sh` で丸ごと上書きするのではなく、`axiarch-upgrade.sh` でグループごとに判断できます。既定では Universal、プロトコル、scripts などの Axiarch 本体寄りファイルは更新候補になり、`blueprint/core/000_project_overview.md` や `blueprint/core/010_project_lessons_log.md` などのプロジェクト固有状態は保持されます。manifestに明示されたAxiarch共有BlueprintはREADME/INDEXとの整合を保つためレビュー対象に入り、Project Stateの広域globからは除外されます。Axiarch本体リポジトリ専用ファイルは既定skipのまま、`--interactive` で明示選択した場合だけ差分確認や適用に進めます。`replace-if-local-unchanged` はtarget欠落またはbase一致時だけ自動更新し、baseなし差分・base欠落・base不一致はreason付きでreview対象にします。ファイル/ディレクトリの型不一致は `TYPE-CONFLICT` としてreview対象にします。怪しい差分は `review-each（ファイルごとに確認）` や `show-diff（差分だけ表示）` を選べます。
>
> **EN**: For existing adopter projects, use `axiarch-upgrade.sh` instead of blindly re-running `git pull && init.sh`. It lets you choose by group: Universal rules, protocols, and scripts are update candidates by default, while project-owned Blueprint state such as `blueprint/core/000_project_overview.md` and `blueprint/core/010_project_lessons_log.md` is preserved. Axiarch-shared Blueprint rules explicitly listed in the manifest are reviewed alongside README/INDEX consistency and excluded from the broad Project State glob. Axiarch source-repository-only files stay skipped by default, but `--interactive` can explicitly move them into diff review or application when needed. `replace-if-local-unchanged` updates automatically only when the target is missing or matches a supplied base; no-base diffs, missing base paths, and base mismatches are reported for review with reason labels. File/directory type mismatches are reported as `TYPE-CONFLICT` for review. Ambiguous changes can be handled with `review-each` or `show-diff`.
>
> **JA**: `--apply` や `--interactive` の確認入力で標準入力がEOFになった場合は、既定Nとしてdry-runへ戻ります。CI等で人間が明示承認済みの確認済み計画を反映する場合だけ `--yes` を使ってください。
>
> **EN**: If confirmation input reaches EOF during `--apply` or `--interactive`, the wizard defaults to N and returns to dry-run behavior. Use `--yes` only for non-interactive automation after the plan has been reviewed and explicitly approved by the human owner.

```bash
# 変更計画だけ確認 / Preview the plan only
bash axiarch-scripts/axiarch-upgrade.sh --to v1.19.0 --dry-run

# 古い採用先で helper が未導入の場合 / When the helper is not installed yet
# TMPDIR（未指定・空なら/tmp）内に専用領域を作成 / Use TMPDIR, defaulting to /tmp if unset or empty
axiarch_bootstrap_dir="$(mktemp -d "${TMPDIR:-/tmp}/axiarch-bootstrap.XXXXXXXX")" &&
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 120 \
  https://raw.githubusercontent.com/hiroyuki-miyauchi/axiarch/v1.19.0/axiarch-scripts/axiarch-upgrade.sh \
  -o "$axiarch_bootstrap_dir/download.part" &&
mv "$axiarch_bootstrap_dir/download.part" "$axiarch_bootstrap_dir/axiarch-upgrade.sh"
# 取得成功と内容・提供元を確認後に実行 / Run after checking successful download, contents and source
test -n "$axiarch_bootstrap_dir" && bash "$axiarch_bootstrap_dir/axiarch-upgrade.sh" --target "$(pwd)" --to v1.19.0 --dry-run

# Codex向けの安全更新だけ反映 / Apply only safe Codex-oriented updates
bash axiarch-scripts/axiarch-upgrade.sh --to v1.19.0 --agent codex --safe-only --apply

# 非対話CI等で人間承認済みの計画を反映 / Apply a human-approved reviewed plan non-interactively
bash axiarch-scripts/axiarch-upgrade.sh --to v1.19.0 --safe-only --apply --yes

# 任意プロンプトも明示的に含めて確認 / Preview with optional prompts explicitly included
bash axiarch-scripts/axiarch-upgrade.sh --to v1.19.0 --safe-only --with-prompts --dry-run

# グループごとに対話選択 / Choose each group interactively
bash axiarch-scripts/axiarch-upgrade.sh --to v1.19.0 --interactive
```

| 選択肢 / Choice | 意味 / Meaning |
|:--|:--|
| `preserve（保持・上書きしない）` | プロジェクト固有状態を維持 / Keep project-owned state |
| `show-diff（差分だけ表示）` | 内容は変えず差分だけ確認 / Show diff without changing files |
| `update-all（すべて更新）` | そのグループをAxiarch最新版で更新 / Update the group from Axiarch source |
| `review-each（ファイルごとに確認）` | ファイル単位で選択 / Choose per file |
| `skip（今回はスキップ）` | 今回は対象外 / Skip for this run |

### エージェント別セットアップ / Agent-Specific Setup

| 手順 / Step | Codex ⚙️ | Claude Code ⚙️ | Antigravity ✅ | Cursor ⚠️ | Copilot ⚠️ | Windsurf ⚠️ |
|:-----------|:----------|:--------------|:------------|:----------|:-----------|:------------|
| 1. `AXIARCH.md` + `AGENTS.md` adapter + `axiarch-rules/` + `axiarch-harness/` をコピー（`axiarch-prompts/` は任意） | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2. `.codex/hooks.json` を配置 | ✅ hook利用時に `init.sh` 自動 / Auto via `init.sh` when using hooks | ❌ 不要 | ❌ 不要 | ❌ 不要 | ❌ 不要 | ❌ 不要 |
| 3. `CLAUDE.md` + `.claude/settings.json` (4 hooks: SessionStart/UserPromptSubmit/PreToolUse/PostToolUse) 配置 | ❌ 不要 | ✅ hook利用時に `init.sh` 自動 / Auto via `init.sh` when using hooks | ❌ 不要 | ❌ 不要 | ❌ 不要 | ❌ 不要 |
| 4. `.agents/rules/prompt_pointer.md` + `.agents/hooks.json` を配置 | ❌ 不要 | ❌ 不要 | ✅ ポインター必須 + hook利用時に `init.sh` 自動 / Pointer required + hooks auto via `init.sh` | ❌ 不要 | ❌ 不要 | ❌ 不要 |
| 5. 追加設定 | — (`AGENTS.md` adapter + hooks native) | — (4 hooks 自動配線済み) | 任意: `axiarch-prompts-install.sh --agent antigravity` でスキル生成 / Optional: generate skills via `axiarch-prompts-install.sh --agent antigravity` | 任意・未検証: `.cursor/rules/*.mdc` | 任意・未検証: `.github/copilot-instructions.md` | 任意・未検証: `.windsurfrules` |

3製品の入口・信頼設定・作業コピー・日英・OSの確認範囲は [エージェント互換性](axiarch-scripts/AGENT_COMPATIBILITY.md) を参照してください。 / See [agent compatibility](axiarch-scripts/AGENT_COMPATIBILITY.md) for product entrypoints, trust, worktrees, language and OS boundaries.

### 🛡️ Codex / Claude Code / Antigravity Hook補強機構 / Hook Reinforcement Mechanism (v1.11.0+ — 4-Role Hooks + TTL + Task Boundary + Diff Guard + Native Task State)

> **JA**: Codex / Claude Code / Google Antigravity 採用プロジェクトでは、`.codex/hooks.json`、`.claude/settings.json`、または `.agents/hooks.json` を導入した場合に、**4 役割のフック**が AXIARCH.md プロトコルの**「Reminder + Physical Block + Bootstrap + Diff Guard」補強**を担います。AI が「軽い会話だから」と LOADING_PROTOCOL をスキップする問題、Anti-Full-Overwrite 違反、`task.md` 記録忘却、大きくなりすぎた差分の見落としを、対応環境では検出しやすくします。v1.6.0+のTTL二段階出力（既定30分）は繰り返す補足を短くします。現行の全体トークン使用量の削減率は検証しておらず、効果は作業と再表示の頻度に依存します。**v1.8.0+ では Check D Task Boundary Detection** を追加し、現プロンプトの domain keyword と必須トリオ（task.md / implementation_plan.md / walkthrough.md）を機械比較。**v1.9.0+ では PostToolUse diff guard** により、編集後の差分規模を warn / block できます（Antigravity は元のツール出力を壊さないよう `PostToolUse` + `PostInvocation` の 2 段階で通知します）。現在の実装は3文書をセッション別に保持し、共有現在値はタスクJSONで管理します。Codex `update_plan`、Claude Code `TaskCreate` / `TaskUpdate` / `TaskList` / `TaskGet`、Google Antigravity `update_steps` / `update_focus` は利用可能な場合に併用します。
>
> **EN**: Codex, Claude Code, and Google Antigravity adopter projects can enable `.codex/hooks.json`, `.claude/settings.json`, or `.agents/hooks.json` to reinforce the AXIARCH.md protocol through **Reminder + Physical Block + Bootstrap + Diff Guard**. In supported environments, this makes it easier to detect skipped LOADING_PROTOCOL steps on "casual" prompts, Anti-Full-Overwrite violations, missing task.md recording, and large diff growth. Two-stage TTL (default 30 min) shortens repeated reminders. No current total-token reduction rate is established; savings depend on the task and reminder frequency. **v1.8.0+ Check D Task Boundary Detection** mechanically compares current-prompt domain keywords against the mandatory trio (task.md / implementation_plan.md / walkthrough.md). **v1.9.0+ PostToolUse diff guard** can warn or block after file edits when the diff exceeds configured thresholds (Antigravity uses a non-destructive two-stage `PostToolUse` + `PostInvocation` flow). The current implementation preserves the three documents per session and manages shared current state in task JSON. Use Codex `update_plan`, Claude Code `TaskCreate` / `TaskUpdate` / `TaskList` / `TaskGet`, and Google Antigravity `update_steps` / `update_focus` when available.

| フック / Hook | 発火タイミング / Fires when | 役割 / Role | スクリプト / Script |
|:--|:--|:--|:--|
| `SessionStart` | 会話開始時 / Conversation start | 3つの現在タスク文書をsession bootstrap + AXIARCH.md reminder 注入 / Bootstrap per session three current-task docs + inject AXIARCH.md reminder | `axiarch-scripts/axiarch-init-task-md.sh` + `axiarch-scripts/axiarch-task-state.sh` |
| `UserPromptSubmit` (Antigravity: `PreInvocation`, `invocationNum == 0`) | 毎ターン開始時 / Every user turn start | system reminder（事実陳述 + 動的違反検出 A/B/C + **v1.6.0+ TTL 短縮版** + **v1.8.0+ Check D Task Boundary Detection**）注入 / Inject factual reminder + dynamic violations A/B/C + v1.6.0+ TTL short-circuit + **v1.8.0+ Check D task-boundary detection** | `axiarch-scripts/axiarch-boot-reminder.sh` |
| `PreToolUse` (Claude: `Write`; Codex: `apply_patch`; Antigravity: `write_file\|write_to_file`) | 対象編集toolの直前 / Before the configured editing tool | 対応環境で既存ファイル全面書き換えを遮断（§7.6） / Blocks overwrite on existing files in supported environments (§7.6) | `axiarch-scripts/axiarch-protect-antifull.sh` |
| `PostToolUse` (Claude: `Edit` / `MultiEdit` / `Write`; Codex: `apply_patch`; Antigravity: `PostToolUse` + `PostInvocation`) | ファイル編集後 / After file-editing tools | git diff の変更行数・変更ファイル数を測定し、閾値超過時に warn / block / Measures changed lines and files, then warns or blocks above thresholds | `axiarch-scripts/axiarch-diff-guard.sh` |

差分フックは初回コミット前も計測し、失敗を未確認として通知します。blockは呼出し側への停止要求であり、適用済み編集を取り消したり、以降の全操作を遮断したりする保証ではありません。計測と互換性の詳細は [スクリプト説明](axiarch-scripts/README.md#axiarch-diff-guardsh) を参照してください。

The diff hook also measures unborn branches and reports failures as unassessed. Block requests a pause from the caller; it does not undo edits or guarantee blocking every subsequent operation. See the [script contract](axiarch-scripts/README.md#axiarch-diff-guardsh) for measurement and compatibility details.

| ファイル / File | 役割 / Role | コミット / Commit |
|:----------------|:------------|:------------------|
| `.agents/hooks.json` | Antigravity 向け Axiarch hook設定 / Axiarch hook settings for Antigravity | ✅ **Antigravity hook共有時は必要** / **Required when sharing Antigravity hooks** |
| `.agents/axiarch-overwrite-allow.txt` | §7.6 物理遮断の whitelist (任意) / Whitelist for §7.6 physical block (optional) | 🔷 任意 / Optional |
| `.agents/skills/axiarch-*/` | `axiarch-prompts-install.sh --agent antigravity` の生成スキル (任意) / Generated Antigravity skills (optional) | 🔷 任意（チーム共有または `.gitignore`） / Optional (commit or gitignore) |
| `.codex/hooks.json` | Codex 向け Axiarch hook設定 / Axiarch hook settings for Codex | ✅ **Codex hook共有時は必要** / **Required when sharing Codex hooks** |
| `.codex/axiarch-overwrite-allow.txt` | §7.6 物理遮断の whitelist (任意) / Whitelist for §7.6 physical block (optional) | 🔷 任意 / Optional |
| `.claude/settings.json` | チーム共有の Axiarch hook設定 / Team-shared Axiarch hook settings | ✅ **Claude Code hook共有時は必要** / **Required when sharing Claude Code hooks** |
| `.claude/axiarch-overwrite-allow.txt` | §7.6 物理遮断の whitelist (任意) / Whitelist for §7.6 physical block (optional) | 🔷 任意 / Optional |
| `.claude/memory/MEMORY.md` | 再発リスク低減用の任意Memoryテンプレート / Optional memory template for recurring lessons | 🔷 任意 / Optional |
| `.claude/settings.local.json` | 個人の権限・許可設定 / Personal permissions | ❌ gitignored |
| `.claude/worktrees/`, `.claude/projects/` | Claude Code セッションデータ / Claude Code session data | ❌ gitignored |

> [!CAUTION]
> **JA**: この **4 役割のフック（Antigravity は 5 イベント）の削除・無効化は「憲法改正」レベルの破壊的変更**であり、オーナーの明示的承認が必要です。特に v1.5.5 で追加された `PreToolUse` は **「Reminder だけでなく Physical Block も使う」設計**です（参考: arXiv:2503.18666 AgentSpec、arXiv:2502.15851 Control Illusion）。詳細は `axiarch-rules/{lang}/LOADING_PROTOCOL.md` の「Hook補強機構」セクションを参照。
>
> **EN**: **Removing or disabling any of these four hook roles (five events on Antigravity) is a constitution-amending destructive change** requiring explicit owner approval. The `PreToolUse` hook in particular (added in v1.5.5) adds a physical-block layer in addition to reminders (references: arXiv:2503.18666 AgentSpec, arXiv:2502.15851 Control Illusion). See "Hook Reinforcement Mechanism" in `axiarch-rules/{lang}/LOADING_PROTOCOL.md`.

#### 🔍 トラブルシュート / Troubleshooting

> **JA**: 「フックが動いていない気がする」場合、`bash axiarch-scripts/check-axiarch-health.sh` を実行してください。**16 段階の axiarch 標準診断**で、4 役割すべてのフック配線確認（Check 3 = UserPromptSubmit / PreInvocation、Check 11 = PreToolUse、Check 12 = SessionStart、Check 15 = v1.9+ integration）+ Check 6（CRYSTAL §5 count + time-axis trigger）+ Check 13（既存 sublimated file APPEND ガイド）+ **Check 14（Task Boundary Detection wiring 確認、v1.8.0+）** + **Check 16（reminder の Language First + Execution Harness + 読み取り専用 subagent/security-scan 委任境界を ja/en で保持確認、v1.13.1+）** + AI 遵守（task.md ロード履歴 / 結晶化閾値）+ Axiarch本体のリリース整合、Safe Upgrade Wizardのmanifest配線・exclude処理・source-only既定skipとinteractive明示override・対話選択肢重複排除・本体リポジトリ専用ファイル分類・`replace-if-local-unchanged` 実行時保護・型不一致review・EOF時の確認入力default N・upgrade metadata版数正規化・fallback core Blueprint検出・任意prompt証跡、Blueprint INDEXの共有Operations登録と版数、safe upgrade promptのREADME/llms/rules索引、README/llms/scripts READMEの必須/任意境界、Claude Memory正本境界、現在リリース中核ファイルのGit追跡状態を一発診断します。`.codex/hooks.json` / `.claude/settings.json` / `.agents/hooks.json` が未導入の場合、hook層は任意未導入として扱い、未導入だけでは失敗にしません。pre-commit / CI 用 `--quiet` flag 対応。`init.sh` 経由で自動配布。
>
> **EN**: When you suspect "the hook isn't firing", run `bash axiarch-scripts/check-axiarch-health.sh`. **16-stage axiarch diagnostic** verifies all four hook roles (Check 3 = UserPromptSubmit / PreInvocation, Check 11 = PreToolUse, Check 12 = SessionStart, Check 15 = v1.9+ integration) + Check 6 (CRYSTAL §5 count + time-axis trigger) + Check 13 (sublimated files APPEND guide) + **Check 14 (Task Boundary Detection wiring, v1.8.0+)** + **Check 16 (reminder retains Language First + Execution Harness + read-only subagent/security-scan delegation boundary in ja/en, v1.13.1+)** + AI adherence (task.md load logs / crystallization threshold) + Axiarch source release parity, Safe Upgrade Wizard manifest wiring and exclude handling, source-only default skip with explicit interactive override, deduplicated interactive choices, source-repository-only file classification, `replace-if-local-unchanged` runtime protection, type-conflict review logging, EOF-safe confirmation defaults, upgrade metadata version normalization, fallback core Blueprint discovery, optional prompt evidence hashing, Blueprint INDEX shared Operations registration and version metadata, safe-upgrade prompt indexing across README, llms, and rules indexes, README/llms/scripts README required/optional boundary checks, Claude Memory canonical boundary, and current release-file Git tracking. If `.codex/hooks.json`, `.claude/settings.json`, and `.agents/hooks.json` are not installed, the hook layer is treated as optional and not-installed rather than a failure by itself. `--quiet` flag for pre-commit / CI usage. Distributed automatically via `init.sh`.

```bash
bash axiarch-scripts/check-axiarch-health.sh
# Or from another directory:
bash /path/to/project/axiarch-scripts/check-axiarch-health.sh /path/to/project
```

> [!NOTE]
> **JA**: 公式仕様: [Hooks](https://code.claude.com/docs/en/hooks) / [Permissions](https://code.claude.com/docs/en/permissions)。`permissions.allow` に `Bash(echo *)` を追加する必要は**ありません**（hook command は permission 経路外）。
>
> **EN**: Official spec: [Hooks](https://code.claude.com/docs/en/hooks) / [Permissions](https://code.claude.com/docs/en/permissions). Adding `Bash(echo *)` to `permissions.allow` is **NOT required** (hook commands are spawned outside the permission pipeline).

### 1. プロジェクトにコピー / Copy to your project

> [!TIP]
> **JA**: `init.sh` を使うと対話式で言語・エージェントを選択し、選択したProject Native Languageを `AXIARCH.md` へ自動設定して、必要ファイルをコピーできます。手動セットアップの代わりに使用可能です。
>
> **EN**: Use `init.sh` for an interactive setup that selects language/agent, writes the selected Project Native Language into `AXIARCH.md`, and copies required files. It can be used instead of manual setup.

```bash
# 手元の確認済みソースで新規導入 / Fresh install from a reviewed local checkout
bash /path/to/axiarch/init.sh /path/to/your/project

# 安定版タグ固定 / Pinned stable tag
# TMPDIR（未指定・空なら/tmp）内に専用領域を作成 / Use TMPDIR, defaulting to /tmp if unset or empty
axiarch_bootstrap_dir="$(mktemp -d "${TMPDIR:-/tmp}/axiarch-bootstrap.XXXXXXXX")" &&
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 120 \
  https://raw.githubusercontent.com/hiroyuki-miyauchi/axiarch/v1.19.0/init.sh \
  -o "$axiarch_bootstrap_dir/download.part" &&
mv "$axiarch_bootstrap_dir/download.part" "$axiarch_bootstrap_dir/init.sh"
# 取得成功と内容・提供元を確認後に実行 / Run after checking successful download, contents and source
test -n "$axiarch_bootstrap_dir" && AXIARCH_REF=tags/v1.19.0 bash "$axiarch_bootstrap_dir/init.sh" /path/to/your/project

# または手動でコピー / Or copy manually:
# 必須の正本・アダプター・ルール・harnessをコピー / Copy the required canonical entry, adapter, rules, and harness
cp AXIARCH.md /path/to/your/project/
cp AGENTS.md /path/to/your/project/
cp -r axiarch-rules /path/to/your/project/
cp -r axiarch-harness /path/to/your/project/

# 推奨：診断・ヘルスチェックスクリプト集 / Recommended: diagnostic & health-check scripts
cp -r axiarch-scripts /path/to/your/project/

# 推奨：安全アップグレード用マニフェスト / Recommended: safe-upgrade manifest
cp axiarch-manifest.json /path/to/your/project/

# 任意：プロンプト集もコピー / Optional: copy prompt library
cp -r axiarch-prompts /path/to/your/project/
```

### 2. エージェント固有の設定 / Agent-specific config

```bash
# === OpenAI Codex ===
# CodexはAGENTS.mdを入口として読み、AGENTS.mdはAXIARCH.mdを正本として指します。
# Codex reads AGENTS.md as the entrypoint; AGENTS.md points to AXIARCH.md as canonical.
# hook補強を使う場合のみ / Only when using hook reinforcement:
mkdir -p /path/to/your/project/.codex
cp .codex/hooks.json /path/to/your/project/.codex/hooks.json

# === Claude Code ===
# Claude CodeはCLAUDE.mdをネイティブに読むのでポインターをコピー。
# Claude Code reads CLAUDE.md natively — copy the pointer file.
cp CLAUDE.md /path/to/your/project/CLAUDE.md
# hook補強を使う場合のみ / Only when using hook reinforcement:
mkdir -p /path/to/your/project/.claude
cp .claude/settings.json /path/to/your/project/.claude/settings.json
# Memory Persistenceを使う場合のみ / Only when using Memory Persistence:
mkdir -p /path/to/your/project/.claude/memory
cp .claude/memory/MEMORY.md /path/to/your/project/.claude/memory/MEMORY.md

# === Google Antigravity ===
# .agents/rules/ はAntigravity固有。自動読み込み対象なのでポインターを配置。
# .agents/rules/ is Antigravity-specific. Place a pointer for auto-loading.
mkdir -p /path/to/your/project/.agents/rules
cp .agents/rules/prompt_pointer.md /path/to/your/project/.agents/rules/
# hook補強を使う場合 / When using hook reinforcement:
cp .agents/hooks.json /path/to/your/project/.agents/hooks.json

# === Cursor ===
# 未検証の拡張ポインター候補です。必要な場合のみ配置します。
# Unverified extended pointer candidate. Place only when needed.
# 手動セットアップの場合 / For manual setup:
mkdir -p /path/to/your/project/.cursor/rules
cp .cursor/rules/axiarch.mdc /path/to/your/project/.cursor/rules/

# === GitHub Copilot ===
# 未検証の拡張ポインター候補です。必要な場合のみ配置します。
# Unverified extended pointer candidate. Place only when needed.
# 手動セットアップの場合 / For manual setup:
mkdir -p /path/to/your/project/.github
cp .github/copilot-instructions.md /path/to/your/project/.github/

# === Windsurf ===
# 未検証の拡張ポインター候補です。必要な場合のみ配置します。
# Unverified extended pointer candidate. Place only when needed.
# 手動セットアップの場合 / For manual setup:
cp .windsurfrules /path/to/your/project/
```

> [!CAUTION]
> **JA**: `.agents/rules/` および `.agents/hooks.json` は **Antigravity固有**の設定です。Claude Code、Codex、Cursor、GitHub Copilotでは不要です（Claude Code は別途 `CLAUDE.md` + `.claude/settings.json`、Codex は `AGENTS.md` + `.codex/hooks.json` を使用）。各ツールには固有の設定ディレクトリがあります（上表参照）。Antigravityの場合も `.agents/rules/` にはポインターのみ配置し、正本入口は `AXIARCH.md` に集約します。詳細なルール本体は `AXIARCH.md` から `axiarch-rules/` をロードします。
>
> **EN**: `.agents/rules/` and `.agents/hooks.json` are **Antigravity-specific**. They are NOT needed for Claude Code, Codex, Cursor, or GitHub Copilot (Claude Code uses `CLAUDE.md` + `.claude/settings.json`; Codex uses `AGENTS.md` + `.codex/hooks.json`). Each tool has its own native configuration directory (see table above). For Antigravity, place only the pointer under `.agents/rules/`; the canonical entrypoint is `AXIARCH.md`, and detailed rule bodies are loaded from `axiarch-rules/` through it.

### 3. 初期化 / Initialize

```bash
# init.sh利用時: AXIARCH.md の Project Native Language は選択言語へ自動設定済み
# With init.sh: AXIARCH.md Project Native Language is already set to the selected language

# 手動コピー時: AXIARCH.md を編集 → Project Native Language を Japanese または English に設定
# Manual copy: edit AXIARCH.md → Set Project Native Language to Japanese or English

# 既定では ja / en の両方を保持
# Keep both ja / en by default

# 単一言語運用に固定する場合だけ、不要な言語ディレクトリをレビューして削除
# Only when intentionally fixing the project to one language, review and remove unused language directories
# 対象例 / Examples:
# - axiarch-rules/en and axiarch-harness/en for Japanese-only projects
# - axiarch-rules/ja and axiarch-harness/ja for English-only projects
# - axiarch-prompts/{unused-lang} only if axiarch-prompts/ was copied
```

### 4. 設定と開発 / Configure & Develop

| Step | JA | EN |
|:-----|:---|:---|
| 1 | `{lang}/blueprint/core/000_project_overview.md` をプロジェクトに合わせて編集 | Edit `{lang}/blueprint/core/000_project_overview.md` for your project |
| 2 | 新機能は `core/998_feature_spec_template.md` を対応するドメインフォルダにコピー | For new features, copy `core/998_feature_spec_template.md` to the corresponding domain folder |
| 3 | **コードを書く前に受け入れ条件を書く**（Blueprint First） | **Write Acceptance Criteria before writing code** (Blueprint First) |
| 4 | 開発開始 — AIエージェントが憲法を参照できる状態で進める | Start development with the constitution available to the AI agent |

### 導入後のディレクトリ構成 / Post-Setup Directory Structure

```text
your-project/
 ├── AXIARCH.md                   ← 必須：正本入口 / Required: Canonical Protocol
 ├── AGENTS.md                    ← AGENTS標準利用時のアダプター / Adapter for AGENTS readers
 ├── axiarch-manifest.json         ← 任意：安全アップグレード用マニフェスト / Optional: safe-upgrade manifest
 ├── .codex/                      ← Codex のみ / Codex only
 │    └── hooks.json              ← Codex hook補強設定 / Codex hook-reinforcement config
 ├── CLAUDE.md                    ← Claude Code のみ（ポインター） / Claude Code only (pointer)
 ├── .claude/                     ← Claude Code のみ / Claude Code only
 │    ├── settings.json           ← 4 hooks 設定（SessionStart / UserPromptSubmit / PreToolUse / PostToolUse、共有利用時にコミット） / Four-hook config (commit when sharing)
 │    └── memory/
 │         └── MEMORY.md          ← 任意：Memory Persistenceテンプレート / Optional Memory Persistence template
 ├── .agents/                     ← Antigravity のみ / Antigravity only
 │    ├── hooks.json              ← Antigravity hook補強設定 / Antigravity hook-reinforcement config
 │    └── rules/
 │         └── prompt_pointer.md  ← ポインター / Pointer
 ├── axiarch-rules/               ← 必須：ルール本体 / Required: Rule Definitions
 │    └── ja/ (or en/)             ← 言語選択 / Language selected
 │         ├── INDEX.md
 │         ├── LOADING_PROTOCOL.md
 │         ├── CRYSTALLIZATION_PROTOCOL.md
 │         ├── universal/          ← 不変 / Immutable
 │         └── blueprint/          ← プロジェクト固有 / Project-Specific
 ├── axiarch-harness/             ← 必須：ハーネスエンジニアリング実装 / Required: Harness Engineering implementation
 │    └── ja/ (or en/)
 │         ├── EXECUTION_HARNESS_PROTOCOL.md
 │         ├── AUDIT_GATE_PROTOCOL.md
 │         ├── ROLE_PASS_PROTOCOL.md
 │         ├── EVIDENCE_PACKET_PROTOCOL.md
 │         ├── HUMAN_APPROVAL_GATE.md
 │         └── SUBAGENT_DELEGATION_PROTOCOL.md
 ├── axiarch-prompts/             ← 任意：プロンプト集 / Optional: Prompt Library
 │    ├── ja/                     ← 日本語版 / Japanese
 │    │    ├── develop/           ← 開発・実行 / Development & Execution
 │    │    ├── audit/             ← 品質監査 / Quality Auditing
 │    │    ├── govern/            ← ガバナンス / Governance
 │    │    └── operate/           ← インシデント・参入 / Incidents & Onboarding
 │    └── en/                     ← 英語版 / English
 │         ├── develop/
 │         ├── audit/
 │         ├── govern/
 │         └── operate/
 ├── axiarch-scripts/             ← 任意：hook・診断・安全アップグレード / Optional: hooks, diagnostics, safe upgrades
 │    ├── check-axiarch-health.sh
 │    └── axiarch-upgrade.sh
 └── src/                         ← プロジェクトコード / Your Code
```

---

## 🏗️ 背景 / Background

### 🇯🇵 なぜAxiarchを作ったか

Axiarch（アクシアーク）は、AIとの協働における品質課題への危機感から生まれました。

AIエージェントが登場する以前から、生成AI（ChatGPT等）を新規事業の構想や実務の中で活用していました。コードを書かせてみることもありましたが、本格的な開発に使ったわけではありません。それでも、AIと向き合う中でひとつだけ確信していたことがありました — **ハルシネーション、コンテキストの喪失、品質のブレ。明確なルールなしにAIを使い続ければ、品質は静かに劣化し、立て直しが難しくなる。**

2025年、[Google Antigravity](https://antigravity.google/)のようなAIエージェントが登場したとき、直感しました：**「ガバナンス構造なしにこれを使い始めると、後から立て直す負荷が大きくなる」**と。逆に言えば、**最初から「憲法」を整備すれば、品質の底上げに寄与できる**はずだと。

そこで、開発を始める**前に**強固なガバナンスの構築に着手しました。そしてそのアーキテクチャを携えて実際のプロダクション開発に投入し、数百セッションの実績を経てブラッシュアップしていきました。

**その過程で、ルールなしでは起きやすいパターンが明確になりました：**

- **コンテキスト健忘症。** セッション間でアーキテクチャの決定を忘れる。命名規約がドリフトする。セキュリティパターンが退行する。修正済みのバグが再導入される。
- **操縦者依存の品質。** 正確な指示を出せば優れた成果物が出る。曖昧な指示では、バリデーションを省略し、型安全を無視し、安易なショートカットに逃げる。
- **Vibe Coding の引力。** 明示的な制約がなければ、すべてのセッションが "vibe coding" に引き寄せられる — 正しく見えるが、確立されたパターンを暗黙に違反するコード。
- **知見の蒸発。** 苦労して得た教訓が失われ、同じ問題を何度も再発見させられる。

業界全体も同じ問題に直面していました。AIが生成したコードがセキュリティ脆弱性の主要な原因となりつつあるとの報告、"AI slop"現象 — 低品質・重複コードの氾濫、コンテキストウィンドウの劣化による一貫性の喪失。たとえ個別ステップの成功率が高くとも、マルチステップのワークフローでは失敗率が大きく膨れ上がります。

**気づき：** 問題はAIモデルではなく、*ガバナンスの不在*でした。セッション、操縦者、コンテキストリセットを超えて生き残る、継続的に参照されるガバナンス構造 — 「憲法」 — が存在しなかったのです。

この問題に対する一つの実践的アプローチとして構築したのが Axiarch です。作者自身、フロントエンドエンジニアとしての経験はあるものの、バックエンドやインフラは未経験からのスタートでした。だからこそ、**特定の言語やフレームワークに依存せず、エンジニア経験の差があっても、AIと協働する開発者 — 非エンジニアや個人開発者を含む — が最低品質の底上げを狙いやすい**フレームワークを目指しました。

世界中の開発者がAIエージェントの恩恵を最大限に受けられるように。特にAI活用においてまだ発展途上にある日本からの発信として、自国のAI活用促進にも貢献できればと考えています。そして何より、この取り組み自体が自身の知見を深めるプロセスでもあります。

成果：数千規模の憲法基準を扱う55のUniversalルールファイル、ハルシネーションリスクを軽減する5ステップのBoot Sequence Protocol、教訓をルール化しやすくするCrystallization Protocol。現行構成では `AXIARCH.md` を正本入口として参照します。

### 🇺🇸 Why Axiarch Was Built

Axiarch was born from a conviction that AI without governance will inevitably fail.

Before AI agents existed, working with generative AI (ChatGPT, etc.) for business planning and day-to-day work revealed a persistent risk — **hallucinations, context loss, and inconsistent quality become more likely without explicit rules.** AI is powerful, but using it without governance can let quality erode in ways that become increasingly hard to course-correct.

When AI agents like [Google Antigravity](https://antigravity.google/) emerged in 2025, the intuition was immediate: **"Starting without a governance structure would make later correction expensive."** Conversely, **establishing a "constitution" from day one could help raise the quality floor.**

So the governance architecture was built **before** development began. Then it was deployed into real production development and refined through hundreds of real production sessions.

**Through that process, patterns that were likely to recur without governance became clear:**

- **Context amnesia.** The AI forgot architectural decisions between sessions. Naming conventions drifted. Security patterns regressed. Fixed bugs were re-introduced.
- **Operator-dependent quality.** When instructions were precise, output was excellent. When vague, the AI took shortcuts — skipping validation, ignoring type safety, reaching for easy escapes.
- **Vibe coding gravity.** Without explicit constraints, every session tended toward "vibe coding" — code that looked correct but silently violated established patterns.
- **Knowledge evaporation.** Hard-won lessons were lost and had to be re-discovered repeatedly.

The industry was facing the same problem at scale. AI-generated code becoming a common vector for security vulnerabilities. The "AI slop" phenomenon — proliferation of low-quality, duplicated code — accelerating technical debt. Context window degradation causing models to lose coherence. High individual step reliability compounding into significant failure rates across multi-step workflows.

**The realization:** The problem wasn't the AI model. It was the absence of *governance*. There was no "constitution" — no persistent, enforceable set of rules that survived across sessions, operators, and context resets.

Axiarch was built as one practical approach to this challenge. The author's own background — front-end engineering experience, but no prior back-end or infrastructure expertise — shaped the core design principle: **language-agnostic, framework-agnostic, and approachable across different engineering experience levels. A Constitution-Driven AI Agent Governance Framework that helps developers working with AI — including non-engineers and solo developers — raise their minimum quality floor.**

The goal extends beyond personal use: to contribute to the global adoption of AI-assisted development, and to help accelerate AI utilization worldwide. The result: 55 Universal Rule files covering thousands of constitution standards, a 5-step Boot Sequence Protocol that reduces startup hallucination risk, and a Crystallization Protocol that helps convert lessons into rules. The current structure routes them through `AXIARCH.md` as the canonical entrypoint.

---

## 💡 設計思想 / Philosophy

**Axiarch** は、「普遍憲法（Universal・不変）」と「固有ルール（Blueprint・可変）」の明確な責務分離による**2大コア層**と、必要なときだけ実行を駆動する**任意の第3層（Prompts）**からなる**「3層統合ガバナンス・アーキテクチャ（Three-Layer Governance Architecture）」**の上に構築されています。この3層構造が、ハルシネーションと品質ドリフトのリスクを下げ、最低品質を底上げするためのAxiarchの中核です。

**Axiarch** is built on a **"Three-Layer Governance Architecture"**, separating responsibilities into two core layers—the **Immutable Constitution (Universal)** and the **Mutable Project State (Blueprint)**—plus a third **Optional Execution Layer (Prompts)**. This three-layer structure is the core of Axiarch's approach to reducing hallucination and quality-drift risk while raising the minimum quality floor.

### 🏛️ The Three-Layer Architecture (3層ガバナンス構造)

#### Layer 1: Universal (不変層 / Immutable Constitution)
- **役割**: 時代やプロジェクトが変わっても共通して参照すべき「開発・品質・運用・プロダクト判断の基準と制約」を定義する土台層（`AXIARCH.md` + `universal/`）。
- **特性**: **Read-Only（原則保護）**。AIエージェントによる独断の変更を固く禁じた「不変の領域」です。AI特有の独自解釈（Vibe Coding）やセキュリティ脆弱化のリスクを構造的に軽減します。

#### Layer 2: Blueprint (可変層 / Mutable Project State)
- **役割**: プロジェクトの事業目的、固有の機能仕様、そして開発中に得られた「実践の教訓」を蓄積・結晶化する層（`blueprint/`）。
- **特性**: **Read-Write（動的成長）**。AIエージェント自身が継続的に仕様や教訓を書き込み、自律ロードを通じて文脈を復元するための「生きた記憶領域」です。「昨日までの前提を忘れる（Context Amnesia）」リスクを軽減し、継続的な品質の底上げ（Quality Floorの向上）を狙います。

#### Layer 3: Prompts (任意実行層 / Optional Execution Engine)
- **役割**: Layer 1と2のルールを、特定タスク（セキュリティ監査、設計最適化、インシデント対応など）へ明示的に呼び出しやすくするエンジン（`axiarch-prompts/`）。
- **特性**: **Optional（任意）**。Axiarchの核はLayer 1と2の遵守であり、Layer 3を導入しなくてもフレームワーク自体は機能します。必要に応じて特定の高品質タスクを実行するためのオプショナルなプラグインとして機能します。

---

### 原則 / Principles

| 原則 / Principle | JA | EN |
|:-----------------|:---|:---|
| **Blueprint First** | 大規模変更は実装前に仕様更新を義務化 | Specs before code — major changes require spec updates before implementation |
| **Multi-step refinement** | INDEX → ルールロード → Blueprint → タスク → 計画 → 実装 → Walkthrough → 教訓 | INDEX → Rule Load → Blueprint → Task → Plan → Implement → Walkthrough → Lessons |
| **Strong guardrails** | 16の禁止事項 + 5つのプロトコル + 対応エージェントのhooks | 16 prohibitions + 5 protocols + supported-agent hooks |
| **Continuous learning** | タスク完了後に教訓をルールに結晶化 | Lessons crystallized into rules after every task |
| **Quality floor** | 操縦者のスキルに依存しすぎず最低品質基準を保ちやすくする | Minimum standards made easier to maintain with less dependence on operator skill |

> **JA**: Axiarch（アクシアーク）の核心的価値は、単なるプロンプトの集合体ではなく、この「**普遍（Layer 1）と可変（Layer 2）の明確な責務分離**」と「**プロンプト（Layer 3）による任意の実行駆動**」という3層構造による状態管理アーキテクチャにあります。「Blueprint First（実装前の仕様定義）」と「憲法」を連動させることで、AIのハルシネーションや品質ドリフトのリスクを軽減し、開発から運用までの全体品質の底上げを狙います。
> 
> **EN**: Axiarch's core value lies not in being a mere prompt collection, but in its state-management architecture built upon "the **Clear Separation of Immutable (Layer 1) and Mutable (Layer 2)**" and "the **Optional Execution-driven Prompts (Layer 3)**". By integrating "Blueprint First" with the Constitution, it helps reduce hallucination and quality-drift risk while raising the overall quality floor from development to operations.


---

## 🤝 コントリビュート / Contributing

**JA**: コントリビュートを歓迎します。プルリクエストの前に、まずIssueで変更提案を議論してください。

**EN**: Contributions are welcome. Please open an issue to discuss proposed changes before submitting a pull request.

> [!IMPORTANT]
> **JA**: Universal Rules (`{lang}/universal/`) は**憲法**です。変更には明示的な「憲法改正」の承認が必要です。Blueprintテンプレートや基盤ファイルは通常のコントリビュートを受け付けます。
>
> **EN**: Universal Rules (`{lang}/universal/`) are the **Constitution**. Modifications require explicit "Amend Constitution" approval. Blueprint templates and infrastructure files accept standard contributions.

---

## 📄 ライセンス / License

**JA**: このプロジェクトは **Apache License 2.0** の下でライセンスされています。詳細は [LICENSE](LICENSE) ファイルを参照してください。

**EN**: This project is licensed under the **Apache License 2.0** — see the [LICENSE](LICENSE) file for details.

---

## 著者 / Author

**Hiroyuki Miyauchi** — [LinkedIn](https://www.linkedin.com/in/hiroyuki-miyauchi/) / [chronoviq.com](https://chronoviq.com/)

**JA**: バグ報告や機能リクエストは [GitHub Issues](https://github.com/hiroyuki-miyauchi/axiarch/issues) をご利用ください。

**EN**: For bug reports and feature requests, use [GitHub Issues](https://github.com/hiroyuki-miyauchi/axiarch/issues).

## 実行記録・更新結果・保証範囲 / Runtime evidence, upgrade outcomes and guarantees

記録・更新結果の基盤はv1.17.0で導入しました。この節は現在のソースを説明し、v1.18.0のWindows実行条件・エージェント別保護等の修正およびv1.19.0のGoogle Antigravityネイティブフック対応も含みます。版ごとの差分は [CHANGELOG.md](CHANGELOG.md) を確認してください。旧導入先は自動更新されません。公開済みの更新先を選んでdry-runし、固有状態を保持して適用してください。
The record and upgrade-outcome foundation was introduced in v1.17.0. This section describes the current source, including v1.18.0 Windows execution requirements and agent-specific protection fixes and v1.19.0 native Google Antigravity hook support. Consult the changelog for version-specific changes. Older adopters are not updated automatically; select a published target, review a dry-run and preserve project-specific state when applying changes.

ゴール・現在値の内容は `axiarch-rules/{lang}/universal/core/300_goal_and_current_state.md`、保存と検査の手順は [日本語の実行契約](axiarch-harness/ja/TASK_STATE_PROTOCOL.md) を正本とします。自律距離D1–D5、成熟度M1–M5、ハーネスH0–H4（旧L0–L4）は別の軸で、数値の自動対応はありません。H0の読み取りに記録作成や完了検査を強制せず、H2以上で準備・完了を分けて検査します。

Goal/current-state content is governed by `axiarch-rules/{lang}/universal/core/300_goal_and_current_state.md`; storage and checks by the [English execution contract](axiarch-harness/en/TASK_STATE_PROTOCOL.md). Distance D1–D5, maturity M1–M5 and harness H0–H4 (legacy L0–L4) are separate axes without numeric conversion. H0 read-only work needs no task creation/completion gate; H2+ separates readiness from completion.

| 機構 / Mechanism | 実際にできること / Actual boundary |
|:--|:--|
| PreToolUse `Write` | 対応runtimeがhookを発火・尊重する場合、既存pathへのWriteを拒否。新規作成は許可。設定済みallowlistは例外 / Reject existing-path Write on runtimes that invoke and honor the hook; new paths and configured allowlists are allowed |
| PreToolUse `apply_patch`（Codex） | v1.18.0でAdd File・Move toの既存宛先検査を追加。対応イベントを製品が発火・尊重する場合に限定。通常のUpdate差分は許可し、未知の形式は未確認として拒否 / v1.18.0 adds checks for existing Add File and Move to destinations when the product invokes and honors the event; focused Update hunks remain allowed and unknown syntax is rejected as unassessed |
| PreToolUse `write_file` / `write_to_file`（Antigravity） | v1.19.0で `.agents/hooks.json` による既存ファイル全面上書きの終了0・`decision: "deny"` 遮断と `.agents/axiarch-overwrite-allow.txt` を追加（`Append: true` 追記や symlink でない `artifactDirectoryPath` 配下は許可） / v1.19.0 adds exit-0 `decision: "deny"` overwrite blocking and `.agents/axiarch-overwrite-allow.txt` via `.agents/hooks.json` (`Append: true` and non-symlink `artifactDirectoryPath` writes remain allowed) |
| Shell・Edit・外部API / Shell, Edit, external APIs | 上記のWrite／apply_patch／write_file／write_to_file検査の対象外。これらの操作全体を遮断しない / Outside the Write/apply_patch/write_file/write_to_file checks above; not comprehensively blocked |
| SessionStart・補足 / SessionStart and reminder | 記録先・規則への誘導、キーワードによる見直し候補。遵守・理解はAIに依存 / Evidence/rule routing and heuristic review hints; understanding and compliance depend on the agent |
| PostToolUse差分検出 / Diff guard | 編集後の閾値検出。既に行われた編集の取消しを保証しない / Post-edit threshold signal, not guaranteed rollback |
| health・完了検査 / Health and completion | 構造・記録・ハッシュ・時刻の整合。意味理解・証拠の十分性・全操作の安全性は保証しない / Structural and recorded consistency, hashes and timestamps; no proof of understanding, evidence sufficiency or all-operation safety |

差分ガードはGit環境上書きと外部変換フィルターを診断から切り離し、不足オブジェクトを自動取得しません。フィルターを使う環境では通常Gitと件数が異なる場合があり、`--no-lazy-fetch` 非対応のGitでは未確認を通知します。設定の保持、対象の選び方、互換性は [差分ガードの説明](axiarch-scripts/README.md#axiarch-diff-guardsh) を参照してください。

The diff guard isolates inherited Git overrides and external conversion filters, and does not lazily download missing objects. Counts may differ from ordinary Git in filtered repositories; Git without `--no-lazy-fetch` produces an unassessed notice. See [diff guard documentation](axiarch-scripts/README.md#axiarch-diff-guardsh) for retained settings, target selection and compatibility.

healthもGit取得失敗を0件や同期済みへ置き換えません。既存リポジトリのGitが `--no-lazy-fetch` に非対応の場合も診断失敗になります。取得済み参照との比較、Git管理外・初回コミット前の扱いは [Git診断の範囲](axiarch-scripts/README.md#git診断の範囲--git-observation-scope) を参照してください。

Health also rejects failed Git queries instead of inventing zero counts or synchronization. An existing repository with Git that lacks `--no-lazy-fetch` fails diagnostics. See [Git observation scope](axiarch-scripts/README.md#git診断の範囲--git-observation-scope) for local-reference comparisons and non-Git/unborn handling.

更新された補助ツールにはPython 3とPOSIXローカルファイルシステムが必要です。新規導入は `init.sh` が補助スクリプトを配布します。既存導入先はSafe Upgradeのdry-runを確認し、scriptsとharness、core/300、LOADING_PROTOCOLを更新し、mixed/reviewのAXIARCH.md・hook・索引は利用先設定を残して差分適用してください。単独ダウンロードした新しいupgrade scriptは、展開したsourceからPython補助を読み込めます。古いsourceに補助が無ければ適用前に停止します。

The updated helpers require Python 3 and a POSIX local filesystem. `init.sh` distributes them on fresh installs. Existing adopters should review a Safe Upgrade dry-run, update scripts/harness/core/300/LOADING_PROTOCOL, and reconcile mixed/review AXIARCH.md, hooks and indexes while retaining local settings. A standalone new upgrade launcher can load its Python helpers from the extracted source; missing helpers stop application before changes.

WindowsではWSL 2内のLinux Python・Bash・プロジェクトを使用します。ネイティブWindows PythonやGit Bash単独は非対応で、導入・更新は対象を変更する前に停止します。製品側の実行環境設定、Linux側への配置、検証範囲は [Windows手順](axiarch-scripts/WINDOWS.md) を参照してください。

On Windows, use Linux Python, Bash and a project inside WSL 2. Native Windows Python and Git Bash alone are unsupported; installation and upgrades stop before target changes. See the [Windows guide](axiarch-scripts/WINDOWS.md) for agent environment settings, Linux storage and verification boundaries.

リモート取得はcurlとtarも必要です。HTTP失敗・時間切れ・不正アーカイブと曖昧なJSONは適用前に停止します。wgetだけの環境は確認済みローカルソースを使ってください。詳細とサイズ・時間の上限、真正性を保証しない範囲は [取得・入力検査](axiarch-scripts/README.md#取得入力検査の境界--download-and-input-validation-boundary) を参照してください。

Remote retrieval also requires curl and tar. HTTP failures, deadlines, invalid archives and ambiguous JSON stop before application. Use a reviewed local source in wget-only environments. See [download and input validation](axiarch-scripts/README.md#取得入力検査の境界--download-and-input-validation-boundary) for size/time limits and the authenticity boundary.

hook診断は導入済みの3製品設定（`.claude/settings.json` / `.codex/hooks.json` / `.agents/hooks.json`）について、イベント・対象操作・同期の呼出し先を突合します。独自wrapper等は勝手に実行・置換せず未確認として非0終了になります。対応形式と実動作を保証しない範囲は [hook宣言の検査](axiarch-scripts/README.md#hook宣言の静的検査--static-hook-declaration-checks) を参照してください。

Hook diagnostics correlate events, matched operations and synchronous invocations across installed hook configurations (`.claude/settings.json`, `.codex/hooks.json`, and `.agents/hooks.json`). Custom wrappers are neither executed nor replaced; unassessed declarations produce a nonzero result. See [static hook checks](axiarch-scripts/README.md#hook宣言の静的検査--static-hook-declaration-checks) for supported forms and runtime limits.

既存のルート3文書、過去の退避記録、プロジェクト仕様・教訓・独自ファイルは保持します。`--mode new --task ID --session ID --import-legacy` で旧記録をコピーし、以降は表示されたセッション固有の文書を編集します。同じセッションの再開は `--mode resume`。共有JSONは `publish --expected-revision` で更新し、競合時は再読込して突合します。`AXIARCH_PROCESS_DOC_MODE=current|append` はどちらも旧記録を保持します。

Root evidence, historical archives, project specifications, lessons and custom files are retained. Import old evidence with `--mode new --task ID --session ID --import-legacy`, then edit the displayed session-specific documents. Resume with `--mode resume`; publish shared JSON with `publish --expected-revision`, rereading and reconciling conflicts. Both `AXIARCH_PROCESS_DOC_MODE=current|append` preserve legacy evidence.

管理記録のGit除外・保存権限・異常通知と保持の扱いは [実行記録の保護](axiarch-harness/ja/TASK_STATE_PROTOCOL.md#実行記録の保護) を参照。新しいscriptsで導入・適用する更新・セッション再開を行うと除外設定を補完します。Git管理済みの記録は自動で除去せず検知し、バックアップ・診断ログを自動匿名化済みと扱いません。

See [runtime artifact protection](axiarch-harness/en/TASK_STATE_PROTOCOL.md#runtime-artifact-protection) for exclusions, permissions, notification and retention. Installation, applied upgrades or session resume with the updated scripts supplement local exclusions. Already tracked records are detected without automatic removal; backups and diagnostic logs are not automatically anonymized.

| upgrade終了値 / Exit code | 意味 / Meaning |
|:--|:--|
| 0 | dry-run・不適用、または適用全件完了＋診断成功。ログのmodeも区別する / Preview/no application, or complete application and passed diagnosis; inspect mode too |
| 1 | source取得など起動処理の失敗 / Source retrieval or startup failure |
| 2 | 入力・前提条件の不備、適用前停止 / Invalid input or missing prerequisites |
| 3 | 診断成功だが保留・競合あり / Diagnosis passed, with pending work or conflicts |
| 4 | 診断失敗または診断不能 / Diagnosis failed or unavailable |
| 5 | 事前パス検査、ファイル適用または記録処理の失敗 / Path preflight, application or recording failure |
| 6 | 同一導入先の更新が実行中。後から再実行 / Another upgrade is using this target; retry later |
| 130 / 143 | 割込み / 終了シグナルによる中断。結果記録も確認する / Interrupted by INT / TERM; inspect the retained outcome |

適用ごとの `.axiarch/upgrades/{run_id}/` に途中状態、actions.log、置換前backup、result.jsonを残します。`.axiarch/upgrade-result.json` が直近結果です。強制終了でin_progressが残った場合も成功とは扱いません。`.axiarch/version.json` のversionは最後に指定範囲の全件を確認できた版数（初回未確認はnull）、requestedVersionは試みた版数です。`confirmedScope` / `requestedScope` と結果の `selection` に言語・エージェント・任意プロンプトの選択を残します。選択外の言語やアダプターまで更新済みとは扱わず、applicationStatusとhealthStatusも必ず併読します。変更済み・比較元不明ファイルは保留し、`--base-source` または既知ハッシュで保護します。再実行は保持された差分とbackupを確認して行います。

Each `.axiarch/upgrades/{run_id}/` retains in-progress status, actions.log, pre-replacement backups and result.json; `.axiarch/upgrade-result.json` is the latest result. An interrupted in_progress run is not success. In `.axiarch/version.json`, version is the last completely confirmed version within the selected scope (null if none), while requestedVersion is attempted. `confirmedScope` / `requestedScope` and result `selection` record language, agent and optional prompt selection. Do not infer that unselected languages or adapters were updated; also read applicationStatus and healthStatus. Modified/unknown-base files are deferred and protected using `--base-source` or known hashes. Review retained diffs/backups before retrying.

同じOSユーザー・同じ導入先への更新は、計画・対話・適用・診断・結果保存を通じて排他制御する。ロックはOSの一時領域に保持し、dry-runやEOFでは導入先を変更しない。ロックファイル自体は消さず、プロセス終了時にロックを解放する。自己更新中も開始時のPython補助を使用する。中断後に適用済みハッシュが残っていれば再実行の比較元として使う。SIGKILL・電源断ではin_progressが残りうるため、記録と実体を突合する。同一ローカル環境の協調するスクリプトが対象であり、別ユーザー・別ホスト・外部writerとの排他は保証しない。

For the same OS user and target, a lock covers planning, interaction, application, diagnosis and outcome recording. The OS temporary directory holds the lock, so dry-run/EOF do not change the adopter. Keep the lock file in place; process exit releases its lock. A private copy of the starting Python helpers finishes self-updates. Retained applied-file hashes remain valid bases for retries after interruption. SIGKILL or power loss can leave in_progress records; reconcile them with actual files. This coordinates cooperating scripts in one local environment, not other users, hosts or external writers.

プレビューでも、対象・更新元・比較元の範囲外を参照するパスやシンボリックリンクは事前に拒否する。事前検査の失敗時は導入先へ結果ファイルを新規作成せず、終了コードと標準エラーを返す。適用を始めた後は結果ファイルを残す。今回と同一内容で変更不要だったファイルも、更新元との一致を確認して次回の比較元へ登録する。

Preflight rejects paths escaping the declared target/source/base or traversing symlinks, including previews. Preflight failures return an exit code and stderr without creating adopter outcome files; runs that start application retain outcomes. Files already identical to upstream also become verified comparison bases for later upgrades.

CIは一時導入先で `python3 -m unittest discover -s tests -p 'test_*.py' -v` を実行します。main pushのrelease workflowが同じcommitのlint workflowを呼び出し、Markdown・ShellCheck・構造health・日英対称性・Linux/macOSの実動作テストが全て成功してから署名tag・公開へ進みます。既存の署名鍵検証、版数整合、tagだけ残った場合の同じrevisionでの復旧と公開済みno-opを保持します。手動操作・workflow自体の改変まで防ぐ境界ではありません。仕組みは [GitHubのworkflow構文](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_iduses) に基づきます。

CI runs the temporary-adopter suite above. The main-push release workflow calls the lint workflow at the same commit and waits for Markdown, ShellCheck, structural health, bilingual symmetry and Linux/macOS behavioral tests before signed tags and publishing. Signing trust, version consistency, same-revision tag-only recovery and already-published no-op remain intact. This does not prevent manual publication or modification of the workflows themselves. See the linked GitHub workflow syntax for same-commit reuse and needs semantics.
