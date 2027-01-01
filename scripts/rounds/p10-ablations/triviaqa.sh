#!/bin/bash
# p10-ablations: triviaqa
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p10-ablations triviaqa
