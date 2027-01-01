#!/bin/bash
# r01a-tune: spacev
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py r01a-tune spacev
