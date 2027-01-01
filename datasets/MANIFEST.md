# Data manifest

Data files are gitignored. The request vectors, Zipf draws, rewordings and the LAION row list are in one data
folder (link below); the corpora come from their original sources. `scripts/fetch_data.sh` takes the data folder's
files by name (set `RECAL_DRIVE_DATA` to the folder link, in the environment or in `.env.local`), keeps files that
are already in place and stops when one is missing. Real downloads run on the cluster.

The data files are not covered by this repository's MIT license. Each carries the terms of its upstream source, listed in Section 7 of the data folder's README.txt.

## Stored embeddings and request files

The files below are in one data folder: [recall-calibrated-vector-caching-data](https://drive.google.com/drive/folders/1u3_zsSUZQB8jSh-HxDtTchEe3E_Ba1UH). Re-embedding the texts with
the scripts in this repository gives vectors that are not byte-identical: the cosine is at least 0.9999998 for DPR and CLIP
(no value differed by more than 4e-6) and at least 0.995 for MedCPT, so use these files to reproduce the streams exactly.

| File | Bytes | SHA-256 | Workload | Read by |
|---|---|---|---|---|
| `triviaqa-ip-sim-100k-0.99.npy` | 307,314,060 | `5dafcb125693af4638d08c84abf335029877c18de19d4fa6a5da086ba6fe6de3` | TriviaQA 0.99 | request vectors of the stream (769-d, float32); read by the TriviaQA prep |
| `triviaqa-dpr-sim-100k-0.99-lineidx.npy` | 399,756 | `7d0586dab883c96a8b3ee6299e75fd0f47d30f304866be60a15f32b942209a46` | TriviaQA 0.99 | no script reads it; entry i is a zero-based position in the sorted distinct lines of `triviaqa.txt`, so it looks up a request's text |
| `triviaqa-ip-sim-100k-0.6.npy` | 307,569,368 | `398dc4c05e1d80898be3a7f229bf53a8606334dfaba316bf85db619a9c59d2e7` | TriviaQA 0.6 | request vectors of the stream (769-d, float32); read by the TriviaQA prep |
| `triviaqa-dpr-sim-100k-0.6-lineidx.npy` | 400,088 | `bcf807aa374235c690c0e69b1d4c08a0cbcb2ce1b4ac60dc71fbe8712b52a1a6` | TriviaQA 0.6 | no script reads it; entry i is a zero-based position in the sorted distinct lines of `triviaqa.txt`, so it looks up a request's text |
| `triviaqa_shift_clusters.npy` (in this repository) | 649,760 | `49766d84dcbdf606fba85fdfc30768da967f4583f91def1ced815c2c6d61bb57` | TriviaQA 0.6 | stored k-means labels of the 0.6 prep; read by `datasets/triviaqa_shift_streams.py` |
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
`python -m scripts.laion_subset build --raw datasets/laion/raw --row-list row_to_passage_id.npy --out datasets/laion/shards`
writes the 100 shards and checks each against `datasets/laion_shard_sha256.csv`.

## Sources

| Dataset | Source | Files |
|---|---|---|
| SPACEV | Hugging Face `sjoon-oh/aker` | `spacev-10m.npy` (10,000,000 x 100 int8), `spacev-sim-100k-<z>.npy` (100,000 x 100 int8), Zipf 0.3, 0.6, 0.99 |
| SPHERE base | Hugging Face `sjoon-oh/aker` | `sphere-10m.npy` (10,000,000 x 768 float64, 61.4 GB) |
| TriviaQA requests | Data folder (`RECAL_DRIVE_DATA`) | `triviaqa-ip-sim-100k-<z>.npy` (request vectors, 769-d float32) and `triviaqa-dpr-sim-100k-<z>-lineidx.npy` for Zipf 0.6 and 0.99 |
| MedRAG corpus | NCBI MedCPT article embeddings (`datasets/medrag/download_medcpt.sh`) | built by `medrag_pmids.py` and `build_workload.py base`: `medrag-ip-docs.npy`, `base_pmids.npy`, `base.json`, `medrag_pmids.npy` |
| MedRAG requests (100K) | Data folder (`RECAL_DRIVE_DATA`) | `medrag-ip_100k-requests.npy`, `zipf_draw_100k.json`, `paraphrases_100k.json`; `requests_100k.json` is rebuilt from the last two by `datasets/medrag/rebuild_requests.py` |
| LAION-prompts requests | Data folder (`RECAL_DRIVE_DATA`) | `rc-diffusiondb-requests.npy` (100,000 x 512 float32, stream order), `row_to_passage_id.npy` (9,646,707 int64), `requests.json` |
| LAION-10M corpus | LAION-400M image embeddings `img_emb_0` to `img_emb_9` (`scripts/laion_subset.py`) | 100 shards `datasets/laion/shards/shard_000.npz` ... `shard_099.npz` (keys `passage_ids` int64 (N,), `embeddings` float16 (N, 512); 9,646,707 rows in total); `scripts/laion_data.py build` writes `datasets/aker/rc-laion-10m.npy` (float32, same row order) with its SHA-256 in `rc-laion-10m.json` |

## Transforms

- Inner product to Euclidean (SPHERE, MedRAG): every corpus vector x gets sqrt(M^2 - |x|^2) appended, M the
  largest corpus norm, and every request gets 0, so Euclidean neighbors equal inner-product neighbors (769-d).
- The SPHERE inner-product corpus `sphere-ip-10m.npy` (10,000,000 x 769 float32, 30.8 GB) is not on Drive: it is built
  from `sphere-10m.npy` by `scripts/build_sphere_ip.py` and its M must equal `SPHERE_M` in that script (16.745741960502404).
- TriviaQA requests are Aker's TriviaQA traces with each request re-embedded by SPHERE's DPR_web question encoder
  (CLS, at most 256 tokens). Request counts: Zipf 0.6: 99,990; 0.99: 99,907.
- MedRAG: 23,888,832 articles (MedCPT article embeddings, 768-d before the transform) in `base_pmids.npy` order;
  requests are MedCPT query-encoder embeddings (at most 64 tokens). The 100K stream is 100,000 independent Zipf 0.8
  draws (seed 0) over the 500 PubMedQA questions (counts: maximum 7,602, median 92, minimum 38), every occurrence a
  unique rewording by Claude Haiku 5.5 through Amazon Bedrock (prompts in `datasets/medrag/paraphrase.py`). The
  earlier 10K stream (rewordings by another model) is not used by the experiments.

## Files

Sizes in bytes; `-` means not yet on this machine.

| File | Bytes | Shape | Dtype | SHA-256 | Status |
|---|---|---|---|---|---|
| `spacev-10m.npy` | - | 10000000x100 | int8 | - | expected, cluster only |
| `sphere-ip-10m.npy` | - | 10000000x769 | float32 | - | expected, cluster only |
| `spacev-sim-100k-0.3.npy` | - | 100000x100 | int8 | - | expected |
| `spacev-sim-100k-0.6.npy` | - | 100000x100 | int8 | - | expected |
| `spacev-sim-100k-0.99.npy` | - | 100000x100 | int8 | - | expected |
| `triviaqa-ip-sim-100k-0.6.npy` | - | 99990x769 | float32 | - | expected |
| `triviaqa-ip-sim-100k-0.99.npy` | - | 99907x769 | float32 | - | expected |
| `medrag-ip-docs.npy` | - | 23888832x769 | float32 | - | expected, cluster only |
| `base_pmids.npy` | - | 23888832 | int64 | - | expected, cluster only |
| `medrag_pmids.npy` | - | 23895135 | int64 | - | expected, cluster only |
| `medrag-ip_100k-requests.npy` | - | 100000x769 | float32 | - | expected |

- LAION-prompts: unit-norm CLIP ViT-B/32 vectors, so inner product, cosine and Euclidean rank the same and no coordinate is appended. `scripts/laion_data.py verify` checks the request file (shape and unit norms), the length of the row list and, once the shards are built, shard rows (sum 9,646,707) and `row_to_passage_id` against the shards' passage ids. Corpus row r is the r-th vector of the shards in order. Hubness is strong (the 1,000 most frequent images fill 16.8% of top-10 slots) and distances are flat (nearest at about 0.985 of the 10th's distance).
