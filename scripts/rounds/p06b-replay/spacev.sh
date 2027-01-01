#!/bin/bash
# p06b-replay: spacev
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p06b-replay spacev
