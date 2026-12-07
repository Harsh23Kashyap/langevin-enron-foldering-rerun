# scripts

- run_extension.py: the sealed run on the 4-user cohort. Checks the seal and the data hash, refuses an existing output folder, keeps one gzip receipt per user, then writes analysis.json and the run record. Run from the package folder with the toolkit on PYTHONPATH: `python3 -m prt heavy -- environment/.venv/bin/python scripts/run_extension.py <run-name>`.
- evaluate_user.py: evaluates every method on one user over the 9 chronological rounds; called by the two runners. Writes integer folder ids only, never text.
- run_dev_baseline.py: the pre-seal development baseline on sanders-r. It refuses to run again because results/dev-baseline/ exists.
- fetch_enron.py: downloads the CMU tarball into the shared cache with parallel range requests (`environment/.venv/bin/python scripts/fetch_enron.py`).
