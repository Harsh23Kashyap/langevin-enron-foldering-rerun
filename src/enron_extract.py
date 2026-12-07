"""Pull the seven Enron users of Table 2.5 out of the CMU tarball into one gzip JSONL file in the shared cache.

Each record keeps user, folder path, Date header as epoch seconds, subject and body. The output holds message
text, so it stays in the cache and never enters a public file.
"""
import email
import email.policy
import email.utils
import gzip
import json
import sys
import tarfile

from paths import DATA, TARBALL

USERS = ("beck-s", "farmer-d", "kaminski-v", "kitchen-l", "lokay-m", "sanders-r", "williams-w3")
OUT = DATA


def parse(raw):
    msg = email.message_from_bytes(raw, policy=email.policy.compat32)
    try:
        when = email.utils.parsedate_to_datetime(msg.get("Date", "")).timestamp()
    except (TypeError, ValueError, IndexError):
        when = None
    payload = msg.get_payload(decode=True) if not msg.is_multipart() else b""
    if msg.is_multipart():
        payload = b"\n".join(p.get_payload(decode=True) or b"" for p in msg.walk() if p.get_content_maintype() == "text")
    return when, str(msg.get("Subject", "")), (payload or b"").decode("latin-1")


def main(tarball=TARBALL, out=OUT):
    counts = {u: 0 for u in USERS}
    with tarfile.open(tarball, mode="r|gz") as tar, gzip.open(out, "xt", encoding="utf-8") as sink:
        for member in tar:
            parts = member.name.split("/")
            if not member.isfile() or len(parts) < 4 or parts[0] != "maildir" or parts[1] not in USERS:
                continue
            when, subject, body = parse(tar.extractfile(member).read())
            sink.write(json.dumps({"user": parts[1], "folder": "/".join(parts[2:-1]), "file": parts[-1],
                                   "date": when, "subject": subject, "body": body}) + "\n")
            counts[parts[1]] += 1
    print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
