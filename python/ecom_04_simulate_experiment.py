"""
ecom_04_simulate_experiment.py
--------------------------------
Simulates the actual 6-week experiment (control vs. treatment) at the
sample size determined in ecom_03_ab_test_design.py, with a true
treatment effect baked in so the downstream statistical test has
something real to detect (this is a simulation standing in for data
we'd otherwise collect live).
"""

import random
import csv

random.seed(21)

N_PER_GROUP = 4267

TRUE_P1_CONTROL = 0.4123     # matches observed baseline
TRUE_P2_TREATMENT = 0.448    # a realistic true lift (slightly above the +3pp MDE we planned for)

# guardrail: average order value should NOT meaningfully change
AOV_CONTROL_MEAN, AOV_CONTROL_SD = 1653.9, 650
AOV_TREATMENT_MEAN, AOV_TREATMENT_SD = 1661.0, 650   # tiny, non-meaningful difference by design

# guardrail: checkout -> purchase completion should also hold steady
CHECKOUT_TO_PURCHASE_CONTROL = 0.5855
CHECKOUT_TO_PURCHASE_TREATMENT = 0.590   # tiny, non-meaningful uptick

rows = []
uid = 1
for arm, p_checkout, aov_mean, aov_sd, p_purchase in [
    ("control", TRUE_P1_CONTROL, AOV_CONTROL_MEAN, AOV_CONTROL_SD, CHECKOUT_TO_PURCHASE_CONTROL),
    ("treatment", TRUE_P2_TREATMENT, AOV_TREATMENT_MEAN, AOV_TREATMENT_SD, CHECKOUT_TO_PURCHASE_TREATMENT),
]:
    for _ in range(N_PER_GROUP):
        started_checkout = 1 if random.random() < p_checkout else 0
        purchased = 0
        order_value = 0.0
        if started_checkout:
            purchased = 1 if random.random() < p_purchase else 0
            if purchased:
                order_value = round(max(299, random.gauss(aov_mean, aov_sd)), 2)
        rows.append({"user_id": uid, "arm": arm, "started_checkout": started_checkout,
                      "purchased": purchased, "order_value": order_value})
        uid += 1

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_ab_experiment_data.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"Simulated {len(rows)} users across control/treatment ({N_PER_GROUP} each) -> ecom_ab_experiment_data.csv")
