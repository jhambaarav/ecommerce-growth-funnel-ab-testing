"""
ecom_02_hypotheses_rice.py
---------------------------
Turns the funnel analysis into 3 improvement hypotheses and scores
them with RICE (Reach x Impact x Confidence / Effort). Reach is pulled
directly from the funnel data (weekly average users at the relevant
stage) rather than guessed - Impact/Confidence/Effort are judgment
calls, explained inline the way you'd defend them to a PM.
"""

import pandas as pd

df = pd.read_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_sessions_funnel.csv")
n_weeks = df["week"].nunique()

weekly_visits = df["visited"].sum() / n_weeks
weekly_views = df["viewed_product"].sum() / n_weeks
weekly_carts = df["added_to_cart"].sum() / n_weeks
weekly_checkouts = df["started_checkout"].sum() / n_weeks

hypotheses = [
    {
        "id": "H1",
        "hypothesis": "Simplifying checkout from 4 steps (cart review, shipping, payment, confirm) to a single-page "
                      "checkout increases checkout-start -> purchase completion rate.",
        "target_stage": "Checkout Start -> Purchase",
        "reach": round(weekly_checkouts),
        "reach_note": "Weekly users who reach checkout start - only these users are exposed to the redesigned flow.",
        "impact": 3, "impact_note": "High: checkout friction is removed at the exact moment of purchase intent; "
                                     "industry benchmarks put simplified-checkout lifts in the 10-20% relative range.",
        "confidence": 0.8, "confidence_note": "High: well-documented CRO pattern, and our own funnel shows this "
                                               "stage still loses ~41% of checkout-starters.",
        "effort": 2.0, "effort_note": "Full flow redesign - new UI, payment step consolidation, form validation, QA "
                                       "across devices. ~2 person-months (1 PM/designer + 1-2 engineers).",
    },
    {
        "id": "H2",
        "hypothesis": "Personalized homepage and product-page recommendations increase session -> add-to-cart rate.",
        "target_stage": "Product View -> Add to Cart",
        "reach": round(weekly_views),
        "reach_note": "Weekly users who view a product - the largest pool in the funnel, and the single biggest "
                      "drop-off stage today (only 35.4% of viewers add to cart).",
        "impact": 1, "impact_note": "Medium: recommendation relevance is inherently uncertain until live, and "
                                     "publicly reported lifts for on-site recommendations are typically low single digits.",
        "confidence": 0.6, "confidence_note": "Medium: depends on recommendation quality/data coverage, which we "
                                               "haven't validated yet - real risk of a null result.",
        "effort": 3.0, "effort_note": "Needs a recommendation model, ranking logic, and homepage/PDP surfacing - "
                                       "~3 person-months (1 data scientist + 1-2 engineers).",
    },
    {
        "id": "H3",
        "hypothesis": "Adding trust badges (secure payment, easy 7-day returns) and a delivery-date estimate on the "
                      "cart page increases cart -> checkout-start rate.",
        "target_stage": "Add to Cart -> Checkout Start",
        "reach": round(weekly_carts),
        "reach_note": "Weekly users who add an item to cart - the second-largest drop-off stage (only 41.2% of "
                      "cart-adders start checkout).",
        "impact": 1, "impact_note": "Medium: trust signals and delivery-date clarity are a well-known but modest "
                                     "lever (a few points of relative lift), not a step-function change.",
        "confidence": 0.7, "confidence_note": "Fairly high: this is a small, low-risk UI addition with strong "
                                               "precedent in e-commerce CRO playbooks.",
        "effort": 0.5, "effort_note": "Front-end only - static badge components + a delivery-estimate lookup already "
                                       "available from the logistics service. ~2 engineer-weeks.",
    },
]

for h in hypotheses:
    h["rice_score"] = round((h["reach"] * h["impact"] * h["confidence"]) / h["effort"], 1)

rice_df = pd.DataFrame(hypotheses).sort_values("rice_score", ascending=False)
rice_df.to_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_rice_matrix.csv", index=False)

print(rice_df[["id", "target_stage", "reach", "impact", "confidence", "effort", "rice_score"]].to_string(index=False))
print(f"\nTop priority: {rice_df.iloc[0]['id']} - {rice_df.iloc[0]['hypothesis']}")
print(f"RICE score: {rice_df.iloc[0]['rice_score']} (next best: {rice_df.iloc[1]['id']} at {rice_df.iloc[1]['rice_score']})")
