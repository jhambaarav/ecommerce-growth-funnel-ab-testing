"""
ecom_01_funnel_aarrr.py
------------------------
Funnel + AARRR analysis on the simulated session data.
"""

import pandas as pd

df = pd.read_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_sessions_funnel.csv")
users = pd.read_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_users.csv")

STAGES = ["visited", "viewed_product", "added_to_cart", "started_checkout", "purchased"]
STAGE_LABELS = ["Visit", "Product View", "Add to Cart", "Checkout Start", "Purchase"]

# ---------------------------------------------------------------
# Overall funnel: absolute counts + stage-over-previous-stage conversion
# ---------------------------------------------------------------
counts = [df[s].sum() for s in STAGES]
stage_over_prev = [100.0] + [round(counts[i] / counts[i-1] * 100, 2) for i in range(1, len(counts))]
overall_funnel = pd.DataFrame({"stage": STAGE_LABELS, "users": counts, "pct_of_previous_stage": stage_over_prev,
                                "pct_of_total": [round(c / counts[0] * 100, 2) for c in counts]})
overall_funnel.to_csv("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_funnel_overall.csv", index=False)
print("=== OVERALL FUNNEL ===")
print(overall_funnel.to_string(index=False))

biggest_drop_idx = stage_over_prev[1:].index(min(stage_over_prev[1:])) + 1
print(f"\nBiggest single-stage drop-off: {STAGE_LABELS[biggest_drop_idx-1]} -> {STAGE_LABELS[biggest_drop_idx]} "
      f"(only {stage_over_prev[biggest_drop_idx]}% carry through)")

# ---------------------------------------------------------------
# Funnel segmented by device, region, user_type, channel
# ---------------------------------------------------------------
segment_reports = {}
for dim in ["device", "region", "user_type", "channel"]:
    seg = df.groupby(dim)[STAGES].sum()
    seg["session_to_purchase_pct"] = round(seg["purchased"] / seg["visited"] * 100, 2)
    seg["cart_to_checkout_pct"] = round(seg["started_checkout"] / seg["added_to_cart"] * 100, 2)
    seg["checkout_to_purchase_pct"] = round(seg["purchased"] / seg["started_checkout"] * 100, 2)
    seg = seg.sort_values("session_to_purchase_pct", ascending=False)
    segment_reports[dim] = seg
    seg.to_csv(f"/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_funnel_by_{dim}.csv")
    print(f"\n=== FUNNEL BY {dim.upper()} ===")
    print(seg.to_string())

# ---------------------------------------------------------------
# AARRR metrics
# ---------------------------------------------------------------
print("\n=== AARRR SUMMARY ===")

# Acquisition: sessions by channel (already in ecom_funnel_by_channel.csv); total new users in window
acquisition_new_users = (users["user_type"] == "New").sum()
print(f"Acquisition - New users acquired in window: {acquisition_new_users}")

# Activation: view -> cart rate (meaningful product engagement, the classic "aha moment" proxy)
activation_rate = round(df["added_to_cart"].sum() / df["viewed_product"].sum() * 100, 2)
print(f"Activation - Product-view -> Add-to-cart rate: {activation_rate}%")

# Retention: % of users with a session in week W who also have a session in week W+1
df["week_num"] = df["week"]
weekly_users = df.groupby("week_num")["user_id"].apply(set).sort_index()
weeks = list(weekly_users.index)
retentions = []
for i in range(len(weeks) - 1):
    this_week, next_week = weekly_users.iloc[i], weekly_users.iloc[i + 1]
    if len(this_week) == 0:
        continue
    retentions.append(len(this_week & next_week) / len(this_week))
week_over_week_retention = round(sum(retentions) / len(retentions) * 100, 2)
print(f"Retention - Avg week-over-week returning rate: {week_over_week_retention}%")

# Repeat purchase rate (North Star candidate): % of purchasing users who purchase in >=2 distinct weeks
purchasers = df[df["purchased"] == 1]
weeks_purchased_per_user = purchasers.groupby("user_id")["week_num"].nunique()
repeat_purchase_rate = round((weeks_purchased_per_user >= 2).sum() / weeks_purchased_per_user.shape[0] * 100, 2)
print(f"North Star candidate - Repeat purchase rate (>=2 distinct purchase weeks, among purchasers): {repeat_purchase_rate}%")

# Referral: % of sessions from the Referral channel, and their conversion vs other channels
referral_share = round((df["channel"] == "Referral").mean() * 100, 2)
referral_conv = round(df[df["channel"] == "Referral"]["purchased"].mean() * 100, 2)
other_conv = round(df[df["channel"] != "Referral"]["purchased"].mean() * 100, 2)
print(f"Referral - Share of sessions from referral: {referral_share}% | conv {referral_conv}% vs non-referral {other_conv}%")

# Revenue: AOV + total revenue in window
aov = round(purchasers["order_value"].mean(), 2)
total_revenue = round(purchasers["order_value"].sum(), 2)
print(f"Revenue - AOV: Rs.{aov} | Total revenue in window: Rs.{total_revenue:,.0f}")

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_aarrr_summary.txt", "w") as f:
    f.write("AARRR SUMMARY\n")
    f.write("=" * 60 + "\n")
    f.write(f"Acquisition - New users acquired in window: {acquisition_new_users}\n")
    f.write(f"Activation - Product-view -> Add-to-cart rate: {activation_rate}%\n")
    f.write(f"Retention - Avg week-over-week returning rate: {week_over_week_retention}%\n")
    f.write(f"North Star - Repeat purchase rate (>=2 distinct purchase weeks): {repeat_purchase_rate}%\n")
    f.write(f"Referral - Share of sessions: {referral_share}% | conv {referral_conv}% vs non-referral {other_conv}%\n")
    f.write(f"Revenue - AOV: Rs.{aov} | Total revenue in window: Rs.{total_revenue:,.0f}\n")
    f.write(f"\nBiggest single-stage drop-off: {STAGE_LABELS[biggest_drop_idx-1]} -> {STAGE_LABELS[biggest_drop_idx]} "
            f"({stage_over_prev[biggest_drop_idx]}% carry-through)\n")

print("\nSaved: ecom_funnel_overall.csv, ecom_funnel_by_*.csv, ecom_aarrr_summary.txt")
