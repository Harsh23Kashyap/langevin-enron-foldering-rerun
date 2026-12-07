"""Check a downloaded mailbox case record against the site's data.json. Exit 0 when every field ties back."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json beside the checker (run npm run build first)")


def fmt(x):
    return str(int(x)) if float(x).is_integer() else str(x)


def check(rec, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if rec.get(key) != data.get(key):
            problems.append(f"{key} differs from data.json")
    claims = {c["id"]: c for c in data["claims"]}
    ids = rec.get("claim_ids") or []
    if "C5" not in ids or any(i not in claims for i in ids):
        problems.append(f"claim_ids {ids} must include C5 and name only claims in data.json")
    if rec.get("record") != "mailbox case record" or rec.get("methods") != data["methods"]:
        problems.append("record type or methods differ from data.json")
    cases = {c["mailbox"]: c for c in data["cases"]}
    case = rec.get("case") or {}
    mine = cases.get(case.get("mailbox"))
    if mine is None or case != mine:
        problems.append(f"case {case.get('mailbox')} differs from data.json")
        return problems
    if fmt(mine["diff_points"]) not in claims["C5"]["display_values"]:
        problems.append("case value is not a display value of claim C5")
    cmp = rec.get("compare") or {}
    pooled = data["pooled"]
    if cmp.get("kind") == "pooled":
        if "C2" not in ids:
            problems.append("a pooled comparison must cite claim C2")
        if cmp != {"kind": "pooled", **pooled}:
            problems.append("pooled comparison differs from data.json")
        lo, hi = pooled["ci95"]
        expected = "above" if mine["diff_points"] > hi else "below" if mine["diff_points"] < lo else "inside"
    elif cmp.get("kind") == "mailbox":
        other = cases.get(cmp.get("mailbox"))
        if other is None or other["mailbox"] == mine["mailbox"] or cmp != {"kind": "mailbox", **other}:
            problems.append("mailbox comparison differs from data.json")
            return problems
        expected = "larger" if mine["diff_points"] > other["diff_points"] else "smaller"
    else:
        return problems + ["compare.kind must be pooled or mailbox"]
    if rec.get("relation") != expected:
        problems.append(f"relation {rec.get('relation')!r} should be {expected!r}")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/check_export.py <case-record.json>")
    problems = check(json.load(open(sys.argv[1])), load_data())
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
