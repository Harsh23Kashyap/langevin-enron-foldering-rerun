# Substance

## What an expert learns

In our reimplementation of the thesis's Enron foldering test, the Langevin mixture classifier's 27.874-point lead over default-setting SVMs comes from SVMs that predict the majority folder for every test email, and a linear SVM with C tuned on a chronological holdout is 7.878 points ahead of the Langevin mixture classifier over 9,812 test emails from 4 users (interval 7.052 to 8.693).

## Strongest objection

Our pipeline sits far below the thesis's. Our Langevin mixture classifier scores 11.37 to 29.43 points below Table 2.5 on each of the 4 users, and the tokenizer (8,407 terms against 56,004 on the development user), the protocol (chronological rounds, not the stratified 10-fold cross-validation stated in Section 2.4), the GMM setup and the SVM settings all differ from the thesis or are not stated in it. A tuned SVM that beats a weaker Langevin mixture classifier may not beat the thesis's: our tuned linear SVM is below the thesis's own Langevin mixture value for 4 of 4 users. The validator and the clean rerun confirm our arithmetic and that the run repeats; they do not show that our Langevin mixture classifier matches the thesis's.

## Auditor verdict

Accept. All 13 claims trace to their evidence files and appear word for word on the site. The primary result has its denominator (9,812 test emails), its sealed decision rule and both floors met, and the positive control (27.874 points) sits beside it. A separately written validator (82 of 82 checks) and a clean rerun (34 of 34 fields) back the arithmetic. The objection above limits what the result means; it does not make the package thin, because the result is stated as a comparison inside this pipeline and the shortfall against Table 2.5 is given per user.
