"""
ecom_03_ab_test_design.py
---------------------------
A/B TEST DESIGN for H3 (top RICE priority):
  "Adding trust badges + a delivery-date estimate on the cart page
   increases cart -> checkout-start conversion."

Control:   current cart page (no trust badges, no delivery estimate)
Treatment: cart page with trust badges (secure payment / easy returns)
           + a delivery-date estimate shown next to the CTA

Unit of randomization: user (assigned once, sees the same variant for
the whole experiment window - avoids within-user contamination).

Success metric:  cart -> checkout-start conversion rate
Guardrail metrics:
  - Average Order Value (make sure the redesign doesn't quietly hurt
    upsell/basket size while chasing a checkout-rate win)
  - Checkout -> Purchase completion rate (make sure people who reach
    checkout still convert at the same rate downstream)
"""

from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
import math

# Baseline observed in the funnel data (Add to Cart -> Checkout Start)
p1 = 0.4123
mde_absolute = 0.03          # minimum lift worth shipping for: +3 percentage points
p2 = p1 + mde_absolute        # 0.4423

alpha = 0.05                  # two-sided
power = 0.80

effect_size = proportion_effectsize(p1, p2)
analysis = NormalIndPower()
n_per_group = analysis.solve_power(effect_size=effect_size, alpha=alpha, power=power, ratio=1.0, alternative="two-sided")
n_per_group = math.ceil(n_per_group)

print("=== A/B TEST DESIGN: H3 Cart Page Trust Badges + Delivery Estimate ===")
print(f"Baseline cart->checkout rate (p1):  {p1*100:.2f}%")
print(f"Minimum detectable effect (MDE):     +{mde_absolute*100:.1f}pp (absolute) -> target p2 = {p2*100:.2f}%")
print(f"Alpha (two-sided):                   {alpha}")
print(f"Power:                                {power}")
print(f"Cohen's h (effect size):              {effect_size:.4f}")
print(f"Required sample size PER GROUP:       {n_per_group:,} users")
print(f"Required sample size TOTAL:           {n_per_group*2:,} users")

# how long would this take to collect, given our observed weekly cart-adder volume?
weekly_cart_adders = 1356  # from ecom_02_hypotheses_rice.py output (Reach for H3)
weeks_needed = (n_per_group * 2) / weekly_cart_adders
print(f"\nAt ~{weekly_cart_adders}/week cart-adders (both arms combined at 100% allocation), "
      f"this needs ~{weeks_needed:.1f} weeks to reach {n_per_group*2:,} users.")

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_ab_test_design.txt", "w") as f:
    f.write("A/B TEST DESIGN: H3 Cart Page Trust Badges + Delivery Estimate\n")
    f.write("=" * 65 + "\n")
    f.write("Control:    current cart page\n")
    f.write("Treatment:  cart page + trust badges + delivery-date estimate\n")
    f.write("Randomization unit: user (persistent assignment for the test window)\n")
    f.write(f"Success metric: cart -> checkout-start conversion rate\n")
    f.write(f"Guardrail metrics: Average Order Value, checkout -> purchase completion rate\n\n")
    f.write(f"Baseline (p1): {p1*100:.2f}%\n")
    f.write(f"MDE: +{mde_absolute*100:.1f}pp -> target p2 = {p2*100:.2f}%\n")
    f.write(f"Alpha: {alpha} (two-sided) | Power: {power}\n")
    f.write(f"Effect size (Cohen's h): {effect_size:.4f}\n")
    f.write(f"Required N per group: {n_per_group:,} | Total: {n_per_group*2:,}\n")
    f.write(f"Estimated runtime at observed traffic: ~{weeks_needed:.1f} weeks\n")

print("\nSaved ecom_ab_test_design.txt")
