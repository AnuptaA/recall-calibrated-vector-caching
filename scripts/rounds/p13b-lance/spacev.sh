#!/bin/bash
# p13b-lance: spacev
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p13b-lance spacev
