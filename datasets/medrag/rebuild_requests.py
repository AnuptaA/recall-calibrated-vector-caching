#!/usr/bin/env python3
"""Rebuild requests_100k.json from zipf_draw_100k.json and paraphrases_100k.json.

  python datasets/medrag/rebuild_requests.py --draw zipf_draw_100k.json --paraphrases paraphrases_100k.json \\
      --out requests_100k.json
"""

import argparse
import json
from pathlib import Path

import numpy as np


def rebuild(draw: dict, paraphrases: dict) -> dict:
    rng = np.random.default_rng(draw["seed"] + 1)
    shuffled = {int(k): list(v) for k, v in paraphrases.items()}
    for key in shuffled:
        rng.shuffle(shuffled[key])
    used = {key: 0 for key in shuffled}
    texts = []
    for question in draw["seq"]:
        texts.append(shuffled[question][used[question]])
        used[question] += 1
    return {"texts": texts, "question": draw["seq"]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--draw", type=Path, required=True)
    ap.add_argument("--paraphrases", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    draw = json.loads(args.draw.read_text())
    paraphrases = json.loads(args.paraphrases.read_text())
    args.out.write_text(json.dumps(rebuild(draw, paraphrases)))


if __name__ == "__main__":
    main()
