#!/bin/sh
# Fetch the evaluation datasets, one mode per dataset, then verify them.
#   sh scripts/fetch_data.sh --spacev --triviaqa --sphere [--dry-run]
#   sh scripts/fetch_data.sh --all [--dry-run]    (LAION is never part of --all)
#   sh scripts/fetch_data.sh --list
# The Drive data folder comes from RECAL_DRIVE_DATA or .env.local; files already in place need no Drive access.
# Needs gdown and numpy: FETCH_PY, else .venv-fetch, else .venv-core (python3 -m venv .venv-fetch && .venv-fetch/bin/pip install gdown numpy).
# Free space is checked before every download. Data stays gitignored.
set -e
cd "${RECAL_REPO:-$(cd "$(dirname "$0")/.." && pwd)}"
PY=${FETCH_PY:-.venv-fetch/bin/python}
[ -x "$PY" ] || PY=.venv-core/bin/python
[ -x "$PY" ] || { echo "no Python with gdown found: create .venv-fetch (pip install gdown numpy) or set FETCH_PY" >&2; exit 1; }
"$PY" -m scripts.data_fetch "$@"
for arg in "$@"; do
  case "$arg" in --dry-run|--list) exit 0 ;; esac
done
DIR=${AKER_DIR:-datasets/aker}
for arg in "$@"; do
  case "$arg" in
    --spacev|--all) "$PY" scripts/verify_data.py spacev --dir "$DIR" ;;
  esac
  case "$arg" in
    --sphere|--all) "$PY" scripts/verify_data.py sphere --dir "$DIR" ;;
  esac
  case "$arg" in
    --triviaqa|--all) "$PY" scripts/verify_data.py triviaqa --dir "$DIR" ;;
  esac
  case "$arg" in
    --laion) "$PY" scripts/verify_data.py laion ;;
  esac
  case "$arg" in
    --medrag|--all) "$PY" scripts/verify_data.py medrag --aker-dir "$DIR" ;;
  esac
done
