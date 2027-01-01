#!/bin/bash
# p9zzb-replay-v6: medrag (timed)
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p9zzb-replay-v6 medrag
