#!/bin/bash
# p03-aker: triviaqa
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p03-aker triviaqa
