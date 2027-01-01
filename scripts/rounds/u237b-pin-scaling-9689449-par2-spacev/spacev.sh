#!/bin/bash
# u237b-pin-scaling-9689449-par2-spacev: spacev (untimed, 2 at once; stored commit 9689449 plus round files only)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
export RECAL_S3_LABEL=spacev-on-spacev
export RECAL_PAR=2
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u237b-pin-scaling-9689449-par2-spacev spacev
