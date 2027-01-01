#!/bin/bash
# pbc7b-aker-budget-rerun: triviaqa
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py pbc7b-aker-budget-rerun triviaqa
