#!/usr/bin/env bash
set -e
git pull --ff-only origin feat/upgrade-2027
python -m py_compile app/excel_engine/*.py app/email_engine/*.py
sha256sum app/excel_engine/*.py app/email_engine/*.py > out/upgrade.sha256
