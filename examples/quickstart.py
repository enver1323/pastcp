"""Quickstart: certify the next day's interval on a drifting series of hourly forecast errors.

    python examples/quickstart.py
"""
import numpy as np

import whatpast as wp

rng = np.random.default_rng(0)

# 600 days of 24 hourly absolute residuals: the scale drifts upward and each day shares a shock across its hours.
n_days, b = 600, 24
shock = 0.25 * rng.standard_normal(n_days)
days = [np.abs((1 + 4e-4 * t) * (1 + shock[t]) * rng.standard_normal(b)) for t in range(n_days)]

# 1. State the inputs from a burn-in that then carries no weight in the claim: the dispersion of a day's misses
#    (shared shocks) and the gap between days after a high and a low day.
burn = 180
labels = wp.plugins.previous_level_labels(days)
phi, gap = wp.plugins.stated_from_burn_in(days[:burn], labels[:burn], alpha=0.2)
print(f"stated from the burn-in: dispersion {phi}, label gap {gap}")

# 2. The stated-drift certificate: weights (mu - k drift)_+ on the day k back, read at a raised level.
rule = wp.StatedDrift(alpha=0.2, delta=0.1, drift=3e-4, dispersion=phi, label_gap=gap, allowance=0.05)
cert = rule.certify(days[:-1], labels=labels[:-1])
print(f"next day: certified {cert.certified}, promise {cert.promise:.2f}, level {cert.level:.3f} "
      f"(water level {cert.water_level:.3f}, label term {cert.details['tau']:.3f}, allowance {cert.details['e_w']:.3f}), "
      f"window {cert.window} days, threshold {cert.threshold:.3f}")
lo, hi = cert.interval(point_forecast=np.zeros(b))          # forecast -/+ threshold for absolute-residual scores

# 3. Run it day by day after the burn-in, beside split conformal at the nominal level.
df = wp.run_online(days, rule, start=burn, labels=labels)
s = wp.summary(df, start=burn, target=0.8)
split = np.array([np.mean(days[t] <= wp.baselines.split_conformal(days[:t], 0.2)) for t in range(burn, n_days)])
q = (np.arange(burn, n_days) - burn) // 90
split_q = np.array([split[q == k].mean() for k in np.unique(q) if (q == k).sum() >= 45])
print(f"certificate: certified on {100 * s['certified']:.0f}% of days, mean coverage {s['coverage']:.3f}, "
      f"{100 * s['quarters_below']:.0f}% of {s['quarters']} quarters below 0.8")
print(f"split conformal: mean coverage {split.mean():.3f}, {100 * np.mean(split_q < 0.8):.0f}% of {len(split_q)} quarters below 0.8")

# 4. What past is needed at all? The margin no valid rule can avoid (Theorem 3), for costs k * drift per score.
costs = np.repeat(np.arange(400, 0, -1) * 3e-4, b)
t = wp.bounds.what_past_is_needed(costs, alpha=0.2, delta=0.1)
print(f"Theorem 3: water-filling certifies margin {t['enough']:.3f}; every valid rule over-covers by at least "
      f"{t['overcoverage_needed']:.3f} with probability 1/2 - delta")
