#!/bin/bash
# u103-recal-state-medrag-drift: medrag
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u103-recal-state-medrag-drift medrag
