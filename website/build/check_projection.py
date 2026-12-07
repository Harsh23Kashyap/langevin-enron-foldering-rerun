"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
ANALYSIS = "results/extension-run-1/analysis.json"


def fmt(x):
    return str(int(x)) if float(x).is_integer() else str(x)


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    primary = analysis["primary_tuned_linear_minus_lmm"]
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "display_values", "label", "evidence")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    cases = {c["mailbox"]: c for c in data["cases"]}
    if list(cases) != analysis["cohort"]:
        problems.append("cases differ from the cohort in analysis.json")
    for m, v in primary["per_user_diff_points"].items():
        case = cases.get(m, {})
        if case.get("diff_points") != v:
            problems.append(f"case {m} differs from analysis.json")
        if fmt(v) not in claims["C5"]["display_values"] or m not in claims["C5"]["text"]:
            problems.append(f"case {m} is not shown in claim C5")
        if not case.get("evidence", "").startswith(ANALYSIS + "#/primary_tuned_linear_minus_lmm/per_user_diff_points/"):
            problems.append(f"case {m} evidence pointer is wrong")
    pooled = data["pooled"]
    if (pooled["diff_points"], pooled["ci95"], pooled["emails"]) != (primary["diff_points"], primary["ci95"], primary["emails"]):
        problems.append("pooled result differs from analysis.json")
    for v in (pooled["diff_points"], *pooled["ci95"]):
        if fmt(v) not in claims["C2"]["display_values"]:
            problems.append(f"pooled value {v} is not in claim C2")
    if f"{pooled['emails']:,}" not in claims["C2"]["display_values"]:
        problems.append("pooled email count is not in claim C2")
    if data["margin_points"] != analysis["primary_decision"]["margin_points"] or fmt(data["margin_points"]) not in claims["C4"]["display_values"]:
        problems.append("margin differs from analysis.json or claim C4")
    if data["methods"] != {"a": primary["a"], "b": primary["b"]}:
        problems.append("methods differ from analysis.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
