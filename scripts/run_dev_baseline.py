"""Pre-seal baseline on the development slice only (sanders-r), plus the discriminating-power check.

Refuses to run if the output directory already exists. One gzip receipt for the evaluation call.
"""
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
DEV_USER = "sanders-r"
OUT = os.path.join(PKG, "results", "dev-baseline")


def main():
    os.makedirs(OUT, exist_ok=False)
    os.chdir(PKG)
    cmd = [paths.rel(sys.executable), os.path.join("scripts", "evaluate_user.py"), "--user", DEV_USER,
           "--data", paths.rel(DATA), "--out", paths.rel(OUT), "--progress", os.path.join(paths.rel(OUT), "progress.jsonl")]
    rec = integrity.run_with_receipt(cmd, os.path.join(OUT, f"receipt-{DEV_USER}.json.gz"), timeout=1800,
                                     inputs=[paths.rel(DATA)])
    print(rec["stdout"], rec["stderr"][-2000:], sep="\n")
    if rec["returncode"] != 0:
        return 1
    per_user = {DEV_USER: analysis.load_predictions(os.path.join(OUT, f"{DEV_USER}-predictions.jsonl.gz"))}
    with open(os.path.join(OUT, f"{DEV_USER}.json")) as f:
        metrics = json.load(f)
    paper_svms = ("SVM-p", "SVM-RBF", "SVM-s")
    best_svm = max(paper_svms, key=lambda m: metrics["methods"][m]["mean"])
    power = {"dev_user": DEV_USER, "best_default_svm": best_svm,
             "lmm_vs_best_default_svm": analysis.paired(per_user, "LMM", best_svm),
             "tuned_linear_vs_lmm": analysis.paired(per_user, "SVM-linear-tuned", "LMM")}
    for key in ("lmm_vs_best_default_svm", "tuned_linear_vs_lmm"):
        power[key]["emails_for_half_width_1pt"] = analysis.half_width_needed_n(power[key]["discordant_rate"], 1.0)
    with integrity.open_new(os.path.join(OUT, "power-check.json")) as f:
        json.dump(power, f, indent=1)
        f.write("\n")
    print(json.dumps(power, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
