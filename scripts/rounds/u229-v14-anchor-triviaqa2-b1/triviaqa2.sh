#!/bin/bash
# u229-v14-anchor-triviaqa2-b1: triviaqa2 (timed: the machine runs nothing else)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
PY="${RECAL_PY:-.venv-core/bin/python}"
"$PY" scripts/rounds/peer.py fetch-inputs || exit 1
export RECAL_OWN_LATENCY=1
export RECAL_S3_LABEL=triviaqa2
exec "$PY" scripts/rounds/run.py u229-v14-anchor-triviaqa2-b1 triviaqa
