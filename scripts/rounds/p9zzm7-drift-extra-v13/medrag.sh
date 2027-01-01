#!/bin/bash
# p9zzm7-drift-extra-v13: medrag
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p9zzm7-drift-extra-v13 medrag
