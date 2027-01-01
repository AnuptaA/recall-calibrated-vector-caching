#!/usr/bin/env python3
"""Fetch the evaluation datasets, one mode per dataset.

Run it through scripts/fetch_data.sh. Datasets:
  --spacev    SPACEV base vectors and Aker's request streams (Zipf 0.3, 0.6, 0.99), Hugging Face sjoon-oh/aker
  --triviaqa  TriviaQA request vectors (Zipf 0.6 and 0.99) re-embedded with SPHERE's DPR query encoder
              (inner-product form), from the data folder
  --sphere    SPHERE base (Hugging Face sphere-10m.npy), then the inner-product corpus built from it; its M
              must equal build_sphere_ip.SPHERE_M
  --medrag    MedRAG 100K request vectors, Zipf draw and rewordings (data folder); the request texts are
              rebuilt from the draw and the rewordings. The corpus is built by datasets/medrag
  --laion     LAION request vectors, row list and request texts (data folder). The corpus shards are built
              by scripts/laion_subset.py
  --all       every dataset above except LAION
  --list      print what each mode would fetch (no network)
  --dry-run   print the actions and the space check without downloading

The data folder is given by RECAL_DRIVE_DATA (DRIVE_VARS), a Drive folder link or ID, also read from
<root>/.env.local when present; the environment wins. Files already in place are kept and need no Drive access.
A missing variable stops the run before any listing or download, and so does a file missing from the folder
listing. Free space is checked before every download.
"""

import os
import re
import json
import shutil
import subprocess
import sys
import time
import argparse
from dataclasses import dataclass
from pathlib import Path

HF_BASE = "https://huggingface.co/datasets/sjoon-oh/aker/resolve/main"
ZIPF = ("0.3", "0.6", "0.99")
MIN_FREE_GB = 10
NPY_HEADER = 128

DRIVE_VARS = {"data": "RECAL_DRIVE_DATA"}
ENV_FILE = ".env.local"
RETRIES = 3
QUOTA_MARKERS = ("too many users", "many accesses", "quota")
TRIVIAQA_ZIPF = ("0.6", "0.99")
TRIVIAQA_COUNTS = {"0.6": 99_990, "0.99": 99_907}


@dataclass(frozen=True)
class Item:
    source: str
    name: str
    dest: str
    size: int | None = None
    folder: str | None = None


def npy_size(rows: int, dim: int, itemsize: int) -> int:
    return rows * dim * itemsize + NPY_HEADER


def spacev_items() -> list[Item]:
    items = [Item("hf", "spacev-10m.npy", "datasets/aker/spacev-10m.npy", npy_size(10_000_000, 100, 1))]
    for zipf in ZIPF:
        name = f"spacev-sim-100k-{zipf}.npy"
        items.append(Item("hf", name, f"datasets/aker/{name}", npy_size(100_000, 100, 1)))
    return items


def triviaqa_items() -> list[Item]:
    return [Item("drive", f"triviaqa-ip-sim-100k-{z}.npy", f"datasets/aker/triviaqa-ip-sim-100k-{z}.npy",
                 npy_size(TRIVIAQA_COUNTS[z], 769, 4), "data") for z in TRIVIAQA_ZIPF]


def sphere_items() -> list[Item]:
    return [Item("hf", "sphere-10m.npy", "datasets/aker/sphere-10m.npy", 61_440_000_128)]


MEDRAG_FILES = {
    "medrag-ip_100k-requests.npy": "datasets/aker/medrag-ip_100k-requests.npy",
    "zipf_draw_100k.json": "datasets/medrag/zipf_draw_100k.json",
    "paraphrases_100k.json": "datasets/medrag/paraphrases_100k.json",
}
MEDRAG_REQUESTS_JSON = "datasets/medrag/requests_100k.json"
SIZES = {"medrag-ip_100k-requests.npy": npy_size(100_000, 769, 4)}


LAION_SHARDS = 100
LAION_ROWS = 9_646_707
LAION_REQUESTS = 100_000
LAION_FILES = {
    "rc-diffusiondb-requests.npy": "datasets/aker/rc-diffusiondb-requests.npy",
    "row_to_passage_id.npy": "datasets/laion/row_to_passage_id.npy",
    "requests.json": "datasets/realcand/diffusiondb/requests.json",
}
SIZES.update({"rc-diffusiondb-requests.npy": npy_size(LAION_REQUESTS, 512, 4),
              "row_to_passage_id.npy": npy_size(LAION_ROWS, 1, 8)})


def laion_shard_name(index: int) -> str:
    return f"shard_{index:03d}.npz"


def drive_items(files: dict) -> list[Item]:
    return [Item("drive", name, dest, SIZES.get(name), "data") for name, dest in files.items()]


