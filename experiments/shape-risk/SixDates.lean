import Std

/-!
Brier gain over a fixed roster of six dates. All integers here have cleared denominators.
Each row of the table gives the coefficients of gain minus 1/200, multiplied by a positive
scale recorded in the last component. The CSV-to-coefficients calculation is separate.
-/

namespace SixDates

/-- After scaling, e is the old residual, r the residual after the warning, and
    v is the transported indicator minus the forecast after the warning. -/
theorem expansion (e r v n d : Int) :
    (d*e)*(d*e) - (d*r-n*v)*(d*r-n*v) =
      (e*e-r*r)*d*d + 2*r*v*n*d - v*v*n*n := by
  grind

/-- Tangent of a squared-loss gain. This identity is also used in the pool bound. -/
theorem tangent (e r v : Int) :
    e*e - (r-v)*(r-v) = (e*e-r*r) + 2*r*v - v*v := by
  grind

/-- A row represents (c + b t - a t²) / scale. -/
structure Row where
  a : Int
  b : Int
  c : Int
  scale : Int

/-- Margin numerator at a rational weight n/d. -/
def margin (r : Row) (n d : Int) : Int :=
  r.c*d*d + r.b*n*d - r.a*n*n

/-- Certify a full interval by two checks with a shared positive denominator. -/
theorem between (r : Row) (n d l h k : Int) (a : 0 ≤ r.a)
    (d0 : 0 < d) (k0 : 0 < k) (lh : l < h) (lower : l*d ≤ n*k) (upper : n*k ≤ h*d)
    (left : 0 ≤ margin r l k) (right : 0 ≤ margin r h k) : 0 ≤ margin r n d := by
  have u : 0 ≤ h*d - n*k := by omega
  have v : 0 ≤ n*k - l*d := by omega
  have width : 0 < h-l := by omega
  have dp : 0 ≤ d := by omega
  have eq : margin r n d * (k*k*(h-l)) =
      margin r l k * d * (h*d-n*k) + margin r h k * d * (n*k-l*d)
      + r.a * (h*d-n*k) * (n*k-l*d) * (h-l) := by
    unfold margin
    grind
  apply (Int.mul_nonneg_iff_of_pos_right (Int.mul_pos (Int.mul_pos k0 k0) width)).mp
  rw [eq]
  exact Int.add_nonneg (Int.add_nonneg
    (Int.mul_nonneg (Int.mul_nonneg left dp) u)
    (Int.mul_nonneg (Int.mul_nonneg right dp) v))
    (Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg a u) v) (by omega))

/-- In chronological order, starting on 1 April 2015 and ending on 13 May 2016. -/
def table : Fin 6 → Row
  | 0 => ⟨303816828120049, 240368146199858, -3503078036393, 5768418128212800⟩
  | 1 => ⟨400, 800, -81, 16200⟩
  | 2 => ⟨628, 816, -15, 3000⟩
  | 3 => ⟨704, 1408, -45, 9000⟩
  | 4 => ⟨50179604517689, 72643085896818, -1156711716361, 450387001001600⟩
  | 5 => ⟨808, 1616, -99, 19800⟩

/-- The six separate margin conditions at the declared interior endpoints. -/
theorem endpoints : ∀ i : Fin 6, 0 < (table i).scale ∧ 0 ≤ (table i).a ∧
    0 ≤ margin (table i) 1069715 10000000 ∧ 0 ≤ margin (table i) 7763087 10000000 := by
  decide +kernel

/-- Every weight in this rational interval achieves the target on every date of the table. -/
theorem interval (n d : Int) (hd : 0 < d)
    (lo : 1069715*d ≤ n*10000000) (hi : n*10000000 ≤ 7763087*d) (i : Fin 6) :
    0 ≤ margin (table i) n d := by
  obtain ⟨_, ha, L, R⟩ := endpoints i
  exact between (table i) n d 1069715 7763087 10000000 ha hd
    (by decide) (by decide) lo hi L R

/-- The prespecified one-sixth weight clears the threshold on all six dates. -/
theorem one_sixth (i : Fin 6) : 0 ≤ margin (table i) 1 6 :=
  interval 1 6 (by decide) (by decide) (by decide) i

/-- A step of one ten-millionth beyond either endpoint fails. So does one tenth. -/
theorem outside : margin (table 1) 1069714 10000000 < 0 ∧
    margin (table 0) 7763088 10000000 < 0 ∧ margin (table 1) 1 10 < 0 := by
  decide +kernel

end SixDates

#print axioms SixDates.expansion
#print axioms SixDates.tangent
#print axioms SixDates.between
#print axioms SixDates.endpoints
#print axioms SixDates.interval
#print axioms SixDates.one_sixth
#print axioms SixDates.outside
