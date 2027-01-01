#!/bin/bash
# p12-drift: spacev
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p12-drift spacev
