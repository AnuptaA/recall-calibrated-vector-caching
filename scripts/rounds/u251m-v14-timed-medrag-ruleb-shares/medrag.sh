#!/bin/bash
# u251m-v14-timed-medrag-ruleb-shares: medrag (timed: the machine runs nothing else)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
PY="${RECAL_PY:-.venv-core/bin/python}"
exec "$PY" scripts/rounds/run.py u251m-v14-timed-medrag-ruleb-shares medrag
