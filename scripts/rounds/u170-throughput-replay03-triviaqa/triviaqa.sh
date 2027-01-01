#!/bin/bash
# u170-throughput-replay03-triviaqa: triviaqa (throughput replay at 0.3% memory, TriviaQA 0.99 (triviaqa))
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u170-throughput-replay03-triviaqa triviaqa
