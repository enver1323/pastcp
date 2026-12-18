#!/bin/sh
# Builds main.tex and then notes.tex (which reads main.aux) in one clean copy of the paper folder, and prints checks.
# Usage: sh build.sh [paper folder]   (default: paper)
set -e
SRC=${1:-paper}
B=$(mktemp -d /tmp/tex.XXXXXX)
find "$SRC" -maxdepth 1 -type f ! -name ".*" ! -name "*.aux" ! -name "*.log" ! -name "*.out" ! -name "main.pdf" ! -name "notes.pdf" -exec cp {} "$B"/ \;
for d in main notes; do
  (cd "$B" && for i in 1 2 3; do pdflatex -no-shell-escape -interaction=nonstopmode "$d.tex" > /dev/null || true; done)
  echo "$d: overfull $(grep -c 'Overfull' "$B/$d.log" || true), undefined $(grep -ci 'undefined' "$B/$d.log" || true)"
done
echo "built in $B"
