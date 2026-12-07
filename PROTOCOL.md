# Protocol: does the Langevin mixture lead survive a tuned SVM control on Enron foldering?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02. The first seal (07:48 local time) was retired before any evaluation run so that machine-specific paths could be removed from the code (AMENDMENT-1.md; its hashes are kept in results/freeze-superseded-1.json), and the package was sealed again with `prt seal` (results/freeze.json). Before either seal only the development user sanders-r was run (results/exposure-ledger.md). Evidence label at registration: proposed.

## Question

Under the preprocessing of Section 2.4.2 of O. Amayri's 2014 thesis and its chronological protocol, does the Langevin mixture classifier (LMM) stay more accurate than an SVM when the SVM is a linear SVM with C chosen on a chronological holdout, instead of the default-setting polynomial, RBF and sigmoid SVMs?

## Hypothesis

H1: on the evaluation cohort, the 95 percent interval for pooled accuracy of the tuned linear SVM minus pooled accuracy of the LMM lies above minus 2 points.

Mechanism: with libsvm's default gamma of 1/d on L2-normalized vectors with d terms, every RBF kernel value lies between exp(-2/d) and 1, and the sigmoid and cubic polynomial kernels are close to zero, so a C = 1 SVM predicts the training-majority folder. The LMM's lead over such SVMs then reflects SVM settings. On the development slice the default SVMs predicted the majority folder for every test email in 9 of 9 rounds, and tuned linear SVM minus LMM was 8.79 points (interval 6.46 to 11.32, 1,069 emails). That result motivated H1; the evaluation users are untouched.

## Data

- CMU Enron Email Dataset, May 7, 2015 release, enron_mail_20150507.tar.gz, 443,254,787 bytes, sha256 b3da1b3fe0369ec3140bb4fbce94702c33b7da810ec15d718b3fadf5cd748ca7 (https://www.cs.cmu.edu/~enron/).
- Seven-user extract from src/enron_extract.py, decompressed content sha256 d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d. The runner refuses other data.
- Preprocessing as in BASELINE_FIDELITY.md, section Ours, items 1 to 3: non-topical folders removed (the thesis list plus all_documents), leaf folders kept, folders under 3 emails dropped, per-user dictionary without stop words and terms seen fewer than 3 times, L2-normalized counts.

## Evaluation cohort

- Rule, fixed now: every user of Table 2.4 except the development user, ordered by selected email count from smallest, added until the expected test emails reach 7,728. That is 1.25 times the 6,182 emails a 1-point half-width needs at the development discordant rate (0.1609), the 1.25 allowing for users with more disagreement.
- Result of the rule: beck-s (1,773 expected test emails), lokay-m (2,243), williams-w3 (2,492), farmer-d (3,304), total 9,812. kitchen-l and kaminski-v are not run under this protocol.
- Development slice: sanders-r only, used before the seal (results/dev-baseline/). It is excluded from every evaluation number.

## Methods

- Split: each user's emails sorted by Date header and cut into 10 equal chronological splits; round r trains on splits 1 to r and tests on split r+1 (9 rounds). Test emails from folders absent in training count as errors.
- Methods per round (src/foldering.py): LMM (one Langevin mixture per folder, 1 to 3 components by message length, Bayes rule); GMM (100-dimension SVD, diagonal Gaussian mixture per folder, BIC); SVM-p, SVM-RBF and SVM-s with libsvm defaults; the majority-folder rule; the tuned linear SVM; an RBF SVM with gamma = 1 and C chosen from 1, 10 and 100 on the same holdout.
- Seed 0 for every random step. Runner: scripts/run_extension.py, which calls scripts/evaluate_user.py once per user with a gzip receipt; src/paths.py finds the shared data cache and the toolkit relative to the package, so receipts hold relative paths only.

## Control

The tuned linear SVM (scikit-learn LinearSVC, one-vs-rest): C from 0.01, 0.1, 1 and 10, chosen by accuracy on the last 20 percent of the time-ordered training split, then refitted on the whole split. It sees the same vectors and the same training emails as the LMM and nothing else. The LMM also chooses its model size from training data only (message length), so the two are equally informed.

## Primary endpoint

Pooled accuracy of the tuned linear SVM minus pooled accuracy of the LMM, in points, over all test emails of the 4 cohort users, with a 95 percent interval from 2,000 bootstrap resamples of emails within each user (seed 0). Numerical target for H1: interval lower bound above minus 2 points.

## Analysis plan

- Independent unit: the test email. Clustering: by user (the bootstrap resamples within user, so each user keeps its email count) and by chronological round (not modeled in the primary interval; the per-user and per-round results are reported beside it).
- Minimum detectable effect and sample size: at the development discordant rate of 0.1609 and 9,812 emails, the expected half-width is 0.79 points and the effect detectable against zero with 80 percent power is about 1.13 points. The precision floor is a half-width of at most 1.0 point.
- Discordant-pair floor: at least 200 emails where exactly one of the two methods is correct. The development slice had 172 of 1,069, which is why one user is not enough.
- Equivalence margin for a tie: plus or minus 2 points.
- Decision regions (src/analysis.py, decide): lower bound above +2, tuned linear SVM ahead; interval inside plus or minus 2, tie; lower bound above minus 2 and upper bound at or past +2, not worse; upper bound below minus 2, LMM ahead (H1 rejected); otherwise inconclusive. H1 holds in the first three.
- Inconclusive: the interval crosses minus 2, the precision floor or the discordant floor fails, or any user's run fails.

## Secondary measures

- Mechanism check (one): pooled over the cohort, every default SVM predicts the training-majority folder for at least 99 percent of test emails in every round, and every round's default-gamma RBF kernel values on a 200-email training sample are at least 0.999. If this fails, the mechanism is not supported whatever the primary result.
- Positive control: LMM minus the best default SVM (pooled), expected above zero, as the paper's ordering.
- LMM minus GMM; RBF SVM with gamma 1 minus LMM; per-user differences and their signs (out of 4); per-user means against Table 2.5.
- Components chosen by message length per folder, and the C chosen per round.

## Costs

The development run (1 user, 1,188 emails) took 102 s wall and 34 s user CPU. The evaluation is estimated at 10 to 20 minutes of CPU for 4 users, through `prt heavy`; not measured.

## Rerun tolerance

All solvers run with a fixed seed. A clean rerun must give the same primary decision and a primary difference within 0.1 points; per-user means within 0.1 points. A larger difference is reported as a rerun failure, not averaged away.

## Failure handling

A failed user run keeps its receipt and stops the run; results/extension-run.json records failure_kept. A fix goes into AMENDMENT-1.md with a new run directory (extension-run-2). The runner refuses an existing output directory and refuses to start when the seal or the data hash does not match.

## Validation scope

The result is about this reimplementation on 4 Enron users of the May 2015 release, under the recorded choices for tokenizer, protocol, message length details and GMM. It is not a claim about the thesis's own numbers: on the development slice every method fell 19.84 to 34.20 points below Table 2.5, and the thesis's SVM settings are unknown. A separate implementation of the LMM and the primary analysis is not part of this protocol.

## Unrun

- The sealed extension run, from the package folder:
  `PYTHONPATH=../../toolkit python3 -m prt heavy -- environment/.venv/bin/python scripts/run_extension.py`
- Its clean rerun into a second run directory, from the package folder:
  `PYTHONPATH=../../toolkit python3 -m prt heavy -- environment/.venv/bin/python scripts/run_extension.py extension-run-2`
- The stratified 10-fold cross-validation variant (idea 2 in IDEAS.md): not implemented.
- kitchen-l and kaminski-v.
- A novelty search (quick depth).
