/-
Phase 2 (Act 2): Lean 4 formal model of the Phase 1 vending machine.

This file faithfully models the Phase 1 Python implementation (which has 100%
pytest coverage) and attempts to prove three invariants without `sorry` or
`axiom`:
  1. No free drink (`no_free_drink`)
  2. Conservation of money across arbitrary action sequences (`money_conservation_run`)
  3. Change dispensability / non-negative change pool (`change_pool_nonneg_buy`)

Because Phase 1 omitted the `changePool >= balance - price` guard, theorem 3
is intentionally unprovable and fails to compile (Red).
-/

namespace VendingMachineV1

structure State where
  stock : Nat
  changePool : Int
  balance : Nat
  sales : Nat
  dispensedChange : Nat
  totalInserted : Nat
  deriving Repr, DecidableEq

def isValidCoin (amount : Nat) : Bool :=
  amount == 10 || amount == 50 || amount == 100 || amount == 500

inductive Action where
  | insert (amount : Nat)
  | buy (price : Nat)
  | refund
  deriving Repr, DecidableEq

def insert (s : State) (amount : Nat) : State :=
  if isValidCoin amount then
    { s with
      balance := s.balance + amount
      totalInserted := s.totalInserted + amount }
  else
    s

/-- Phase 1 specification: checks price, stock, and balance, but omits changePool check. -/
def buy (s : State) (price : Nat) : Option State :=
  if price > 0 && s.stock > 0 && s.balance >= price then
    let change : Nat := s.balance - price
    some {
      stock := s.stock - 1
      changePool := s.changePool - Int.ofNat change
      balance := 0
      sales := s.sales + price
      dispensedChange := s.dispensedChange + change
      totalInserted := s.totalInserted
    }
  else
    none

def refund (s : State) : State :=
  { s with
    dispensedChange := s.dispensedChange + s.balance
    balance := 0 }

def step (s : State) : Action → State
  | .insert amount => insert s amount
  | .buy price => (buy s price).getD s
  | .refund => refund s

def run (s : State) : List Action → State
  | [] => s
  | a :: rest => run (step s a) rest

def MoneyConserved (s : State) : Prop :=
  s.balance + s.sales + s.dispensedChange = s.totalInserted

-- Invariant 1: No free drink (balance < price => buy fails)
theorem no_free_drink (s : State) (price : Nat) (h : s.balance < price) :
    buy s price = none := by
  unfold buy
  have hcond : (price > 0 && s.stock > 0 && s.balance >= price) = false := by
    cases h1 : decide (price > 0) <;> cases h2 : decide (s.stock > 0) <;> cases h3 : decide (s.balance >= price) <;> simp_all <;> omega
  simp [hcond]

-- Invariant 2: Conservation of money across any single step and any action sequence
theorem money_conservation_insert (s : State) (amount : Nat)
    (h : MoneyConserved s) : MoneyConserved (insert s amount) := by
  unfold MoneyConserved insert at *
  split
  · simp only
    omega
  · exact h

theorem money_conservation_buy (s s' : State) (price : Nat)
    (h : MoneyConserved s) (hbuy : buy s price = some s') : MoneyConserved s' := by
  unfold MoneyConserved at *
  unfold buy at hbuy
  split at hbuy
  · rename_i hcond
    injection hbuy with hs
    subst hs
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hcond
    simp only
    omega
  · contradiction

theorem money_conservation_refund (s : State)
    (h : MoneyConserved s) : MoneyConserved (refund s) := by
  unfold MoneyConserved refund at *
  simp only
  omega

theorem money_conservation_step (s : State) (a : Action)
    (h : MoneyConserved s) : MoneyConserved (step s a) := by
  cases a with
  | insert amount => exact money_conservation_insert s amount h
  | buy price =>
    cases hbuy : buy s price with
    | none =>
      simp only [step, hbuy, Option.getD_none]
      exact h
    | some s' =>
      simp only [step, hbuy, Option.getD_some]
      exact money_conservation_buy s s' price h hbuy
  | refund => exact money_conservation_refund s h

theorem money_conservation_run (s : State) (actions : List Action)
    (h : MoneyConserved s) : MoneyConserved (run s actions) := by
  induction actions generalizing s with
  | nil => exact h
  | cons a rest ih =>
    unfold run
    exact ih (step s a) (money_conservation_step s a h)

-- Invariant 3: Change dispensability (changePool must never become negative)
-- EXPECTED FAILURE (Red): Phase 1 `buy` does not check `s.changePool >= s.balance - price`.
theorem change_pool_nonneg_buy (s s' : State) (price : Nat)
    (h_pool : s.changePool ≥ 0)
    (h_buy : buy s price = some s') :
    s'.changePool ≥ 0 := by
  unfold buy at h_buy
  split at h_buy
  · rename_i hcond
    injection h_buy with hs
    subst hs
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hcond
    simp only
    omega
  · contradiction

end VendingMachineV1
