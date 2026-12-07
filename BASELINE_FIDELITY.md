# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the full development-slice baseline ran. One earlier smoke test (one chronological round of sanders-r, listed in results/exposure-ledger.md) had already run while the code was being debugged; the tolerance below was not changed after it.

## Reported

O. Amayri, Ph.D. thesis, Concordia University, 2014, Section 2.4.2, Table 2.5 (PDF page 44), classification accuracy in percent as "average±variance". The development slice is one user, sanders-r:

| Method | Reported |
|---|---|
| LMM | 73.01 ± 1.1 |
| GMM | 69.1 ± 0.5 |
| SVM-p | 68.40 ± 0.6 |
| SVM-RBF | 66.35 ± 0.1 |
| SVM-s | 68.88 ± 1.3 |

Reported ordering on sanders-r: LMM above GMM, and GMM above all three SVMs. Table 2.4 gives sanders-r 30 folders, 1,188 emails and 56,004 terms.

No code, outputs, logs or checkpoints were released, so this baseline is a reimplementation run, not a replay of released outputs.

## Ours

Data: CMU Enron release of May 7, 2015, file enron_mail_20150507.tar.gz, 443,254,787 bytes, sha256 b3da1b3fe0369ec3140bb4fbce94702c33b7da810ec15d718b3fadf5cd748ca7. The thesis does not name its release.

Choices where the thesis is silent or ambiguous (each one is a deviation risk):

1. Non-topical folders: the thesis list mapped to maildir names, plus all_documents. Folders are leaf paths (subfolders kept as separate folders), and folders with fewer than 3 emails are dropped. With this rule our counts equal Table 2.4 exactly for 6 of 7 users (folders and emails); lokay-m has 2,493 emails against 2,489 reported, with the same 11 folders. sanders-r: 30 folders, 1,188 emails, as reported.
2. Text: Subject line plus body, lowercased alphabetic tokens of 2 or more letters, scikit-learn's English stop word list, terms with fewer than 3 occurrences in the user's emails dropped, then L2-normalized counts. This gives 8,407 terms for sanders-r against 56,004 reported, so the tokenizer differs from the thesis in a way the text does not let us recover.
3. Protocol: the chronological protocol of Section 2.4.2, not the stratified 10-fold cross-validation stated in Section 2.4. Emails are sorted by Date header, cut into 10 equal splits, and round r trains on splits 1 to r and tests on split r+1 (9 rounds). Mean and variance run over the 9 rounds. Test emails from folders absent in training count as errors.
4. LMM: one Langevin mixture per folder, fitted by EM (Algorithm 1, spherical k-means start, kappa by the approximation of Banerjee et al., JMLR 2005), with 1, 2 or 3 components chosen by the message length of Section 2.2.1 (2 or 3 only when the folder has at least 10 training emails per component), then a Bayes rule with training folder frequencies as priors. The mean resultant length is capped at 0.99, so a folder with one or two training emails gets a finite kappa. Bessel functions use the uniform asymptotic expansion, tested against SciPy in tests/test_foldering.py.
5. GMM: the thesis does not say how it fitted a Gaussian mixture to vectors with thousands of terms. Ours: a 100-dimension truncated SVD fitted on the training split, then one diagonal Gaussian mixture per folder with 1 to 3 components chosen by BIC, and the same Bayes rule.
6. SVMs: the thesis names libsvm and gives no settings, so all three use libsvm defaults through scikit-learn's SVC (C = 1, gamma = 1/number of terms, degree 3, coef0 = 0, one-vs-one).
7. One seed (0) for every random step.

## Tolerance

Stated before the full run:

- Ordering (the pass condition for this baseline): our LMM mean accuracy over the 9 rounds is above the mean of each of the three default-setting SVMs on sanders-r.
- Level (reported, not a pass condition): each method's mean within 5 points of its Table 2.5 value. The tokenizer, protocol and SVM settings are unknown, so a level miss is recorded as a discrepancy, not as a failed reimplementation.
- A failed ordering is not fixed by tuning on sanders-r. It is recorded here, and the extension's question is changed before the seal if the design can no longer test it.

## Verdict

Filled 2026-12-02 after one run of scripts/run_dev_baseline.py (results/dev-baseline/, gzip receipt receipt-sanders-r.json.gz, 102 s wall, 34 s user CPU). Evidence label: actual local execution, development slice only.

| Method | Reported | Ours, mean ± variance over 9 rounds | Ours minus reported |
|---|---|---|---|
| LMM | 73.01 | 49.73 ± 301.4 | -23.28 |
| GMM | 69.1 | 49.27 ± 335.8 | -19.84 |
| SVM-p | 68.40 | 34.68 ± 523.2 | -33.72 |
| SVM-RBF | 66.35 | 34.68 ± 523.2 | -31.67 |
| SVM-s | 68.88 | 34.68 ± 523.2 | -34.20 |

- Ordering: pass. Our LMM (49.73) is above each default SVM (34.68 each). Pooled over the 1,069 test emails, LMM minus SVM-p is 15.06 points, 95 percent bootstrap interval 11.69 to 18.15. LMM above GMM holds by 0.47 points pooled, interval -2.06 to 3.09, so that step of the ordering is not resolved on one user.
- Level: outside the 5-point tolerance for all five methods. What the run shows about why:
  - The three default SVMs predicted the training-majority folder for 100 percent of test emails in 9 of 9 rounds, so each equals the majority rule (34.68). Default-gamma RBF kernel values on a 200-email training sample all lie between 0.999762 and 1. The reported SVM accuracies (66.35 to 68.88) are far above that, so the thesis's SVMs used settings it does not state, or a different protocol.
  - The chronological protocol starts with 119 training emails, and 112 of the 1,069 test emails (10.5 percent) belong to folders not yet seen in training (55 of 119 in round 1).
  - Our per-round variances (301 to 523) are two orders of magnitude above the reported ones (0.1 to 1.3), which is consistent with a different evaluation protocol in the thesis.
- Decision: keep the reimplementation and the chronological protocol, and do not tune on sanders-r toward the reported levels. The extension's question changes from "does the LMM advantage reproduce" to "does the LMM advantage survive a tuned SVM control", which the development slice shows this design can resolve (PROTOCOL.md, Analysis plan). Claims stay about this pipeline, not about the thesis's exact numbers.
