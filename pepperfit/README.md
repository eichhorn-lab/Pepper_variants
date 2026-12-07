# pepperfit

Fit Pepper–HBC530 fluorescence titrations from the raw curves in **Supplementary
Document 2** and write **Supplementary Document 3**.

`pepperfit` is a small, tested Python package that fits Hill models to the deposited
titration curves (scipy bounded least-squares), applies ND / unsaturated rules, and
aggregates replicate means into the Document 3 summary tables.

> **Provenance.** Written on 2026-12-07 with AI assistance (Cursor Auto / Composer).
> Source files carry the same header.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"      # drop [dev] if you do not need pytest / ruff
```

Python ≥ 3.10; dependencies: numpy, scipy, pandas, openpyxl, pyyaml.

## Quick start

```bash
pepperfit examples/SupplementalDocument_2_final.xlsx \
  --config examples/config.yaml \
  --metadata examples/replicate_metadata.csv \
  --out results/
```

Expected output:

```
  HBC530: determined=41  ND=15  unsaturated=4  total=60
    Mg2+: determined=40  ND=16  unsaturated=4  total=60
Wrote results/SupplementalDocument_3.xlsx
Wrote results to results/
```

Output files in `results/`:

| File | Content |
|------|---------|
| `SupplementalDocument_3.xlsx` | fitted summary in the Document 3 layout (HBC Summary + Mg²⁺ Summary) |
| `replicate_fits.csv` | one row per replicate curve: KD, FImax, FImin, Hill *n*, R², ΔG, temperature, flags |
| `construct_summary.csv` | one row per construct: means ± SD, ΔΔG, fold change, relative FImax, status |
| `classification_summary.md` | counts of determined / ND / unsaturated constructs |

Library use:

```python
from pepperfit import Config, run, write_doc3_xlsx

cfg = Config.from_yaml("examples/config.yaml")
res = run("examples/SupplementalDocument_2_final.xlsx", cfg, "examples/replicate_metadata.csv")
write_doc3_xlsx(res, "SupplementalDocument_3.xlsx")
```

## Inputs

### Supplementary Document 2 (raw curves)

An `.xlsx` with two worksheets, `HBC530 titration` and `MgCl2 titration`. Column 1 is the
titrant concentration in molar (descending). Every following pair of columns is one
replicate: `<construct>_rep_<k>` (baseline-corrected signal, RFU) and
`<construct>_error_rep_<k>`. Empty cells (a concentration that was not measured) are
ignored. Column order defines construct order.

### `config.yaml` (curation decisions that cannot be read from the curves)

Fit settings per assay, the curated `force_nd` lists (flat or non-reproducible curves), and
`unsaturated_hbc` (curves that rise but do not saturate). See
[`examples/config.yaml`](examples/config.yaml).

### `replicate_metadata.csv` (optional)

Two things Document 2 does not store, per replicate (`assay` = `hbc`/`mg`, `construct`,
`replicate`):

* `temperature_c` – the plate-reader temperature of that run, used for ΔG = RT ln KD;
* `excluded_conc_molar` – concentrations (semicolon-separated) dropped from that fit.

Without this file the package falls back to 25.0 °C for ΔG and keeps every measured point.
For the bundled Pepper example, temperatures and point exclusions are needed to match the
lab's published means.

## What is fitted

| | HBC530 titration | Mg²⁺ titration |
|---|---|---|
| Model | binding-only Hill, `F = FImax / (1 + (KD/c)^n)` (3 parameters) | 4-parameter Hill, `F = FImin + (FImax − FImin) / (1 + (KD/c)^n)` |
| Hill *n* bounds | 0.5 – 2.0 | 0.05 – 5.0 |
| Offset | none (baseline already subtracted) | free, may be negative |
| ND if max signal below | 5000 RFU | 5000 RFU |
| Rejected if | two lowest concentrations both > 5000 RFU | – |
| Solver | `scipy.optimize.curve_fit`, trust-region reflective, bounded, `maxfev` 30000 | same, `maxfev` 20000 |

Common rules: KD bounds are `[min(c)·1e-6, max(c)·1e4]`; the initial KD is the geometric mean
of the concentrations and *n* starts at 1; a curve needs ≥ 4 points; a fit with R² < 0 is unusable.

**Aggregation.** A replicate contributes to a construct mean if its fit is usable and the
construct is not on the `force_nd` list. Means are arithmetic means of per-replicate values,
spreads are sample SDs (`ddof=1`, 0 for one replicate). ΔG is the mean of per-replicate
RT ln KD; ΔΔG = ΔG − ΔG(WT) with errors added in quadrature; fold change and relative FImax
are relative to WT with propagated errors. A construct without any usable replicate is
**ND**. Constructs in `unsaturated_hbc` are reported as `KD > 3.33 µM`; Hill *n*, FImax, ΔG,
ΔΔG, fold change, relative FImax and all Mg²⁺ values are **NA**. The `N replicates` column
counts usable replicates for determined constructs and measured replicates otherwise.

## Example result (bundled Document 2)

Running the example (`60` constructs, `144` HBC530 + `125` Mg²⁺ replicate curves):

* HBC530: 41 determined (WT + 40 variants), 15 ND (flat), 4 unsaturated (KD > 3.33 µM).
* Mg²⁺: 40 determined, 16 ND, 4 unsaturated.
* Of the 15 flat HBC530 constructs, 10 are rejected automatically (low signal) and 5 are on
  the curated `force_nd` list.

`pytest` checks these classification counts and that Document 3 is written with the expected
sheets and WT / A36C/C37G rows.

## Scope notes

Means and SDs are across biological replicates. Per-curve bootstrap standard errors are
not computed. Baseline subtraction is assumed to already be done in Document 2.

## Using your own data

Put your curves in the Document 2 layout, copy `examples/config.yaml`, list the constructs
you want forced to ND / flagged unsaturated, and run `pepperfit`. Omit `--metadata` if you
have no per-replicate temperatures or exclusions.

## Development

```bash
pip install -e ".[dev]"
ruff check src tests
pytest
```

Continuous integration (`.github/workflows/ci.yml`) runs both on Python 3.10 and 3.12.

## Layout

```
src/pepperfit/   package (models, fit, pipeline, doc3, io, config, cli)
tests/           unit tests + Document 2 → Document 3 end-to-end check
examples/        Document 2 example, config, replicate metadata
```

## License

MIT License — see [`LICENSE`](LICENSE). Copyright (c) 2026 Eichhorn Lab.
