# Which code produced which results

The paper's results come from the source of this tree (the tag v14, a tag in our development repo) and from a few
earlier source states; this file gives, for each figure and table, the code state that produced it and the patch in
`pinned_code/` that rebuilds that code.

## Results

| Paper | Repository name | Code states (run folders) | Patches in `pinned_code/` |
|---|---|---|---|
| Figs. 1 to 5 | recal_concept, diagram-structure, diagram-pipeline, diagram-calibration_population_exchange, diagram-geometry | none (diagrams, no runs) | none |
| Fig. 6 | eval-main | This tree (v14) (16); v13 (6); v13 with replay start-up logging (5); v14 with a short pause (14); Baseline code (17); Runs with no stored code state (3) | `pinned_code/recal-final-v13.patch`; `pinned_code/v13plus-53lines.patch`; `pinned_code/v14minus-51lines.patch` |
| Fig. 7 | eval-robustness2 | This tree (v14) (2); v13 with replay start-up logging (4); Pinned code for the scaling and first update runs (2); Pinned code for the second update runs (3); Older code for the scale, update and K runs (2); Baseline code (7) | `pinned_code/v13plus-53lines.patch`; `pinned_code/pins-6b275ca-6fff2a6-898edb5-9689449.patch`; `pinned_code/pin-28ff21c.patch`; `pinned_code/a96c4a1.patch` |
| Fig. 8 | eval-scaling | This tree (v14) (1); v13 with replay start-up logging (1); Pinned code for the scaling and first update runs (3); Older code for the scale, update and K runs (2); Baseline code (2); Runs with no stored code state (3) | `pinned_code/v13plus-53lines.patch`; `pinned_code/pins-6b275ca-6fff2a6-898edb5-9689449.patch`; `pinned_code/a96c4a1.patch` |
| Table 1 | workloads | This tree (v14) (4); v13 with replay start-up logging (2) | `pinned_code/v13plus-53lines.patch` |
| Table 2 | LanceDB | This tree (v14) (2); v13 with replay start-up logging (1); v14 with a short pause (1) | `pinned_code/v13plus-53lines.patch`; `pinned_code/v14minus-51lines.patch` |
| Table 3 | recall target and K | This tree (v14) (5); v13 with replay start-up logging (3); Older code for the scale, update and K runs (2); Baseline code (13); Runs with no stored code state (2) | `pinned_code/v13plus-53lines.patch`; `pinned_code/a96c4a1.patch` |
| Table 4 | ablation | This tree (v14) (3); v13 with replay start-up logging (1); v14 with a short pause (2); Pinned code for the ablation runs (2); Pinned code for the no-shells ablation runs (2) | `pinned_code/v13plus-53lines.patch`; `pinned_code/v14minus-51lines.patch`; `pinned_code/pin-1d44fbc.patch`; `pinned_code/pin-d970629.patch` |

To rebuild a code state, run `patch -E -p1 < pinned_code/<name>.patch` from the repository root, on a clean copy of this
tree. The patches cover every source folder of this tree (`recal/`, `simulations/`, `utils/`, `harness/`, `workloads/`,
`scripts/` except `scripts/rounds/`, `datasets/`, and the other top-level files) and not `tests/`.

Commit hashes in patch names, run folder names and the `pinned_code/` CSVs identify code states in our development
history, which this repository does not include; they serve only as identifiers.

The jobs of `u109-recal-state-laion-scale` and `u113-recal-state-spacev-scale` need a results file that is not included;
the figures use their data from the snapshots in `paper_figures/data/`.

## Code states

