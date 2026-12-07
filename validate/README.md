# validate

Checks written from the raw run outputs and PROTOCOL.md only. Neither script imports anything from src/ or scripts/.

- validate_extension.py: recomputes the primary endpoint, every count and the per-user means from the 4 prediction files of results/extension-run-1, checks hashes, splits and receipts, and plants corruptions to confirm each one is rejected. `environment/.venv/bin/python -B validate/validate_extension.py --dry-run` prints the record (about 4 seconds); without `--dry-run` it writes results/extension-validation.json once and refuses to overwrite it.
- compare_rerun.py: compares results/extension-run-2 with results/extension-run-1 under the PROTOCOL.md rerun rule and writes results/rerun.json once.
