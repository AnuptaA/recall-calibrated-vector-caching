#!/bin/bash
# u170-throughput-replay03-spacev: spacev (throughput replays at 0.3% memory)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u170-throughput-replay03-spacev spacev
