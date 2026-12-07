"""Download the CMU Enron tarball into the shared cache with parallel HTTP range requests.

The server allows about 0.25 MB/s per connection, so one stream takes about 30 minutes.
An existing partial file is kept as the first range.
"""
import concurrent.futures
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from paths import TARBALL  # noqa: E402

URL = "https://www.cs.cmu.edu/~enron/enron_mail_20150507.tar.gz"
TOTAL = 443_254_787
DEST = TARBALL


def fetch(start, end, path):
    if os.path.exists(path) and os.path.getsize(path) == end - start + 1:
        return path
    subprocess.run(["curl", "-sS", "--fail", "--retry", "5", "-r", f"{start}-{end}", "-o", path, URL], check=True)
    if os.path.getsize(path) != end - start + 1:
        raise RuntimeError(f"short range {start}-{end}")
    return path


def main(parts=10):
    have = os.path.getsize(DEST) if os.path.exists(DEST) else 0
    if have < TOTAL:
        step = -(-(TOTAL - have) // parts)
        ranges = [(s, min(s + step, TOTAL) - 1) for s in range(have, TOTAL, step)]
        paths = [f"{DEST}.part{i:02d}" for i in range(len(ranges))]
        with concurrent.futures.ThreadPoolExecutor(len(ranges)) as pool:
            list(pool.map(lambda a: fetch(*a), [(s, e, p) for (s, e), p in zip(ranges, paths)]))
        with open(DEST, "ab") as out:
            for p in paths:
                with open(p, "rb") as f:
                    while block := f.read(1 << 20):
                        out.write(block)
        for p in paths:
            os.remove(p)
    size = os.path.getsize(DEST)
    h = hashlib.sha256()
    with open(DEST, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    print(f"bytes {size} expected {TOTAL} sha256 {h.hexdigest()}")
    return 0 if size == TOTAL else 1


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
