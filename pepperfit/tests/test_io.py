# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
import numpy as np
import pytest

from pepperfit.io import parse_pm, read_titrations


def test_example_doc2_layout(example_paths):
    hbc = read_titrations(example_paths["doc2"], "HBC530 titration")
    mg = read_titrations(example_paths["doc2"], "MgCl2 titration")
    assert (len(hbc), len(mg)) == (144, 125)
    assert hbc[0].construct == "WT" and hbc[0].replicate == 1
    assert len(hbc[0].conc_molar) == 12
    assert hbc[0].conc_molar[0] == pytest.approx(3.333e-6)
    assert mg[0].conc_molar[0] == pytest.approx(0.05)
    # error columns are paired with the right replicate
    assert np.isfinite(hbc[0].error).all()
    # the three series that were measured with a 10 uM top point lack the lowest concentration
    missing = [c for c in hbc if np.isnan(c.signal).any()]
    assert sorted((c.construct, c.replicate) for c in missing) == [
        ("A36C/C37G", 1), ("U19C", 1), ("U38A/G40A", 1)
    ]


def test_parse_pm_variants():
    assert parse_pm("7.95 ± 1.48") == {"kind": "value", "mean": 7.95, "sd": 1.48, "mean_dp": 2, "sd_dp": 2}
    assert parse_pm("929 ± 218")["mean_dp"] == 0
    assert parse_pm("ND") == {"kind": "ND"}
    assert parse_pm("NA") == {"kind": "NA"}
    assert parse_pm("> 3.33 µM")["kind"] == "limit"
    assert parse_pm(3)["kind"] == "count"
    assert parse_pm("0.080 ± 0.008")["sd"] == pytest.approx(0.008)
    assert parse_pm("-0.00 ± 0.16")["mean"] == 0.0
