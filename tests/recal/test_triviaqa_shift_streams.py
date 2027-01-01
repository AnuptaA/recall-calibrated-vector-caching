import hashlib

import numpy as np

from datasets import triviaqa_shift_streams as tss
from simulations.approximate_hits import online_prepare


def test_streams_follow_the_given_labels(tmp_path):
    rng = np.random.default_rng(0)
    queries = rng.normal(size=(400, 8)).astype(np.float32)
    requests = queries[rng.integers(0, 400, size=4000)]
    unique = np.unique(requests, axis=0)
    labels = np.arange(len(unique)) % 20
    tss.build_streams(requests, labels, tmp_path / "a")
    _, inverse = np.unique(requests, axis=0, return_inverse=True)
    (tmp_path / "b").mkdir()
    online_prepare.write_streams(tmp_path / "b", labels, inverse.reshape(-1).astype(np.int64),
                                 np.random.default_rng(tss.SEED), None)
    a, b = np.load(tmp_path / "a" / "streams.npz"), np.load(tmp_path / "b" / "streams.npz")
    assert a.files == b.files
    assert all(np.array_equal(a[k], b[k]) for k in a.files)


def test_stored_labels_match_their_checksum():
    assert hashlib.sha256(tss.CLUSTERS.read_bytes()).hexdigest() == tss.CLUSTERS_SHA256
