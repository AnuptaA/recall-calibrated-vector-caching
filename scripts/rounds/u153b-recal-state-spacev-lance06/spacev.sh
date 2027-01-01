#!/bin/bash
# u153b-recal-state-spacev-lance06: spacev (SPACEV LanceDB)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u153b-recal-state-spacev-lance06 spacev
