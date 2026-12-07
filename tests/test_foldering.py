import os
import sys

import numpy as np
import pytest
from scipy import sparse
from scipy.special import ive

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import analysis  # noqa: E402
import foldering as fd  # noqa: E402


@pytest.mark.parametrize("v", [50.0, 200.0, 1000.0])
@pytest.mark.parametrize("x", [5.0, 50.0, 500.0, 5000.0])
def test_log_bessel_matches_scipy(v, x):
    ref = np.log(ive(v, x)) + x
    if not np.isfinite(ref):
        pytest.skip("scipy underflows here")
    assert abs(fd.log_bessel_iv(v, x) - ref) < 1e-4 * max(1.0, abs(ref))


def test_kappa_estimate_is_consistent_with_mean_resultant():
    d = 2000
    kappa = np.array([500.0, 3000.0])
    a = np.exp(fd.log_bessel_iv(d / 2.0, kappa) - fd.log_bessel_iv(d / 2.0 - 1.0, kappa))
    est = (a * d - a ** 3) / (1.0 - a ** 2)
    assert np.all(np.abs(est - kappa) / kappa < 0.05)


def test_rounds_train_before_test():
    sizes = []
    for tr, te in fd.rounds(25, 5):
        assert tr.max() < te.min()
        sizes.append((tr.size, te.size))
    assert sizes == [(5, 5), (10, 5), (15, 5), (20, 5)]


def test_select_folders():
    recs = [{"folder": f, "file": str(i), "date": float(i)} for i, f in enumerate(
        ["inbox"] * 5 + ["all_documents"] * 4 + ["deals/east"] * 3 + ["misc"] * 2 + ["Inbox/old"] * 3)]
    kept = fd.select_folders(recs)
    assert {r["folder"] for r in kept} == {"deals/east"}


def _two_direction_data(rng, n=60, d=300):
    base = np.zeros((2, d))
    base[0, :20] = 1.0
    base[1, 20:40] = 1.0
    y = np.repeat([0, 1], n // 2)
    X = base[y] + rng.random((n, d)) * (rng.random((n, d)) < 0.05)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    return sparse.csr_matrix(X), y


def test_langevin_classifier_separates_two_directions():
    rng = np.random.default_rng(1)
    X, y = _two_direction_data(rng)
    model = fd.LangevinClassifier(seed=0).fit(X[::2], y[::2])
    assert np.mean(model.predict(X[1::2]) == y[1::2]) > 0.95


def test_mml_prefers_one_component_for_one_direction():
    rng = np.random.default_rng(2)
    X, y = _two_direction_data(rng, n=80)
    Xc = X[y == 0]
    lengths = {}
    for m in (1, 2):
        w, mu, kappa, ll = fd.fit_langevin_mixture(Xc, m, np.random.default_rng(0))
        lengths[m] = fd.message_length(Xc.shape[0], Xc.shape[1], w, kappa, ll)
    assert lengths[1] < lengths[2]


def test_paired_difference_and_interval():
    rows = [{"y": 0, "A": 0, "B": 1}] * 30 + [{"y": 0, "A": 0, "B": 0}] * 70
    res = analysis.paired({"u": rows}, "A", "B", boot=500)
    assert res["diff_points"] == 30.0
    assert res["a_only_correct"] == 30 and res["b_only_correct"] == 0
    assert res["ci95"][0] > 20.0 and res["ci95"][1] < 40.0


@pytest.mark.parametrize("ci,label,h1", [
    ([2.5, 5.0], "tuned linear SVM ahead", True),
    ([-1.5, 1.0], "tie within", True),
    ([-1.5, 3.0], "tuned linear SVM not worse", True),
    ([-6.0, -3.0], "LMM ahead", False),
    ([-3.0, 0.5], "inconclusive", False),
])
def test_decision_rule(ci, label, h1):
    out = analysis.decide({"ci95": ci})
    assert out["label"].startswith(label) and out["h1_supported"] is h1
