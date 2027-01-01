import hashlib

import numpy as np

from scripts import laion_subset


def test_build_orders_rows_by_the_row_list(tmp_path, monkeypatch):
    rng = np.random.default_rng(0)
    sizes = [5, 3, 4]
    raw = tmp_path / "raw"
    raw.mkdir()
    full = rng.normal(size=(sum(sizes), 4)).astype(np.float16)
    start = 0
    for i, size in enumerate(sizes):
        np.save(raw / laion_subset.part_name(i), full[start:start + size])
        start += size
    rows = rng.permutation(sum(sizes)).astype(np.int64)
    row_list = tmp_path / "rows.npy"
    np.save(row_list, rows)
    checksums = []
    for lo, hi in ((0, 7), (7, 12)):
        digest = hashlib.sha256(np.ascontiguousarray(full[rows[lo:hi]]).tobytes()).hexdigest()
        checksums.append((hi - lo, digest))
    monkeypatch.setattr(laion_subset, "PARTS", len(sizes))
    monkeypatch.setattr(laion_subset, "TOTAL_ROWS", sum(sizes))
    out = tmp_path / "shards"
    assert laion_subset.build(raw, row_list, out, checksums) == []
    with np.load(out / "shard_001.npz") as shard:
        assert np.array_equal(shard["passage_ids"], rows[7:12])
        assert np.array_equal(shard["embeddings"], full[rows[7:12]])
    bad = [(7, "0" * 64), checksums[1]]
    assert laion_subset.build(raw, row_list, out, bad) == [0]
