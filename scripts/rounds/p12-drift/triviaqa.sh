#!/bin/bash
# p12-drift: triviaqa
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p12-drift triviaqa
