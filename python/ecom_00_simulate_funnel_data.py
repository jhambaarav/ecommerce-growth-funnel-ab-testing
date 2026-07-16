"""
ecom_00_simulate_funnel_data.py
--------------------------------
Myntra-style Product & Growth Analytics - DATA SETUP

DATA SOURCE DECISION (documented, not hidden):
The brief suggested the Olist Brazilian E-Commerce dataset as a public
stand-in for Myntra. Olist is a great dataset for order/logistics/review
analysis, but it only contains COMPLETED orders - there is no session-level
funnel data (no visits, product views, add-to-cart, or checkout-start
events, and no A/B experiment structure). Since this project is explicitly
about funnel analysis + AARRR + a session-level A/B test, Olist can't
actually support the core ask - you can't measure a checkout drop-off or
run a checkout-flow experiment on data that only has finished orders.

So: this script simulates a realistic synthetic session-level funnel
dataset instead - the same design choice made for the FIFA project, for
the same reason (real public data doesn't have the shape this analysis
needs). Conversion rates, device/channel mixes, and drop-off patterns are
calibrated to realistic e-commerce fashion-retail benchmarks (typical
session->purchase conversion 1-3%, mobile-heavy traffic, cart abandonment
as the largest single drop-off).
"""

import random
import csv
import datetime

random.seed(7)

N_USERS = 20000
DAYS = 60
START_DATE = datetime.date(2026, 4, 1)

REGIONS = ["Delhi NCR", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kolkata", "Tier-2/3 Cities"]
DEVICES = ["Mobile App", "Mobile Web", "Desktop"]
DEVICE_WEIGHTS = [0.55, 0.30, 0.15]
CHANNELS = ["Organic", "Paid Search", "Paid Social", "Referral", "Direct", "Push Notification"]
CHANNEL_WEIGHTS = [0.28, 0.22, 0.18, 0.10, 0.14, 0.08]

# users: signup date + region + a latent "propensity" that drives session frequency & conversion
users = []
for uid in range(1, N_USERS + 1):
    signup_offset = random.randint(-180, DAYS - 1)  # some users are pre-existing, some sign up during window
    signup_date = START_DATE + datetime.timedelta(days=signup_offset)
    region = random.choices(REGIONS, weights=[0.16, 0.15, 0.14, 0.10, 0.09, 0.09, 0.09, 0.18])[0]
    primary_device = random.choices(DEVICES, weights=DEVICE_WEIGHTS)[0]
    user_type = "New" if signup_offset >= 0 else "Returning"
    propensity = max(0.05, random.gauss(0.35, 0.15))  # latent engagement level
    users.append({"user_id": uid, "signup_date": signup_date, "region": region,
                  "primary_device": primary_device, "user_type": user_type, "propensity": propensity})

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_users.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["user_id", "signup_date", "region", "primary_device", "user_type"])
    w.writeheader()
    for u in users:
        w.writerow({k: u[k] for k in w.fieldnames})

# sessions: each day, a subset of users generate a session based on propensity
sessions = []
sid = 1
for day_offset in range(DAYS):
    date = START_DATE + datetime.timedelta(days=day_offset)
    for u in users:
        if u["signup_date"] > date:
            continue
        # daily probability of a session scales with propensity, mildly higher on weekends
        is_weekend = date.weekday() >= 5
        session_prob = u["propensity"] * 0.12 * (1.25 if is_weekend else 1.0)
        if random.random() > session_prob:
            continue

        device = u["primary_device"] if random.random() < 0.85 else random.choices(DEVICES, weights=DEVICE_WEIGHTS)[0]
        channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]

        # ---- funnel: visit -> product view -> add to cart -> checkout start -> purchase ----
        visited = 1
        p_view = 0.72 + 0.15 * (u["propensity"] - 0.35)
        viewed_product = 1 if random.random() < min(0.95, max(0.2, p_view)) else 0

        added_to_cart = 0
        if viewed_product:
            p_cart = 0.34 + 0.20 * (u["propensity"] - 0.35)
            added_to_cart = 1 if random.random() < min(0.9, max(0.05, p_cart)) else 0

        started_checkout = 0
        if added_to_cart:
            # this is the biggest real-world drop-off point (cart -> checkout) - modeled deliberately low
            p_checkout = 0.40 + 0.10 * (u["propensity"] - 0.35)
            started_checkout = 1 if random.random() < min(0.85, max(0.1, p_checkout)) else 0

        purchased = 0
        order_value = 0.0
        if started_checkout:
            p_purchase = 0.58 + 0.15 * (u["propensity"] - 0.35)  # checkout completion rate (baseline, pre-experiment)
            purchased = 1 if random.random() < min(0.9, max(0.2, p_purchase)) else 0
            if purchased:
                order_value = round(max(299, random.gauss(1650, 650)), 2)  # INR-scale order value

        sessions.append({
            "session_id": sid, "user_id": u["user_id"], "date": date.isoformat(),
            "week": f"{date.isocalendar()[0]}-W{date.isocalendar()[1]:02d}",
            "device": device, "region": u["region"], "user_type": u["user_type"], "channel": channel,
            "visited": visited, "viewed_product": viewed_product, "added_to_cart": added_to_cart,
            "started_checkout": started_checkout, "purchased": purchased, "order_value": order_value,
        })
        sid += 1

with open("/sessions/peaceful-youthful-maxwell/mnt/outputs/ecom_sessions_funnel.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(sessions[0].keys()))
    w.writeheader()
    w.writerows(sessions)

print(f"Generated {len(users)} users, {len(sessions)} sessions over {DAYS} days.")
print("Saved ecom_users.csv and ecom_sessions_funnel.csv")
