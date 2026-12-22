#!/bin/bash
# light job (under 1 GB, about a minute): run directly
cd "$(dirname "$0")" && PYTHONPATH=../../../../src exec ../../../../.venv/bin/python -W ignore "$@"
