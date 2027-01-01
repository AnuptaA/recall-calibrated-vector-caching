#!/bin/bash
# u203-v14-timed-spacev: spacev (timed: the machine runs nothing else)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
PY="${RECAL_PY:-.venv-core/bin/python}"
"$PY" scripts/rounds/run.py u203-v14-timed-spacev spacev || exit 1
export RECAL_S3_LABEL=triviaqa-spacev
exec "$PY" scripts/rounds/run.py u203-v14-timed-spacev triviaqa
