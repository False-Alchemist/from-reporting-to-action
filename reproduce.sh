#!/bin/sh
set -eu
cd "$(dirname "$0")"
test -x .venv/bin/python || python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if [ "${1:-}" = "--refresh" ]; then
    .venv/bin/python -m research.kenya
    .venv/bin/python -m research.collect
fi
.venv/bin/python -m research.analyze
.venv/bin/python -m research.verify
.venv/bin/python -m unittest discover -s tests -v
