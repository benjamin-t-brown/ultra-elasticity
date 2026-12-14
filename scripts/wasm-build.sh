#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
EMSDK_DIR="${EMSDK:-/c/progs/emsdk}"

export PATH="$EMSDK_DIR:$EMSDK_DIR/upstream/emscripten:/ucrt64/bin:/usr/bin:$PATH"
export EMSDK="$EMSDK_DIR"
export EM_CONFIG="C:/progs/emsdk/.emscripten"
if [[ -d "/c/progs/emsdk/python" ]]; then
  PY_EXE=$(find /c/progs/emsdk/python -maxdepth 2 -name python.exe 2>/dev/null | head -1)
  if [[ -n "$PY_EXE" ]]; then
    export EMSDK_PYTHON="$(cygpath -m "$PY_EXE")"
  fi
fi

if [[ "$TEMP" == /tmp* ]] || [[ -z "$TEMP" ]]; then
  export TEMP="$(cygpath -w "$USERPROFILE" 2>/dev/null)/AppData/Local/Temp"
  export TMP="$TEMP"
fi

cd "$PROJECT_DIR"
if [[ "$1" == "clean" ]]; then
  rm -rf "$PROJECT_DIR/build/wasm"
fi

cmake --preset wasm
cmake --build --preset wasm
ls -lh "$PROJECT_DIR/web/ULTRAELASTICITY."*
