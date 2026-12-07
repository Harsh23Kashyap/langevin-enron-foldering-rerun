"""Compare the clean rerun (results/extension-run-2) with the sealed run (results/extension-run-1).

Rule from PROTOCOL.md, Rerun tolerance: same primary decision, primary difference within 0.1 points, per-user
means within 0.1 points. Everything else is also compared for exact equality and reported beside the rule, with
timings and run-directory names excluded. Reads raw outputs only; imports nothing from src/ or scripts/.
Writes results/rerun.json once (exclusive mode).
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, SECOND = "results/extension-run-1", "results/extension-run-2"
COHORT = ["beck-s", "lokay-m", "williams-w3", "farmer-d"]
TOL = 0.1
COMMAND = ("cd <root>/toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
           "PYTHONPYCACHEPREFIX=<package>/private/no-pycache-rerun <package>/environment/.venv/bin/python -B "
           "<package>/scripts/run_extension.py extension-run-2")


def load_json(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def content_sha256(rel):
    with gzip.open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def strip_timings(metrics):
    out = json.loads(json.dumps(metrics))
    for r in out["rounds"]:
        r.pop("seconds", None)
    return out


def main(started, finished):
    a1, a2 = load_json(f"{FIRST}/analysis.json"), load_json(f"{SECOND}/analysis.json")
    record2 = load_json("results/extension-run-2-record.json")
    compared, differences = [], []

    def compare(path, x, y, tol=None):
        compared.append(path)
        ok = x == y if tol is None else abs(x - y) <= tol
        if not ok:
            differences.append({"field": path, "first": x, "second": y, "rule": "exact" if tol is None else f"within {tol}"})

    compare("analysis.json:primary_decision", a1["primary_decision"], a2["primary_decision"])
    compare("analysis.json:primary_tuned_linear_minus_lmm.diff_points",
            a1["primary_tuned_linear_minus_lmm"]["diff_points"], a2["primary_tuned_linear_minus_lmm"]["diff_points"], TOL)
    for u in COHORT:
        for m, v in a1["per_user_means"][u].items():
            compare(f"analysis.json:per_user_means.{u}.{m}.mean", v["mean"], a2["per_user_means"][u][m]["mean"], TOL)

    exact = {"analysis.json (whole file)": a1 == a2}
    for u in COHORT:
        exact[f"{u}-predictions.jsonl.gz (decompressed content)"] = (
            content_sha256(f"{FIRST}/{u}-predictions.jsonl.gz") == content_sha256(f"{SECOND}/{u}-predictions.jsonl.gz"))
        exact[f"{u}.json (rounds.seconds removed)"] = (
            strip_timings(load_json(f"{FIRST}/{u}.json")) == strip_timings(load_json(f"{SECOND}/{u}.json")))
    receipts = {}
    for u in COHORT:
        with gzip.open(os.path.join(PKG, SECOND, f"receipt-{u}.json.gz")) as f:
            r = json.load(f)
        receipts[u] = {"returncode": r["returncode"], "seconds": r["seconds"], "stderr_empty": r["stderr"] == ""}
    with open(os.path.join(PKG, SECOND, "progress.jsonl")) as f:
        progress_lines = sum(1 for line in f if line.strip())

    record = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from environment/uv.lock, not rebuilt); "
                        "PYTHONDONTWRITEBYTECODE=1 and python -B, PYTHONPYCACHEPREFIX pointed at an absent folder so no "
                        "existing bytecode was read; new run directory results/extension-run-2; the runner checked the "
                        "seal and the data content hash before starting"),
        "commands": [COMMAND],
        "started": started,
        "finished": finished,
        "runner_record": "results/extension-run-2-record.json",
        "runner_exit_code": record2.get("exit_code"),
        "receipts": receipts,
        "progress_lines": progress_lines,
        "compared": compared,
        "excluded_fields": ["timings: rounds[].seconds in the per-user metrics, progress.jsonl time, receipt seconds",
                            "run directory names in receipt commands and record paths"],
        "tolerances": {"primary_decision": "exact", "primary_difference_points": TOL, "per_user_means_points": TOL},
        "matched": not differences and record2.get("exit_code") == 0,
        "differences": differences,
        "exact_comparison_beyond_rule": exact,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"matched={record['matched']} compared={len(compared)} differences={len(differences)} exact={exact}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
