# Ideas

## Candidates

1. Tuned SVM control (chosen). Replace the default-setting SVMs with a linear SVM whose C is chosen on a chronological holdout inside each training split, and test whether LMM keeps its lead. Mechanism: libsvm's default gamma of 1/d on unit vectors with d terms makes the RBF kernel lie within exp(-2/d) of 1 for every pair, and makes the sigmoid and cubic polynomial kernels nearly zero, so a C = 1 SVM predicts the majority folder.
2. Protocol sensitivity. Run the same eight methods under stratified 10-fold cross-validation (Section 2.4) as well as under the chronological splits (Section 2.4.2), and test whether the LMM lead and the reported levels depend on the protocol. The development slice points this way: our per-round variances are two orders of magnitude above the reported ones.
3. Small-folder concentration. The per-folder concentration estimate grows as a folder's training count falls (one email gives a mean resultant length of 1), so small folders get very peaked densities. Test whether one shared concentration across folders, which turns the Bayes rule into a weighted cosine nearest-centroid rule, matches the MML-selected mixtures.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Banerjee, Dhillon, Ghosh and Sra, "Clustering on the unit hypersphere using von Mises-Fisher distributions", JMLR 6, 2005 (https://www.jmlr.org/papers/v6/banerjee05a.html). Its title and the thesis's use of it (the EM and the concentration estimate) place it in clustering; it was not read here, so whether it compares a Langevin classifier with tuned SVMs is unchecked. No citing or later work was looked up, so novelty is unestablished.

## Chosen hypothesis

Candidate 1. On the evaluation users, under the thesis's preprocessing and the chronological protocol, a linear SVM with C chosen on a chronological holdout is not less accurate than the LMM by more than 2 points: the 95 percent interval for pooled accuracy (tuned linear SVM minus LMM) lies above minus 2 points.

Mechanism link: if the LMM lead over SVMs comes from default kernel scaling, then (a) the default SVMs predict the training-majority folder for at least 99 percent of test emails in every round, and (b) a tuned linear SVM on the same vectors closes the gap. Outcomes that can be told apart: the interval above +2 (tuned linear SVM ahead), inside plus or minus 2 (tie), above minus 2 but reaching past +2 (not worse, superiority not shown), below minus 2 (LMM ahead, hypothesis rejected), crossing minus 2 (inconclusive). If (a) fails, the mechanism is not supported whatever the primary result. On the development slice, tuned linear SVM minus LMM was 8.79 points (interval 6.46 to 11.32, 1,069 emails); the evaluation users have not been run.
