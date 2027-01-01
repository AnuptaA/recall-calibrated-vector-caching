#!/bin/bash
# u144-recal-state-spacev-drift3: spacev (SPACEV drift)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u144-recal-state-spacev-drift3 spacev
