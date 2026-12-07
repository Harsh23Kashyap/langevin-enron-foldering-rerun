# Exposure ledger

Everything run on Enron data before the seal. The first seal (2026-12-02 07:48 local time, results/freeze-superseded-1.json) was replaced before any evaluation run (AMENDMENT-1.md); the current seal is results/freeze.json. The evaluation cohort users must not appear below in any row that computes a classifier outcome. Times are local (UTC+05:30) and come from file modification times where a range is given; the rows are in run order.

| When (2026-12-02) | Users | What ran | Outcome seen |
|---|---|---|---|
| after the extract finished at 07:36 | all 7 users | folder and email counts only (src/foldering.py select_folders), no classifier | counts per user, compared with Table 2.4 |
| between 07:36 and 07:38 | sanders-r | smoke test, round 5 of 9 only, all 8 methods, while debugging (two attempts; the first stopped at a GMM error after the LMM result) | accuracies for that one round (LMM 59.66, GMM 55.46, the three default SVMs and the majority rule 62.18 each, tuned linear SVM 68.07, RBF with gamma 1 66.39); default-gamma kernel spread |
| 07:38 to 07:39 | sanders-r | full development baseline, scripts/run_dev_baseline.py, 9 rounds, all 8 methods, and the power check | everything in results/dev-baseline/ (summarized in BASELINE_FIDELITY.md, Verdict) |
| between 07:39 and the seal | sanders-r | dry check of the sealed runner's analysis function on the development outputs, to catch errors before the seal | the same numbers as the row above, plus both floors failing at 1,069 emails |
| between the first seal (07:48) and the second seal | sanders-r | path check for AMENDMENT-1.md: evaluate_user.py with the majority rule and the tuned linear SVM, into a scratch folder later deleted | 34.683 and 58.518, equal to the development baseline |

Evaluation cohort users (beck-s, lokay-m, williams-w3, farmer-d) and the held-out users (kitchen-l, kaminski-v): counts only, no classifier run, as of the seal.
