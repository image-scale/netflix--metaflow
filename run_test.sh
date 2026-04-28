#!/bin/bash
set -eo pipefail

export PYTHONDONTWRITEBYTECODE=1
export PYTHONUNBUFFERED=1
export CI=true
export USERNAME=testuser
export METAFLOW_USER=testuser

cd /workspace/metaflow

rm -rf .pytest_cache

pytest -v --tb=short -p no:cacheprovider --no-cov --timeout=120 \
    test/unit/ \
    test/cmd/ \
    2>&1

