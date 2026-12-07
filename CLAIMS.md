# Claims

Every sentence and number planned for the site or the email. Evidence paths are relative to the package; the part after # is a JSON pointer into that file. claims.json holds the same list with display_values.

## C1

We reimplemented the Enron email foldering experiment in Section 2.4.2 and Table 2.5 of O. Amayri's 2014 Ph.D. thesis (Concordia University) on the CMU Enron release of May 7, 2015, with 9 chronological rounds per user.

- Label: actual local execution
- Evidence: SOURCES.md, PROTOCOL.md, results/extension-run.json
- Display values: 2.4.2, 2.5, 2014, 7, 2015, 9

## C2

Pooled over 9,812 test emails from 4 Enron users, a linear SVM with C tuned on a chronological holdout was 7.878 points more accurate than the Langevin mixture classifier (95 percent interval 7.052 to 8.693).

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/diff_points, results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/ci95, results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/emails
- Display values: 9,812, 4, 7.878, 95, 7.052, 8.693

## C3

Of the 9,812 test emails, 1,651 were discordant: the tuned linear SVM alone was right on 1,212 and the Langevin mixture classifier alone on 439.

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/a_only_correct, results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/b_only_correct
- Display values: 9,812, 1,651, 1,212, 439

## C4

The sealed decision rule labels this result "tuned linear SVM ahead by more than the margin" (margin 2 points), and both floors were met: half-width 0.82 points against a 1.0-point precision floor, and 1,651 discordant emails against a 200-email floor.

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/primary_decision, results/extension-run-1/analysis.json#/floors, PROTOCOL.md
- Display values: 2, 0.82, 1.0, 1,651, 200

## C5

Per user, the tuned linear SVM minus the Langevin mixture classifier was positive for 4 of 4 users: beck-s 12.126, lokay-m 9.452, williams-w3 4.856 and farmer-d 6.81 points.

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/primary_tuned_linear_minus_lmm/per_user_diff_points
- Display values: 4, 12.126, 9.452, 3, 4.856, 6.81

## C6

Positive control: the Langevin mixture classifier was 27.874 points more accurate than the best default-setting SVM on the same 9,812 emails (interval 26.733 to 28.995), the ordering Table 2.5 reports.

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/positive_control_lmm_minus_best_default_svm
- Display values: 27.874, 9,812, 26.733, 28.995, 2.5

## C7

Each default-setting SVM predicted the training-majority folder for 100 percent of test emails in 36 of 36 rounds, and the smallest default-gamma RBF kernel value on a 200-email training sample was 0.99961.

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/mechanism
- Display values: 100, 36, 200, 0.99961

## C8

The Langevin mixture classifier was 3.71 points more accurate than the Gaussian mixture classifier (interval 2.813 to 4.627), and an RBF SVM with gamma 1 was 3.098 points more accurate than the Langevin mixture classifier (interval 2.344 to 3.883).

- Label: actual local execution
- Evidence: results/extension-run-1/analysis.json#/lmm_minus_gmm, results/extension-run-1/analysis.json#/rbf_gamma1_minus_lmm
- Display values: 3.71, 2.813, 4.627, 1, 3.098, 2.344, 3.883

## C9

A separately written validator, which imports nothing from the producer code, passed 82 of 82 checks, rejected 13 of 13 planted corruptions and recomputed the primary difference as 7.8781 points.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests, results/extension-validation.json#/recomputed/primary_tuned_linear_minus_lmm
- Display values: 82, 13, 7.8781

## C10

A clean rerun matched on 34 of 34 compared fields with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/differences, results/rerun.json#/compared
- Display values: 34, 0

## C11

Our Langevin mixture accuracy was 11.37 to 29.43 points below the Table 2.5 value for each of the 4 users, and our tuned linear SVM was also below the thesis's Langevin mixture value for 4 of 4 users, so the result compares two classifiers inside our pipeline, not the thesis's numbers.

- Label: authored diagnostic
- Evidence: results/extension-run-1/analysis.json#/per_user_means, FINDINGS.md, SOURCES.md
- Display values: 11.37, 29.43, 2.5, 4

## C12

The thesis names libsvm without settings and reports SVM accuracies of 54.01 to 74.31 percent on these 4 users, well above what libsvm's default settings give in our pipeline, so the gap is a difference in setup.

- Label: authored diagnostic
- Evidence: FINDINGS.md, BASELINE_FIDELITY.md, results/extension-run-1/analysis.json#/per_user_means
- Display values: 54.01, 74.31, 4

## C13

Not run: 2 of the 7 thesis users (kitchen-l and kaminski-v), the stratified 10-fold cross-validation variant, and a second implementation of the classifiers.

- Label: unrun
- Evidence: PROTOCOL.md, FINDINGS.md
- Display values: 2, 7, 10
