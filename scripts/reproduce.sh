#!/usr/bin/env bash
# Rebuild the paper's results with the package and compare them with the supplement's stored outputs.
# Set the paths below (or export them) before running.
set -euo pipefail

SUPPLEMENT="${SUPPLEMENT:-../supplement}"                       # the paper's supplement (results/ inside)
ADDITIONS="${ADDITIONS:-../supplement-additions}"               # the supplement additions (results_revision/ inside)
DATA="${DATA:-./data}"                                          # electricity.txt.gz, traffic.txt.gz, isone_hourly.csv.gz
OUT="${OUT:-./out}"

python scripts/reproduce_synthetic.py "$OUT/synthetic" --stored "$SUPPLEMENT/results/synthetic_validity_raw.csv"
python scripts/reproduce_run_s.py "$DATA/electricity.txt.gz" "$SUPPLEMENT/results/confirm4" "$OUT/run_s"
python scripts/reproduce_state_account.py "$DATA/electricity.txt.gz" "$ADDITIONS/results_revision/state_menu" "$OUT/state_electricity"
python scripts/reproduce_state_account.py "$DATA/traffic.txt.gz" "$ADDITIONS/results_revision/traffic" "$OUT/state_traffic"
python scripts/reproduce_state_account.py "$DATA/isone_hourly.csv.gz" "$ADDITIONS/results_revision/isone" "$OUT/state_isone"
