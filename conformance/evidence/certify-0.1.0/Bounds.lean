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

def v2 (x2 : Rat) : Rat := x2
theorem p2 (x2 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) : Box (v2 x2) ((24 : Rat) / 5) ((26 : Rat) / 5) := by
  unfold v2
  exact h2
#print axioms p2
def u2 : List Int := [2, 1, -3, -1, 0, 0]

def v3 (x3 : Rat) : Rat := x3
theorem p3 (x3 : Rat) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) : Box (v3 x3) ((9 : Rat) / 50) ((11 : Rat) / 50) := by
  unfold v3
  exact h3
#print axioms p3
def u3 : List Int := [0, 0, 0, 1, 0, 0]

def v4 (x2 : Rat) (x3 : Rat) : Rat := (v2 x2) * (v3 x3)
theorem p4 (x2 : Rat) (x3 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) : Box (v4 x2 x3) ((108 : Rat) / 125) ((143 : Rat) / 125) := by
  unfold v4
  exact timesB (p2 x2 h2) (p3 x3 h3) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel)
#print axioms p4
theorem bound4 (x2 : Rat) (x3 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) : Box (v4 x2 x3) ((43 : Rat) / 50) ((23 : Rat) / 20) := by
  exact widen (p4 x2 x3 h2 h3) (by decide +kernel) (by decide +kernel)
#print axioms bound4
def u4 : List Int := List.zipWith (· + ·) u2 u3
theorem dim4 : u4 = [2, 1, -3, 0, 0, 0] := by decide +kernel
#print axioms dim4

def v5 (x5 : Rat) : Rat := x5
theorem p5 (x5 : Rat) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) : Box (v5 x5) ((1 : Rat) / 20) ((1 : Rat) / 10) := by
  unfold v5
  exact h5
#print axioms p5
def u5 : List Int := [2, 1, -3, 0, 0, 0]

def v6 (x2 : Rat) (x3 : Rat) (x5 : Rat) : Rat := (v4 x2 x3) + (v5 x5)
theorem p6 (x2 : Rat) (x3 : Rat) (x5 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) : Box (v6 x2 x3 x5) ((457 : Rat) / 500) ((311 : Rat) / 250) := by
  unfold v6
  exact widen (plusB (p4 x2 x3 h2 h3) (p5 x5 h5)) (by decide +kernel) (by decide +kernel)
#print axioms p6
def u6 : List Int := u4
theorem dim6 : u4 = u5 ∧ u6 = [2, 1, -3, 0, 0, 0] := by decide +kernel
#print axioms dim6

def v7 (x7 : Rat) : Rat := x7
theorem p7 (x7 : Rat) (h7 : Box x7 ((59 : Rat) / 2) ((61 : Rat) / 2)) : Box (v7 x7) ((59 : Rat) / 2) ((61 : Rat) / 2) := by
  unfold v7
  exact h7
#print axioms p7
def u7 : List Int := [0, 0, 1, 0, 0, 0]

def v8 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) : Rat := (v6 x2 x3 x5) * (v7 x7)
theorem p8 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) (h7 : Box x7 ((59 : Rat) / 2) ((61 : Rat) / 2)) : Box (v8 x2 x3 x5 x7) ((26963 : Rat) / 1000) ((18971 : Rat) / 500) := by
  unfold v8
  exact timesB (p6 x2 x3 x5 h2 h3 h5) (p7 x7 h7) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel)
#print axioms p8
theorem bound8 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) (h7 : Box x7 ((59 : Rat) / 2) ((61 : Rat) / 2)) : Box (v8 x2 x3 x5 x7) ((26 : Rat) / 1) ((38 : Rat) / 1) := by
  exact widen (p8 x2 x3 x5 x7 h2 h3 h5 h7) (by decide +kernel) (by decide +kernel)
#print axioms bound8
def u8 : List Int := List.zipWith (· + ·) u6 u7
theorem dim8 : u8 = [2, 1, -2, 0, 0, 0] := by decide +kernel
#print axioms dim8

def v9 (x9 : Rat) : Rat := x9
theorem p9 (x9 : Rat) (h9 : Box x9 ((36 : Rat) / 1) ((39 : Rat) / 1)) : Box (v9 x9) ((36 : Rat) / 1) ((39 : Rat) / 1) := by
  unfold v9
  exact h9
