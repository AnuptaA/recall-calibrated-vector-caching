#!/bin/bash
# u179-throughput-replay03-tq06-medrag: triviaqa 0.6 at 0.3% hosted on medrag (ReCal, Aker, Proximity+, QVCache, node cache)
cd "${RECAL_REPO:-.}" || exit 1
PY="${RECAL_PY:-.venv-core/bin/python}"
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
export RECAL_S3_LABEL=triviaqa-medrag RECAL_OWN_LATENCY=1
exec "$PY" scripts/rounds/run.py u179-throughput-replay03-tq06-medrag triviaqa
