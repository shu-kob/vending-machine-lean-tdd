# TDD × Lean 4 自販機デモ 実行レポート（ブログ執筆用証跡）

本レポートは、新規リポジトリ `vending-machine-lean-tdd` における Phase 1 〜 Phase 3 の実際の実行ログ、Lean 4 のエラー全文、および修正前後の仕様・コード差分を記録した証跡です。

- **検証環境**
  - Python: `3.11.7`
  - pytest: `9.2.0` / `pytest-cov`: `7.1.0`
  - Lean 4: `Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)`
  - ズル禁止確認：`lean/VendingMachineV1.lean`・`lean/VendingMachineV2.lean` ともに証明コード内の `sorry` / `axiom` 使用ゼロ

---

## Phase 1（第1幕）：通常の TDD 実行結果（Green・カバレッジ 100%）

通常の TDD として `insert` / `buy` / `refund` および正常系・基本異常系（不正硬貨・残高不足・売り切れ・不正価格）のテストを実装し、`.venv/bin/pytest --cov=python` を実行した結果は以下の通り。
（※この段階では意図的に `change_pool` 不足チェックを実装していない）

```text
============================= test session starts ==============================
platform darwin -- Python 3.11.7, pytest-9.2.0, pluggy-1.7.0 -- /Users/kobuchishu/programing/vending-machine-lean-tdd/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/kobuchishu/programing/vending-machine-lean-tdd
configfile: pyproject.toml
testpaths: python
plugins: cov-7.1.0
collecting ... collected 16 items

python/test_vending_machine.py::test_insert_valid_coins PASSED           [  6%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[0] PASSED [ 12%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[-10] PASSED [ 18%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[1] PASSED [ 25%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[5] PASSED [ 31%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[200] PASSED [ 37%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[1000] PASSED [ 43%]
python/test_vending_machine.py::test_buy_exact_amount PASSED             [ 50%]
python/test_vending_machine.py::test_buy_with_change PASSED              [ 56%]
python/test_vending_machine.py::test_buy_insufficient_balance_raises PASSED [ 62%]
python/test_vending_machine.py::test_buy_out_of_stock_raises PASSED      [ 68%]
python/test_vending_machine.py::test_buy_invalid_price_raises[0] PASSED  [ 75%]
python/test_vending_machine.py::test_buy_invalid_price_raises[-100] PASSED [ 81%]
python/test_vending_machine.py::test_refund_returns_full_balance PASSED  [ 87%]
python/test_vending_machine.py::test_refund_with_zero_balance PASSED     [ 93%]
python/test_vending_machine.py::test_multiple_operations_preserve_money PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform darwin, python 3.11.7-final-0 _______________

Name                        Stmts   Miss  Cover   Missing
---------------------------------------------------------
python/__init__.py              2      0   100%
python/vending_machine.py      39      0   100%
---------------------------------------------------------
TOTAL                          41      0   100%
============================== 16 passed in 0.06s ==============================
```

---

## Phase 2（第2幕）：Lean 4 V1 モデル検証結果（Red・エラー全文）

Phase 1 と同一の仕様を `lean/VendingMachineV1.lean` にモデル化し、以下の3つの不変条件を検証した。

1. `no_free_drink`（タダ飲み防止）：**通過**
2. `money_conservation_run`（任意の操作列でのお金の保存則）：**通過**
3. `change_pool_nonneg_buy`（お釣り払い出し可能性：`s'.changePool ≥ 0`）：**失敗（Red）**

### 実行コマンドとエラー全文

```bash
lean lean/VendingMachineV1.lean
```

```text
Command exited with code 1.

lean/VendingMachineV1.lean:146:4: error: omega could not prove the goal:
a possible counterexample may satisfy the constraints
  d ≥ 0
  c ≥ 1
  b ≥ 1
  b - d ≤ 0
  a ≥ 0
  a - e ≤ -1
where
 a := s.changePool
 b := ↑price
 c := ↑s.stock
 d := ↑s.balance
 e := Int.ofNat (s.balance - price)
```

### エラー診断の読み解き
Lean 4 の線形算術ソルバ `omega` は、以下の条件を同時に満たす反例が存在するため証明不能と診断した。

- `a := s.changePool ≥ 0`（購入前の釣り銭在庫は非負）
- `c := s.stock ≥ 1`（在庫あり）
- `b := price ≥ 1` かつ `b ≤ d`（残高は商品価格以上）
- **`a - e ≤ -1`（つまり `s.changePool < s.balance - price`）**

具体例：`change_pool = 200`, `stock = 5`, `balance = 500`, `price = 120` のとき、必要なお釣りは `380` 円だが釣り銭在庫は `200` 円しかない。Phase 1 の実装ではそのまま購入が成立してしまい、`change_pool` が `-180` 円（破綻）になる仕様漏れが数学的に検出された。

