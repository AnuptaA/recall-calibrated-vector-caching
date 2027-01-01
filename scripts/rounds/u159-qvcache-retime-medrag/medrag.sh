#!/bin/bash
# u159-qvcache-retime-medrag: medrag (timed, serial)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u159-qvcache-retime-medrag medrag
