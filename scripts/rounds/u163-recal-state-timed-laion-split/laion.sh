#!/bin/bash
# u163-recal-state-timed-laion-split: laion (untimed state run first, then timed steps, serial)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u163-recal-state-timed-laion-split laion
