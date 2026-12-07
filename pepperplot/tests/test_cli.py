# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
from __future__ import annotations

from pathlib import Path

from pepperplot.catalog import MAINTEXT, SUPPLEMENTAL, all_specs
from pepperplot.cli import main


def test_catalog_figure_ids() -> None:
    ids = {s.figure_id for s in all_specs()}
    assert ids == {
        "Fig2A",
        "Fig2C",
        "Fig3F",
        "Fig4E",
        "Fig4F",
        "Fig4G",
        "Fig4H",
        "Fig5A",
        "Fig5B",
        "Fig5C",
        "Fig5D",
        "FigS18",
        "FigS20",
        "FigS21",
        "FigS25",
        "FigS26",
    }


def test_cli_builds_pdf_and_png(
    summary_csv: Path,
    layers_csv: Path,
    itc_csv: Path,
    tmp_path: Path,
) -> None:
    data = summary_csv.parent
    out = tmp_path / "out"
    rc = main(
        [
            str(summary_csv),
            "--layers",
            str(layers_csv),
            "--itc",
            str(itc_csv),
            "--nn",
            str(data / "nn_P2_P1_pair_swaps.csv"),
            "--nn-p1",
            str(data / "nn_P1_only_stem_vs_ddG_HBC.csv"),
            "--nn-p3",
            str(data / "nn_P3_only_stem_vs_ddG_HBC.csv"),
            "--doc2",
            str(data / "SupplementalDocument_2_final.xlsx"),
            "--lig-fits",
            str(data / "curated_replicate_fits_LIG_t15.csv"),
            "--mg-fits",
            str(data / "curated_replicate_fits_MG_t15.csv"),
            "--out",
            str(out),
        ]
    )
    assert rc == 0
    for spec in MAINTEXT + SUPPLEMENTAL:
        pdf = out / spec.section / spec.filename
        png = pdf.with_suffix(".png")
        assert pdf.is_file(), spec.filename
        assert png.is_file(), png.name
