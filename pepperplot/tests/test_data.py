# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from pepperplot.data import (
    format_label,
    load_construct_table,
    load_itc_points,
    order_all_constructs_colab,
    select_by_construct_names,
)


def test_format_label_keeps_hyphen_double_mutant() -> None:
    assert format_label("C44U-G13A") == "C44U-G13A"
    assert format_label("delC10") == "ΔC10"


def test_load_construct_table(summary_csv: Path, layers_csv: Path) -> None:
    df = load_construct_table(summary_csv, layers_csv)
    assert len(df) == 60
    need = {
        "ddG_lig",
        "KD_fold_lig",
        "rel_FImax_lig",
        "nd_lig",
        "censor_unsaturated",
        "si_layer",
        "color",
    }
    assert need.issubset(df.columns)
    wt = df.loc[df["is_wt"]].iloc[0]
    assert wt["construct_name"] == "WT"
    assert wt["ddG_lig"] == pytest.approx(0.0)
    assert wt["KD_fold_lig"] == pytest.approx(1.0)
    unsat = df.loc[df["censor_unsaturated"]]
    assert len(unsat) == 4
    assert unsat["ddG_lig"].isna().all()
    assert not unsat["nd_lig"].any()
    assert (df["construct_name"] == "C44U-G13A").any()
    assert df.loc[df["construct_name"] == "C44U-G13A", "si_layer"].iloc[0] == "Layer5"


def test_order_and_group_lookup(summary_csv: Path, layers_csv: Path) -> None:
    df = load_construct_table(summary_csv, layers_csv)
    ordered = order_all_constructs_colab(df)
    assert bool(ordered.iloc[0]["is_wt"]) or ordered.iloc[0]["si_layer"] == "WT"
    sub, missing = select_by_construct_names(df, ["WT", "C44U-G13A", "no_such"])
    assert "no_such" in missing
    assert list(sub["construct_name"]) == ["WT", "C44U-G13A"]


def test_itc_fisher_matches_summary(summary_csv: Path, layers_csv: Path, itc_csv: Path) -> None:
    df = load_construct_table(summary_csv, layers_csv)
    pts = load_itc_points(itc_csv, df, exclude_u17a=True)
    assert "U17A" not in set(pts["construct_name"].astype(str))
    wt = pts.loc[pts["construct_name"] == "WT"].iloc[0]
    assert wt["Fisher_ddG"] == pytest.approx(0.0)
    # WT ΔΔG error uses method replicate variance (ITC absolute ΔG SD)
    assert float(wt["ITC_ddG_std"]) == pytest.approx(0.18)
    assert float(wt["Fisher_ddG_std"]) > 0
    s = float(df.loc[df["construct_name"] == "ΔC10", "ddG_lig"].iloc[0])
    p = float(pts.loc[pts["construct_name"] == "ΔC10", "Fisher_ddG"].iloc[0])
    assert p == pytest.approx(s)
    pts_all = load_itc_points(itc_csv, df, exclude_u17a=False)
    merged = pts_all.merge(df[["construct_name", "ddG_lig"]], on="construct_name", how="left")
    assert np.allclose(
        merged["Fisher_ddG"].to_numpy(float),
        merged["ddG_lig"].to_numpy(float),
        equal_nan=True,
    )
