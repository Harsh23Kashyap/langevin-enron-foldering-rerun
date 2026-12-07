"""Enron email foldering: a Langevin (von Mises-Fisher) mixture classifier against GMM and SVM baselines.

Follows Section 2.4.2 of O. Amayri's 2014 Concordia thesis where it is specific, and records a choice where
it is not (see BASELINE_FIDELITY.md, section Ours).
"""
import gzip
import json

import numpy as np
from scipy.special import betaln, gammaln, logsumexp
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import normalize
from sklearn.svm import SVC, LinearSVC

# Thesis list ("calender, sent items, sent, notes inbox, discussion threads, sent mail, contacts, deleted items,
# inbox") as Enron maildir names, plus all_documents, the other computer-generated copy folder.
NON_TOPICAL = {"calendar", "sent_items", "sent", "notes_inbox", "discussion_threads", "_sent_mail", "sent_mail",
               "contacts", "deleted_items", "inbox", "all_documents"}
MIN_FOLDER = 3
MIN_TERM_COUNT = 3
K_SPLITS = 10
RBAR_MAX = 0.99
PAPER_METHODS = ("LMM", "GMM", "SVM-p", "SVM-RBF", "SVM-s")
EXTRA_METHODS = ("majority", "SVM-linear-tuned", "SVM-RBF-gamma1")


def load_user(path, user):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [r for r in map(json.loads, f) if r["user"] == user]


def select_folders(records):
    """Drop non-topical folders (by top-level name), flatten the rest, drop folders with fewer than 3 emails."""
    kept = [r for r in records if r["folder"].split("/")[0].lower() not in NON_TOPICAL]
    sizes = {}
    for r in kept:
        sizes[r["folder"]] = sizes.get(r["folder"], 0) + 1
    return [r for r in kept if sizes[r["folder"]] >= MIN_FOLDER]


def chronological_order(records):
    keys = [((r["date"] is None), r["date"] or 0.0, r["folder"], r["file"]) for r in records]
    return sorted(range(len(records)), key=keys.__getitem__)


def vectorize(texts):
    """Per-user dictionary: stop words removed, terms seen fewer than 3 times dropped, L2-normalized counts."""
    cv = CountVectorizer(lowercase=True, token_pattern=r"(?u)\b[a-z][a-z]+\b", stop_words=sorted(ENGLISH_STOP_WORDS))
    counts = cv.fit_transform(texts).tocsc()
    keep = np.flatnonzero(np.asarray(counts.sum(axis=0)).ravel() >= MIN_TERM_COUNT)
    return normalize(counts[:, keep].tocsr().astype(np.float64)), int(keep.size)


def rounds(n, k=K_SPLITS):
    """Train on splits 1..r, test on split r+1, over the time-sorted emails (Section 2.4.2)."""
    splits = np.array_split(np.arange(n), k)
    for r in range(1, k):
        yield np.concatenate(splits[:r]), splits[r]


def log_bessel_iv(v, x):
    """log I_v(x) by the uniform (Debye) asymptotic expansion with two correction terms; v is in the thousands here."""
    x = np.asarray(x, dtype=np.float64)
    z = x / v
    s = np.sqrt(1.0 + z * z)
    t = 1.0 / s
    eta = s + np.log(z / (1.0 + s))
    u1 = t * (3.0 - 5.0 * t * t) / 24.0
    u2 = t * t * (81.0 - 462.0 * t * t + 385.0 * t ** 4) / 1152.0
    return -0.5 * np.log(2.0 * np.pi * v) + v * eta - 0.5 * np.log(s) + np.log1p(u1 / v + u2 / v ** 2)


def log_cd(kappa, d):
    v = d / 2.0 - 1.0
    return v * np.log(kappa) - (d / 2.0) * np.log(2.0 * np.pi) - log_bessel_iv(v, kappa)


def _m_step(X, resp, d):
    nk = resp.sum(axis=0) + 1e-12
    r = np.asarray(X.T @ resp).T
    rn = np.linalg.norm(r, axis=1) + 1e-300
    mu = r / rn[:, None]
    rbar = np.clip(rn / nk, 1e-6, RBAR_MAX)
    kappa = (rbar * d - rbar ** 3) / (1.0 - rbar ** 2)
    return nk / nk.sum(), mu, kappa


