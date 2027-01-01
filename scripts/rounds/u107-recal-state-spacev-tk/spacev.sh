#!/bin/bash
# u107-recal-state-spacev-tk: spacev
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u107-recal-state-spacev-tk spacev
