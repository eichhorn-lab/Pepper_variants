# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Command-line interface: fit Document 2 and write Document 3."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .config import Config
from .doc3 import write_doc3_xlsx
from .pipeline import Results, run


def _write_outputs(results: Results, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    results.replicate_fits.to_csv(out / "replicate_fits.csv", index=False)
    results.constructs.to_csv(out / "construct_summary.csv", index=False)
    doc3 = write_doc3_xlsx(results, out / "SupplementalDocument_3.xlsx")
    lines = ["# Construct classification", ""]
    for key in ("hbc", "mg"):
        c = results.classification_counts(key)
        lines.append(
            f"- {results.config.assays[key].label}: {c['determined']} determined, "
            f"{c['ND']} ND (no usable curve), {c['unsaturated']} unsaturated "
            f"(total {sum(c.values())})"
        )
    (out / "classification_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return doc3


def _print_classification(results: Results) -> None:
    for key in ("hbc", "mg"):
        c = results.classification_counts(key)
        print(
            f"{results.config.assays[key].label:>8}: determined={c['determined']}  "
            f"ND={c['ND']}  unsaturated={c['unsaturated']}  total={sum(c.values())}"
        )


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="pepperfit",
        description="Fit Supplementary Document 2 and write Supplementary Document 3.",
    )
    ap.add_argument("--version", action="version", version=f"pepperfit {__version__}")
    ap.add_argument(
        "doc2",
        type=Path,
        help="Supplementary Document 2 (.xlsx, raw titration curves)",
    )
    ap.add_argument("--config", type=Path, required=True, help="YAML run configuration")
    ap.add_argument(
        "--metadata",
        type=Path,
        default=None,
        help="optional replicate_metadata.csv (temperatures, excluded points)",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("pepperfit_output"),
        help="output directory (default: pepperfit_output)",
    )
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    config = Config.from_yaml(args.config)
    results = run(args.doc2, config, args.metadata)
    doc3 = _write_outputs(results, args.out)
    _print_classification(results)
    print(f"Wrote {doc3}")
    print(f"Wrote results to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
