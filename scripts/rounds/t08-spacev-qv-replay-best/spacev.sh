#!/bin/bash
# t08-spacev-qv-replay-best: spacev (anchored throughput replay of the changed QVCache picks)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
export RECAL_AKER_TAG=_pbcc2
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py t08-spacev-qv-replay-best spacev