#print axioms p9
def u9 : List Int := [2, 1, -2, 0, 0, 0]

def v10 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (x9 : Rat) : Rat := (v9 x9) - (v8 x2 x3 x5 x7)
theorem p10 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (x9 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) (h7 : Box x7 ((59 : Rat) / 2) ((61 : Rat) / 2)) (h9 : Box x9 ((36 : Rat) / 1) ((39 : Rat) / 1)) : Box (v10 x2 x3 x5 x7 x9) ((-971 : Rat) / 500) ((12037 : Rat) / 1000) := by
  unfold v10
  exact widen (minusB (p9 x9 h9) (p8 x2 x3 x5 x7 h2 h3 h5 h7)) (by decide +kernel) (by decide +kernel)
#print axioms p10
def u10 : List Int := u9
theorem dim10 : u9 = u8 ∧ u10 = [2, 1, -2, 0, 0, 0] := by decide +kernel
#print axioms dim10

def v11 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (x9 : Rat) : Rat := (v10 x2 x3 x5 x7 x9) / (v9 x9)
theorem p11 (x2 : Rat) (x3 : Rat) (x5 : Rat) (x7 : Rat) (x9 : Rat) (h2 : Box x2 ((24 : Rat) / 5) ((26 : Rat) / 5)) (h3 : Box x3 ((9 : Rat) / 50) ((11 : Rat) / 50)) (h5 : Box x5 ((1 : Rat) / 20) ((1 : Rat) / 10)) (h7 : Box x7 ((59 : Rat) / 2) ((61 : Rat) / 2)) (h9 : Box x9 ((36 : Rat) / 1) ((39 : Rat) / 1)) : Box (v11 x2 x3 x5 x7 x9) ((-971 : Rat) / 18000) ((12037 : Rat) / 36000) := by
  unfold v11
  rw [Rat.div_def]
  exact timesB (p10 x2 x3 x5 x7 x9 h2 h3 h5 h7 h9) (inverseB (p9 x9 h9) (by decide +kernel)) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel) (by unfold Box; decide +kernel)
#print axioms p11
def u11 : List Int := List.zipWith (· - ·) u10 u9
theorem dim11 : u11 = [0, 0, 0, 0, 0, 0] := by decide +kernel
#print axioms dim11

def v13 (x13 : Rat) : Rat := x13
theorem p13 (x13 : Rat) (h13 : Box x13 ((302 : Rat) / 1) ((306 : Rat) / 1)) : Box (v13 x13) ((302 : Rat) / 1) ((306 : Rat) / 1) := by
  unfold v13
  exact h13
#print axioms p13
def u13 : List Int := [0, 0, 0, 0, 1, 0]

def v14 (x14 : Rat) : Rat := x14
theorem p14 (x14 : Rat) (h14 : Box x14 ((313 : Rat) / 1) ((313 : Rat) / 1)) : Box (v14 x14) ((313 : Rat) / 1) ((313 : Rat) / 1) := by
  unfold v14
  exact h14
#print axioms p14
def u14 : List Int := [0, 0, 0, 0, 1, 0]

def v15 (x13 : Rat) (x14 : Rat) : Rat := (v14 x14) - (v13 x13)
theorem p15 (x13 : Rat) (x14 : Rat) (h13 : Box x13 ((302 : Rat) / 1) ((306 : Rat) / 1)) (h14 : Box x14 ((313 : Rat) / 1) ((313 : Rat) / 1)) : Box (v15 x13 x14) ((7 : Rat) / 1) ((11 : Rat) / 1) := by
  unfold v15
  exact widen (minusB (p14 x14 h14) (p13 x13 h13)) (by decide +kernel) (by decide +kernel)
#print axioms p15
theorem bound15 (x13 : Rat) (x14 : Rat) (h13 : Box x13 ((302 : Rat) / 1) ((306 : Rat) / 1)) (h14 : Box x14 ((313 : Rat) / 1) ((313 : Rat) / 1)) : Box (v15 x13 x14) ((7 : Rat) / 1) ((11 : Rat) / 1) := by
  exact widen (p15 x13 x14 h13 h14) (by decide +kernel) (by decide +kernel)
#print axioms bound15
def u15 : List Int := u14
theorem dim15 : u14 = u13 ∧ u15 = [0, 0, 0, 0, 1, 0] := by decide +kernel
#print axioms dim15
