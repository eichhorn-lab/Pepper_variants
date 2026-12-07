# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
from openpyxl import load_workbook

from pepperfit.cli import main


def test_run_command(example_paths, tmp_path):
    code = main(
        [
            str(example_paths["doc2"]),
            "--config",
            str(example_paths["config"]),
            "--metadata",
            str(example_paths["metadata"]),
            "--out",
            str(tmp_path),
        ]
    )
    assert code == 0
    for name in (
        "replicate_fits.csv",
        "construct_summary.csv",
        "SupplementalDocument_3.xlsx",
        "classification_summary.md",
    ):
        assert (tmp_path / name).exists()
    wb = load_workbook(tmp_path / "SupplementalDocument_3.xlsx")
    assert wb.sheetnames == ["HBC Summary", "Mg²⁺ Summary"]
    assert wb["HBC Summary"]["A2"].value == "WT"
