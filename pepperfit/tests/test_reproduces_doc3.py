# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""End-to-end: Supplementary Document 2 -> fit -> Supplementary Document 3."""

import pandas as pd
import pytest
from openpyxl import load_workbook

from pepperfit import Config, run, write_doc3_xlsx


def test_construct_classification_counts(example_results):
    assert example_results.classification_counts("hbc") == {
        "determined": 41,
        "ND": 15,
        "unsaturated": 4,
    }
    assert example_results.classification_counts("mg") == {
        "determined": 40,
        "ND": 16,
        "unsaturated": 4,
    }
    for key in ("hbc", "mg"):
        assert sum(example_results.classification_counts(key).values()) == 60


def test_unsaturated_constructs(example_results):
    c = example_results.constructs.set_index("construct")
    assert set(c.index[c["hbc_status"] == "unsaturated"]) == {
        "Pepper-top",
        "G14A-C43U/ΔC15-ΔG42",
        "U12.1U/G14C-C43G/C15G-G42C",
        "G18U",
    }


def test_writes_doc3_with_expected_layout(example_results, tmp_path):
    path = write_doc3_xlsx(example_results, tmp_path / "SupplementalDocument_3.xlsx")
    wb = load_workbook(path)
    assert wb.sheetnames == ["HBC Summary", "Mg²⁺ Summary"]
    hbc = wb["HBC Summary"]
    assert hbc["A1"].value == "Construct Name"
    assert hbc["A2"].value == "WT"
    assert "±" in str(hbc["B2"].value)
    # A36C/C37G is fitted from Document 2 (no special case)
    names = [row[0].value for row in hbc.iter_rows(min_row=2, max_col=1)]
    assert "A36C/C37G" in names
    row = names.index("A36C/C37G") + 2
    assert hbc.cell(row, 2).value == "346 ± 44"


def test_wt_relative_values_are_zero_for_wt(example_results):
    wt = example_results.constructs.set_index("construct").loc["WT"]
    assert wt["hbc_ddG"] == pytest.approx(0.0, abs=1e-12)
    assert wt["hbc_fold"] == pytest.approx(1.0)
    assert wt["hbc_rel_fimax"] == pytest.approx(100.0)


def test_without_metadata_fits_still_run(example_paths):
    cfg = Config.from_yaml(example_paths["config"])
    res = run(example_paths["doc2"], cfg, None)
    fits = res.replicate_fits
    assert isinstance(fits, pd.DataFrame) and len(fits) == 269
    # without per-replicate temperatures the nominal 298.15 K is used throughout
    assert (fits["temperature_c"] == 25.0).all()
    assert (fits["delta_g_kcal_mol"] - fits["delta_g_nominal_kcal_mol"]).abs().max() == 0.0


def test_measured_plate_temperatures_shift_dg_slightly(example_results):
    f = example_results.replicate_fits.dropna(subset=["delta_g_kcal_mol"])
    shift = (f["delta_g_kcal_mol"] - f["delta_g_nominal_kcal_mol"]).abs()
    assert 0.0 < shift.max() < 0.25  # plates ran at 25.0-26.7 C instead of 25.0 C
