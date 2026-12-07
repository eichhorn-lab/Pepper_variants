# pepperplot

Build quantitative manuscript and SI figure panels from a
[`pepperfit`](../pepperfit) `construct_summary.csv`.

For the full Document 2 → fit → figures pipeline, see [`../README.md`](../README.md).
This package also runs standalone using the bundled example data (the included
`construct_summary.csv` matches a pepperfit example run).

> **Provenance.** Written on 2026-12-07 with AI assistance (Cursor Auto / Composer).

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Quick start

```bash
pepperplot examples/data/construct_summary.csv \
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

Each figure is written as **both** `.pdf` and `.png` under `output/maintext/` or
`output/supplemental/`.

## Figures produced

| Output | Panel | Notes |
|--------|-------|-------|
| `maintext/Figure2A.pdf` (+ `.png`) | Fig. 2A | fold KD / fold Mg½ / rel FImax |
| `maintext/Figure2C.pdf` (+ `.png`) | Fig. 2C | ITC vs fluorescence-assay ΔΔG (no U17A; no point labels) |
| `maintext/Figure3F.pdf` (+ `.png`) | Fig. 3F | Layer1–2 affinity triad |
| `maintext/Figure4E.pdf` (+ `.png`) | Fig. 4E | P2/P1 pairs + P2 indels triad |
| `maintext/Figure4F.pdf` (+ `.png`) | Fig. 4F | Turner ΔΔG_fold vs ΔΔG_HBC |
| `maintext/Figure4G.pdf` (+ `.png`) | Fig. 4G | J1/2 (C6–U12) triad |
| `maintext/Figure4H.pdf` (+ `.png`) | Fig. 4H | J1/2 indel positional ΔΔG_HBC |
| `maintext/Figure5A.pdf` (+ `.png`) | Fig. 5A | ΔΔG_HBC vs rel FImax |
| `maintext/Figure5B.pdf` (+ `.png`) | Fig. 5B | ΔΔG_Mg vs ΔΔG_HBC |
| `maintext/Figure5C.pdf` (+ `.png`) | Fig. 5C | near-WT overlays, normalized FI |
| `maintext/Figure5D.pdf` (+ `.png`) | Fig. 5D | near-WT overlays, FI ×10⁵ RFU |
| `supplemental/FigureS18.pdf` (+ `.png`) | Fig. S18 | replicate KD / Mg½ / FImax + HBC vs Mg |
| `supplemental/FigureS20.pdf` (+ `.png`) | Fig. S20 | absolute KD / Mg½ / FImax |
| `supplemental/FigureS21.pdf` (+ `.png`) | Fig. S21 | ΔΔG HBC + Mg |
| `supplemental/FigureS25.pdf` (+ `.png`) | Fig. S25 | Turner ΔΔG_fold vs ΔΔG_HBC (P1, P3) |
| `supplemental/FigureS26.pdf` (+ `.png`) | Fig. S26 | rel FImax vs ΔΔG_Mg |

Out of scope for this package: structure cartoons, chemistry schemes, titration-curve
grids, and raw ITC thermograms (Fig. 1, 2B, 3A–E, 4A–D, 6; Fig. S1–S17, S19, S22–S24).

Bar and correlation panels use the `construct_summary.csv` you pass in. Fig. S18
replicate–replicate panels additionally need the curated replicate-fit CSVs.

## Inputs

| File | Role |
|------|------|
| `construct_summary.csv` | pepperfit means (required) |
| `construct_layers.csv` | SI layer + `apt_num` for colors / order (bundled) |
| `ITC_ddG_points.csv` | ITC ΔΔG for Fig. 2C (5% DMSO averages from Supplementary Document 4); fluorescence ΔΔG from the summary. WT ΔΔG error = ITC absolute ΔG SD |
| `SupplementalDocument_4_final.xlsx` | Source ITC table (bundled); `ITC_ddG_points.csv` is derived from its 5% DMSO Average rows |
| `nn_P2_P1_pair_swaps.csv` | Turner NN ΔΔG_fold for Fig. 4F; y-values from pepperfit |
| `nn_P1_only_stem_vs_ddG_HBC.csv` | Turner NN P1 stem ΔΔG_fold for Fig. S25 |
| `nn_P3_only_stem_vs_ddG_HBC.csv` | Turner NN P3 stem ΔΔG_fold for Fig. S25 |
| `SupplementalDocument_2_final.xlsx` | Raw HBC curves for Fig. 5C/5D |
| `curated_replicate_fits_LIG_t15.csv` | Per-replicate HBC fits for Fig. S18 A/C |
| `curated_replicate_fits_MG_t15.csv` | Per-replicate Mg fits for Fig. S18 B/D |

## Tests

```bash
pytest
```

## License

MIT License — see [`LICENSE`](LICENSE). Copyright (c) 2026 Eichhorn Lab.
