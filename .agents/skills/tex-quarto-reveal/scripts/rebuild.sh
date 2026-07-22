#!/usr/bin/env bash
# rebuild.sh — assemble slides.qmd from slides/*.md then render to HTML
# Usage: bash rebuild.sh <deck_dir>
#
# deck_dir must contain _header.yml and slides/
# Rendered output goes to <deck_dir>/rendered/

set -euo pipefail

DECK_DIR="${1:-.}"
DECK_DIR="$(cd "$DECK_DIR" && pwd)"

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
ASSEMBLE="$SKILL_DIR/scripts/assemble_slides.py"
RENDER="$SKILL_DIR/scripts/render_deck.sh"

command -v python3 >/dev/null 2>&1 || { echo "[ERROR] python3 not found"; exit 1; }
command -v quarto  >/dev/null 2>&1 || { echo "[ERROR] quarto not found";  exit 1; }

echo "=== Assembling slides.qmd from slides/*.md ==="
python3 "$ASSEMBLE" "$DECK_DIR"

echo ""
echo "=== Rendering slides.qmd ==="
bash "$RENDER" "$DECK_DIR/slides.qmd" "$DECK_DIR/rendered"

echo ""
echo "=== Done: $DECK_DIR/rendered/slides.html ==="
