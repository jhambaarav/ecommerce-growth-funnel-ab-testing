"""
ecom_05_ab_test_analysis.py
-----------------------------
Runs the statistical analysis on the simulated experiment:
  - Two-proportion z-test (+ chi-square cross-check) on the primary
    metric (cart -> checkout-start rate)
  - Welch's t-test on the AOV guardrail
  - Two-proportion z-test on the checkout->purchase guardrail
  - 95% confidence intervals and effect sizes throughout
  - A plain ship / don't ship / run longer recommendation
"""

import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, proportion_confint

df = pd.read_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_ab_experiment_data.csv")

control = df[df["arm"] == "control"]
treatment = df[df["arm"] == "treatment"]

report_lines = []
def log(line=""):
    print(line)
    report_lines.append(line)

log("=" * 70)
log("PRIMARY METRIC: Cart -> Checkout-Start Conversion Rate")
log("=" * 70)

n_c, n_t = len(control), len(treatment)
x_c, x_t = control["started_checkout"].sum(), treatment["started_checkout"].sum()
p_c, p_t = x_c / n_c, x_t / n_t

# Two-proportion z-test
count = np.array([x_t, x_c])
nobs = np.array([n_t, n_c])
z_stat, p_value = proportions_ztest(count, nobs, alternative="two-sided")

# Chi-square cross-check (should agree with z-test for 2x2)
contingency = np.array([[x_c, n_c - x_c], [x_t, n_t - x_t]])
chi2, p_chi2, dof, _ = stats.chi2_contingency(contingency, correction=False)

# 95% CI for the difference in proportions (Wald)
diff = p_t - p_c
se_diff = np.sqrt(p_c*(1-p_c)/n_c + p_t*(1-p_t)/n_t)
ci_low, ci_high = diff - 1.96*se_diff, diff + 1.96*se_diff

# relative lift
rel_lift = diff / p_c * 100

log(f"Control:    n={n_c:,}, conversions={x_c:,}, rate={p_c*100:.2f}%")
log(f"Treatment:  n={n_t:,}, conversions={x_t:,}, rate={p_t*100:.2f}%")
log(f"Absolute lift: {diff*100:+.2f}pp | Relative lift: {rel_lift:+.1f}%")
log(f"95% CI on absolute lift: [{ci_low*100:.2f}pp, {ci_high*100:.2f}pp]")
log(f"Two-proportion z-test: z={z_stat:.3f}, p-value={p_value:.5f}")
log(f"Chi-square cross-check: chi2={chi2:.3f}, p-value={p_chi2:.5f}")
significant = p_value < 0.05
log(f"Statistically significant at alpha=0.05? {'YES' if significant else 'NO'}")

log("")
log("=" * 70)
log("GUARDRAIL 1: Average Order Value (Welch's t-test)")
log("=" * 70)
aov_c = control[control["purchased"] == 1]["order_value"]
aov_t = treatment[treatment["purchased"] == 1]["order_value"]
t_stat, p_aov = stats.ttest_ind(aov_t, aov_c, equal_var=False)
log(f"Control AOV:   n={len(aov_c)}, mean=Rs.{aov_c.mean():.2f}, sd=Rs.{aov_c.std():.2f}")
log(f"Treatment AOV: n={len(aov_t)}, mean=Rs.{aov_t.mean():.2f}, sd=Rs.{aov_t.std():.2f}")
log(f"Difference: Rs.{aov_t.mean()-aov_c.mean():+.2f} | Welch t-test: t={t_stat:.3f}, p-value={p_aov:.4f}")
aov_flag = p_aov < 0.05
log(f"Guardrail breached (AOV significantly changed)? {'YES - INVESTIGATE' if aov_flag else 'No - AOV held steady'}")

log("")
log("=" * 70)
log("GUARDRAIL 2: Checkout-Start -> Purchase completion rate")
log("=" * 70)
n_c2, n_t2 = control["started_checkout"].sum(), treatment["started_checkout"].sum()
x_c2 = control[(control["started_checkout"]==1) & (control["purchased"]==1)].shape[0]
x_t2 = treatment[(treatment["started_checkout"]==1) & (treatment["purchased"]==1)].shape[0]
p_c2, p_t2 = x_c2/n_c2, x_t2/n_t2
z2, p2 = proportions_ztest(np.array([x_t2, x_c2]), np.array([n_t2, n_c2]), alternative="two-sided")
log(f"Control checkout->purchase:   {p_c2*100:.2f}% (n={n_c2})")
log(f"Treatment checkout->purchase: {p_t2*100:.2f}% (n={n_t2})")
log(f"z={z2:.3f}, p-value={p2:.4f}")
guardrail2_flag = p2 < 0.05
log(f"Guardrail breached? {'YES - INVESTIGATE' if guardrail2_flag else 'No - held steady'}")

log("")
log("=" * 70)
log("RECOMMENDATION")
log("=" * 70)
if significant and diff > 0 and not aov_flag and not guardrail2_flag:
    rec = ("SHIP. Primary metric shows a statistically significant, positive lift "
           f"({diff*100:+.2f}pp, {rel_lift:+.1f}% relative, p={p_value:.4f} < 0.05), "
           "and neither guardrail metric moved significantly - no evidence the redesign is "
           "trading a checkout-rate win for a hidden cost elsewhere.")
elif not significant:
    rec = ("RUN LONGER / INCONCLUSIVE. The observed difference did not reach statistical "
           "significance at alpha=0.05 - either collect more traffic to the planned sample size, "
           "or treat this as a null result if the sample size target has already been met.")
else:
    rec = "DO NOT SHIP as-is - a guardrail metric moved significantly; investigate before rolling out."
log(rec)

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_ab_test_report.txt", "w") as f:
    f.write("\n".join(report_lines))
print("\nSaved ecom_ab_test_report.txt")
