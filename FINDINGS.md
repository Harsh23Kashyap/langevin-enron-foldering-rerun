# Findings

Study: a reimplementation of the Enron email foldering experiment in O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014, Section 2.4.2, Table 2.5 (https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf). No code or outputs were released with the thesis, so every number below comes from our own code on the CMU Enron release of May 7, 2015.

Evidence labels: actual local execution (run 1), separately implemented local validation, clean rerun. The comparison with Table 2.5 is an authored diagnostic (our arithmetic on the run output and the thesis table).

## Primary result

Pooled over 9,812 test emails from 4 Enron users (beck-s, lokay-m, williams-w3, farmer-d), a linear SVM with C tuned on a chronological holdout was 7.878 points more accurate than the Langevin mixture classifier (LMM). The 95 percent interval is 7.052 to 8.693 points (2,000 bootstrap resamples of emails within each user, seed 0).

- Discordant emails: 1,651 of 9,812. The tuned linear SVM alone was right on 1,212 and the LMM alone on 439.
- Decision: the sealed decision rule (PROTOCOL.md, Analysis plan) labels this "tuned linear SVM ahead by more than the margin" (margin 2 points). H1, an interval lower bound above minus 2 points, holds.
- Floors: half-width 0.82 points against a 1.0-point precision floor, met; 1,651 discordant emails against a 200-email floor, met.
- Per user, the tuned linear SVM minus the LMM is positive for 4 of 4: beck-s 12.126, lokay-m 9.452, williams-w3 4.856, farmer-d 6.81 points.
- Protocol: each user's emails sorted by date and cut into 10 chronological splits; round r trains on splits 1 to r and tests on split r+1, giving 9 rounds per user and 36 rounds in all. C came from 0.01, 0.1, 1 and 10, chosen on the last 20 percent of each training split. Over the 36 rounds it was 1 in 17, 10 in 14, 0.1 in 4 and 0.01 in 1.

We read this as a difference in SVM setup. The thesis names libsvm but gives no SVM settings, and it reports SVM accuracies of 54.01 to 74.31 percent on these 4 users, well above what libsvm's default settings give in our pipeline.

## Control beside it

- Positive control: on the same 9,812 emails, the LMM was 27.874 points more accurate than the best default-setting SVM (interval 26.733 to 28.995). This is the ordering Table 2.5 reports. The polynomial, RBF and sigmoid SVMs gave identical predictions, equal to the majority-folder rule, so the polynomial SVM was taken as the first of three ties.
- Mechanism check, supported: each default-setting SVM (C = 1, gamma = 1/number of terms, degree 3) predicted the training-majority folder for 100 percent of test emails in 36 of 36 rounds (threshold 99 percent). The smallest default-gamma RBF kernel value on a 200-email training sample was 0.99961 over the 36 rounds (threshold 0.999), so on that sample the kernel values are nearly constant. In our pipeline the LMM's lead over the default SVMs comes from those settings.
- Other secondary measures, pooled over the same 9,812 emails:
  - LMM minus the Gaussian mixture classifier (GMM): 3.71 points (2.813 to 4.627).
  - RBF SVM with gamma 1 and C from 1, 10 and 100 minus the LMM: 3.098 points (2.344 to 3.883). Per user it is negative only for beck-s (minus 2.425 points).

## Checks on the result

- Separately implemented local validation (validate/validate_extension.py, record in results/extension-validation.json). It reads only the raw run outputs and PROTOCOL.md and imports nothing from the producer code. It passed 82 of 82 checks and rejected 13 of 13 planted corruptions. From the 4 prediction files it recomputed the primary difference as 7.8781 points, with the same 1,212 and 439 discordant emails and the same interval.
  - Caveat: its interval equals ours to 3 decimals, so it probably uses the same resampling stream. It confirms the procedure, not an independent Monte Carlo estimate.
  - Not recomputed: the RBF kernel values (only gamma, the lower bound exp(-2/d) and the reported minimum are checked), the counts of test emails from unseen folders, and the classifiers themselves (no model is refitted).
- Clean rerun (results/rerun.json): matched on 34 of 34 fields compared under the protocol's rule (decision exact; primary difference and 32 per-user means within 0.1 points), with 0 differences. Beyond the rule, analysis.json and the 4 prediction files were identical in content.

## What failed

Levels against Table 2.5 (authored diagnostic). Mean accuracy in percent over 9 rounds; the thesis column is Table 2.5, which reports average and variance.

| User | LMM, thesis | LMM, ours | Tuned linear SVM, ours |
|---|---|---|---|
| beck-s | 60.0 | 30.57 | 42.696 |
| lokay-m | 81.98 | 70.178 | 79.628 |
| williams-w3 | 93.2 | 81.828 | 86.682 |
| farmer-d | 80.12 | 58.958 | 65.77 |

- Our LMM is below the thesis value for 4 of 4 users, by 11.37 (williams-w3) to 29.43 (beck-s) points. Our default SVMs are 7.19 to 48.49 points below the thesis's SVM values. Our GMM is 20.68 points above the thesis value for williams-w3 and 14.47 to 26.46 points below it for the other 3 users.
- Our tuned linear SVM is also below the thesis's LMM value for 4 of 4 users. The primary result compares two classifiers inside our pipeline; it says nothing about the thesis's reported numbers.
- On the development user (sanders-r, before the seal), every method was 19.84 to 34.20 points below Table 2.5, outside the 5-point level tolerance set before that run, and LMM above GMM was not resolved (0.47 points, interval minus 2.06 to 3.09 over 1,069 test emails).

## Limits

- Setup choices where the thesis is silent or differs, any of which may explain the level gap; this run does not separate them:
  - tokenizer: 8,407 terms for sanders-r against the 56,004 in Table 2.4;
  - protocol: the chronological rounds of Section 2.4.2, not the stratified 10-fold cross-validation stated in Section 2.4;
  - GMM: a 100-dimension truncated SVD, then diagonal mixtures chosen by BIC;
  - SVMs: libsvm defaults, since the thesis states none.
- Coverage: 4 of the 7 users in Table 2.4, on one Enron release (the thesis does not name its release). lokay-m has 2,493 emails against 2,489 reported.
- Test emails from folders not yet seen in training count as errors for every method.
- The interval resamples emails within user. Clustering by chronological round is not modeled in it; per-user results are reported beside it.
- The question changed after the development run and before the seal (BASELINE_FIDELITY.md, PROTOCOL.md). The development user is excluded from every evaluation number.

## Unrun

- kitchen-l and kaminski-v: excluded by the sealed cohort rule. Running them needs a new protocol; no command exists for them under this one.
- The stratified 10-fold cross-validation variant (IDEAS.md, idea 2): not implemented, so there is no command.
- A second implementation of the LMM and the GMM: the validator checks the arithmetic on the predictions, not the classifiers.
- An interval from an independent resampling stream.
- A novelty search (quick depth).
