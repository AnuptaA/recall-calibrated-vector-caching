#!/usr/bin/env python3
"""Rebuild the LAION-10M corpus shards from LAION-400M's released image embeddings (parts 0 to 9).

The ten parts hold 9,646,707 rows in total, none dropped. Passage id g is row g of the parts concatenated in order.
The corpus row order and the shard split follow row_to_passage_id.npy (row list); the shards are checked against
datasets/laion_shard_sha256.csv (SHA-256 of each shard's float16 embedding bytes).

  python -m scripts.laion_subset download --dir datasets/laion/raw
  python -m scripts.laion_subset build --raw datasets/laion/raw --row-list row_to_passage_id.npy \\
      --out datasets/laion/shards

Release: https://deploy.laion.ai/8f83b608504d46bb81708ec86e912220/embeddings/img_emb/ (LAION-400M, CC BY 4.0).
"""

import argparse
import csv
import hashlib
import urllib.request
from pathlib import Path

import numpy as np

BASE_URL = "https://deploy.laion.ai/8f83b608504d46bb81708ec86e912220/embeddings/img_emb"
PARTS = 10
TOTAL_ROWS = 9_646_707
CHECKSUMS = Path(__file__).resolve().parent.parent / "datasets" / "laion_shard_sha256.csv"


def part_name(index: int) -> str:
    return f"img_emb_{index}.npy"


def download(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for i in range(PARTS):
        target = directory / part_name(i)
        if not target.exists():
            urllib.request.urlretrieve(f"{BASE_URL}/{part_name(i)}", target)


def expected_hashes(path: Path = CHECKSUMS) -> list[tuple[int, str]]:
    with open(path, newline="") as f:
        return [(int(r["rows"]), r["sha256_embeddings_bytes"]) for r in csv.DictReader(f)]


def load_parts(directory: Path) -> tuple[list[np.ndarray], np.ndarray]:
    parts = [np.load(directory / part_name(i), mmap_mode="r") for i in range(PARTS)]
    offsets = np.concatenate([[0], np.cumsum([len(p) for p in parts])])
    if offsets[-1] != TOTAL_ROWS:
        raise ValueError(f"parts hold {offsets[-1]} rows, expected {TOTAL_ROWS}")
    return parts, offsets


def gather(parts: list[np.ndarray], offsets: np.ndarray, ids: np.ndarray) -> np.ndarray:
    out = np.empty((len(ids), parts[0].shape[1]), dtype=parts[0].dtype)
    which = np.searchsorted(offsets, ids, side="right") - 1
    for p, part in enumerate(parts):
        mask = which == p
        if mask.any():
            out[mask] = part[ids[mask] - offsets[p]]
    return out


def build(raw: Path, row_list: Path, out: Path, checksums: list[tuple[int, str]]) -> list[int]:
    parts, offsets = load_parts(raw)
    rows = np.load(row_list)
    if len(rows) != TOTAL_ROWS:
        raise ValueError(f"row list has {len(rows)} rows, expected {TOTAL_ROWS}")
    out.mkdir(parents=True, exist_ok=True)
    mismatched = []
    start = 0
    for shard, (count, expected) in enumerate(checksums):
        ids = rows[start:start + count]
        start += count
        embeddings = gather(parts, offsets, ids)
        digest = hashlib.sha256(np.ascontiguousarray(embeddings).tobytes()).hexdigest()
        if digest != expected:
            mismatched.append(shard)
        np.savez(out / f"shard_{shard:03d}.npz", passage_ids=ids, embeddings=embeddings)
    return mismatched


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    d = sub.add_parser("download")
    d.add_argument("--dir", type=Path, required=True)
    b = sub.add_parser("build")
    b.add_argument("--raw", type=Path, required=True)
    b.add_argument("--row-list", type=Path, required=True)
    b.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.command == "download":
        download(args.dir)
        return
    mismatched = build(args.raw, args.row_list, args.out, expected_hashes())
    if mismatched:
        raise SystemExit(f"checksum mismatch in shards {mismatched}")
    print(f"all {len(expected_hashes())} shards match")


if __name__ == "__main__":
    main()
