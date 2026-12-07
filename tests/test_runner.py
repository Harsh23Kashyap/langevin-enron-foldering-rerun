import gzip
import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("run_extension", os.path.join(HERE, "..", "scripts", "run_extension.py"))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def _package(tmp_path, sealed=True, tamper=False):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    if sealed:
        runner.integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    if tamper:
        (tmp_path / "PROTOCOL.md").write_text("changed\n")
    return tmp_path


def test_refuses_without_seal(tmp_path):
    pkg = _package(tmp_path, sealed=False)
    with pytest.raises(runner.RefuseToRun, match="no seal"):
        runner.preflight(str(pkg), str(pkg / "results" / "run"))


def test_refuses_when_sealed_file_changed(tmp_path):
    pkg = _package(tmp_path, tamper=True)
    with pytest.raises(runner.RefuseToRun, match="seal check failed"):
        runner.preflight(str(pkg), str(pkg / "results" / "run"))


def test_refuses_to_overwrite_results(tmp_path):
    pkg = _package(tmp_path)
    (pkg / "results" / "run").mkdir()
    with pytest.raises(runner.RefuseToRun, match="never overwritten"):
        runner.preflight(str(pkg), str(pkg / "results" / "run"))


def test_refuses_on_wrong_data(tmp_path):
    pkg = _package(tmp_path)
    data = tmp_path / "data.jsonl.gz"
    with gzip.open(data, "wt") as f:
        f.write(json.dumps({"user": "x"}) + "\n")
    with pytest.raises(runner.RefuseToRun, match="content hash"):
        runner.preflight(str(pkg), str(pkg / "results" / "run"), data=str(data))


def test_seal_cannot_be_replaced(tmp_path):
    pkg = _package(tmp_path)
    with pytest.raises(FileExistsError):
        runner.integrity.seal(str(pkg), ["PROTOCOL.md"])


def test_refuses_when_run_record_exists(tmp_path):
    pkg = _package(tmp_path)
    record = runner.record_path(str(pkg), "extension-run-1")
    open(record, "w").close()
    with pytest.raises(runner.RefuseToRun, match="never overwritten"):
        runner.preflight(str(pkg), str(pkg / "results" / "run"), record=record)


def test_rerun_gets_its_own_record():
    assert runner.record_path("/p", "extension-run-1").endswith("results/extension-run.json")
    assert runner.record_path("/p", "extension-run-2").endswith("results/extension-run-2-record.json")
