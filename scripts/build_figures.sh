#!/usr/bin/env bash
# Compile TikZ figures to PDF (for the book) and SVG (for the web), next to
# their .tex source (DECISIONS.md, decisions 5b and 5g).
#
# Usage:
#   bash scripts/build_figures.sh                 # every figure whose .pdf is older than its .tex
#   bash scripts/build_figures.sh path/to/fig.tex # just these figures
#
# Needs lualatex and dvisvgm from a TeX Live install (not part of pixi;
# see decision 2f). Figures generated from data (e.g. the Ising lattices)
# have a Python script next to them; run that first.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ "$#" -gt 0 ]; then
  files=("$@")
else
  files=()
  for tex in chapters/*/figures/*.tex; do
    # Skip fragments that another figure \input's (e.g. generated paths).
    grep -q '\\documentclass' "$tex" || continue
    pdf="${tex%.tex}.pdf"
    if [ ! -e "$pdf" ] || [ "$tex" -nt "$pdf" ] ||
       { grep -q _tikz-common "$tex" && [ _tikz-common.tex -nt "$pdf" ]; }; then
      files+=("$tex")
    fi
  done
fi

for tex in "${files[@]}"; do
  dir=$(dirname "$tex"); name=$(basename "$tex" .tex)
  echo "building $tex"
  (cd "$dir" &&
   lualatex -interaction=nonstopmode -halt-on-error "$name.tex" > /dev/null &&
   dvisvgm --pdf --font-format=woff2 "$name.pdf" -o "$name.svg" 2> /dev/null &&
   rm -f "$name.aux" "$name.log")
done
