# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Build main-text and supplemental PDFs from a pepperfit construct_summary."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd

from .catalog import FigureSpec, specs_for
from .construct_groups import GROUPS
from .data import (
    load_construct_table,
    order_all_constructs_colab,
    select_by_construct_names,
    select_layers,
)
from .plot_bars import (
    plot_all_ddg,
    plot_all_fold,
    plot_si_absolute_three,
    plot_three_panel_affinity,
)
from .plot_correlations import plot_ddg_lig_vs_mg, plot_ddg_vs_rel_fimax
from .plot_fig2_itc import plot_fig2c_itc_ddg
from .plot_fig4f import plot_fig4f
from .plot_fig4h import plot_fig4h
from .plot_fig5cd import plot_fig5c, plot_fig5d
from .plot_figs18 import plot_figs18
from .plot_figs25 import plot_figs25
from .style import setup_matplotlib

SectionArg = Literal["maintext", "supplemental", "all"]


def _group_frame(df: pd.DataFrame, group_key: str) -> tuple[pd.DataFrame, list[str]]:
    spec = GROUPS[group_key]
    if spec["mode"] == "layers":
        sub = select_layers(df, spec["layers"], include_wt=True)
        missing = list(spec.get("missing_in_fisher", []))
        return sub, missing
    sub, missing = select_by_construct_names(df, spec["constructs"])
    missing = list(missing) + list(spec.get("missing_in_fisher", []))
    return sub, sorted(set(missing))


def _render_one(
    spec: FigureSpec,
    df: pd.DataFrame,
    all_df: pd.DataFrame,
    out_pdf: Path,
    *,
    itc_path: Path | None,
    nn_path: Path | None,
    nn_p1_path: Path | None,
    nn_p3_path: Path | None,
    doc2_path: Path | None,
    lig_fits_path: Path | None,
    mg_fits_path: Path | None,
) -> dict:
    kind = spec.kind
    if kind == "fold_all":
        h = max(5.7, 0.095 * len(all_df) + 0.4)
        plot_all_fold(all_df, out_pdf, figsize=(1.15 * 3 + 1.2, h))
    elif kind == "absolute_three":
        h = max(5.7, 0.095 * len(all_df) + 0.4)
        plot_si_absolute_three(all_df, out_pdf, figsize=(1.9 * 3 + 1.0, h))
    elif kind == "ddg_all":
        h = max(5.7, 0.095 * len(all_df) + 0.4)
        plot_all_ddg(all_df, out_pdf, figsize=(2.4 * 2 + 0.9, h))
    elif kind == "group":
        assert spec.group_key is not None
        gspec = GROUPS[spec.group_key]
        sub, missing = _group_frame(df, spec.group_key)
        if sub.empty:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "empty",
                "missing": missing,
            }
        plot_kw = {
            "title": None,
            "fig_height": gspec.get("fig_height"),
            "ylabel_fontsize": gspec.get("ylabel_fontsize"),
            "bar_height": gspec.get("bar_height"),
        }
        if gspec.get("panel_width") is not None:
            plot_kw["panel_width"] = gspec["panel_width"]
        plot_three_panel_affinity(sub, out_pdf, **plot_kw)
        return {
            "figure_id": spec.figure_id,
            "file": str(out_pdf),
            "status": "ok",
            "n": len(sub),
            "missing": missing,
        }
    elif kind == "correlation":
        corr = spec.correlation
        if corr == "ddg_vs_rel_fimax_lig":
            plot_ddg_vs_rel_fimax(df, out_pdf, assay="LIG")
        elif corr == "ddg_vs_rel_fimax_mg":
            plot_ddg_vs_rel_fimax(df, out_pdf, assay="MG")
        elif corr == "ddg_lig_vs_mg":
            plot_ddg_lig_vs_mg(df, out_pdf)
        else:
            raise ValueError(f"unknown correlation: {corr}")
    elif kind in {"itc", "itc_with_u17a"}:
        if itc_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --itc CSV",
            }
        stats = plot_fig2c_itc_ddg(
            df,
            itc_path,
            out_pdf,
            exclude_u17a=(kind == "itc"),
        )
        return {"figure_id": spec.figure_id, "status": "ok", **stats}
    elif kind == "fig4f":
        if nn_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --nn CSV",
            }
        stats = plot_fig4f(df, nn_path, out_pdf, exclude_c15u=False)
        return {"figure_id": spec.figure_id, "status": "ok", **stats}
    elif kind == "fig4h":
        stats = plot_fig4h(df, out_pdf)
        return {"figure_id": spec.figure_id, **stats}
    elif kind == "fig5c":
        if doc2_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --doc2 xlsx",
            }
        stats = plot_fig5c(df, doc2_path, out_pdf)
        return {"figure_id": spec.figure_id, **stats}
    elif kind == "fig5d":
        if doc2_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --doc2 xlsx",
            }
        stats = plot_fig5d(df, doc2_path, out_pdf)
        return {"figure_id": spec.figure_id, **stats}
    elif kind == "figs18":
        if lig_fits_path is None or mg_fits_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --lig-fits / --mg-fits CSVs",
            }
        stats = plot_figs18(df, lig_fits_path, mg_fits_path, out_pdf)
        return {"figure_id": spec.figure_id, **stats}
    elif kind == "figs25":
        if nn_p1_path is None or nn_p3_path is None:
            return {
                "figure_id": spec.figure_id,
                "file": str(out_pdf),
                "status": "skipped",
                "reason": "no --nn-p1 / --nn-p3 CSVs",
            }
        stats = plot_figs25(df, nn_p1_path, nn_p3_path, out_pdf)
        return {"figure_id": spec.figure_id, **stats}
    else:
        raise ValueError(f"unknown figure kind: {kind}")
    return {"figure_id": spec.figure_id, "file": str(out_pdf), "status": "ok"}


def build_figures(
    summary_path: Path | str,
    layers_path: Path | str,
    out_dir: Path | str,
    *,
    itc_path: Path | str | None = None,
    nn_path: Path | str | None = None,
    nn_p1_path: Path | str | None = None,
    nn_p3_path: Path | str | None = None,
    doc2_path: Path | str | None = None,
    lig_fits_path: Path | str | None = None,
    mg_fits_path: Path | str | None = None,
    section: SectionArg = "all",
) -> list[dict]:
    """Write PDFs under ``out_dir/maintext`` and/or ``out_dir/supplemental``."""
    setup_matplotlib()
    out_dir = Path(out_dir)
    df = load_construct_table(summary_path, layers_path)
    all_df = order_all_constructs_colab(df)
    itc = Path(itc_path) if itc_path is not None else None
    nn = Path(nn_path) if nn_path is not None else None
    nn_p1 = Path(nn_p1_path) if nn_p1_path is not None else None
    nn_p3 = Path(nn_p3_path) if nn_p3_path is not None else None
    doc2 = Path(doc2_path) if doc2_path is not None else None
    lig_fits = Path(lig_fits_path) if lig_fits_path is not None else None
    mg_fits = Path(mg_fits_path) if mg_fits_path is not None else None

    results: list[dict] = []
    for spec in specs_for(section):
        dest = out_dir / spec.section / spec.filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        info = _render_one(
            spec,
            df,
            all_df,
            dest,
            itc_path=itc,
            nn_path=nn,
            nn_p1_path=nn_p1,
            nn_p3_path=nn_p3,
            doc2_path=doc2,
            lig_fits_path=lig_fits,
            mg_fits_path=mg_fits,
        )
        info["section"] = spec.section
        info["title"] = spec.title
        results.append(info)
    return results
