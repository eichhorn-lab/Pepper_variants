# Pepper_variants

Code for Pepper aptamer variant analysis from the Eichhorn Lab.

## Contents

| Path | Description |
|------|-------------|
| [`Pepper_X_raystructural_metal_survey.ipynb`](Pepper_X_raystructural_metal_survey.ipynb) | Colab notebook: X-ray structural metal-site survey and thermodynamic plots |
| [`pepperfit/`](pepperfit/) | Fit Supplementary Document 2 titration curves → Document 3 + `construct_summary.csv` |
| [`pepperplot/`](pepperplot/) | Build manuscript / SI quantitative figure panels from that summary |

## Quick start (pepperfit → pepperplot)

```bash
# 1) Fit Document 2
cd pepperfit
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pepperfit examples/SupplementalDocument_2_final.xlsx \
  --config examples/config.yaml \
  --metadata examples/replicate_metadata.csv \
  --out results/

# 2) Make figures from that summary
cd ../pepperplot
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pepperplot ../pepperfit/results/construct_summary.csv \
  --layers examples/data/construct_layers.csv \
  --itc examples/data/ITC_ddG_points.csv \
  --nn examples/data/nn_P2_P1_pair_swaps.csv \
  --nn-p1 examples/data/nn_P1_only_stem_vs_ddG_HBC.csv \
  --nn-p3 examples/data/nn_P3_only_stem_vs_ddG_HBC.csv \
  --doc2 examples/data/SupplementalDocument_2_final.xlsx \
  --lig-fits examples/data/curated_replicate_fits_LIG_t15.csv \
  --mg-fits examples/data/curated_replicate_fits_MG_t15.csv \
  --out output/
```

Or run `./run_examples.sh` from the repo root.

`pepperplot` can also be used alone with its bundled `examples/data/construct_summary.csv`.

See each package README for figure lists, inputs, and tests.

## License

MIT License — see [`LICENSE`](LICENSE). Copyright (c) 2026 Eichhorn Lab.
