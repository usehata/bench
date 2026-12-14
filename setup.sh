#!/bin/bash
# What the bench needs beside the repository, made once in ~/.cache/hata-bench (or HATA_BENCH_DIR):
# the browser its checks look at pages with, the Python its office checks read files with, and the
# project the tasks on someone else's code are done in. Nothing is installed outside that folder.
set -euo pipefail
WORK="${HATA_BENCH_DIR:-$HOME/.cache/hata-bench}"
mkdir -p "$WORK/webcheck" "$WORK/venvs" "$WORK/repos"

# The checks of the web tasks open the page in Chromium
(cd "$WORK/webcheck" && { [ -d node_modules/playwright ] || npm install --silent playwright@1.56; } && npx playwright install chromium)

# The checks of the office tasks read .xlsx, .docx, .pptx and .pdf
[ -d "$WORK/venvs/office" ] || python3 -m venv "$WORK/venvs/office"
"$WORK/venvs/office/bin/pip" install -q openpyxl==3.1.5 python-docx==1.2.0 python-pptx==1.0.2 pypdf==7.3.1

# Jinja at a tag, for the tasks on a project that is not Hata; its tests run against the copy of a task
[ -d "$WORK/repos/jinja" ] || git clone -q --depth 1 --branch 3.1.6 https://github.com/pallets/jinja "$WORK/repos/jinja"
[ -d "$WORK/venvs/jinja" ] || python3 -m venv "$WORK/venvs/jinja"
"$WORK/venvs/jinja/bin/pip" install -q pytest==9.2.0 trio==0.35.0 markupsafe==3.0.4
echo "$WORK/copy/src" > "$("$WORK/venvs/jinja/bin/python" -c 'import site; print(site.getsitepackages()[0])')/jinja-of-the-task.pth"
# Commander.js at a tag: its tests run with node --test and need nothing installed
[ -d "$WORK/repos/commander" ] || git clone -q --depth 1 --branch v15.1.0 https://github.com/tj/commander.js "$WORK/repos/commander"
echo "Ready: $WORK"
