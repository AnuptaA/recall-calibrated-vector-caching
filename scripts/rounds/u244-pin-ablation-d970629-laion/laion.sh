#!/bin/bash
# u244-pin-ablation-d970629-laion: laion (untimed, 4 at once; stored commit d970629 plus round files only)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u244-pin-ablation-d970629-laion laion
