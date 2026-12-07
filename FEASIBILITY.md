# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop (14 cores, 48 GB, macOS 26.7.3), CPU only.

## Tools

- Python 3.14.6 (Homebrew), uv 0.11.31.
- Locked by environment/uv.lock (14 packages): numpy 2.3.5, scipy 1.18.1, scikit-learn 1.9.1, pytest 9.0.2, joblib 1.6.0, threadpoolctl 3.8.0 and pytest's own dependencies.
- No third-party code was cloned; the method is reimplemented in src/ from the thesis text.

## Install commands used

From the package folder (the shared uv cache sits in the workspace's cache/ folder, two levels up):

```
cd environment
UV_CACHE_DIR=../../../cache/uv uv lock --python /opt/homebrew/bin/python3.14
UV_CACHE_DIR=../../../cache/uv uv sync --frozen --python /opt/homebrew/bin/python3.14
```

These were run with the absolute form of the same cache path.

## Pinned inputs

| Input | Where | Size | sha256 |
|---|---|---|---|
| Thesis PDF | https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf (kept privately, not redistributed) | 2,184,622 bytes | 55849804c5da6d4e0424520ede9161858ae421c6d22b4e22edacc864b25971dc |
| Enron tarball, May 7, 2015 release | https://www.cs.cmu.edu/~enron/enron_mail_20150507.tar.gz, stored in the shared cache (cache/datasets/enron/) | 443,254,787 bytes | b3da1b3fe0369ec3140bb4fbce94702c33b7da810ec15d718b3fadf5cd748ca7 |
| Seven-user extract written by src/enron_extract.py | cache/datasets/enron/seven-users-20150507.jsonl.gz | 133,758,831 bytes decompressed | content (decompressed) d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d |

The extract holds message text, so it stays in the cache and is never copied into a public file. Results files hold integer folder ids only.

## Preflight results

- Download: one curl stream (about 0.25 MB/s) fetched the first 58,548,224 bytes; scripts/fetch_enron.py fetched the rest with 12 parallel HTTP range requests in about 3 minutes. The size matched the server's Content-Length.
- Extraction: 46.6 s wall through `prt heavy`; per-user message counts before folder selection: beck-s 11,830, farmer-d 13,032, kaminski-v 28,465, kitchen-l 5,546, lokay-m 5,567, sanders-r 7,329, williams-w3 3,440.
- Folder selection against Table 2.4: exact folder and email counts for 6 of 7 users; lokay-m 2,493 emails against 2,489, folders equal.
- Tests: `environment/.venv/bin/python -m pytest -q tests/` gave 27 passed, 3 skipped (the 3 skips are points where SciPy's Bessel function underflows, so there is no reference value).
- Development baseline (sanders-r only): 102 s wall, 34 s user CPU.

## Fit

The sealed evaluation (4 users, 9,812 expected test emails) is estimated at 10 to 20 minutes of CPU from the development timing and the user sizes. This is an estimate, not a measurement. Disk: the package holds well under 100 MB; the tarball and extract (about 490 MB together) sit in the shared cache.
