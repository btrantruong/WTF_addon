#!/usr/bin/env bash
set -euo pipefail

command -v quarto >/dev/null 2>&1 || { echo "quarto not found"; exit 1; }

INPUT_QMD="${1:-slides.qmd}"
OUTPUT_DIR="${2:-rendered}"
LOG_DIR="${3:-build/logs}"

mkdir -p "$OUTPUT_DIR" "$LOG_DIR"

HTML_LOG="$LOG_DIR/render-html.log"
PDF_LOG="$LOG_DIR/render-pdf.log"

quarto render "$INPUT_QMD" --output-dir "$OUTPUT_DIR" >"$HTML_LOG" 2>&1

echo "[OK] rendered HTML deck to $OUTPUT_DIR"
echo "[OK] html log: $HTML_LOG"

if [[ "${RENDER_PDF:-0}" == "1" ]]; then
  quarto render "$INPUT_QMD" --to pdf --output-dir "$OUTPUT_DIR" >"$PDF_LOG" 2>&1
  echo "[OK] rendered PDF deck to $OUTPUT_DIR"
  echo "[OK] pdf log: $PDF_LOG"
fi
