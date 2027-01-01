#!/bin/bash
# p20-sensitivity: medrag
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p20-sensitivity medrag