def _log_joint(X, w, mu, kappa, d):
    return np.log(w)[None, :] + log_cd(kappa, d)[None, :] + np.asarray(X @ mu.T) * kappa[None, :]


def fit_langevin_mixture(X, m, rng, iters=50, tol=1e-7):
    """EM for a finite Langevin mixture (Algorithm 1) with spherical k-means initialization."""
    n, d = X.shape
    centers = X[rng.choice(n, m, replace=False)].toarray()
    for _ in range(10):
        lab = np.asarray(X @ centers.T).argmax(axis=1)
        for j in range(m):
            if np.any(lab == j):
                c = np.asarray(X[lab == j].sum(axis=0)).ravel()
                centers[j] = c / (np.linalg.norm(c) + 1e-300)
    resp = np.eye(m)[lab]
    prev = -np.inf
    for _ in range(iters):
        w, mu, kappa = _m_step(X, resp, d)
        lj = _log_joint(X, w, mu, kappa, d)
        ll_i = logsumexp(lj, axis=1)
        ll = float(ll_i.sum())
        resp = np.exp(lj - ll_i[:, None])
        if abs(ll - prev) <= tol * abs(ll):
            break
        prev = ll
    return w, mu, kappa, ll


def message_length(n, d, w, kappa, ll):
    """MML criterion of Section 2.2.1 with the complete-data Fisher information approximation."""
    m = len(w)
    log_h = gammaln(m)
    log_h += m * (gammaln(d / 2.0) - np.log(2.0) - (d / 2.0) * np.log(np.pi))
    log_h += np.sum(np.log(2.0) - betaln(d / 2.0, 0.5) + (d - 1) * np.log(kappa) - ((d + 1) / 2.0) * np.log1p(kappa ** 2))
    a = np.exp(log_bessel_iv(d / 2.0, kappa) - log_bessel_iv(d / 2.0 - 1.0, kappa))
    a_prime = np.maximum(1.0 - a ** 2 - (d - 1.0) / kappa * a, 1e-300)
    nk = n * w
    log_f = (m - 1) * np.log(n) - np.sum(np.log(w))
    log_f += np.sum((d - 1) * np.log(nk * kappa * a) + np.log(nk * a_prime))
    n_par = m * (d + 1) - 1
    return float(-log_h - ll + 0.5 * log_f + 0.5 * n_par * (1.0 - np.log(12.0)))


def component_candidates(n_c):
    return [m for m in (1, 2, 3) if m == 1 or n_c >= 10 * m]


class LangevinClassifier:
    """One Langevin mixture per folder, components chosen by MML (Algorithm 2), Bayes rule with folder priors."""

    def __init__(self, seed):
        self.seed = seed

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        self.classes_ = np.unique(y)
        self.models_, self.chosen_ = [], []
        for c in self.classes_:
            Xc = X[y == c]
            best = None
            for m in component_candidates(Xc.shape[0]):
                w, mu, kappa, ll = fit_langevin_mixture(Xc, m, rng)
                if m > 1 and np.any(w * Xc.shape[0] < 1.0):
                    continue
                ml = message_length(Xc.shape[0], X.shape[1], w, kappa, ll)
                if best is None or ml < best[0]:
                    best = (ml, w, mu, kappa)
            self.models_.append(best[1:])
            self.chosen_.append(len(best[1]))
        self.log_prior_ = np.log(np.array([np.mean(y == c) for c in self.classes_]))
        return self

    def predict(self, X):
        d = X.shape[1]
        scores = np.column_stack([logsumexp(_log_joint(X, w, mu, kappa, d), axis=1) for w, mu, kappa in self.models_])
        return self.classes_[np.argmax(scores + self.log_prior_[None, :], axis=1)]


class GaussianClassifier:
    """One diagonal Gaussian mixture per folder on a 100-dimension truncated SVD, components chosen by BIC."""

    def __init__(self, seed, dims=100):
        self.seed, self.dims = seed, dims

    def fit(self, X, y):
        self.svd_ = TruncatedSVD(n_components=min(self.dims, X.shape[0] - 1, X.shape[1] - 1), random_state=self.seed)
        Z = self.svd_.fit_transform(X)
        self.classes_ = np.unique(y)
        self.models_ = []
        for c in self.classes_:
            Zc = Z[y == c]
            if Zc.shape[0] < 2:
                self.models_.append(_SingleEmailGaussian(Zc[0]))
                continue
            fits = [GaussianMixture(m, covariance_type="diag", random_state=self.seed).fit(Zc)
                    for m in component_candidates(Zc.shape[0])]
            self.models_.append(min(fits, key=lambda g: g.bic(Zc)))
        self.log_prior_ = np.log(np.array([np.mean(y == c) for c in self.classes_]))
        return self

    def predict(self, X):
        Z = self.svd_.transform(X)
        scores = np.column_stack([g.score_samples(Z) for g in self.models_])
        return self.classes_[np.argmax(scores + self.log_prior_[None, :], axis=1)]