| Code state | Rebuild with | How it differs from this tree |
|---|---|---|
| This tree (v14) | none, this tree | Reference. ReCal's cache behavior is the tag v14's. |
| v13 | `pinned_code/recal-final-v13.patch` | After the debt reaches its limit, the pause lasts only until the end of the next full batch (this tree pauses until the paused queries have repaid the debt, Section 4.3, "Pausing"). QVCache's memory is charged differently in its tuning: this tree charges each setting for its region records at the region count measured on the full stream, v13 at the count of the setting's shorter tuning run. No start-up logging in the throughput replay. |
| v13 with replay start-up logging | `pinned_code/v13plus-53lines.patch` | As v13, with this tree's start-up logging in the throughput replay. |
| v14 with a short pause | `pinned_code/v14minus-51lines.patch` | As this tree, but after the debt reaches its limit the pause lasts only until the end of the next full batch (Section 4.3, "Pausing"). |
| Pinned code for the scaling and first update runs | `pinned_code/pins-6b275ca-6fff2a6-898edb5-9689449.patch` | Older code with update support. The short pause, as in v13. Inserted vectors are added to the stored lists of cache entries, updates can be applied in the middle of a batch and update steps are timed; a FreshDiskANN-style backend for updates; changed scaling backend; QVCache memory charged as in v13; no replay start-up logging. |
| Pinned code for the second update runs | `pinned_code/pin-28ff21c.patch` | Same ReCal code as the previous state; only a baseline tuning script differs. |
| Pinned code for the ablation runs | `pinned_code/pin-1d44fbc.patch` | The short pause, as in v13; logs the share of shell samples a lookup scans; the bookkeeping log leaves out candidate vectors; QVCache memory charged as in v13. |
| Pinned code for the no-shells ablation runs | `pinned_code/pin-d970629.patch` | As the ablation state, plus a `--no-shells` option (shell sample rate 0). |
| Older code for the scale, update and K runs | `pinned_code/a96c4a1.patch` | As the scaling and first update state, with this tree's replay script. |
| Baseline code | none, baseline code | Aker, Proximity+ and QVCache with the DiskANN, pgvector and LanceDB harness, at the commits that ran them. Not ReCal code; not compared with this tree. |
| Runs with no stored code state | none | Not known: these runs have no record of the code that ran them. |

## Run folders and runs by code state

Run folder names are internal labels kept as they were run (for example triviaqa2, triviaqa3, b1, par2, tq250, v6); the
code state heading, not the name, says which code ran them.

The lists hold 111 run folders and 560 runs. Four folders have no run count and add no runs: `u202a`, `u215`, `u228c`
and `u233` are throughput replays that take ReCal's throughput from other folders' recordings (they feed Fig. 6).
`p03-aker`, `p04-qvcache` and `p12-drift` ran under two baseline commits; their counts are summed. `u079-tq250-burst`
and `u083d-tq250-gradual` ran the same code as the pinned update states and are not in
`pinned_code/finished_pinned_runs.csv`. A folder marked * has no run folder in `scripts/rounds/`; its runs came from
direct commands.

**This tree (v14)** (21 run folders, 128 runs): `u202a-v14-anchor-replay-spacev` (no run count), `u203-v14-timed-spacev`
(11 runs), `u207-v14-untimed-spacev` (9 runs), `u209-v14-timed-medrag` (4 runs), `u211-v14-untimed-medrag` (32 runs),
`u213-v14-timed-laion` (7 runs), `u215-v14-replay-laion` (no run count), `u217-v14-untimed-laion` (23 runs),
`u219b-v14-timed-triviaqa-b1-retry` (1 run), `u221-v14-timed-triviaqa-b2` (1 run), `u223-v14-timed-triviaqa-b3` (2
runs), `u226-v14-timed-triviaqa2-b1` (1 run), `u228c-v14-replay-ours-triviaqa2-b1` (no run count),
`u230-v14-timed-triviaqa2-b2` (2 runs), `u233-v14-replay-triviaqa2-b2` (no run count), `u235-v14-timed-triviaqa2-b3` (4
runs; memory split, Section 7.3), `u246b-v14-untimed-triviaqa3` (21 runs), `u247m-v14-untimed-seeds-medrag` (2 runs),
`u249m-v14-untimed-sens-rule-b-medrag` (3 runs), `u251m-v14-timed-medrag-ruleb-shares` (3 runs; memory split, Section
7.3), `u252-v14-timed-triviaqa2-b4` (2 runs; memory split, Section 7.3)

**v13** (6 run folders, 10 runs): `p99zzs1-v6-spacev-latency` (1 run), `p9zi-latency-v6-tq` (2 runs),
`p9zj-newbudgets-v6-tq` (4 runs), `p9zza-latency-v6` (1 run), `p9zzb-replay-v6` (1 run), `pa8-v6-latency` (1 run)

**v13 with replay start-up logging** (12 run folders, 59 runs): `p99zzs2-v6-spacev-drift-replay` (1 run),
`p99zzs9-v6-spacev099-latency` (1 run), `p9zzm6-drift-v13` (2 runs), `p9zzm9-lance-v13` (2 runs),
`u098-recal-state-full` (24 runs), `u100-recal-state-full2` (3 runs), `u102-recal-state-medrag-t` (1 run),
`u103-recal-state-medrag-drift` (2 runs), `u107-recal-state-spacev-tk` (8 runs), `u131-recal-state-timed-triviaqa` (1
run), `u144-recal-state-spacev-drift3` (2 runs), `u146-recal-state-timed-spacev` (12 runs)

