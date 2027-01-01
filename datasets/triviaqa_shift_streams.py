#!/usr/bin/env python3
"""Rebuild the request streams of the TriviaQA 0.6 prep from the stored cluster labels.

k-means does not return the same clusters on a rerun, so the shift streams of this prep are built from the stored
labels (datasets/triviaqa_shift_clusters.npy) instead of a new k-means. Writes q.npy, clusters.npy and streams.npz.

  python datasets/triviaqa_shift_streams.py --requests triviaqa-ip-sim-100k-0.6.npy --out <prep folder>
"""

import argparse
import hashlib
from pathlib import Path

import numpy as np

from simulations.approximate_hits import online_prepare

CLUSTERS = Path(__file__).resolve().parent / "triviaqa_shift_clusters.npy"
CLUSTERS_SHA256 = "49766d84dcbdf606fba85fdfc30768da967f4583f91def1ced815c2c6d61bb57"
SEED = 42


def build_streams(requests: np.ndarray, labels: np.ndarray, out: Path) -> None:
    unique, inverse = np.unique(requests, axis=0, return_inverse=True)
    if len(labels) != len(unique):
        raise ValueError(f"{len(labels)} labels for {len(unique)} distinct queries")
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "q.npy", unique.astype(np.float32))
    np.save(out / "clusters.npy", labels)
    online_prepare.write_streams(out, labels, inverse.reshape(-1).astype(np.int64), np.random.default_rng(SEED), None)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--clusters", type=Path, default=CLUSTERS)
    args = ap.parse_args()
    if args.clusters == CLUSTERS and hashlib.sha256(CLUSTERS.read_bytes()).hexdigest() != CLUSTERS_SHA256:
        raise SystemExit(f"{CLUSTERS} does not match its recorded SHA-256")
    build_streams(np.load(args.requests), np.load(args.clusters), args.out)


if __name__ == "__main__":
    main()
