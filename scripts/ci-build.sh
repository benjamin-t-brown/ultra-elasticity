#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

emcmake cmake -S . -B build/wasm
cmake --build build/wasm -j"$(nproc)"
ls -lh web/ULTRAELASTICITY.*
