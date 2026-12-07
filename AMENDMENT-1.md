# Amendment 1: machine paths removed before any evaluation run

Date: 2026-12-02, after the first seal (07:48 local time) and before any run on the evaluation cohort. results/ held only the development baseline and the exposure ledger at the time; no extension run directory existed.

## Why

The sealed code held absolute paths to the shared cache and toolkit on the laptop. Those paths contain the login name and the workspace folder name, which the toolkit's privacy scan rejects in public files, and the receipts of a run would have copied them. Fixing this after the run would have broken the seal on the run's own code.

## What changed

- New src/paths.py: finds the shared data cache and the toolkit relative to the package; ENRON_CACHE and PRT_TOOLKIT override them on another machine.
- src/enron_extract.py, scripts/evaluate_user.py, scripts/run_extension.py: use src/paths.py. The runner moves into the package folder and passes relative paths, so receipts record no absolute path. evaluate_user.py prints warnings without their file path and replaces machine paths in a traceback.
- PROTOCOL.md: Status at registration names this amendment; the Methods line names src/paths.py; the Unrun commands are given from the package folder.
- Not changed: question, hypothesis, data, cohort, methods, control, primary endpoint, analysis plan, thresholds, seeds, tests of the method.

## Checks

- The first seal's hashes are kept unchanged in results/freeze-superseded-1.json; the new seal is results/freeze.json.
- After the change, evaluate_user.py ran on the development user only (sanders-r, majority rule and tuned linear SVM) into a scratch folder that was then deleted. It gave 34.683 and 58.518, the same as the development baseline, and its receipt passed the privacy scan.
- The development baseline's original receipt moved to the private folder; results/dev-baseline/receipt-sanders-r.scrubbed.json.gz is a copy with the package, workspace and home paths replaced by placeholders.
