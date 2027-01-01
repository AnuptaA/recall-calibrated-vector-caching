#!/bin/bash
# u237-pin-scaling-6b275ca-spacev: spacev (untimed, 4 at once; stored commit 6b275ca plus round files only)
cd "${RECAL_REPO:-.}" || exit 1
export RECAL_BUCKET="${RECAL_BUCKET:?set RECAL_BUCKET}"
export RECAL_S3_LABEL=spacev-on-spacev
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py u237-pin-scaling-6b275ca-spacev spacev
