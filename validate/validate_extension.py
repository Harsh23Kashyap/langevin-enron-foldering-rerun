"""Independent validator for the sealed extension run (results/extension-run-1).

Written from the raw outputs and PROTOCOL.md only; it imports nothing from src/ or scripts/. It recomputes the
primary endpoint, every reported count and the per-user means from the per-email prediction files, checks
identities, chronological splits and hashes, then plants corruptions in memory and confirms each one is rejected.

Usage: python validate/validate_extension.py [--dry-run]
--dry-run prints the record instead of writing results/extension-validation.json (written once, exclusive mode).
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension-run-1"
OUT = "results/extension-validation.json"
DATA = "../../cache/datasets/enron/seven-users-20150507.jsonl.gz"

# Fixed by PROTOCOL.md
COHORT = ["beck-s", "lokay-m", "williams-w3", "farmer-d"]
NOT_RUN = ["sanders-r", "kitchen-l", "kaminski-v"]
EXPECTED_TEST = {"beck-s": 1773, "lokay-m": 2243, "williams-w3": 2492, "farmer-d": 3304}
K_SPLITS, ROUNDS, SEED, RESAMPLES = 10, 9, 0, 2000
MARGIN, HALF_WIDTH_FLOOR, DISCORDANT_FLOOR = 2.0, 1.0, 200
MAJORITY_SHARE_MIN, RBF_MIN = 0.99, 0.999
DEFAULT_SVMS = ["SVM-p", "SVM-RBF", "SVM-s"]
METHODS = ["LMM", "GMM", "SVM-p", "SVM-RBF", "SVM-s", "majority", "SVM-linear-tuned", "SVM-RBF-gamma1"]
DATA_CONTENT_SHA256 = "d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d"

# Tolerances, set before the first run of this file
ROUNDED = 0.0006      # reported values are rounded to 3 decimals
EXACT_FLOAT = 1e-12   # per-round accuracies are count / n
CI_TOL = 0.15         # this file resamples with its own stream, so interval endpoints agree only to Monte Carlo error

COMPARISONS = {
    "primary_tuned_linear_minus_lmm": ("SVM-linear-tuned", "LMM"),
    "lmm_minus_gmm": ("LMM", "GMM"),
    "rbf_gamma1_minus_lmm": ("SVM-RBF-gamma1", "LMM"),
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def input_files():
    files = ["PROTOCOL.md", "results/freeze.json", "results/extension-run.json", "results/extension-run-as-written.json",
             f"{RUN}/analysis.json", f"{RUN}/progress.jsonl"]
    for u in COHORT:
        files += [f"{RUN}/{u}.json", f"{RUN}/{u}-predictions.jsonl.gz", f"{RUN}/receipt-{u}.json.gz"]
    return files


def load():
    raw = {rel: read(rel) for rel in input_files()}
    freeze = json.loads(raw["results/freeze.json"])
    sealed = {rel: read(rel) for rel in freeze["files"]}
    return {
        "raw": raw,
        "sealed_bytes": sealed,
        "freeze": freeze,
        "analysis": json.loads(raw[f"{RUN}/analysis.json"]),
        "record": json.loads(raw["results/extension-run.json"]),
        "metrics": {u: json.loads(raw[f"{RUN}/{u}.json"]) for u in COHORT},
        "preds": {u: [json.loads(line) for line in gzip.decompress(raw[f"{RUN}/{u}-predictions.jsonl.gz"]).splitlines()]
                  for u in COHORT},
        "receipts": {u: json.loads(gzip.decompress(raw[f"{RUN}/receipt-{u}.json.gz"])) for u in COHORT},
        "progress": [json.loads(line) for line in raw[f"{RUN}/progress.jsonl"].splitlines() if line.strip()],
    }


def close(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


def region(lo, hi):
    """Decision regions as PROTOCOL.md, Analysis plan, states them."""
    if lo > MARGIN:
        return "tuned linear SVM ahead"
    if -MARGIN <= lo and hi <= MARGIN:
        return "tie"
    if lo > -MARGIN and hi >= MARGIN:
        return "not worse"
    if hi < -MARGIN:
        return "LMM ahead"
    return "inconclusive"


def bootstrap(diffs_by_user, n_total):
    rng = np.random.default_rng(SEED)
    totals = np.zeros(RESAMPLES)
    for u in COHORT:
        d = diffs_by_user[u]
        idx = rng.integers(0, d.size, size=(RESAMPLES, d.size), dtype=np.int32)
        totals += d[idx].sum(axis=1)
    lo, hi = np.percentile(totals / n_total * 100, [2.5, 97.5])
    return float(lo), float(hi)


def run_checks(b):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    an, rec, metrics, preds = b["analysis"], b["record"], b["metrics"], b["preds"]

    # Hashes
    bad_seal = [rel for rel, digest in b["freeze"]["files"].items() if sha256(b["sealed_bytes"][rel]) != digest]
    check("sealed files match results/freeze.json", not bad_seal, f"{len(b['freeze']['files'])} files, changed: {bad_seal}")
    as_written = b["raw"]["results/extension-run-as-written.json"]
    check("runner record hash", rec.get("runner_record_sha256") == sha256(as_written), "extension-run-as-written.json sha256")
    runner = json.loads(as_written)
    kept = [k for k in runner if k != "outputs" and rec.get(k) != runner[k]]
    check("runner keys unchanged in extension-run.json", not kept and set(runner["outputs"]) <= set(rec.get("outputs", [])),
          f"changed keys: {kept}")
    missing = [o for o in rec.get("outputs", []) if not os.path.exists(os.path.join(PKG, o))]
    check("every listed output exists", not missing and rec.get("exit_code") == 0 and rec.get("failure_kept") is False,
          f"{len(rec.get('outputs', []))} outputs, missing {missing}")
    for u in COHORT:
        r = b["receipts"][u]
        means = {m: v["mean"] for m, v in metrics[u]["methods"].items()}
        check(f"receipt {u}", r["returncode"] == 0 and not r["timed_out"] and r["stderr"] == ""
              and json.loads(r["stdout"]) == means and r["input_sha256"].get(DATA) == b.get("data_sha256"),
              f"exit {r['returncode']}, stdout means equal metrics means, data sha256 recorded")

    # Cohort and membership
    check("cohort as registered", an.get("cohort") == COHORT and sorted(metrics) == sorted(COHORT)
          and not any(u in an.get("per_user_means", {}) for u in NOT_RUN), f"{an.get('cohort')}")
    counts = {u: len(preds[u]) for u in COHORT}
    check("test emails per user equal the protocol", counts == EXPECTED_TEST, f"{counts}")
    n_total = sum(counts.values())
    check("pooled test emails 9,812", n_total == 9812 and an["primary_tuned_linear_minus_lmm"]["emails"] == n_total,
          f"{n_total}")

    # Identities and splits per user
    correct = {}
    for u in COHORT:
        p, m = preds[u], metrics[u]
        nf = m["folders"]
        keys_ok = all(set(row) == {"round", "email", "y", *METHODS} and all(isinstance(row[k], int) for k in row) for row in p)
        range_ok = keys_ok and all(0 <= row[k] < nf for row in p for k in ["y", *METHODS])
        check(f"{u}: fields and label range", keys_ok and range_ok, f"{len(p)} lines, {nf} folders")
        emails = [row["email"] for row in p]
        check(f"{u}: no repeated email", len(set(emails)) == len(emails), f"{len(emails) - len(set(emails))} repeats")
        order = [(row["round"], row["email"]) for row in p]
        check(f"{u}: lines ordered by round then email", order == sorted(order))
        check(f"{u}: metrics header", m["user"] == u and m["seed"] == SEED and m["k_splits"] == K_SPLITS
              and len(m["rounds"]) == ROUNDS and [r["round"] for r in m["rounds"]] == list(range(1, ROUNDS + 1)))
        sizes = [m["rounds"][0]["train"]] + [r["test"] for r in m["rounds"]]
        check(f"{u}: 10 equal chronological splits", len(sizes) == K_SPLITS and sum(sizes) == m["emails"]
              and max(sizes) - min(sizes) <= 1, f"split sizes {sorted(set(sizes))}, emails {m['emails']}")
        split_ok, acc_ok, share_ok, maj_ok = True, True, True, True
        for r in m["rounds"]:
            rows = [row for row in p if row["round"] == r["round"]]
            got = sorted(row["email"] for row in rows)
            if got != list(range(r["train"], r["train"] + r["test"])) or (r["round"] > 1 and r["train"] != prev_end):
                split_ok = False
            prev_end = r["train"] + r["test"]
            maj_labels = {row["majority"] for row in rows}
            maj_ok &= len(maj_labels) == 1
            maj = next(iter(maj_labels)) if rows else None
            for meth in METHODS:
                acc = sum(row[meth] == row["y"] for row in rows) / len(rows) if rows else None
                share = sum(row[meth] == maj for row in rows) / len(rows) if rows else None
                acc_ok &= close(acc, r["acc"][meth], EXACT_FLOAT)
                share_ok &= close(share, r["share_predicted_majority"][meth], EXACT_FLOAT)
            maj_share = sum(row["y"] == maj for row in rows) / len(rows) if rows else None
            acc_ok &= close(maj_share, r["majority_folder_share_test"], EXACT_FLOAT)
        check(f"{u}: round r tests split r+1 and trains on splits 1 to r", split_ok)
        check(f"{u}: majority rule predicts one folder per round", maj_ok)
        check(f"{u}: per-round accuracies recomputed", acc_ok, f"{ROUNDS} rounds x {len(METHODS)} methods")
        check(f"{u}: share predicted majority recomputed", share_ok)
        means_ok = True
        for meth in METHODS:
            accs = np.array([sum(row[meth] == row["y"] for row in p if row["round"] == k) / r["test"]
                             for k, r in zip(range(1, ROUNDS + 1), m["rounds"])]) * 100
            rep = m["methods"][meth]
            means_ok &= (close(float(accs.mean()), rep["mean"], ROUNDED) and close(float(accs.var()), rep["variance"], ROUNDED)
                         and close(float(accs.std()), rep["std"], ROUNDED) and an["per_user_means"][u][meth] == rep)
        check(f"{u}: per-user mean, variance and std recomputed", means_ok, "mean over 9 rounds of accuracy x 100, ddof 0")
        prog = [row for row in b["progress"] if row["user"] == u]
        check(f"{u}: progress.jsonl accuracies", [row["round"] for row in prog] == list(range(1, ROUNDS + 1))
              and all(row["acc"] == r["acc"] for row, r in zip(prog, m["rounds"])))
        correct[u] = {meth: np.array([row[meth] == row["y"] for row in p], dtype=np.int64) for meth in METHODS}
    check("progress.jsonl line count", len(b["progress"]) == len(COHORT) * ROUNDS, f"{len(b['progress'])}")

    # Pooled comparisons
    recomputed = {}
    best = max(DEFAULT_SVMS, key=lambda s: sum(int(correct[u][s].sum()) for u in COHORT))
    best_count = sum(int(correct[u][best].sum()) for u in COHORT)
    ties = [s for s in DEFAULT_SVMS if sum(int(correct[u][s].sum()) for u in COHORT) == best_count]
    comps = dict(COMPARISONS)
    comps["positive_control_lmm_minus_best_default_svm"] = ("LMM", an["positive_control_lmm_minus_best_default_svm"]["b"])
    check("best default SVM is a pooled maximum", comps["positive_control_lmm_minus_best_default_svm"][1] in ties,
          f"tied at {best_count} correct: {ties}")
    for key, (a, bm) in comps.items():
        rep = an[key]
        ca = sum(int(correct[u][a].sum()) for u in COHORT)
        cb = sum(int(correct[u][bm].sum()) for u in COHORT)
        a_only = sum(int(((correct[u][a] == 1) & (correct[u][bm] == 0)).sum()) for u in COHORT)
        b_only = sum(int(((correct[u][a] == 0) & (correct[u][bm] == 1)).sum()) for u in COHORT)
        diff = (ca - cb) / n_total * 100
        per_user = {u: (int(correct[u][a].sum()) - int(correct[u][bm].sum())) / counts[u] * 100 for u in COHORT}
        lo, hi = bootstrap({u: correct[u][a] - correct[u][bm] for u in COHORT}, n_total)
        recomputed[key] = {"a": a, "b": bm, "diff_points": round(diff, 4), "a_only_correct": a_only, "b_only_correct": b_only,
                           "ci95": [round(lo, 3), round(hi, 3)], "per_user_diff_points": {u: round(v, 4) for u, v in per_user.items()}}
        check(f"{key}: methods named", rep["a"] == a and rep["b"] == bm, f"{rep['a']} minus {rep['b']}")
        check(f"{key}: pooled difference", close(diff, rep["diff_points"], ROUNDED), f"recomputed {diff:.4f}, reported {rep['diff_points']}")
        check(f"{key}: discordant counts", a_only == rep["a_only_correct"] and b_only == rep["b_only_correct"]
              and close((a_only + b_only) / n_total, rep["discordant_rate"], 0.00006), f"{a_only} and {b_only}")
        check(f"{key}: per-user differences", all(close(per_user[u], rep["per_user_diff_points"][u], ROUNDED) for u in COHORT))
        check(f"{key}: bootstrap interval within {CI_TOL} points", close(lo, rep["ci95"][0], CI_TOL) and close(hi, rep["ci95"][1], CI_TOL),
              f"recomputed [{lo:.3f}, {hi:.3f}], reported {rep['ci95']}")

    # Decision, floors and mechanism
    p = recomputed["primary_tuned_linear_minus_lmm"]
    lo, hi = p["ci95"]
    floors = {"precision_floor_met": (hi - lo) / 2 <= HALF_WIDTH_FLOOR,
              "discordant_floor_met": p["a_only_correct"] + p["b_only_correct"] >= DISCORDANT_FLOOR}
    reg = region(lo, hi) if all(floors.values()) else "inconclusive"
    h1 = reg in ("tuned linear SVM ahead", "tie", "not worse")
    dec = an["primary_decision"]
    check("floors recomputed", floors == an["floors"], f"{floors}")
    check("primary decision region recomputed", dec["label"].startswith(reg) and dec["h1_supported"] == h1
          and dec.get("margin_points") == MARGIN, f"recomputed '{reg}', reported '{dec['label']}'")
    rounds = [(u, r) for u in COHORT for r in metrics[u]["rounds"]]
    share_min = min(r["share_predicted_majority"][s] for _, r in rounds for s in DEFAULT_SVMS)
    tuned_share = sum(r["share_predicted_majority"]["SVM-linear-tuned"] for _, r in rounds) / len(rounds)
    rbf_min = min(r["kernel"]["rbf_min"] for _, r in rounds)
    gamma_ok = all(close(r["kernel"]["gamma"], 1 / metrics[u]["terms"], 1e-15) for u, r in rounds)
    bound_ok = all(r["kernel"]["rbf_min"] >= math.exp(-2 * r["kernel"]["gamma"]) - 1e-12 for _, r in rounds)
    mech = an["mechanism"]
    supported = share_min >= MAJORITY_SHARE_MIN and rbf_min >= RBF_MIN
    check("mechanism values recomputed", close(share_min, mech["default_svm_share_predicted_majority_min"], EXACT_FLOAT)
          and close(tuned_share, mech["tuned_linear_share_predicted_majority_mean"], EXACT_FLOAT)
          and close(rbf_min, mech["rbf_kernel_min_over_rounds"], EXACT_FLOAT) and mech["supported"] == supported,
          f"{len(rounds)} rounds, majority share min {share_min}, RBF min {rbf_min:.5f}")
    check("default gamma equals 1/d and RBF values respect exp(-2/d)", gamma_ok and bound_ok,
          "kernel values are taken from the metrics files; the vectors are not rebuilt here")
    recomputed.update({"primary_endpoint": p["diff_points"], "primary_region": reg, "h1_supported": h1, "floors": floors,
                       "mechanism": {"default_svm_share_predicted_majority_min": share_min, "rbf_kernel_min_over_rounds": rbf_min,
                                     "supported": supported},
                       "test_emails": counts})
    return checks, recomputed


def first_index(rows, pred):
    return next(i for i, row in enumerate(rows) if pred(row))


def corruptions():
    def swap_lines(b):
        p = b["preds"]["beck-s"]
        p[0], p[-1] = p[-1], p[0]

    def swap_rounds(b):
        p = b["preds"]["lokay-m"]
        i = first_index(p, lambda r: r["round"] == 1)
        j = first_index(p, lambda r: r["round"] == 2)
        p[i]["round"], p[j]["round"] = 2, 1

    def analysis_score(b):
        b["analysis"]["primary_tuned_linear_minus_lmm"]["diff_points"] += 0.1

    def metrics_score(b):
        b["metrics"]["lokay-m"]["rounds"][3]["acc"]["LMM"] += 0.01

    def prediction_score(b):
        p = b["preds"]["williams-w3"]
        i = first_index(p, lambda r: r["SVM-linear-tuned"] != r["y"])
        p[i]["SVM-linear-tuned"] = p[i]["y"]

    def ci_moved(b):
        b["analysis"]["primary_tuned_linear_minus_lmm"]["ci95"][0] -= 0.5

    def drop_email(b):
        del b["preds"]["farmer-d"][100]

    def duplicate_email(b):
        p = b["preds"]["farmer-d"]
        p.insert(51, dict(p[50]))

    def swap_user(b):
        b["analysis"]["cohort"][3] = "kitchen-l"

    def flip_label(b):
        p = b["preds"]["beck-s"]
        i = first_index(p, lambda r: r["LMM"] == r["y"])
        p[i]["y"] = (p[i]["y"] + 1) % b["metrics"]["beck-s"]["folders"]

    def flip_decision(b):
        b["analysis"]["primary_decision"]["h1_supported"] = False

    def tamper_record(b):
        raw = bytearray(b["raw"]["results/extension-run-as-written.json"])
        raw[raw.index(b"0")] = ord("1")
        b["raw"]["results/extension-run-as-written.json"] = bytes(raw)

    def tamper_sealed(b):
        rel = sorted(b["sealed_bytes"])[0]
        b["sealed_bytes"][rel] = b["sealed_bytes"][rel] + b"\n"

    return [("reorder: swap the first and last prediction lines of beck-s", swap_lines),
            ("reorder: swap the round numbers of two lokay-m emails", swap_rounds),
            ("score change: primary difference in analysis.json plus 0.1 points", analysis_score),
            ("score change: one lokay-m round accuracy of the LMM plus 0.01", metrics_score),
            ("score change: one wrong tuned linear SVM prediction made correct (williams-w3)", prediction_score),
            ("score change: primary interval lower bound minus 0.5 points", ci_moved),
            ("membership change: drop one farmer-d test email", drop_email),
            ("membership change: repeat one farmer-d test email", duplicate_email),
            ("membership change: kitchen-l in place of farmer-d in the cohort", swap_user),
            ("label flip: true folder of one beck-s email changed", flip_label),
            ("label flip: h1_supported set to false", flip_decision),
            ("hash: one byte changed in extension-run-as-written.json", tamper_record),
            ("hash: one sealed file changed", tamper_sealed)]


def data_content_sha256():
    h, raw = hashlib.sha256(), hashlib.sha256()
    path = os.path.join(PKG, DATA)
    with open(path, "rb") as f:
        raw.update(f.read())
    with gzip.open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return raw.hexdigest(), h.hexdigest()


def main(dry_run=False):
    bundle = load()
    data_sha, content_sha = data_content_sha256()
    bundle["data_sha256"] = data_sha
    checks, recomputed = run_checks(bundle)
    checks.insert(0, {"name": "data content hash equals PROTOCOL.md", "ok": content_sha == DATA_CONTENT_SHA256,
                      "detail": f"decompressed sha256 {content_sha}"})
    tests = []
    for name, fn in corruptions():
        b = copy.deepcopy(bundle)
        fn(b)
        try:
            failed = [c["name"] for c in run_checks(b)[0] if not c["ok"]]
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as exc:
            failed = [f"validator raised {type(exc).__name__}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:6]})
    inputs = {rel: sha256(data) for rel, data in bundle["raw"].items()}
    inputs[DATA] = data_sha
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": inputs, "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
              "tolerances": {"rounded_values": ROUNDED, "per_round_accuracy": EXACT_FLOAT, "bootstrap_interval_points": CI_TOL,
                             "counts": "exact"},
              "not_recomputed": ["kernel values (need the term vectors; only their reported minimum, gamma and bound are checked)",
                                 "test_unseen_folder (needs split 1 labels, which no prediction file holds)",
                                 "the classifiers themselves (this file does not refit any model)"]}
    text = json.dumps(record, indent=1) + "\n"
    if dry_run:
        sys.stdout.write(text)
    else:
        with open(os.path.join(PKG, OUT), "x") as f:
            f.write(text)
        print(f"passed={record['passed']} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
              f"corruptions rejected={sum(t['rejected'] for t in tests)}/{len(tests)}")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv[1:]))
