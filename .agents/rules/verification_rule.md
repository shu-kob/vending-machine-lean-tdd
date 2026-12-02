# Verification Rules for `vending-machine-lean-tdd`

このリポジトリで自動販売機モデルおよび実装を変更・検証する際は、以下のルールを厳守すること。

## 1. ズル禁止（Formal Verification Integrity）
- Lean 4 ファイル（`lean/*.lean`）に `sorry` や `axiom` を絶対に含めないこと。
- 証明を省略したり、公理を追加して無理やり型チェックを通す行為は禁止する。

## 2. モデルファイルの役割分担
- `lean/VendingMachineV1.lean` は Phase 2 の意図的な仕様漏れデモ（Red 確認用）として残し、破壊的な上書きを行わないこと。
- `lean/VendingMachineV2.lean` で仕様修正後のモデルを定義し、すべての不変条件の完全証明（Green）を達成すること。

## 3. 完了条件（Definition of Done）
仕様または実装を変更した後は、必ず以下の両方のコマンドを実行し、すべてパスすることを確認すること。

1. Python 単体テスト & カバレッジ確認：
   ```bash
   pytest --cov=python
   ```
2. Lean 4 形式検証（完全証明の型チェック）：
   ```bash
   lean lean/VendingMachineV2.lean
   ```
   （エラーおよび警告なしで終了コード 0 となること）
