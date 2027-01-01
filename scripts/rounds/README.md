# Run folders

A run folder is a folder `scripts/rounds/<round>/` that holds one set of experiment jobs for the four dataset instances
(SPACEV, TriviaQA, LAION, MedRAG). The list of run folders with their status is `INDEX.md`. `index.py` generates it; in this repository its wording was
edited by hand (run folders instead of rounds), so running `index.py` again restores the generator's wording.

## Layout of a run folder

| File | Purpose |
|---|---|
| `BRANCH` | branch the instances take the code from (`recal`) |
| `<dataset>.sh` | one script per dataset; it calls `scripts/rounds/run.py <round> <dataset>` |
| `jobs.py` | `cells(dataset)` -> `(cell, budget)` pairs, `jobs(...)` -> replay jobs, `post(...)` -> commands run after the jobs |

`common.py` runs the jobs of a dataset in order (`run_job`), skips a job whose result already exists, runs the post steps
(`run_post`, skipped when their marker file exists) and writes one `job.json` per run. Results go to
`s3://$RECAL_BUCKET/runs/final/<round>/<dataset>/`.

## Publishing and pinning

`python scripts/rounds/publish.py <round> --per-dataset --datasets <names> [--pin SHA]` writes `BRANCH` once and the dataset
scripts to `s3://$RECAL_BUCKET/ops/rounds/<round>/`. A published script is never overwritten. With a pin the script checks out
that commit detached before it starts and returns to `recal` when it ends. Every final run folder is pinned to a tested commit.

On an instance a waiter polls the `ops/rounds/` folder every 5 minutes, runs the run folders one at a time in name order
and fetches the branch head at the start of each. A failed or finished run folder is not run again; a rerun needs a new
folder name. Names therefore have to sort in dependency order.

## Presets

`--preset final-v6` is the design of the final evaluation (bytes memory accounting, native-precision pool, graph M 16,
30 shell balls, logistic model, `min_neff` 100, PQ shells with f 0.99, miss-fetch rule; R and K'max come from
`deep_rule.py`). Older run folders ran earlier presets.

## Kinds of run folders

Only the run folders behind the paper's results are included; earlier ones, dry runs and cleanup runs are not.

| Status | Run folders | Notes |
|---|---|---|
| final | `p01e-latency` .. `p21-drift-extra` (including `p02c-qvregions`) | run folders of the final plan; the evaluation figures come from these |
| experiment | `e01-tune-budgets` | tuned budgets that the tuned run folders read |
| v14 | `u202` to `u254` | reruns of the cells that changed with v14: references, timed recordings, replays, anchors, untimed runs |
| pinned | `u237` to `u245`, `u255` | reruns of earlier commits' source with the final budgets (`pinned_code/`) |
| earlier | run folders of the tk extension, baseline reruns, replays, SPACEV and TriviaQA burst and gradual updates, the scaling baselines and the first state-counted ReCal reruns (`u007` to `u116`, `t02` to `t13c`, `pbc7b`, `pbcc2`, `pbcd2`) | copied from the commit that ran them; see `PROVENANCE.md` at the repository root |

## Environment

`RECAL_REPO` (this checkout, default the current directory), `RECAL_PY`, `RECAL_RES`, `RECAL_RUNS`, `RECAL_LOGS`, `RECAL_BUCKET` (required: names the upload target, used only to upload results with `aws s3 sync`; `RECAL_S3` overrides the full `s3://bucket/prefix`), `RECAL_PAR`
and `RECAL_DRY` (dry mode). `INDEX.md` is regenerated with `python scripts/rounds/index.py` after a run folder is added or renamed.

A job that passes a tuning variant (p01, p02, p07 to p13) stops when its file from `e01-tune-budgets` is missing; jobs without a variant (e01, r01a, m01, m02, p17, timed Aker) use the design table of search lists and log it.
