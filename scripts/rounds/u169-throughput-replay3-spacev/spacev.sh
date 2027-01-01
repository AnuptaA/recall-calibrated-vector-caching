#!/bin/bash
# u169-throughput-replay3-spacev: spacev (throughput replays at 3% memory)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u169-throughput-replay3-spacev spacev
