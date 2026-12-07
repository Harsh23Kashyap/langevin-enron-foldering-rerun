# Environment

Setup on a fresh macOS or Linux machine with Python 3.14 and uv installed.

1. Create the environment from the lockfile:

   ```
   cd environment
   uv sync --frozen --python python3.14
   ```

2. Download the Enron tarball (443,254,787 bytes) and check its hash:

   ```
   mkdir -p ../../../cache/datasets/enron
   curl -L --fail -o ../../../cache/datasets/enron/enron_mail_20150507.tar.gz https://www.cs.cmu.edu/~enron/enron_mail_20150507.tar.gz
   shasum -a 256 ../../../cache/datasets/enron/enron_mail_20150507.tar.gz
   ```

   Expected: b3da1b3fe0369ec3140bb4fbce94702c33b7da810ec15d718b3fadf5cd748ca7. A single connection to this server ran at about 0.25 MB/s on 2 Dec 2026; scripts/fetch_enron.py splits the download into parallel range requests.

3. Extract the seven users (writes cache/datasets/enron/seven-users-20150507.jsonl.gz):

   ```
   .venv/bin/python ../src/enron_extract.py
   ```

   The sealed runner checks the decompressed content hash d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d and refuses to run on anything else.

4. Run the tests: `.venv/bin/python -m pytest -q ../tests`.

src/paths.py expects the package two folders below a root that holds toolkit/ and cache/. Elsewhere, set ENRON_CACHE (folder with the tarball and extract) and PRT_TOOLKIT (the toolkit folder). The scripts need no credentials and no network after step 2.