---

## Phase 3（第3幕）：Lean 4 V2 完全証明＆Python 反映結果（両方 Green）

### 1. Lean 4 V2 検証成功ログ

```bash
lean lean/VendingMachineV2.lean
```

```text
Command exited with code 0.
(No output — 0 errors, 0 warnings)
```

以下の定理すべてを `sorry` / `axiom` なしで完全証明した。
- `no_free_drink`（タダ飲み防止）
- `no_buy_when_insufficient_change`（釣り銭不足時の購入拒否）
- `money_conservation_step` / `money_conservation_run`（単一操作・任意操作列でのお金の保存則）
- `change_pool_nonneg_buy` / `change_pool_nonneg_step` / `change_pool_nonneg_run`（単一購入・任意操作列での釣り銭在庫非負性）

### 2. 修正前後の仕様・コード差分サマリ

#### Lean 4 モデル差分（`VendingMachineV1.lean` → `VendingMachineV2.lean`）

```diff
 def buy (s : State) (price : Nat) : Option State :=
-  if price > 0 && s.stock > 0 && s.balance >= price then
+  if price > 0 && s.stock > 0 && s.balance >= price &&
+      s.changePool >= Int.ofNat (s.balance - price) then
     let change : Nat := s.balance - price
```

#### Python 実装差分（`python/vending_machine.py`）

```diff
+class InsufficientChangeError(ValueError):
+    """Raised when the machine lacks enough change in its change pool."""
+
...
         change = self.balance - item_price
+        if self.change_pool < change:
+            raise InsufficientChangeError(
+                f"Insufficient change pool: pool={self.change_pool}, required={change}"
+            )
         self.stock -= 1
```

#### 追加された回帰テスト（`python/test_vending_machine.py`）
1. `test_buy_insufficient_change_pool_raises`：釣り銭不足時に `InsufficientChangeError` で購入拒否され、残高・在庫・売上・釣り銭在庫が壊れず、`refund()` で全額返金できることを検証。
2. `test_buy_exact_change_pool_boundary_succeeds`：`change_pool == required change` の境界条件で購入が成功し `change_pool == 0` となることを検証。
3. `test_buy_exact_amount_succeeds_even_when_change_pool_is_zero`：`change_pool == 0` でもお釣り不要（ぴったり支払い）なら購入できることを検証。

### 3. Phase 3 Python テスト＆カバレッジ実行結果

```text
============================= test session starts ==============================
platform darwin -- Python 3.11.7, pytest-9.2.0, pluggy-1.7.0 -- /Users/kobuchishu/programing/vending-machine-lean-tdd/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/kobuchishu/programing/vending-machine-lean-tdd
configfile: pyproject.toml
testpaths: python
plugins: cov-7.1.0
collecting ... collected 19 items

python/test_vending_machine.py::test_insert_valid_coins PASSED           [  5%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[0] PASSED [ 10%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[-10] PASSED [ 15%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[1] PASSED [ 21%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[5] PASSED [ 26%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[200] PASSED [ 31%]
python/test_vending_machine.py::test_insert_invalid_coin_raises[1000] PASSED [ 36%]
python/test_vending_machine.py::test_buy_exact_amount PASSED             [ 42%]
python/test_vending_machine.py::test_buy_with_change PASSED              [ 47%]
python/test_vending_machine.py::test_buy_insufficient_balance_raises PASSED [ 52%]
python/test_vending_machine.py::test_buy_out_of_stock_raises PASSED      [ 57%]
python/test_vending_machine.py::test_buy_invalid_price_raises[0] PASSED  [ 63%]
python/test_vending_machine.py::test_buy_invalid_price_raises[-100] PASSED [ 68%]
python/test_vending_machine.py::test_refund_returns_full_balance PASSED  [ 73%]
python/test_vending_machine.py::test_refund_with_zero_balance PASSED     [ 78%]
python/test_vending_machine.py::test_multiple_operations_preserve_money PASSED [ 84%]
python/test_vending_machine.py::test_buy_insufficient_change_pool_raises PASSED [ 89%]
python/test_vending_machine.py::test_buy_exact_change_pool_boundary_succeeds PASSED [ 94%]
python/test_vending_machine.py::test_buy_exact_amount_succeeds_even_when_change_pool_is_zero PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform darwin, python 3.11.7-final-0 _______________

Name                        Stmts   Miss  Cover   Missing
---------------------------------------------------------
python/__init__.py              2      0   100%
python/vending_machine.py      42      0   100%
---------------------------------------------------------
TOTAL                          44      0   100%
============================== 19 passed in 0.08s ==============================
```
