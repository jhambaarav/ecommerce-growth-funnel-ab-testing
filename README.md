# E-Commerce Growth Funnel & A/B Testing

A hybrid product-analytics project framed as if working as a Product/Growth Analyst at an e-commerce company (Myntra-style) — combining funnel analysis, product-management prioritization frameworks, and real statistical A/B testing.

## Overview

Growth work on an e-commerce app usually starts with the same question: where in the customer journey are we losing the most people, and does a specific, testable fix actually move the number? This project builds that whole loop end to end — funnel analysis, a North Star metric, AARRR mapping, hypothesis generation, RICE prioritization, a properly powered A/B test, and a dashboard to read the results.

## Data

The brief's suggested public stand-in, the Olist Brazilian E-Commerce dataset, only contains completed orders — no sessions, page views, cart events, or checkout steps. Since this project is explicitly about funnel drop-off and a session-level A/B test, Olist can't support that. `ecom_00_simulate_funnel_data.py` instead simulates a realistic session-level dataset: 20,000 users and 47,202 sessions over 60 days, with a 5-stage funnel (visit → product view → add to cart → checkout start → purchase) across device, region, channel, and user-type dimensions, calibrated to realistic fashion-retail conversion benchmarks.

## Pipeline

1. **`ecom_00_simulate_funnel_data.py`** — generates the session-level funnel dataset
2. **`ecom_01_funnel_aarrr.py`** — computes the overall funnel, segments it by device/region/channel/user-type, and reports AARRR metrics (Acquisition, Activation, Retention, Referral, Revenue)
3. **`ecom_02_hypotheses_rice.py`** — turns the funnel findings into 3 improvement hypotheses and scores them with RICE (Reach × Impact × Confidence ÷ Effort)
4. **`ecom_03_ab_test_design.py`** — designs the A/B test for the top-priority hypothesis: control vs. treatment, required sample size for statistical power
5. **`ecom_04_simulate_experiment.py`** — simulates the experiment data at the calculated sample size
6. **`ecom_05_ab_test_analysis.py`** — runs the statistical test (two-proportion z-test + chi-square cross-check), checks guardrail metrics, and produces a ship/don't-ship recommendation

## North Star & funnel

**North Star metric:** Repeat Purchase Rate — the share of purchasers who buy again in a second distinct week (9.4% observed). Chosen over a single-session metric like checkout conversion because it reflects durable customer value rather than a one-time transaction.

**Biggest drop-off:** Product View → Add to Cart, where only 35.4% of viewers add an item — the single largest leak in the funnel.

## Hypotheses & prioritization

Three hypotheses were scored with RICE, each targeting a different funnel stage:

| Hypothesis | Targets | RICE Score |
|---|---|---|
| Cart-page trust badges + delivery estimate | Cart → Checkout | **1,898** (top priority) |
| Personalized recommendations | View → Cart | 766 |
| Simplified checkout flow | Checkout → Purchase | 671 |

The cart-page hypothesis won despite a smaller per-user impact than a full checkout redesign, because it's nearly free to build relative to its reach — RICE is meant to catch exactly this kind of cheap, high-leverage win.

## A/B test result

**Test:** cart page with trust badges + delivery-date estimate vs. the current cart page. Sample size: 4,267 users/arm (planned for 80% power to detect a +3pp lift).

**Result:** control 41.90% → treatment 44.22% cart-to-checkout conversion (+2.32pp, p = 0.030, statistically significant). Both guardrail metrics (average order value, checkout-to-purchase completion) held steady. **Recommendation: ship**, with a note to re-confirm given the effect size is real but modest.

## Dashboard

**`ecom_dashboard.html`** — a self-contained interactive dashboard (open directly in a browser). One tab lets you explore the funnel overall or segmented by device/region/user-type/channel; the other shows the A/B test results with confidence intervals and the guardrail metrics table.

## Project structure

```
ecom_00_simulate_funnel_data.py   # data generation
ecom_01_funnel_aarrr.py            # funnel + AARRR analysis
ecom_02_hypotheses_rice.py         # hypotheses + RICE scoring
ecom_03_ab_test_design.py          # sample size / test design
ecom_04_simulate_experiment.py     # experiment data simulation
ecom_05_ab_test_analysis.py        # statistical analysis
ecom_users.csv                     # user-level data
ecom_sessions_funnel.csv           # session-level funnel data
ecom_ab_experiment_data.csv        # A/B test experiment data
ecom_funnel_overall.csv            # funnel summary
ecom_funnel_by_*.csv               # funnel segmented by dimension
ecom_rice_matrix.csv               # RICE scoring output
ecom_aarrr_summary.txt             # AARRR metrics summary
ecom_ab_test_design.txt            # sample size calculation output
ecom_ab_test_report.txt            # A/B test statistical report
ecom_dashboard.html                # interactive dashboard
```

## Limitations

The dataset is synthetic, so the specific conversion rates and effect sizes are illustrative rather than real Myntra numbers. The A/B test analysis doesn't model transaction costs of implementation, and the "biggest drop-off" (View → Cart) wasn't the hypothesis actually tested — RICE prioritized a cheaper, more confident win instead, which is called out directly rather than glossed over.
