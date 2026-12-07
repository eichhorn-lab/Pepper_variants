# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig. 4F — Turner NN ΔΔG_fold (P2/P1 pair swaps) vs pepperfit ΔΔG_HBC."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .data import format_label
from .style import (
    CATEGORY_COLORS,
    bar_panel_chrome,
    choose_tick_step,
    nice_limits,
    publication_style_ax,
    save_pdf,
    setup_matplotlib,
)

_FIGSIZE = (2.4, 2.4)


def _load_points(
    constructs: pd.DataFrame,
    nn_path: Path | str,
    *,
    exclude_c15u: bool = False,
) -> pd.DataFrame:
    nn = pd.read_csv(nn_path)
    if "ddGfold" not in nn.columns or "construct" not in nn.columns:
        raise ValueError("NN table must have columns 'construct' and 'ddGfold'")
    fisher = constructs[
        ["construct_name", "display_name", "si_layer", "color", "is_wt", "ddG_lig", "ddG_lig_std"]
    ].copy()
    nn = nn.copy()
    nn["construct_name"] = nn["construct"].astype(str)
    keep = [
        "construct_name",
        "display_name",
        "si_layer",
        "color",
        "is_wt",
        "ddG_lig",
        "ddG_lig_std",
    ]
    pts = nn.merge(fisher[keep], on="construct_name", how="left")
    pts["si_layer"] = pts["si_layer"].fillna("Other")
    pts["color"] = [
        CATEGORY_COLORS["WT"]
        if bool(w) or str(c) == "WT"
        else CATEGORY_COLORS.get(str(L), "gray")
        for L, c, w in zip(pts["si_layer"], pts["construct"], pts.get("is_wt", False))
    ]
    pts["label"] = pts["construct"].map(format_label)
    if exclude_c15u:
        pts = pts.loc[pts["construct"].astype(str) != "C15U"].copy()
    pts = pts.loc[pts["ddG_lig"].notna() & pts["ddGfold"].notna()].copy()
    return pts.reset_index(drop=True)


def plot_fig4f(
    constructs: pd.DataFrame,
    nn_path: Path | str,
    out_pdf: Path,
    *,
    exclude_c15u: bool = False,
    figsize: tuple[float, float] = _FIGSIZE,
) -> dict:
    setup_matplotlib()
    pts = _load_points(constructs, nn_path, exclude_c15u=exclude_c15u)
    if pts.empty:
        raise RuntimeError("No NN P2/P1 pair-swap points for Fig 4F")

    x = pts["ddGfold"].to_numpy(float)
    y = pts["ddG_lig"].to_numpy(float)
    ye = pts["ddG_lig_std"].fillna(0.0).to_numpy(float)

    slope, intercept, r, p, _ = stats.linregress(x, y)
    r2 = float(r**2)

    fig, ax = plt.subplots(figsize=figsize, dpi=300)
    publication_style_ax(ax, fsize=7, xtick_size=6, ytick_size=6)
    bar_panel_chrome(ax)

    y_ext = np.concatenate([y - ye, y + ye])
    lo, hi = nice_limits(x, y_ext, include=(0.0,), pad_frac=0.10, pad_abs=0.15)
    lo = min(lo, -0.4)
    hi = max(hi, 3.2)

    xs = np.linspace(lo, hi, 100)
    ax.plot(xs, slope * xs + intercept, color="red", linewidth=1.0, zorder=2)

    for _, row in pts.iterrows():
        ax.errorbar(
            float(row["ddGfold"]),
            float(row["ddG_lig"]),
            yerr=float(row["ddG_lig_std"]) if pd.notna(row.get("ddG_lig_std", np.nan)) else 0.0,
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
        lab = str(row["label"])
        if lab != "WT":
            ax.annotate(
                lab,
                (float(row["ddGfold"]), float(row["ddG_lig"])),
                textcoords="offset points",
                xytext=(3, 3),
                fontsize=4.5,
                color="black",
            )

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    maj, minor = choose_tick_step(hi - lo, target_ticks=6)
    publication_style_ax(ax, x_major_tick=maj, x_minor_tick=minor, y_major_tick=maj, y_minor_tick=minor)
    bar_panel_chrome(ax)
    ax.set_xlabel(r"Turner $\Delta\Delta G_{\mathrm{fold}}$ (kcal/mol)", fontsize=7)
    ax.set_ylabel(r"$\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)", fontsize=7)
    ax.axvline(0, color="#cccccc", linewidth=0.5, zorder=1)
    ax.axhline(0, color="#cccccc", linewidth=0.5, zorder=1)
    ax.text(
        0.05,
        0.95,
        f"$R^2$={r2:.2f}\n$r$={r:.2f}\n$p$={p:.2g}\n$n$={len(pts)}",
        transform=ax.transAxes,
        fontsize=5.5,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="0.75", linewidth=0.5),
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
        "exclude_c15u": exclude_c15u,
        "constructs": pts["construct"].tolist(),
    }