MODES = ("spacev", "triviaqa", "sphere", "medrag", "laion")


def items_for(mode: str) -> list[Item]:
    if mode == "medrag":
        return drive_items(MEDRAG_FILES)
    if mode == "laion":
        return drive_items(LAION_FILES)
    return {"spacev": spacev_items, "triviaqa": triviaqa_items, "sphere": sphere_items}[mode]()


def find_entry(item: Item, listing: dict) -> dict | None:
    return next((e for e in listing.get(item.folder, []) if e["path"] == item.name), None)


def action_for(dest: Path, expected: int | None, force: bool) -> str:
    if not dest.exists():
        return "download"
    if force:
        return "replace"
    if expected is not None and dest.resolve().stat().st_size != expected:
        return "replace"
    return "keep"


def needed_folders(modes: list[str], root: Path | None = None, force: bool = False) -> list[str]:
    """Drive folders to list: those holding a file that is not in place yet (all of them with force)."""
    return sorted({i.folder for m in modes for i in items_for(m) if i.source == "drive"
                   and (force or root is None or not (root / i.dest).exists())})


def build_actions(modes: list[str], root: Path, listing: dict, force: bool) -> list[dict]:
    actions = []
    for mode in modes:
        for item in items_for(mode):
            entry, size = None, item.size
            if item.source == "drive":
                entry = find_entry(item, listing)
                if entry is None:
                    placed = not force and (root / item.dest).exists()
                    actions.append({"mode": mode, "item": item, "action": "keep" if placed else "missing",
                                    "size": size})
                    continue
                size = entry.get("size") or size
            actions.append({"mode": mode, "item": item, "entry": entry, "size": size,
                            "action": action_for(root / item.dest, size, force)})
    return actions


def missing_message(actions: list[dict]) -> str:
    lines = [f"  {a['item'].name} is not in the {a['item'].folder} folder ({DRIVE_VARS[a['item'].folder]})"
             for a in actions if a["action"] == "missing"]
    return "expected files are missing from their Drive folders, nothing was downloaded:\n" + "\n".join(lines)


def total_needed(actions: list[dict]) -> int:
    return sum(a["size"] or 0 for a in actions if a["action"] in ("download", "replace"))


def space_ok(need: int, free: int, floor_gb: float = MIN_FREE_GB) -> bool:
    return free - need >= floor_gb * 2**30


def folder_id(value: str) -> str:
    """Folder ID from a Drive folder link, or the value itself when it is already an ID."""
    match = re.search(r"/folders/([\w-]+)", value)
    return match.group(1) if match else value.strip()


def load_env_file(path: Path) -> dict[str, str]:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.removeprefix("export ").split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def drive_env(root: Path) -> dict[str, str]:
    return {**load_env_file(root / ENV_FILE), **os.environ}


def missing_variables(folders: list[str], env: dict[str, str]) -> list[str]:
    return [DRIVE_VARS[f] for f in folders if not env.get(DRIVE_VARS[f], "").strip()]


def print_variable_status(folders: list[str], env: dict[str, str]) -> None:
    for name in folders:
        var = DRIVE_VARS[name]
        print(f"{var} {'set' if var not in missing_variables([name], env) else 'missing'}")


def import_gdown():
    try:
        import gdown
    except ImportError:
        raise SystemExit("gdown is not installed in this Python (pip install gdown, or run through scripts/fetch_data.sh "
                         "with .venv-core)")
    return gdown


def with_retries(call, what: str, attempts: int = RETRIES, pause: float = 10.0):
    """Run a Drive call; retry transient errors, stop at once with a clear message on a quota limit."""
    for attempt in range(1, attempts + 1):
        try:
            return call()
        except SystemExit:
            raise
        except Exception as exc:
            text = str(exc)
            if any(m in text.lower() for m in QUOTA_MARKERS):
                raise SystemExit(f"Google Drive refused {what}: quota or access limit ({text.strip()[:200]}). Try again "
                                 f"later, or ask the owner for a copy of the file")
            if attempt == attempts:
                raise SystemExit(f"{what} failed after {attempts} attempts: {text.strip()[:300]}")
            print(f"{what}: attempt {attempt} failed ({text.strip()[:120]}), retrying")
            time.sleep(pause * attempt)


def list_drive(folder_id: str) -> list[dict]:
    gdown = import_gdown()
    files = with_retries(lambda: gdown.download_folder(id=folder_id, skip_download=True, quiet=True, use_cookies=False),
                         "listing a Drive folder")
    if files is None:
        raise SystemExit("Drive returned no listing (is the folder shared with 'anyone with the link'?)")
    return [{"path": f.path, "id": f.id, "size": getattr(f, "size", None)} for f in files]


