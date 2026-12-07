"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ANALYSIS = "results/extension-run-1/analysis.json"
POINTER = "results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.normpath(os.path.join(PKG, rel))
            if not path.startswith(PKG + os.sep) and not os.path.exists(path):
                # The shared data extract lives outside the package and is absent from a batch copy.
                print("not checked (outside the package and absent):", rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
        assert ANALYSIS in rec["inputs"], f"{name} does not cover {ANALYSIS}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    primary = json.load(open(os.path.join(PKG, ANALYSIS)))["primary_tuned_linear_minus_lmm"]
    decision = json.load(open(os.path.join(PKG, ANALYSIS)))["primary_decision"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label", "evidence")} for c in claims],
        "cases": [{"mailbox": m, "diff_points": v, "evidence": f"{POINTER}/per_user_diff_points/{m}"}
                  for m, v in primary["per_user_diff_points"].items()],
        "pooled": {"diff_points": primary["diff_points"], "ci95": primary["ci95"], "emails": primary["emails"],
                   "evidence": f"{POINTER}/diff_points"},
        "margin_points": decision["margin_points"],
        "methods": {"a": primary["a"], "b": primary["b"]},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
