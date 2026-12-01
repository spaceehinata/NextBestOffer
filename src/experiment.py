"""Educational randomized experiment simulator with a two-proportion z-test."""
import math
import numpy as np


def simulate_ab(n_per_arm=1500, baseline_rate=0.16, relative_lift=0.10, seed=25):
    if n_per_arm < 100:
        raise ValueError("At least 100 participants per arm are required for this toy demo")
    if not 0 < baseline_rate < 1:
        raise ValueError("Baseline probability must be between 0 and 1")
    treatment_rate = baseline_rate * (1 + relative_lift)
    if not 0 <= treatment_rate <= 1:
        raise ValueError("Treatment probability must be between 0 and 1")
    rng = np.random.default_rng(seed)
    control = rng.binomial(1, baseline_rate, n_per_arm)
    treatment = rng.binomial(1, treatment_rate, n_per_arm)
    p0 = float(control.mean())
    p1 = float(treatment.mean())
    diff = p1 - p0
    unpooled_se = math.sqrt(p0 * (1 - p0) / n_per_arm + p1 * (1 - p1) / n_per_arm)
    pooled = float((control.sum() + treatment.sum()) / (2 * n_per_arm))
    pooled_se = math.sqrt(pooled * (1 - pooled) * (2 / n_per_arm))
    z = diff / pooled_se if pooled_se else 0.0
    p_value = math.erfc(abs(z) / math.sqrt(2))
    return {
        "n_per_arm": int(n_per_arm),
        "control_accepts": int(control.sum()),
        "treatment_accepts": int(treatment.sum()),
        "observed_control": p0,
        "observed_treatment": p1,
        "absolute_difference": diff,
        "relative_difference": diff / p0 if p0 else None,
        "ci_lower": diff - 1.96 * unpooled_se,
        "ci_upper": diff + 1.96 * unpooled_se,
        "two_sided_p_value": float(p_value),
        "assumed_true_control": baseline_rate,
        "assumed_true_treatment": treatment_rate,
    }
