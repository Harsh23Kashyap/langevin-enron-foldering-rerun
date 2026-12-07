# src

The method code, sealed in results/freeze.json.

- foldering.py: folder selection, count vectors, chronological rounds, the Langevin mixture classifier (EM and message-length model choice), the GMM, the SVM baselines and the tuned linear SVM.
- analysis.py: paired accuracy comparisons pooled over users, with a user-stratified bootstrap interval and the pre-registered decision rule.
- enron_extract.py: pulls the 7 Table 2.5 users out of the CMU tarball into one gzip JSONL file in the shared cache. That file holds message text and never enters a public file.
- paths.py: finds the data cache and the toolkit relative to this package; ENRON_CACHE and PRT_TOOLKIT override them.

Nothing here runs on its own except the extractor: `environment/.venv/bin/python src/enron_extract.py` from the package folder.
