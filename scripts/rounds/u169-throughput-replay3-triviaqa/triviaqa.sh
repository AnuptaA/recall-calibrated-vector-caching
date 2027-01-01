#!/bin/bash
# u169-throughput-replay3-triviaqa: triviaqa (throughput replay at 3% memory, TriviaQA 0.99 (triviaqa))
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u169-throughput-replay3-triviaqa triviaqa
