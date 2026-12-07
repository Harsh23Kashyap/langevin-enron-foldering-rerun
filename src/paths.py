"""Locations relative to the package, so no machine-specific absolute path is written into code or receipts.

The package sits two levels below the workspace root, beside the shared toolkit/ and cache/ folders. Set
ENRON_CACHE or PRT_TOOLKIT to point elsewhere on another machine.
"""
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(ROOT, "toolkit"))
ENRON_CACHE = os.environ.get("ENRON_CACHE", os.path.join(ROOT, "cache", "datasets", "enron"))
TARBALL = os.path.join(ENRON_CACHE, "enron_mail_20150507.tar.gz")
DATA = os.path.join(ENRON_CACHE, "seven-users-20150507.jsonl.gz")


def rel(path):
    """Path relative to the package, for commands and receipts."""
    return os.path.relpath(path, PKG)


def scrub(text):
    """Replace the package folder, the workspace root and the home folder in captured output (warnings, tracebacks)."""
    return text.replace(PKG, "<package>").replace(ROOT, "<root>").replace(os.path.expanduser("~"), "<home>")
