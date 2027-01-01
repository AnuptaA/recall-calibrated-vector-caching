#!/bin/bash
# p07-tsweep: triviaqa
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p07-tsweep triviaqa
