# Gap

Paper: O. Amayri, Ph.D. thesis, Concordia University, 2014, Chapter 2, Section 2.4.2, Tables 2.4 and 2.5.

## Demonstrated

- Claim: on email foldering for 7 Enron users, a Langevin mixture classifier (LMM) is more accurate than a Gaussian mixture (GMM) and than SVMs with polynomial, RBF and sigmoid kernels.
- Evidence: Table 2.5. LMM is the most accurate of the five methods on 6 of 7 users (kaminski-v is the exception, GMM 71.21 against LMM 70.4). Its mean over the 7 users is 75.07 against 64.73 to 64.87 for the three SVMs (our arithmetic from the table). LMM minus the best SVM ranges from 0.09 points (kaminski-v) to 34.09 points (williams-w3).
- Data: the 7 users after non-topical folders and folders with fewer than 3 emails are removed (Table 2.4: 11 to 101 folders, 1,188 to 4,477 emails per user).
- Assumptions: documents are L2-normalized count vectors on the unit sphere; the number of mixture components is chosen by minimum message length; SVMs run in libsvm. The SVM settings are not stated, and the text gives two protocols (stratified 10-fold cross-validation in Section 2.4, chronological splits in Section 2.4.2).

## Reproducible here

- Data: our folder rule gives Table 2.4's folder and email counts exactly for 6 of 7 users; lokay-m has 2,493 emails against 2,489 (BASELINE_FIDELITY.md).
- Development slice (sanders-r, 1,069 test emails over 9 chronological rounds): the ordering LMM above the SVMs reproduces (49.73 against 34.68), the levels do not (19.84 to 34.20 points below Table 2.5 for every method).
- Compute: the full development run took 102 s wall on the laptop CPU; numpy, scipy and scikit-learn only.

## Weakness

1. The SVM baselines are underspecified. With libsvm defaults on these vectors (gamma = 1/number of terms, C = 1), the three kernels are nearly constant and every SVM predicted the training-majority folder for all test emails in 9 of 9 development rounds. A gap between LMM and SVMs run this way measures SVM settings, not the Langevin model. The thesis's SVM accuracies on sanders-r (66.35 to 68.88) are far above our majority-rule level (34.68), so its settings or protocol differ from ours in ways the text does not state.
2. No linear SVM is reported, though it is the usual baseline for text categorization on L2-normalized term vectors.
3. The protocol is ambiguous, and the reported variances (0.1 to 4.5) are far below the per-round variances we see under the chronological protocol (301 to 523 on sanders-r).
4. The williams-w3 gap (34.09 points, against 0.09 to 7.67 on the other 6 users) has no explanation in the text.

## Prior work

Novelty search not run (quick depth). The closest work met in the reading is A. Banerjee, I. S. Dhillon, J. Ghosh and S. Sra, "Clustering on the unit hypersphere using von Mises-Fisher distributions", JMLR 6, 2005, which the thesis cites for the EM and the concentration estimate. Its title places it in clustering; it was not read here. Whether it or later work compared Langevin mixture classifiers with tuned linear SVMs on Enron foldering is not known here.

## Outcomes

- Useful: the sealed run gives a primary interval that meets the 1-point precision floor and lands in one of the pre-registered regions (tuned linear SVM ahead, tie within 2 points, not worse by more than 2 points, LMM ahead), with the mechanism check reported beside it.
- Tie: the interval for tuned linear SVM minus LMM lies inside plus or minus 2 points. This supports the hypothesis (the LMM lead over SVMs does not survive a tuned control).
- Failure: a user run fails, a floor fails, or the interval crosses minus 2 points. Each is reported as inconclusive, not as support for either side.
