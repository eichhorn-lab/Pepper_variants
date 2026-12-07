# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Command-line interface: build main-text and supplemental manuscript PDFs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .build import build_figures


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="pepperplot",
        description=(
            "Reproduce Pepper Fisher manuscript / SI bar and correlation figures "
            "from a pepperfit construct_summary.csv."
        ),
    )
    ap.add_argument("--version", action="version", version=f"pepperplot {__version__}")
    ap.add_argument(
        "summary",
        type=Path,
        help="pepperfit construct_summary.csv (means ± SD, ΔΔG, fold, status)",
    )
    ap.add_argument(
        "--layers",
        type=Path,
        required=True,
        help="construct_layers.csv (construct_name, si_layer, apt_num, display_name)",
    )
    ap.add_argument(
        "--itc",
        type=Path,
        default=None,
        help="ITC ΔΔG points CSV (required for Fig 2C; Fisher values taken from summary)",
    )
    ap.add_argument(
        "--nn",
        type=Path,
        default=None,
        help="Turner NN P2/P1 pair-swap CSV with ddGfold (required for Fig 4F)",
    )
    ap.add_argument(
        "--nn-p1",
        type=Path,
        default=None,
        help="Turner NN P1-only stem CSV with ddGfold (required for Fig S25)",
    )
    ap.add_argument(
        "--nn-p3",
        type=Path,
        default=None,
        help="Turner NN P3-only stem CSV with ddGfold (required for Fig S25)",
    )
    ap.add_argument(
        "--doc2",
        type=Path,
        default=None,
        help="Supplementary Document 2 .xlsx (raw HBC curves; required for Fig 5C/5D)",
    )
    ap.add_argument(
        "--lig-fits",
        type=Path,
        default=None,
        help="LIG curated_replicate_fits_t15.csv (required for Fig S18)",
    )
    ap.add_argument(
        "--mg-fits",
        type=Path,
        default=None,
        help="MG curated_replicate_fits_t15.csv (required for Fig S18)",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("pepperplot_output"),
        help="output directory (default: pepperplot_output); writes maintext/ and supplemental/",
    )
    ap.add_argument(
        "--section",
        choices=("all", "maintext", "supplemental"),
        default="all",
        help="which figure set to write (default: all)",
    )
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.section in ("all", "maintext") and args.itc is None:
        print(
            "warning: --itc not given; Fig 2C will fail. Pass examples/data/ITC_ddG_points.csv.",
            file=sys.stderr,
        )
    results = build_figures(
        args.summary,
        args.layers,
        args.out,
        itc_path=args.itc,
        nn_path=args.nn,
        nn_p1_path=args.nn_p1,
        nn_p3_path=args.nn_p3,
        doc2_path=args.doc2,
        lig_fits_path=args.lig_fits,
        mg_fits_path=args.mg_fits,
        section=args.section,
    )
    n_ok = sum(1 for r in results if r.get("status") == "ok")
    n_skip = sum(1 for r in results if r.get("status") == "skipped")
    n_bad = sum(1 for r in results if r.get("status") not in {"ok", "skipped"})
    for r in results:
        status = r.get("status", "?")
        fig = r.get("figure_id", "?")
        path = r.get("file", "")
        extra = ""
        if r.get("missing"):
            extra = f"  (missing: {r['missing']})"
        if status == "ok" and "R2" in r:
            extra = f"  R²={r['R2']:.3f} n={r['n']}"
        if status == "skipped" and r.get("reason"):
            extra = f"  ({r['reason']})"
        print(f"[{status}] {r.get('section', ''):12} {fig:20} → {Path(path).name}{extra}")
    msg = f"Wrote {n_ok}/{len(results)} figures under {args.out}/"
    if n_skip:
        msg += f"  skipped={n_skip}"
    print(msg)
    return 0 if n_bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
