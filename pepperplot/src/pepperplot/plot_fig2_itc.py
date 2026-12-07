# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig 2C — ITC ΔΔG (5% DMSO) vs pepperfit / Fisher fluorescence ΔΔG."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .data import load_itc_points
from .style import (
    bar_panel_chrome,
    choose_tick_step,
    nice_limits,
    publication_style_ax,
    save_pdf,
    setup_matplotlib,
)

_FIGSIZE = (2.4, 2.4)


def plot_fig2c_itc_ddg(
    constructs: pd.DataFrame,
    itc_path: Path | str,
    out_pdf: Path,
    *,
    exclude_u17a: bool = True,
    figsize: tuple[float, float] = _FIGSIZE,
) -> dict:
    """Render Fig 2C; Fisher ΔΔG comes from ``constructs`` (pepperfit values)."""
    setup_matplotlib()
    pts = load_itc_points(itc_path, constructs, exclude_u17a=exclude_u17a)
    if pts.empty:
        raise RuntimeError("No ITC vs Fisher ΔΔG points available for Fig 2C")

    x = pts["Fisher_ddG"].to_numpy(float)
    y = pts["ITC_ddG"].to_numpy(float)
    xe = pts["Fisher_ddG_std"].fillna(0.0).to_numpy(float)
    ye = pts["ITC_ddG_std"].fillna(0.0).to_numpy(float)

    slope, intercept, r, p, _ = stats.linregress(x, y)
    r2 = float(r**2)

    fig, ax = plt.subplots(figsize=figsize, dpi=300)
    publication_style_ax(ax, fsize=7, xtick_size=6, ytick_size=6)
    bar_panel_chrome(ax)

    # Axis window ~(-1, 3); 1:1 guide + red OLS; no construct labels; R² only.
    x_ext = np.concatenate([x - xe, x + xe])
    y_ext = np.concatenate([y - ye, y + ye])
    lo, hi = nice_limits(x_ext, y_ext, include=(-0.5, 0.0, 3.0), pad_frac=0.08)
    lo = min(lo, -0.8)
    hi = max(hi, 3.0)
    ax.plot([lo, hi], [lo, hi], color="lightgray", linestyle="--", linewidth=0.8, zorder=1)
    xs = np.linspace(lo, hi, 100)
    ax.plot(xs, slope * xs + intercept, color="red", linewidth=1.0, zorder=2)

    for _, row in pts.iterrows():
        ax.errorbar(
            float(row["Fisher_ddG"]),
            float(row["ITC_ddG"]),
            xerr=float(row["Fisher_ddG_std"]) if pd.notna(row["Fisher_ddG_std"]) else 0.0,
            yerr=float(row["ITC_ddG_std"]) if pd.notna(row["ITC_ddG_std"]) else 0.0,
            fmt="o",
            markersize=4.0,
            ecolor="black",
            elinewidth=0.5,
            capsize=1.5,
            markerfacecolor=row["color"],
            markeredgecolor="black",
            markeredgewidth=0.45,
            zorder=3,
        )

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    maj, minor = choose_tick_step(hi - lo, target_ticks=6)
    publication_style_ax(ax, x_major_tick=maj, x_minor_tick=minor, y_major_tick=maj, y_minor_tick=minor)
    bar_panel_chrome(ax)
    ax.set_xlabel(r"Fluorescence-based assay $\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)", fontsize=7)
    ax.set_ylabel(r"ITC $\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)", fontsize=7)
    ax.text(
        0.05,
        0.95,
        f"$R^2$={r2:.2f}",
        transform=ax.transAxes,
        fontsize=7,
        va="top",
        ha="left",
        color="black",
    )

    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    save_pdf(fig, out_pdf)
    return {
        "file": str(out_pdf),
        "n": int(len(pts)),
        "R2": r2,
        "r": float(r),
        "p": float(p),
        "exclude_u17a": exclude_u17a,
        "constructs": pts["construct_name"].tolist(),
    }
