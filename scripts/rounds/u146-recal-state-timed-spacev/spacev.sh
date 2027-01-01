#!/bin/bash
# u146-recal-state-timed-spacev: spacev (SPACEV timed)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u146-recal-state-timed-spacev spacev
