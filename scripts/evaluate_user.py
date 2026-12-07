"""Evaluate the foldering methods on one Enron user over the chronological rounds.

Writes a metrics JSON and a gzip JSONL of per-email predictions (integer folder ids only, no text). Both files are
opened in exclusive mode, so an existing result is never overwritten.
"""
import argparse
import gzip
import json
import os
import sys
import time
import traceback
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import paths  # noqa: E402

sys.path.insert(0, paths.TOOLKIT)
import foldering as fd  # noqa: E402
from prt import integrity  # noqa: E402

# Receipts are public: keep warning text but drop the file path that the default format prints.
warnings.formatwarning = lambda message, category, *args, **kwargs: f"{category.__name__}: {message}\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--methods", default=",".join(fd.PAPER_METHODS + fd.EXTRA_METHODS))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--progress", default=None)
    a = ap.parse_args()
    methods = a.methods.split(",")
    metrics_path, preds_path = os.path.join(a.out, f"{a.user}.json"), os.path.join(a.out, f"{a.user}-predictions.jsonl.gz")
    with integrity.open_new(metrics_path) as mf, integrity.open_new(preds_path, "xb") as raw:
        records = fd.select_folders(fd.load_user(a.data, a.user))
        order = fd.chronological_order(records)
        records = [records[i] for i in order]
        folders = sorted({r["folder"] for r in records})
        y = np.array([folders.index(r["folder"]) for r in records])
        X, n_terms = fd.vectorize([r["subject"] + "\n" + r["body"] for r in records])
        out = {"user": a.user, "emails": len(records), "folders": len(folders), "terms": n_terms,
               "undated_emails": sum(r["date"] is None for r in records), "k_splits": fd.K_SPLITS,
               "seed": a.seed, "rounds": [], "methods": {}}
        rng = np.random.default_rng(a.seed)
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            for r, (tr, te) in enumerate(fd.rounds(len(records))):
                row = {"round": r + 1, "train": int(tr.size), "test": int(te.size),
                       "test_unseen_folder": int(np.sum(~np.isin(y[te], y[tr]))),
                       "majority_folder_share_test": None, "kernel": fd.kernel_spread(X[tr], rng), "acc": {}, "info": {},
                       "seconds": {}, "share_predicted_majority": {}}
                maj = fd.MajorityClassifier().fit(X[tr], y[tr]).label_
                row["majority_folder_share_test"] = float(np.mean(y[te] == maj))
                preds = {}
                for m in methods:
                    t0 = time.time()
                    p, info = fd.fit_predict(m, a.seed, X[tr], y[tr], X[te])
                    row["seconds"][m] = round(time.time() - t0, 3)
                    row["acc"][m] = float(np.mean(p == y[te]))
                    row["share_predicted_majority"][m] = float(np.mean(p == maj))
                    if info:
                        row["info"][m] = info
                    preds[m] = p.tolist()
                for i, idx in enumerate(te.tolist()):
                    gz.write((json.dumps({"round": r + 1, "email": idx, "y": int(y[idx]),
                                          **{m: int(preds[m][i]) for m in methods}}) + "\n").encode())
                out["rounds"].append(row)
                if a.progress:
                    integrity.append_progress(a.progress, {"user": a.user, "round": r + 1, "acc": row["acc"],
                                                           "time": time.strftime("%Y-%m-%dT%H:%M:%S")})
        for m in methods:
            accs = np.array([row["acc"][m] for row in out["rounds"]]) * 100
            out["methods"][m] = {"mean": round(float(accs.mean()), 3), "variance": round(float(accs.var()), 3),
                                 "std": round(float(accs.std()), 3)}
        json.dump(out, mf, indent=1)
        mf.write("\n")
    print(json.dumps({m: out["methods"][m]["mean"] for m in methods}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.stderr.write(paths.scrub(traceback.format_exc()))
        sys.exit(1)