class _SingleEmailGaussian:
    """A folder with one training email: GaussianMixture needs two, so use its default variance floor (1e-6)."""

    def __init__(self, mean, var=1e-6):
        self.mean, self.var = mean, var

    def score_samples(self, Z):
        return -0.5 * (np.sum((Z - self.mean) ** 2, axis=1) / self.var + Z.shape[1] * np.log(2 * np.pi * self.var))


class MajorityClassifier:
    def fit(self, X, y):
        vals, cnt = np.unique(y, return_counts=True)
        self.label_ = vals[np.argmax(cnt)]
        return self

    def predict(self, X):
        return np.full(X.shape[0], self.label_)


def _holdout_choice(make, grid, X, y):
    """Pick a setting on the last 20 percent of the time-ordered training split, then refit on all of it."""
    cut = int(0.8 * X.shape[0])
    best, best_acc = grid[0], -1.0
    if cut >= 10 and len(np.unique(y[:cut])) >= 2:
        for g in grid:
            acc = float(np.mean(make(g).fit(X[:cut], y[:cut]).predict(X[cut:]) == y[cut:]))
            if acc > best_acc:
                best, best_acc = g, acc
    return make(best).fit(X, y), best


def build(method, seed):
    """Paper SVMs use libsvm defaults (C=1, gamma=1/n_features, degree 3, coef0 0), since the thesis gives none."""
    if method == "LMM":
        return LangevinClassifier(seed)
    if method == "GMM":
        return GaussianClassifier(seed)
    if method == "SVM-p":
        return SVC(kernel="poly", C=1.0, gamma="auto", degree=3, coef0=0.0, cache_size=500)
    if method == "SVM-RBF":
        return SVC(kernel="rbf", C=1.0, gamma="auto", cache_size=500)
    if method == "SVM-s":
        return SVC(kernel="sigmoid", C=1.0, gamma="auto", coef0=0.0, cache_size=500)
    if method == "majority":
        return MajorityClassifier()
    raise ValueError(method)


def fit_predict(method, seed, Xtr, ytr, Xte):
    if method == "SVM-linear-tuned":
        model, setting = _holdout_choice(lambda c: LinearSVC(C=c, max_iter=20000, random_state=seed),
                                         [0.01, 0.1, 1.0, 10.0], Xtr, ytr)
        return model.predict(Xte), {"C": setting}
    if method == "SVM-RBF-gamma1":
        model, setting = _holdout_choice(lambda c: SVC(kernel="rbf", C=c, gamma=1.0, cache_size=500),
                                         [1.0, 10.0, 100.0], Xtr, ytr)
        return model.predict(Xte), {"C": setting}
    model = build(method, seed).fit(Xtr, ytr)
    info = {"components": model.chosen_} if method == "LMM" else {}
    return model.predict(Xte), info


def kernel_spread(X, rng, sample=200):
    """Range of off-diagonal default-gamma kernel values on a training sample (the mechanism check)."""
    idx = rng.choice(X.shape[0], min(sample, X.shape[0]), replace=False)
    S = np.asarray((X[idx] @ X[idx].T).todense())
    gamma = 1.0 / X.shape[1]
    off = ~np.eye(len(idx), dtype=bool)
    sq = np.clip(np.diag(S)[:, None] + np.diag(S)[None, :] - 2 * S, 0, None)
    rbf = np.exp(-gamma * sq)[off]
    sig = np.tanh(gamma * S)[off]
    poly = ((gamma * S) ** 3)[off]
    return {"gamma": gamma, "rbf_min": float(rbf.min()), "rbf_max": float(rbf.max()),
            "sigmoid_max_abs": float(np.abs(sig).max()), "poly_max_abs": float(np.abs(poly).max())}
