import Std

-- Closed intervals over exact rationals. No floating-point axioms.
def Box (x l u : Rat) : Prop := l ≤ x ∧ x ≤ u

theorem widen {x a b l h : Rat} (hx : Box x a b)
    (hl : l ≤ a) (hh : b ≤ h) : Box x l h :=
  ⟨Rat.le_trans hl hx.1, Rat.le_trans hx.2 hh⟩

theorem plusB {x y a b c d : Rat} (hx : Box x a b) (hy : Box y c d) :
    Box (x+y) (a+c) (b+d) := by
  unfold Box at *
  grind

theorem minusB {x y a b c d : Rat} (hx : Box x a b) (hy : Box y c d) :
    Box (x-y) (a-d) (b-c) := by
  unfold Box at *
  grind

theorem scaleB {x a b l u : Rat} (s : Rat) (hx : Box x a b)
    (ha : Box (s*a) l u) (hb : Box (s*b) l u) : Box (s*x) l u := by
  cases (Rat.le_total : 0 ≤ s ∨ s ≤ 0) with
  | inl pos =>
    exact ⟨Rat.le_trans ha.1 (Rat.mul_le_mul_of_nonneg_left hx.1 pos),
           Rat.le_trans (Rat.mul_le_mul_of_nonneg_left hx.2 pos) hb.2⟩
  | inr neg =>
    have h : 0 ≤ -s := by grind
    have left := Rat.mul_le_mul_of_nonneg_left hx.2 h
    have right := Rat.mul_le_mul_of_nonneg_left hx.1 h
    rw [Rat.neg_mul, Rat.neg_mul, Rat.neg_le_neg_iff] at left right
    exact ⟨Rat.le_trans hb.1 left, Rat.le_trans right ha.2⟩

theorem timesB {x y a b c d l u : Rat} (hx : Box x a b) (hy : Box y c d)
    (ac : Box (c*a) l u) (bc : Box (c*b) l u)
    (ad : Box (d*a) l u) (bd : Box (d*b) l u) : Box (x*y) l u := by
  apply scaleB x hy
  · rw [Rat.mul_comm]
    exact scaleB c hx ac bc
  · rw [Rat.mul_comm]
    exact scaleB d hx ad bd

theorem invAnti {a b : Rat} (hab : a ≤ b) (safe : 0 < a ∨ b < 0) : b⁻¹ ≤ a⁻¹ := by
  have pos : 0 < a*b := by
    cases safe with
    | inl p => exact (Rat.mul_pos_iff_of_pos_left p).2 (by grind)
    | inr n =>
      have pa : 0 < -a := by grind
      have pb : 0 < -b := by grind
      have h := (Rat.mul_pos_iff_of_pos_left pa).2 pb
      rw [Rat.neg_mul, Rat.mul_neg, Rat.neg_neg] at h
      exact h
  have na : a ≠ 0 := by grind
  have nb : b ≠ 0 := by grind
  apply Rat.le_of_mul_le_mul_right _ pos
  rw [← Rat.mul_assoc a⁻¹ a b, Rat.inv_mul_cancel a na, Rat.one_mul]
  rw [Rat.mul_comm a b, ← Rat.mul_assoc b⁻¹ b a, Rat.inv_mul_cancel b nb, Rat.one_mul]
  exact hab

theorem inverseB {x a b : Rat} (hx : Box x a b) (safe : 0 < a ∨ b < 0) :
    Box x⁻¹ b⁻¹ a⁻¹ := by
  unfold Box at *
  exact ⟨invAnti hx.2 (by grind), invAnti hx.1 (by grind)⟩
