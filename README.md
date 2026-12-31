# Langevin mixture email foldering on Enron, rerun with a tuned SVM control

[Study website](https://harsh23kashyap.github.io/langevin-enron-foldering-rerun/)

An independent reimplementation of the Enron email foldering experiment in O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014, Section 2.4.2 and Table 2.5 (https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf), with one pre-registered extension. No code or outputs were released with the thesis, so everything here is our own code run on the CMU Enron release of May 7, 2015.

## Question

Table 2.5 reports a Langevin (von Mises-Fisher) mixture classifier (LMM) ahead of a Gaussian mixture classifier (GMM) and of libsvm SVMs with polynomial, RBF and sigmoid kernels on 7 Enron users. The thesis gives no SVM settings. We asked whether the LMM's lead survives a linear SVM with C tuned on a chronological holdout. The question, cohort, endpoint and decision rule were sealed in PROTOCOL.md before any evaluation user was run.

## Finding

- Primary: pooled over 9,812 test emails from 4 users (beck-s, lokay-m, williams-w3, farmer-d), the tuned linear SVM was 7.878 points more accurate than the LMM (95 percent interval 7.052 to 8.693). Of the 9,812 emails, 1,651 were discordant: 1,212 right only for the tuned linear SVM and 439 right only for the LMM. The difference was positive for 4 of 4 users (4.856 to 12.126 points). The sealed rule labels this "tuned linear SVM ahead by more than the margin" (margin 2 points).
- Control beside it: on the same 9,812 emails the LMM was 27.874 points ahead of the best SVM with libsvm default settings (interval 26.733 to 28.995), the ordering Table 2.5 reports. Each default SVM predicted the training-majority folder for 100 percent of test emails in 36 of 36 rounds, so in this pipeline the LMM's lead over default SVMs comes from those settings.
- What failed: the accuracy levels. Our LMM is 11.37 to 29.43 points below Table 2.5 for each of the 4 users, and our tuned linear SVM is also below the thesis's LMM value for 4 of 4 users. The result compares two classifiers inside our pipeline. We read it as a difference in SVM setup, not as a test of the thesis's reported numbers.

FINDINGS.md has the full result, the secondary measures and the per-user table; CLAIMS.md and claims.json tie each claim to its evidence file.

## What was reproduced, extended and built

- Reproduced: the foldering setup of Section 2.4.2 (folder filtering, count vectors, L2 normalization, chronological rounds) with the LMM, the GMM and the three default-setting SVMs. Folder and email counts equal Table 2.4 for 6 of 7 users (lokay-m has 2,493 emails against 2,489).
- Extended and measured: the tuned linear SVM control and an RBF SVM with gamma 1, over 9 chronological rounds per user (36 rounds), with a user-stratified bootstrap interval (2,000 resamples, seed 0).
- Application: a one-page site (website/) where you pick one of the 4 mailboxes, read its difference and evidence pointer, compare it with the pooled interval or another mailbox, play the 4 mailboxes in turn, and download a case record that website/tools/check_export.py checks against the site data.

## How to run

Run every command from this folder. The experiment needs Python 3.14 and uv; the site needs Node.js and npm.

1. Environment: `cd environment && uv sync --frozen --python python3.14` (environment/README.md).
2. Data: download and extract the Enron release as in environment/README.md, steps 2 and 3. The tarball is 443,254,787 bytes; its sha256 and the extract's content hash are given there.
3. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (27 passed, 3 skipped on 2 Dec 2026).
4. Validator on the saved outputs: `environment/.venv/bin/python -B validate/validate_extension.py --dry-run` prints the validation record; the written record is results/extension-validation.json.
5. Rerun: `python3 -m prt heavy -- environment/.venv/bin/python scripts/run_extension.py <new-run-name>` with the toolkit on PYTHONPATH. The runner checks the seal and the data hash first and refuses to write into an existing run folder. Each run took under 5 minutes of wall time on an Apple laptop.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` serves dist/ on 127.0.0.1. Set SITE_BASE to the path the host serves the site under before building.

## Evidence labels

- actual local execution: the sealed run (results/extension-run-1/) and the development baseline (results/dev-baseline/).
- separately implemented local validation: results/extension-validation.json, 82 of 82 checks passed and 13 of 13 planted corruptions rejected, by a validator that imports nothing from the producer code.
- clean rerun: results/rerun.json, 34 of 34 compared fields matched with 0 differences.
- authored diagnostic: the comparison of our per-user means with Table 2.5 (arithmetic on the run output and the thesis table).
- locally QA checked: the site, 40 of 40 QA checks passed (qa/qa-report.json).
- unrun: kitchen-l and kaminski-v, the stratified 10-fold cross-validation variant, and a second implementation of the classifiers.

## Limits

- Setup choices where the thesis is silent or differs, any of which may explain the level shortfall; this run does not separate them: our tokenizer (8,407 terms for the development user against 56,004 in Table 2.4), chronological rounds instead of the stratified 10-fold cross-validation stated in Section 2.4, our GMM setup (100-dimension SVD, diagonal mixtures chosen by BIC), and libsvm defaults for the SVMs.
- Coverage: 4 of the 7 users in Table 2.4, on one Enron release; the thesis does not name its release.
- Test emails from folders not yet seen in training count as errors for every method.
- The interval resamples emails within each user and does not model clustering by round. The validator's interval equals ours to 3 decimals, so it confirms the procedure, not an independent Monte Carlo estimate.
- The question changed after the development run and before the seal (BASELINE_FIDELITY.md, PROTOCOL.md). The development user is excluded from every evaluation number. AMENDMENT-1.md records one later change before any evaluation run: machine paths were taken out of the sealed code.

## Licenses and credits

- Our code and text: MIT (LICENSE).
- Python dependencies, build tools and the design method are listed with their licenses in THIRD_PARTY_NOTICES.md.
- Data and the thesis: DATA_AND_LICENSES.md. The Enron data has no formal license and is not redistributed here; no message text appears in any public file. The thesis PDF is not redistributed.

Built by Harsh Kashyap.

An independent study of O. Amayri's 2014 Concordia Ph.D. thesis, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
