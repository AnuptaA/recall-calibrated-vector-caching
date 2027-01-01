#!/usr/bin/env python3
"""LAION-prompts: verify the fetched files and build the float32 corpus file from the float16 shards.

  python -m scripts.laion_data verify [--dir datasets/laion] [--aker-dir datasets/aker]
  python -m scripts.laion_data build [--dir datasets/laion] [--out datasets/aker/rc-laion-10m.npy]
  python -m scripts.laion_data check-truth [--prep results/online/rc-diffusiondb]

Corpus row r is the r-th vector of shard_000.npz ... shard_099.npz concatenated in order. Shards are read one at a
time and written into a memory-mapped output, so the corpus is never held in memory.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from scripts import data_fetch
from scripts.verify_data import sha256

DIM = 512
TOP_DEPTH = 128
NORM_TOL = 1e-2
SAMPLE = 2000
REQUESTS_FILE = "rc-diffusiondb-requests.npy"
ID_KEY = "passage_ids"
VECTOR_KEY = "embeddings"


def shard_paths(directory: Path) -> list[Path]:
    return [directory / "shards" / data_fetch.laion_shard_name(i) for i in range(data_fetch.LAION_SHARDS)]


def shard_array(path: Path, key: str) -> np.ndarray:
    with np.load(path) as shard:
        if key not in shard.files:
            raise KeyError(f"{path.name} has no '{key}' array (keys: {shard.files})")
        return shard[key]


def shard_ids(path: Path) -> np.ndarray:
    return shard_array(path, ID_KEY)


def shard_vectors(path: Path) -> np.ndarray:
    return shard_array(path, VECTOR_KEY)


def shard_rows(paths: list[Path]) -> list[int]:
    return [len(shard_ids(p)) for p in paths]


def check_requests(aker_dir: Path) -> list[str]:
    requests = np.load(aker_dir / REQUESTS_FILE, mmap_mode="r")
    if requests.shape != (data_fetch.LAION_REQUESTS, DIM):
        return [f"requests are {requests.shape}, expected {(data_fetch.LAION_REQUESTS, DIM)}"]
    sample = np.sort(np.random.default_rng(0).choice(len(requests), min(SAMPLE, len(requests)), replace=False))
    norms = np.linalg.norm(np.asarray(requests[sample]), axis=1)
    if np.abs(norms - 1).max() > 1e-4:
        return [f"request norms are not 1 (max deviation {np.abs(norms - 1).max():.2e})"]
    return []


def check_corpus(directory: Path) -> list[str]:
    paths = shard_paths(directory)
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        return [f"missing {len(missing)} shards, first {missing[0]}"]
    problems = []
    rows = shard_rows(paths)
    if sum(rows) != data_fetch.LAION_ROWS:
        problems.append(f"shards hold {sum(rows)} rows, expected {data_fetch.LAION_ROWS}")
    mapping = np.load(directory / "row_to_passage_id.npy", mmap_mode="r")
    if len(mapping) != sum(rows):
        return problems + [f"row_to_passage_id has {len(mapping)} entries, shards hold {sum(rows)}"]
    start = 0
    for path, count in zip(paths, rows):
        if not np.array_equal(shard_ids(path), np.asarray(mapping[start:start + count])):
            problems.append(f"{path.name}: passage ids differ from row_to_passage_id rows {start}..{start + count}")
        start += count
    for path in (paths[0], paths[-1]):
        vectors = shard_vectors(path)
        norms = np.linalg.norm(vectors[:SAMPLE].astype(np.float32), axis=1)
        if vectors.shape[1] != DIM or np.abs(norms - 1).max() > NORM_TOL:
            problems.append(f"{path.name}: dimension {vectors.shape[1]} or norms off (max deviation "
                            f"{np.abs(norms - 1).max():.2e})")
    return problems


def verify(directory: Path, aker_dir: Path) -> int:
    needed = [aker_dir / REQUESTS_FILE, directory / "row_to_passage_id.npy"]
    missing = [str(path) for path in needed if not path.exists()]
    if missing:
        print("PROBLEM: missing " + ", ".join(missing))
        return 1
    problems = check_requests(aker_dir)
    if (directory / "shards").exists():
        problems += check_corpus(directory)
    else:
        mapping = np.load(directory / "row_to_passage_id.npy", mmap_mode="r")
        if len(mapping) != data_fetch.LAION_ROWS:
            problems.append(f"row_to_passage_id has {len(mapping)} entries, expected {data_fetch.LAION_ROWS}")
        print("no shards yet (scripts/laion_subset.py builds them); corpus checks skipped")
    for problem in problems:
        print("PROBLEM:", problem)
    if not problems:
        print(f"laion: {data_fetch.LAION_REQUESTS} requests, row list of {data_fetch.LAION_ROWS} rows, consistent")
    return 1 if problems else 0


def build_base(directory: Path, out: Path) -> dict:
    paths = shard_paths(directory)
    rows = shard_rows(paths)
    total = sum(rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    target = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.float32, shape=(total, DIM))
    start = 0
    for path, count in zip(paths, rows):
        vectors = shard_vectors(path)
        if vectors.shape != (count, DIM):
            raise ValueError(f"{path.name}: vectors are {vectors.shape}, expected {(count, DIM)}")
        target[start:start + count] = vectors.astype(np.float32)
        start += count
    target.flush()
    del target
    tmp.replace(out)
    info = {"rows": total, "dim": DIM, "dtype": "float32", "shards": len(paths), "sha256": sha256(out)}
    out.with_suffix(".json").write_text(json.dumps(info, indent=1) + "\n")
    return info


def link_inputs(base: Path) -> None:
    """The float32 copy that loaders memory-map."""
    f32 = base.with_name(base.stem + "-f32.npy")
    if f32.is_symlink() or f32.exists():
        f32.unlink()
    f32.symlink_to(base.resolve())


def check_truth(prep: Path, directory: Path, count: int = 200, min_overlap: float = 0.98) -> list[str]:
    """Compare the prep's exact top-500 with the shipped top-128 for a sample of queries (matched by vector).
    Skipped when q.npy and top128.npy are not in the data folder."""
    if not (directory / "q.npy").exists() or not (directory / "top128.npy").exists():
        print(f"no q.npy and top128.npy in {directory}: top-128 spot check skipped")
        return []
    shipped = np.load(directory / "q.npy", mmap_mode="r")
    shipped_top = np.load(directory / "top128.npy", mmap_mode="r")
    queries = np.load(prep / "q.npy", mmap_mode="r")
    top = np.load(prep / "top500.npy", mmap_mode="r")
    row_of = {np.asarray(shipped[i]).tobytes(): i for i in range(len(shipped))}
    sample = np.sort(np.random.default_rng(0).choice(len(queries), min(count, len(queries)), replace=False))
    overlaps = []
    for i in sample:
        j = row_of.get(np.asarray(queries[i], dtype=np.float32).tobytes())
        if j is None:
            return [f"prep query {i} is not in the shipped q.npy"]
        mine, theirs = set(np.asarray(top[i][:TOP_DEPTH]).tolist()), set(np.asarray(shipped_top[j]).tolist())
        overlaps.append(len(mine & theirs) / TOP_DEPTH)
    mean = float(np.mean(overlaps))
    print(f"top-128 spot check: {len(sample)} queries, mean overlap {mean:.4f}, minimum {min(overlaps):.3f}")
    return [] if min(overlaps) >= min_overlap else [f"top-128 overlap below {min_overlap} for some queries"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("verify", "build", "check-truth"))
    parser.add_argument("--dir", type=Path, default=Path("datasets/laion"))
    parser.add_argument("--aker-dir", type=Path, default=Path("datasets/aker"))
    parser.add_argument("--out", type=Path, default=Path("datasets/aker/rc-laion-10m.npy"))
    parser.add_argument("--prep", type=Path, default=Path("results/online/rc-diffusiondb"))
    args = parser.parse_args(argv)
    if args.command == "verify":
        return verify(args.dir, args.aker_dir)
    if args.command == "check-truth":
        problems = check_truth(args.prep, args.dir)
        for problem in problems:
            print("PROBLEM:", problem)
        return 1 if problems else 0
    existing = args.out.with_suffix(".json")
    if args.out.exists() and existing.exists():
        info = json.loads(existing.read_text())
        if info["rows"] == data_fetch.LAION_ROWS:
            print(f"{args.out} already built ({info['rows']} rows, sha256 {info['sha256'][:12]})")
            link_inputs(args.out)
            return 0
    print(build_base(args.dir, args.out))
    link_inputs(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
