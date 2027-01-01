#!/bin/bash
# p99zzs9-v6-spacev099-latency: spacev
cd "${RECAL_REPO:-.}" || exit 1
exec "${RECAL_PY:-.venv-core/bin/python}" scripts/rounds/run.py p99zzs9-v6-spacev099-latency spacev
