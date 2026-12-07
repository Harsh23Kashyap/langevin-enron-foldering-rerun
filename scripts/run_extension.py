"""Sealed run on the evaluation cohort fixed in PROTOCOL.md.

Checks the seal before anything runs, refuses to write into an existing output directory, keeps one gzip
receipt per user, then writes the pre-registered analysis and results/extension-run.json.
"""
import gzip
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import paths  # noqa: E402

sys.path.insert(0, paths.TOOLKIT)
import analysis  # noqa: E402
from prt import integrity  # noqa: E402

PKG = paths.PKG
DATA = paths.DATA
# sha256 of the decompressed JSONL that src/enron_extract.py wrote from the pinned tarball under Python 3.14.6
DATA_CONTENT_SHA256 = "d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d"
COHORT = ("beck-s", "lokay-m", "williams-w3", "farmer-d")
PAPER_SVMS = ("SVM-p", "SVM-RBF", "SVM-s")
MARGIN = 2.0
HALF_WIDTH_FLOOR = 1.0
DISCORDANT_FLOOR = 200


class RefuseToRun(Exception):
    pass


def content_sha256(path):
    h = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def record_path(pkg, out_name):
    """The first run writes results/extension-run.json; a later run directory gets its own record file."""
    name = "extension-run.json" if out_name == "extension-run-1" else f"{out_name}-record.json"
    return os.path.join(pkg, "results", name)


def preflight(pkg, out_dir, data=DATA, record=None):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise RefuseToRun("no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        raise RefuseToRun(f"seal check failed: {changed}")
    if os.path.exists(out_dir):
        raise RefuseToRun(f"{out_dir} exists; results are never overwritten (start a new run directory by amendment)")
    if record and os.path.exists(record):
        raise RefuseToRun(f"{record} exists; results are never overwritten")
    if content_sha256(data) != DATA_CONTENT_SHA256:
        raise RefuseToRun("extracted Enron data does not match the pinned content hash")


def analyse(out_dir):
    per_user = {u: analysis.load_predictions(os.path.join(out_dir, f"{u}-predictions.jsonl.gz")) for u in COHORT}
    metrics = {}
    for u in COHORT:
        with open(os.path.join(out_dir, f"{u}.json")) as f:
            metrics[u] = json.load(f)
    pooled_best_svm = max(PAPER_SVMS, key=lambda m: sum(analysis.correct(per_user[u], m).sum() for u in COHORT))
    primary = analysis.paired(per_user, "SVM-linear-tuned", "LMM")
    rounds = [r for u in COHORT for r in metrics[u]["rounds"]]
    mechanism = {
        "default_svm_share_predicted_majority_min": min(r["share_predicted_majority"][m] for r in rounds for m in PAPER_SVMS),
        "tuned_linear_share_predicted_majority_mean": sum(r["share_predicted_majority"]["SVM-linear-tuned"] for r in rounds) / len(rounds),
        "rbf_kernel_min_over_rounds": min(r["kernel"]["rbf_min"] for r in rounds),
    }
    mechanism["supported"] = (mechanism["default_svm_share_predicted_majority_min"] >= 0.99
                              and mechanism["rbf_kernel_min_over_rounds"] >= 0.999)
    floors = {"precision_floor_met": (primary["ci95"][1] - primary["ci95"][0]) / 2 <= HALF_WIDTH_FLOOR,
              "discordant_floor_met": primary["a_only_correct"] + primary["b_only_correct"] >= DISCORDANT_FLOOR}
    decision = analysis.decide(primary, MARGIN)
    if not all(floors.values()):
        decision = {"label": "inconclusive: a pre-registered floor failed", "h1_supported": False, "margin_points": MARGIN}
    return {
        "cohort": list(COHORT),
        "primary_tuned_linear_minus_lmm": primary,
        "primary_decision": decision,
        "floors": floors,
        "positive_control_lmm_minus_best_default_svm": analysis.paired(per_user, "LMM", pooled_best_svm),
        "lmm_minus_gmm": analysis.paired(per_user, "LMM", "GMM"),
        "rbf_gamma1_minus_lmm": analysis.paired(per_user, "SVM-RBF-gamma1", "LMM"),
        "mechanism": mechanism,
        "per_user_means": {u: metrics[u]["methods"] for u in COHORT},
    }


def main(out_name="extension-run-1"):
    out_dir = os.path.join(PKG, "results", out_name)
    record_file = record_path(PKG, out_name)
    try:
        preflight(PKG, out_dir, record=record_file)
    except RefuseToRun as exc:
        print(f"refusing to run: {exc}")
        return 2
    os.makedirs(out_dir, exist_ok=False)
    os.chdir(PKG)
    out_rel, data_rel = paths.rel(out_dir), paths.rel(DATA)
    exit_codes = {}
    for user in COHORT:
        cmd = [paths.rel(sys.executable), os.path.join("scripts", "evaluate_user.py"), "--user", user, "--data", data_rel,
               "--out", out_rel, "--progress", os.path.join(out_rel, "progress.jsonl")]
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, f"receipt-{user}.json.gz"), timeout=3600, inputs=[data_rel])
        exit_codes[user] = rec["returncode"]
        if rec["returncode"] != 0:
            break
    ok = all(c == 0 for c in exit_codes.values()) and len(exit_codes) == len(COHORT)
    outputs = []
    if ok:
        result = analyse(out_dir)
        with integrity.open_new(os.path.join(out_dir, "analysis.json")) as f:
            json.dump(result, f, indent=1)
            f.write("\n")
        outputs.append(os.path.relpath(os.path.join(out_dir, "analysis.json"), PKG))
    record = {"ran": True, "exit_code": 0 if ok else 1, "failure_kept": not ok, "exit_codes": exit_codes,
              "outputs": outputs + [os.path.relpath(os.path.join(out_dir, f), PKG) for f in sorted(os.listdir(out_dir))
                                    if f.endswith(".json") and f != "analysis.json"]}
    with integrity.open_new(record_file) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
