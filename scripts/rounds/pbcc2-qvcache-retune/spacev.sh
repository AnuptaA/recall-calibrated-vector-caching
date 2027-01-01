#!/bin/bash
# pbcc2-qvcache-retune: spacev (all eight cells; timed steps run here)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
export RECAL_AKER_TAG=_pbcc2
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py pbcc2-qvcache-retune spacev