**v14 with a short pause** (18 run folders, 67 runs): `u157-recal-state-timed-medrag4` (10 runs),
`u158-recal-state-timed-laion4` (4 runs), `u159-qvcache-retime-medrag` (2 runs), `u163-recal-state-timed-laion-split` (1
run; memory split, Section 7.3), `u164-recal-state-medrag-ablations` (8 runs), `u165-recal-state-medrag-ablations2` (1
run), `u166-recal-state-medrag-lance` (2 runs), `u169-throughput-replay3-laion` (3 runs),
`u169-throughput-replay3-spacev` (6 runs), `u169-throughput-replay3-triviaqa` (3 runs),
`u169-throughput-replay3-triviaqa2` (3 runs), `u170-throughput-replay003-medrag` (3 runs),
`u170-throughput-replay03-laion` (3 runs), `u170-throughput-replay03-spacev` (6 runs),
`u170-throughput-replay03-triviaqa` (3 runs), `u179-throughput-replay03-tq06-medrag` (3 runs),
`u183-throughput-row099-3pct-5k-spacev` (3 runs), `u184-throughput-row099-03pct-5k-spacev` (3 runs)

**Pinned code for the scaling and first update runs** (5 run folders, 27 runs): `u237-pin-scaling-6b275ca-spacev` (6
runs), `u237b-pin-scaling-9689449-par2-spacev` (12 runs), `u239-pin-scaling-898edb5-spacev` (3 runs),
`u240-pin-updates-6fff2a6-triviaqa3` (4 runs), `u079-tq250-burst` (2 runs)

**Pinned code for the second update runs** (3 run folders, 6 runs): `u241a-pin-updates-28ff21c-one-triviaqa3` (1 run),
`u241b-pin-updates-28ff21c-three-triviaqa3` (3 runs), `u083d-tq250-gradual` (2 runs)

**Pinned code for the ablation runs** (2 run folders, 3 runs): `u242-pin-ablation-1d44fbc-laion` (1 run),
`u243-pin-ablation-1d44fbc-triviaqa3` (2 runs)

**Pinned code for the no-shells ablation runs** (2 run folders, 3 runs): `u244-pin-ablation-d970629-laion` (1 run),
`u245-pin-ablation-d970629-triviaqa3` (2 runs)

**Older code for the scale, update and K runs** (6 run folders, 25 runs): `u105-recal-state-upd-gradual` (4 runs),
`u109-recal-state-laion-scale` (9 runs), `u110-recal-state-laion-k` (1 run), `u113-recal-state-spacev-scale` (6 runs),
`u115-recal-state-medrag-k` (1 run), `u116-recal-state-upd-burst` (4 runs)

**Baseline code** (30 run folders, 186 runs): `p03-aker` (52 runs), `p03c-aker-timed` (8 runs), `p04-qvcache` (21 runs),
`p06b-replay` (3 runs), `p06e-tq-replay` (2 runs), `p12-drift` (3 runs), `p16c-aker-timed` (15 runs),
`p16d-qvcache-rerun` (4 runs), `p24-aker-timed` (6 runs), `p01e-latency` (21 runs), `p62-aker-newbudgets` (7 runs),
`p63-latency-newbudgets` (4 runs), `p64-qvcache-newbudgets` (2 runs), `pbc7b-aker-budget-rerun` (9 runs),
`p38-qv-reselect` (4 runs), `p40-qv-replay-10pct` (2 runs), `pbcc2-qvcache-retune` (1 run), `pbcd2-qvcache-retune` (4
runs), `u025-eval-tk-ext` (1 run), `u028-eval-tk-ext` (2 runs), `u041-eval-tk-ext` (1 run), `u051-eval-tk-ext` (1 run),
`t05-tq-replay-best` (1 run), `t08-spacev-qv-replay-best` (2 runs), `t10-spacev-drift-qv-new` (1 run), `p03b-aker-k100`
(3 runs), `u017-updates-diskann-burst` (2 runs), `u022-updates-diskann-gradual` (2 runs),
`t12d-spacev-aker003-ext-confirm` (1 run), `u007-eval-tk-ext` (1 run)

**Runs with no stored code state** (6 run folders, 46 runs): `qvcache-results` * (1 run), `qvcache-timed` * (20 runs),
`t02-copy-baseline-runs` (12 runs), `u087e-scale-baselines-30m` (4 runs), `u087g-scale-pool-100m` (5 runs),
`u092-scale-baselines-3m` (4 runs)
