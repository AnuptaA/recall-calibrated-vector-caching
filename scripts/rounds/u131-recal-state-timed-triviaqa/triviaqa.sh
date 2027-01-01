#!/bin/bash
# u131-recal-state-timed-triviaqa: triviaqa (timed, serial)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u131-recal-state-timed-triviaqa triviaqa
