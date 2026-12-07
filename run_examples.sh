#!/usr/bin/env bash
# End-to-end: pepperfit Document 2 → construct_summary → pepperplot figures.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "== pepperfit =="
cd "$ROOT/pepperfit"
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -e ".[dev]" -q
pepperfit examples/SupplementalDocument_2_final.xlsx \
  --config examples/config.yaml \
  --metadata examples/replicate_metadata.csv \
  --out results/
deactivate

echo "== pepperplot =="
cd "$ROOT/pepperplot"
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -e ".[dev]" -q
pepperplot "$ROOT/pepperfit/results/construct_summary.csv" \
  --layers examples/data/construct_layers.csv \
  --itc examples/data/ITC_ddG_points.csv \
  --nn examples/data/nn_P2_P1_pair_swaps.csv \
  --nn-p1 examples/data/nn_P1_only_stem_vs_ddG_HBC.csv \
  --nn-p3 examples/data/nn_P3_only_stem_vs_ddG_HBC.csv \
  --doc2 examples/data/SupplementalDocument_2_final.xlsx \
  --lig-fits examples/data/curated_replicate_fits_LIG_t15.csv \
  --mg-fits examples/data/curated_replicate_fits_MG_t15.csv \
  --out output/
deactivate

echo "Done."
echo "  pepperfit → $ROOT/pepperfit/results/"
echo "  pepperplot → $ROOT/pepperplot/output/"
