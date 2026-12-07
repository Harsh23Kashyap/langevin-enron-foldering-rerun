"""Paired accuracy comparisons over per-email predictions, pooled across users with a user-stratified bootstrap."""
import gzip
import json

import numpy as np


def load_predictions(path):
    with gzip.open(path, "rt") as f:
        return [json.loads(line) for line in f]


def correct(rows, method):
    return np.array([r[method] == r["y"] for r in rows], dtype=float)


def paired(per_user, a, b, boot=2000, seed=0):
    """Accuracy of a minus accuracy of b in points over all pooled emails, with a 95 percent bootstrap interval
    that resamples emails within each user, so every user keeps its email count."""
    ca = {u: correct(rows, a) for u, rows in per_user.items()}
    cb = {u: correct(rows, b) for u, rows in per_user.items()}
    n = sum(v.size for v in ca.values())
    diff = 100.0 * (sum(v.sum() for v in ca.values()) - sum(v.sum() for v in cb.values())) / n
    rng = np.random.default_rng(seed)
    draws = np.zeros(boot)
    for u in per_user:
        d = ca[u] - cb[u]
        idx = rng.integers(0, d.size, size=(boot, d.size))
        draws += d[idx].sum(axis=1)
    draws = 100.0 * draws / n
    a_only = int(sum(((ca[u] == 1) & (cb[u] == 0)).sum() for u in per_user))
    b_only = int(sum(((ca[u] == 0) & (cb[u] == 1)).sum() for u in per_user))
    per = {u: round(100.0 * float(ca[u].mean() - cb[u].mean()), 3) for u in per_user}
    return {"a": a, "b": b, "emails": int(n), "diff_points": round(float(diff), 3),
            "ci95": [round(float(np.percentile(draws, 2.5)), 3), round(float(np.percentile(draws, 97.5)), 3)],
            "a_only_correct": a_only, "b_only_correct": b_only,
            "discordant_rate": round((a_only + b_only) / n, 4), "per_user_diff_points": per}


def half_width_needed_n(discordant_rate, half_width_points):
    """Emails needed for a 95 percent half-width on a paired difference near zero (variance about the discordant rate)."""
    return int(np.ceil((1.96 / (half_width_points / 100.0)) ** 2 * discordant_rate))


def decide(primary, margin=2.0):
    """Pre-registered reading of the primary endpoint (tuned linear SVM minus LMM, points). H1 holds when the
    interval lies above minus the margin, that is, the tuned linear SVM is not worse than LMM by more than it."""
    lo, hi = primary["ci95"]
    if lo > margin:
        label = "tuned linear SVM ahead by more than the margin"
    elif lo > -margin and hi < margin:
        label = "tie within the margin"
    elif lo > -margin:
        label = "tuned linear SVM not worse than LMM by more than the margin; superiority not shown"
    elif hi < -margin:
        label = "LMM ahead by more than the margin"
    else:
        label = "inconclusive: the interval crosses minus the margin"
    return {"label": label, "h1_supported": bool(lo > -margin), "margin_points": margin}
