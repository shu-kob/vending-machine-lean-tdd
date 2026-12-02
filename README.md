# vending-machine-lean-tdd

## 1. プロジェクト概要

**「単体テストが全件パスし、テストカバレッジ 100% を達成していても、仕様漏れ（エッジケース）は防げない。」**

本リポジトリは、通常の TDD（Python + `pytest`）で一見完璧に見える自動販売機アプリを実装したあと、定理証明支援系 **Lean 4** を用いて不変条件（タダ飲み防止・お金の保存則・お釣り払い出し可能性）を形式検証することで仕様の穴を検出し、修正・完全証明（`sorry` / `axiom` なし）まで到達するプロセスを **3幕構成** で実証するサンプルリポジトリです。

---

## 2. 3幕構成のストーリー

| 幕 | フェーズ | 対象ファイル | 検証結果 | 内容 |
| :--- | :--- | :--- | :--- | :--- |
| **第1幕** | 通常の TDD（Python / pytest） | `python/vending_machine.py`<br>`python/test_vending_machine.py` | **Green**<br>（カバレッジ 100%） | `insert` / `buy` / `refund` と正常系・基本異常系（残高不足・売り切れ・不正硬貨）を実装。しかし**「釣り銭在庫不足」の制御が仕様から漏れている**。 |
| **第2幕** | Lean 4 による不変条件検証 | `lean/VendingMachineV1.lean` | **Red**<br>（コンパイルエラー） | 3つの不変条件を証明しようとしたところ、不変条件3（お釣り払い出し可能性）で `s.changePool < s.balance - price` という**反例制約**が検出され、仕様漏れが発覚。 |
| **第3幕** | 仕様修正＆完全証明＋Python反映 | `lean/VendingMachineV2.lean`<br>`python/vending_machine.py`<br>`python/test_vending_machine.py` | **両方 Green**<br>（完全証明 & カバレッジ 100%） | 購入条件に `change_pool >= balance - price` を追加。Lean 4 で `sorry` / `axiom` なしの完全証明を達成し、Python 実装とエッジケーステストへ反映。 |

---

## 3. ディレクトリ構成

```text
vending-machine-lean-tdd/
├── .agents/
│   └── rules/
│       └── verification_rule.md   # エージェント向け検証ルール（sorry/axiom禁止・完了条件）
├── .gitignore                     # Python / Lean / OS 不要ファイル除外設定
├── README.md                      # 本ファイル（解説・再現手順）
├── pyproject.toml                 # Python プロジェクト設定（pytest, pytest-cov）
├── python/
│   ├── __init__.py
│   ├── vending_machine.py         # 自販機ロジック本体（Phase 3 修正反映済み）
│   └── test_vending_machine.py    # pytest 単体テスト（境界値・釣り銭不足テスト含む）
├── lean/
│   ├── VendingMachineV1.lean      # Phase 2：仕様漏れによりコンパイルエラー（Red）になるモデル
│   └── VendingMachineV2.lean      # Phase 3：釣り銭在庫チェック追加で証明成功（Green）になるモデル
└── docs/
    └── tdd_lean_demo_report.md    # ブログ執筆用の実行ログ・エラー全文・差分レポート
```

---

## 4. セットアップ＆実行手順

### 前提ツール
- Python 3.10 以上
- Lean 4（[elan](https://github.com/leanprover/elan) 経由でのインストールを推奨。Mathlib 等の外部依存は不要で `lean` 単体で動作します）

### 4.1 Python テスト＆カバレッジの実行

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest --cov=python
```

全19件のテストがパスし、カバレッジ 100% となることを確認できます。

### 4.2 Lean 4 による形式検証の体験（Red → Green）

#### Step 1：第2幕（Red）— 仕様漏れが検出されることを確認

```bash
lean lean/VendingMachineV1.lean
```

不変条件1（タダ飲み防止）と不変条件2（お金の保存則）は通過しますが、不変条件3（`change_pool_nonneg_buy`）で `omega` が反例制約（`s.changePool < s.balance - price`）を報告し、終了コード `1`（Red）で停止します。

#### Step 2：第3幕（Green）— 修正後の完全証明を確認

```bash
lean lean/VendingMachineV2.lean
```

`changePool >= balance - price` ガードを追加した `VendingMachineV2.lean` は、**エラー・警告なし（終了コード `0`）** で通過します。`sorry` や `axiom` は一切使用していません。

---

## 5. このデモから得られるポイント

| 観点 | 単体テスト（TDD / pytest） | 形式検証（Lean 4） |
| :--- | :--- | :--- |
| **得意なこと** | 想定した具体例（正常系・既知の異常系）の振る舞いと回帰の高速な確認 | すべての可能な入力・状態・操作列に対して不変条件が破れないことの数学的保証 |
| **限界・弱点** | 開発者が「思いつかなかった仕様漏れ」はカバレッジ 100% でも見逃す | 現実の I/O やランタイム実装そのものではなく、抽象モデルに対する検証である |
| **組み合わせの価値** | Lean 4 が発見した反例を具体的な回帰テストとして Python 側に固定化できる | TDD で固めた基本仕様を土台に、見落としやすい境界条件・不変条件を漏れなく洗い出せる |

**結論**：テストは「知っている仕様の正しさ」を守り、形式検証は「見落としている仕様の穴」を暴きます。両者を組み合わせることで、実装の俊敏さと数学的な堅牢さを両立できます。
