# ReCal: recall-calibrated vector caching

ReCal is a result cache for top-K vector search. It calibrates a threshold so that, on stable workloads, the mean recall
of its hits is at least a target T (default 0.9) with probability 1 - delta (default 0.95), and under any workload or
data shift its long-run mean recall over all queries is at least T. It sits in front of any search backend (DiskANN,
pgvector, LanceDB, an exact scan) and needs no tuning to meet its recall target. It has two tiers: an exact-repeat table
and a main cache of balls (the K' nearest vectors of a past query) and shells (samples from the rest of the top-R list
that point to the backend's PQ codes). The repository holds the cache, the simulator and the run scripts of the paper's
evaluation, the baselines (Aker, Proximity+, QVCache) and the scripts that draw every figure and table of the paper.
ReCal as evaluated in the paper is `simulations/approximate_hits/online_sim.py` with `--preset final-v6`; `recal/` holds
a different cache design that the paper does not evaluate.

## Contents

| Path | Contents |
|---|---|
| `recal/` | A different cache design (4-bit shell codes, a mini cache, rebuilds), not used for the paper's results: C++ core (`recal/core/`), serving loop (`system.py`), policy, construction, updates, experiment cells (`sim.py`, `cells.py`), analysis. Its `prepare.py` prepares the datasets. See `recal/README.md` |
| `simulations/approximate_hits/` | ReCal as evaluated in the paper (`online_sim.py --preset final-v6`, C++ core in `cachecore/`), the baselines, backends (DiskANN, pgvector, LanceDB), timing and replay scripts, dataset preparation. See its `README.md` and `DESIGN.md` |
| `scripts/rounds/` | One run folder per set of runs of the paper's evaluation (`jobs.py` and one script per dataset), and the runner (`run.py`, `common.py`). The folders hold the job lists of the runs; the folder name `rounds` is historical. See `scripts/rounds/README.md` |
| `scripts/` | Data fetch and verify, prepare pipeline, local checks |
| `datasets/` | Workload builders (MedRAG, LAION prompts) and the data manifest (`datasets/MANIFEST.md`) |
| `harness/`, `workloads/` | Builds indexes, answer tables and request streams for the workloads |
| `paper_figures/` | Scripts, data snapshots and CSVs that draw every figure and table of the paper |
| `pinned_code/` | Patches that turn this tree into the other source states that runs used (v13, two groups of commits, seven pinned commits), and the list of pinned runs |
| `third_party/`, `third_party_patches/` | Vendored Aker with local patches, patch for a deterministic QVCache build |
| `tests/` | Tests (`tests/recal`, `tests/approximate_hits`, `tests/harness`, others) |

## ReCal's configuration in the paper

The paper's ReCal runs use the preset `final-v6` (`--preset final-v6`; `online_sim.py` defaults to `final`), or the same
options written out. Its constants are in `simulations/approximate_hits/presets.py`, lines 5 to 59: `FINAL_V6` is `V9`
with the changes of `FINAL` and two more options. Ablations and sweeps change only what they study.

Three options are set per workload, outside the preset. The length R of the list fetched on a miss and the largest ball
(`max_ball_k`) follow `simulations/approximate_hits/deep_rule.py`, lines 7 to 18: with DiskANN, R = min(250, L), where L
is DiskANN's tuned search list, and the largest ball is the largest menu size below R. With LanceDB and the exact
backend, R = 100 and the largest ball is 50. The cache's own search list (`core_ef1`) is chosen per workload and cache
size by `simulations/approximate_hits/tune_core.py`.

| Workload (DiskANN, 10M; MedRAG 23.9M) | R | Largest ball |
|---|---|---|
| TriviaQA 0.6 / 0.99, LAION | 250 | 200 |
| SPACEV 0.6, MedRAG | 128 | 100 |
| SPACEV 0.99 | 100 | 50 |

The scaling runs (Fig. 8) apply the same rule to each database size's own search list.

## Setup

The C++ cores need Python 3.11, numpy, scipy, hnswlib, scikit-learn, pybind11 and a C++17 compiler.

```sh
python3.11 -m venv .venv-core
.venv-core/bin/pip install -r envs/core.txt
sh simulations/approximate_hits/cachecore/build.sh   # the paper's ReCal (PY=... selects another interpreter)
sh recal/core/build.sh                    # the design in recal/: builds recal/core/_recal_core*.so
PYTHONPATH=. .venv-core/bin/python -m pytest tests/recal tests/approximate_hits tests/harness
```

Other environments are described in `envs/README.md`: `envs/ann.txt` (real Aker, DiskANN, throughput), `envs/prep.txt`
(data preparation, embeddings) and `envs/harness.txt`. The figure and table scripts need only numpy and matplotlib.

Two tests fail: `tests/approximate_hits/test_exact_topk.py::test_workers_match_serial` (macOS) and
`tests/workloads/q1/test_shifts.py::test_kmeans_recovers_separated_clusters_and_assigns_nearest` (also on the v14 tag of our development repo).
`tests/recal/test_micro.py::test_jobs_give_the_serial_units` fails intermittently on macOS. `tests/workloads/q1/test_datasets.py` needs pandas.

Baselines: Aker and Proximity+ are built from `third_party/aker` (`simulations/approximate_hits/aker_real/build.sh`).
QVCache is built from its upstream repository with `third_party_patches/qvcache-det/build.sh`.

## Datasets and workloads

| Workload | Database | Requests |
|---|---|---|
| SPACEV 0.6 / 0.99 | SPACEV-10M (100-d int8) | Aker's Zipf 0.6 / 0.99 streams |
| TriviaQA 0.6 / 0.99 | SPHERE-10M (768-d, inner product made Euclidean) | Aker's TriviaQA traces re-embedded with SPHERE's DPR question encoder |
| LAION | LAION-10M (512-d) | DiffusionDB prompts (`datasets/realcand/`) |
| MedRAG | 23.9M PubMed abstracts, MedCPT embeddings | 100,000 Zipf 0.8 draws over the 500 PubMedQA questions of MIRAGE, each reworded by Claude Haiku 5.5 through Amazon Bedrock (`datasets/medrag/`, prompts in `datasets/medrag/paraphrase.py`) |

`datasets/MANIFEST.md` lists every file with its size and source. Public sources: SPACEV-10M, SPHERE-10M and Aker's
streams (Hugging Face `sjoon-oh/aker`), MedCPT article embeddings (NCBI, `datasets/medrag/download_medcpt.sh`) and
MIRAGE (`benchmark.json` from MIRAGE's upstream repository, Teddy-XiongGZ/MIRAGE; place it at `datasets/medrag/benchmark.json`). The MedRAG workload is rebuilt with
`datasets/medrag/{medrag_pmids.py,paraphrase.py,build_workload.py}`, the TriviaQA queries with
`datasets/reembed_triviaqa_queries.py` and `datasets/make_sphere_ip_transform.py`, and the LAION prompt workload with
`datasets/realcand/build_candidates.py`. `sh scripts/fetch_data.sh --list` shows what the fetch script takes from the
data folder (set `RECAL_DRIVE_DATA` to the data folder link given below; files already in place need no Drive access).

### Stored embeddings and request files

The files below are in one data folder: [recall-calibrated-vector-caching-data](https://drive.google.com/drive/folders/1u3_zsSUZQB8jSh-HxDtTchEe3E_Ba1UH). The data files are not covered by this repository's MIT license. Each carries the terms of its upstream source, listed in Section 7 of the data folder's README.txt. Re-embedding the texts with
the scripts in this repository gives vectors that are not byte-identical: the cosine is at least 0.9999998 for DPR and CLIP
(no value differed by more than 4e-6) and at least 0.995 for MedCPT, so use these files to reproduce the streams exactly.

| File | Bytes | SHA-256 | Workload | Read by |
|---|---|---|---|---|
| `triviaqa-ip-sim-100k-0.99.npy` | 307,314,060 | `5dafcb125693af4638d08c84abf335029877c18de19d4fa6a5da086ba6fe6de3` | TriviaQA 0.99 | request vectors of the stream (769-d, float32); read by the TriviaQA prep |
| `triviaqa-dpr-sim-100k-0.99-lineidx.npy` | 399,756 | `7d0586dab883c96a8b3ee6299e75fd0f47d30f304866be60a15f32b942209a46` | TriviaQA 0.99 | no script reads it; entry i is a zero-based position in the sorted distinct lines of `triviaqa.txt`, so it looks up a request's text |
| `triviaqa-ip-sim-100k-0.6.npy` | 307,569,368 | `398dc4c05e1d80898be3a7f229bf53a8606334dfaba316bf85db619a9c59d2e7` | TriviaQA 0.6 | request vectors of the stream (769-d, float32); read by the TriviaQA prep |
| `triviaqa-dpr-sim-100k-0.6-lineidx.npy` | 400,088 | `bcf807aa374235c690c0e69b1d4c08a0cbcb2ce1b4ac60dc71fbe8712b52a1a6` | TriviaQA 0.6 | no script reads it; entry i is a zero-based position in the sorted distinct lines of `triviaqa.txt`, so it looks up a request's text |
| `medrag-ip_100k-requests.npy` | 307,600,128 | `6f7c10bda16f2c813450fbc57e3ce3d4af6db33f8cdc58b1e3c88d4f6c39750f` | MedRAG | MedCPT request vectors (769-d, float32); read by the MedRAG prep |
| `paraphrases_100k.json` | 12,147,702 | `6e8e4f790b578da659cd77b8c4368ee8b955f85fd8d23e2a3d7e678199d27524` | MedRAG | reworded questions; `datasets/medrag/rebuild_requests.py` builds the request texts from this and the draw |
| `zipf_draw_100k.json` | 537,906 | `19f0b6f3fc3ea87aa6df352eae7a2b282495fb64eaabb6546aeb21ee53c9041f` | MedRAG | Zipf draw (seed 0, exponent 0.8) over the 500 questions; read by `rebuild_requests.py` |
| `rc-diffusiondb-requests.npy` | 204,800,128 | `eec23318c82b0e186808598811b8c22a7b83a16a7a0eae35caba0f514812e16d` | LAION | CLIP request vectors in stream order (512-d, float32); read by the LAION prep |
| `requests.json` | 25,665,452 | `a8e85347642e1475e446430a7f10ca0cbfc01b2db22dacb1f5e8275000db116d` | LAION | DiffusionDB prompts of the window; rebuilt byte for byte by `realcand_prep.py diffusiondb`, hosted as a check |
| `row_to_passage_id.npy` | 77,173,784 | `503ddd4edf7ed5b61403bf9eab7dd4a30c27c47d81256a705529208d061c49bd` | LAION | corpus row to passage id (9,646,707 int64); read by `scripts/laion_subset.py` and `scripts/laion_data.py` |

Not hosted: the LAION-10M corpus, the SPACEV streams (Aker's release), and the SPHERE and PubMed corpora (original
sources, see below). The LAION corpus is the first ten parts of LAION-400M's released CLIP image embeddings
(`img_emb_0` to `img_emb_9` at https://deploy.laion.ai/8f83b608504d46bb81708ec86e912220/embeddings/img_emb/,
9,646,707 rows in total, none dropped; passage id g is row g of the ten parts concatenated).
`python -m scripts.laion_subset download --dir datasets/laion/raw` fetches them (about 10 GB) and
`python -m scripts.laion_subset build --raw datasets/laion/raw --row-list datasets/laion/row_to_passage_id.npy --out datasets/laion/shards`
writes the 100 shards and checks each against `datasets/laion_shard_sha256.csv`.

The TriviaQA 0.6 shift stream is rebuilt from stored cluster labels (`datasets/triviaqa_shift_clusters.npy`, SHA-256
`49766d84dcbdf606fba85fdfc30768da967f4583f91def1ced815c2c6d61bb57`) with `datasets/triviaqa_shift_streams.py`, because
k-means does not give the same clusters on a rerun.

### Quick start from the data folder

Download the ten files and `README.txt` of the data folder into `downloads/`, then check and place them:

```sh
cd downloads
grep -E '^[0-9a-f]{64}  ' README.txt | sha256sum -c      # macOS: shasum -a 256 -c
cd ..
mkdir -p datasets/aker datasets/laion datasets/medrag/pubmed_medcpt datasets/realcand/diffusiondb
cp downloads/triviaqa-*.npy downloads/medrag-ip_100k-requests.npy downloads/rc-diffusiondb-requests.npy datasets/aker/
cp downloads/row_to_passage_id.npy datasets/laion/
cp downloads/requests.json datasets/realcand/diffusiondb/
cp downloads/zipf_draw_100k.json downloads/paraphrases_100k.json datasets/medrag/
```

TriviaQA database (SPHERE-10M, 61 GB, then the inner-product corpus):

```sh
curl -L -o datasets/aker/sphere-10m.npy https://huggingface.co/datasets/sjoon-oh/aker/resolve/main/sphere-10m.npy
PYTHONPATH=. .venv-core/bin/python -c "import numpy as np, pathlib; from scripts.build_sphere_ip import build; print(build(np.load('datasets/aker/sphere-10m.npy', mmap_mode='r'), pathlib.Path('datasets/aker/sphere-ip-10m.npy')))"
```

TriviaQA 0.6 (the stored cluster labels give the shift streams; run this before the prep) and 0.99:

```sh
PYTHONPATH=. .venv-core/bin/python datasets/triviaqa_shift_streams.py --requests datasets/aker/triviaqa-ip-sim-100k-0.6.npy --out results/online/triviaqa-ip-0.6
PYTHONPATH=. .venv-core/bin/python simulations/approximate_hits/online_prepare.py --dataset trace --trace triviaqa-ip-0.6 --out results/online/triviaqa-ip-0.6 --R 500
PYTHONPATH=. .venv-core/bin/python simulations/approximate_hits/online_prepare.py --dataset trace --trace triviaqa-ip-0.99 --out results/online/triviaqa-ip-0.99 --R 500
```

LAION (LAION-400M image embeddings parts 0 to 9, about 10 GB; then the shards and the float32 corpus):

```sh
PYTHONPATH=. .venv-core/bin/python -m scripts.laion_subset download --dir datasets/laion/raw
PYTHONPATH=. .venv-core/bin/python -m scripts.laion_subset build --raw datasets/laion/raw --row-list datasets/laion/row_to_passage_id.npy --out datasets/laion/shards
PYTHONPATH=. .venv-core/bin/python -m scripts.laion_data build --out datasets/aker/rc-laion-10m.npy
PYTHONPATH=. .venv-core/bin/python simulations/approximate_hits/online_prepare.py --dataset trace --trace rc-diffusiondb --out results/online/rc-diffusiondb --R 500
```

MedRAG (MedCPT article embeddings from NCBI, then the corpus and the request texts):

```sh
sh datasets/medrag/download_medcpt.sh
.venv-core/bin/pip install huggingface_hub
PYTHONPATH=. .venv-core/bin/python datasets/medrag/medrag_pmids.py
PYTHONPATH=. .venv-core/bin/python datasets/medrag/build_workload.py base
PYTHONPATH=. .venv-core/bin/python simulations/approximate_hits/online_prepare.py --dataset trace --trace medrag-ip-100k --out results/online/medrag-ip-100k --R 500
PYTHONPATH=. .venv-core/bin/python datasets/medrag/rebuild_requests.py --draw datasets/medrag/zipf_draw_100k.json --paraphrases datasets/medrag/paraphrases_100k.json --out datasets/medrag/requests_100k.json
```

The exact top-500 step (`online_prepare.py` and the prep stage of `scripts.prepare`) needs Linux and a lot of memory: it
uses `os.sched_getaffinity` and, at full size, several GB per worker.

`online_prepare.py` writes the distinct queries (`q.npy`), the streams and the exact top-500 answers (`top500.npy`) of a
workload. The prepare command of a dataset runs the same step and the exact ground truth, and stops before the DiskANN,
pgvector and shift stages with `--stages fetch,prep` (`fetch,base,prep` for LAION):

```sh
PYTHONPATH=. .venv-core/bin/python -m scripts.prepare --dataset triviaqa --exclude triviaqa-0.3 --stages fetch,prep --no-upload
PYTHONPATH=. .venv-core/bin/python -m scripts.prepare --dataset laion --stages fetch,base,prep --no-upload
PYTHONPATH=. .venv-core/bin/python -m scripts.prepare --dataset medrag --stages fetch,prep --no-upload
```

The TriviaQA 0.3 stream is not part of the data folder, hence `--exclude triviaqa-0.3`. The TriviaQA fetch stage also builds `sphere-ip-10m.npy` (checking M against `scripts/build_sphere_ip.py`) when it
is missing, and the MedRAG fetch stage rebuilds `requests_100k.json` when it is missing. Run the TriviaQA 0.6 shift command above first, so the prep keeps the stored clusters.

The prepared files (request streams with exact top-500 answers, DiskANN indexes and answer tables, pgvector databases)
and the raw result files of the runs are not in this repository. The steps above produce them; the original ones were
kept in an object store that is not public. The figure and table scripts run from the snapshots in `paper_figures/data/`
and need none of these files.

## Running the experiments

One cell of the paper's ReCal (TriviaQA 0.6, cache of 1% of the database, DiskANN), on the prepared workload:

```sh
PYTHONPATH=. .venv-core/bin/python simulations/approximate_hits/online_sim.py --preset final-v6 \
    --prep results/online/triviaqa-ip-0.6 --stream trace --budget 0.009840433 --R 250 --max-ball-k 200 --core-ef1 64 \
    --backend-file results/backends/triviaqa-ip-0.6/diskann.npz --backend-target 0.95 \
    --core-pq-dir results/backends/triviaqa-ip-0.6/diskann --out results/example
```

R and the largest ball come from `deep_rule.py` and `--core-ef1` from the cache's tuning (see "ReCal's configuration in
the paper"). Besides the quick start's prep, the command needs DiskANN's index and answer table, which the
`diskann_index` and `diskann_answers` stages of step 1 write (with `--exclude triviaqa-0.3`, so that the index lands in
the folder above). Those stages use their own DiskANN search list, so hit rates can differ from the paper's. The result
is `results/example/ogreedy.json`. The paper's runs are the run folders of step 2.

The pipeline of one dataset:

1. Prepare: `python -m scripts.prepare --config experiments/matrix.json --dataset <spacev|triviaqa|laion|medrag>` (for the data folder's files see the quick start above; `--exclude triviaqa-0.3` for TriviaQA).
   `recal/prepare.py` lists the stages: fetch and verify, request streams and exact answers, DiskANN index and answer
   tables, pgvector database, shift streams and update schedules, working set. The artifacts go to the store given by
   `--store` or `RECAL_STORE` (`s3://bucket/prefix` or a local directory); `--no-upload` writes no store.
2. Run the jobs of a run folder: `python scripts/rounds/run.py <round> <dataset>` (`<round>` is the folder's name) with
   `RECAL_REPO` (this checkout), `RECAL_PY`, `RECAL_RES`, `RECAL_RUNS`, `RECAL_LOGS` and `RECAL_BUCKET` set
   (`scripts/rounds/README.md`). A run folder holds `jobs.py` (the list of jobs) and one shell script per dataset that
   calls the runner. Timed runs need a machine that runs nothing else.
3. Draw the figures and tables (next section). `paper_figures/make_data.py`, `make_split.py`, `make_tables.py` and
   `make_throughput.py` rewrite the snapshots in `paper_figures/data/` from the stored results.

Without S3: `scripts.prepare` takes a local directory as its store (`--store /path` or `RECAL_STORE=/path`) or none
(`--no-upload`). `run.py` reads nothing from S3 itself: its inputs are the prepared files under the repository, each job
writes its results to `RECAL_RUNS/<folder>/<dataset>/<job>/` (default `/data/runs/final`) and its log to `RECAL_LOGS`
(default `/data/logs`), so set both to folders you can write to. S3 is used only to upload a finished job with
`aws s3 sync`. `run.py` stops unless `RECAL_BUCKET` (or `RECAL_S3=s3://bucket/prefix`) is set, because it names the
upload target; a local directory does not work there, since `aws s3 sync` needs an `s3://` path. To run without S3, set
`RECAL_BUCKET=x` (too short to be a real bucket name, so an upload can never reach someone else's bucket): every
upload then fails and is ignored, and the results stay in `RECAL_RUNS`. At the start
`run.py` installs the pinned package versions into the environment of `RECAL_PY`. Some run folders read earlier
results from S3 in their own scripts or job lists (tuned baseline settings, reference runs; the LanceDB runs query a
Lance dataset on S3); those need S3 access and the results of the earlier run folders, which are not in this repository.

The snapshots in `paper_figures/data/` list the source run of every point; the run names are run folders under
`scripts/rounds/`.

## Redrawing the figures and tables

Run every command from `paper_figures/`. Each writes to `paper_figures/out/` and prints the plotted values. The PDFs of
the paper are in `paper_figures/figures/`.

| Item | Paper | Command | Output |
|---|---|---|---|
| eval-main (hit rate, latency and throughput speedup) | Fig. 6 | `python preview_main.py` | `out/eval-main.pdf` |
| eval-robustness2 (workload shifts) | Fig. 7 | `python preview_robust2.py` | `out/eval-robustness2.pdf` |
| eval-scaling | Fig. 8 | `python preview_b.py f6` | `out/eval-scaling.pdf` |
| recal_concept | Fig. 1 | `python concept_diagram_v2.py out/recal_concept.pdf` | diagram |
| diagram-structure | Fig. 2 | `python diagram_structure_v2.py out/diagram-structure.pdf` | diagram |
| diagram-pipeline | Fig. 3 | `python diagram_pipeline_v2.py out/diagram-pipeline.pdf` | diagram |
| diagram-geometry | Fig. 5 | `python diagram_geometry_v2.py out/diagram-geometry.pdf` | diagram |
| diagram-calibration_population_exchange | Fig. 4 | `python diagram_calpop_v3.py out/diagram-calibration_population_exchange.pdf` | diagram |
| table ablation | Table 4 | `python tables_tex.py ablation` | LaTeX rows on stdout |
| table recall target and K | Table 3 | `python tables_tex.py tk` | LaTeX rows on stdout |
| table LanceDB | Table 2 | `python tables_tex.py lance` | LaTeX rows on stdout |
| table workloads | Table 1 | `python tables_tex.py workloads` | LaTeX rows on stdout |
| all four tables | Tables 1 to 4 | `python tables_tex.py all` | LaTeX rows on stdout |

The Paper column gives the figure or table number in the paper. `preview_a.py`, `preview_b.py` and `preview_c.py` also
draw earlier figures that are not in the paper; they stay because the paper's figures and tables import from them.

`paper_figures/README.md` has the details (snapshot files, the Repeats column, rounding options).
`paper_figures/data/background_times_final.csv` (background work of ReCal per replay batch) and
`paper_figures/data/cache_entries_final.csv` (entries and bytes per entry at equal memory) hold the data of the
corresponding numbers in the paper.

## Which code produced which results

Most results come from the tag recal-final-v14 (a tag in our development repo), which is the source of this tree. Some runs used earlier source states:
PROVENANCE.md lists the run folders behind the paper's figures and tables, the code that ran them, and the patch in
pinned_code/ that rebuilds that code.

## Third-party code

| Code | Where | License |
|---|---|---|
| Aker (sjoon-oh/aker, `release` e7639a5) with the local patches in `third_party/aker/PATCHES.md` | `third_party/aker/` | MIT (`third_party/aker/LICENSE`) |
| xxHash | `third_party/aker/extern/xxHash/` | BSD 2-Clause (`LICENSE` in that folder) |
| hnswlib | `simulations/approximate_hits/cachecore/third_party/hnswlib/` | Apache-2.0 (`LICENSE` in that folder) |
| QVCache (qvcache/qvcache-vldb26, commit 39731c6): the patch only; the build script clones upstream | `third_party_patches/qvcache-det/` | Upstream's license applies to upstream's code |

All other code is under the MIT license (`LICENSE`).