def place(staged: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink() or dest.exists():
        dest.unlink()
    shutil.move(str(staged), str(dest))


def download_item(action: dict, root: Path, staging: Path) -> None:
    item = action["item"]
    dest = root / item.dest
    if item.source == "hf":
        from workloads.q1.datasets import common
        dest.parent.mkdir(parents=True, exist_ok=True)
        common.download_file(f"{HF_BASE}/{item.name}", dest)
        return
    gdown = import_gdown()
    staging.mkdir(parents=True, exist_ok=True)
    target = staging / Path(item.dest).name
    what = f"downloading {item.name}"
    with_retries(lambda: gdown.download(id=action["entry"]["id"], output=str(target), quiet=False, resume=True), what)
    if not target.exists():
        raise SystemExit(f"{what}: Drive gave no file (quota or sharing problem); partial data stays in {staging}")
    expected = action["entry"].get("size")    # the listing's size only; computed sizes are estimates
    if expected is not None and target.stat().st_size != expected:
        raise SystemExit(f"{what}: got {target.stat().st_size} bytes, expected {expected}; the file is kept in {staging}, "
                         f"rerun to resume")
    place(target, dest)


def print_actions(actions: list[dict]) -> None:
    for a in actions:
        item = a["item"]
        size = a["size"] if a["size"] is not None else "?"
        print(f"{a['action']:9s} {a['mode']:9s} {item.source:5s} {item.name} -> {item.dest} ({size} bytes)")


def print_listing(env: dict[str, str]) -> None:
    for mode in MODES:
        for item in items_for(mode):
            where = item.folder or "hf"
            print(f"{mode:9s} {where:11s} {item.name} -> {item.dest}")
    print_variable_status(list(DRIVE_VARS), env)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for mode in MODES + ("all", "list"):
        parser.add_argument(f"--{mode}", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--staging", type=Path, default=Path("datasets/.drive_staging"))
    parser.add_argument("--listing", type=Path, help="JSON {folder: [{path, id, size}]} instead of asking Drive")
    return parser.parse_args(argv)


def selected_modes(args: argparse.Namespace) -> list[str]:
    return [m for m in MODES if m != "laion"] if args.all else [m for m in MODES if getattr(args, m)]


def run_post_steps(modes: list[str], root: Path) -> None:
    """The inner-product SPHERE corpus is built from the downloaded base (cluster only); the MedRAG request
    texts are rebuilt from the draw and the rewordings."""
    if "sphere" in modes and not (root / "datasets/aker/sphere-ip-10m.npy").exists():
        from scripts import build_sphere_ip
        build_sphere_ip.build_from_files(root / "datasets/aker/sphere-10m.npy",
                                         root / "datasets/aker/sphere-ip-10m.npy")
    if "medrag" in modes and not (root / MEDRAG_REQUESTS_JSON).exists():
        subprocess.run([sys.executable, str(root / "datasets/medrag/rebuild_requests.py"),
                        "--draw", str(root / MEDRAG_FILES["zipf_draw_100k.json"]),
                        "--paraphrases", str(root / MEDRAG_FILES["paraphrases_100k.json"]),
                        "--out", str(root / MEDRAG_REQUESTS_JSON)], check=True)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    env = drive_env(args.root)
    if args.list:
        print_listing(env)
        return 0
    modes = selected_modes(args)
    if not modes:
        print("choose a dataset (--spacev --triviaqa --sphere --medrag --laion) or --all")
        return 2
    folders = needed_folders(modes, args.root, args.force)
    if args.listing:
        listing = json.loads(args.listing.read_text())
    else:
        if args.dry_run:
            print_variable_status(folders, env)
        missing = missing_variables(folders, env)
        if missing:
            print("set these environment variables (or put them in .env.local): " + ", ".join(missing))
            return 4
        listing = {name: list_drive(folder_id(env[DRIVE_VARS[name]])) for name in folders}
    actions = build_actions(modes, args.root, listing, args.force)
    print_actions(actions)
    if any(a["action"] == "missing" for a in actions):
        print(missing_message(actions))
        return 3
    if args.dry_run:
        free = shutil.disk_usage(args.root).free
        ok = space_ok(total_needed(actions), free)
        print(f"needs {total_needed(actions)} bytes, free {free}, "
              f"{'enough' if ok else 'NOT enough'} with a {MIN_FREE_GB} GB floor")
        return 0
    args.staging.mkdir(parents=True, exist_ok=True)
    for a in actions:
        if a["action"] not in ("download", "replace"):
            continue
        free = shutil.disk_usage(args.root).free
        if not space_ok(a["size"] or 0, free):
            print(f"refusing {a['item'].name}: fewer than {MIN_FREE_GB} GB would remain free")
            return 2
        download_item(a, args.root, args.staging)
    shutil.rmtree(args.staging, ignore_errors=True)
    run_post_steps(modes, args.root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
