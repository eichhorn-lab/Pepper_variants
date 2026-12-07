# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig. S25 — Turner NN ΔΔG_fold (P1 and P3 stems) vs ΔΔG_HBC.

Uses stored 37 °C ddGfold from the NN tables; y-values from pepperfit summary
when joinable.
"""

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

_ANNOT_OFFSET = {
    ("P1", "G2.1A-G47.1U"): (3, 6),
    ("P3", "P3bpswap"): (4, -8),
    ("P3", "ΔU25-ΔA32/G21.1A-C35.1U"): (3, 6),
}


def _load_stem_points(
    constructs: pd.DataFrame,
    nn_path: Path | str,
    *,
    panel: str,
) -> pd.DataFrame:
    nn = pd.read_csv(nn_path)
    if "ddGfold" not in nn.columns or "construct" not in nn.columns:
        raise ValueError(f"NN table {nn_path} must have columns 'construct' and 'ddGfold'")
    fisher = constructs[
        ["construct_name", "display_name", "si_layer", "color", "is_wt", "ddG_lig", "ddG_lig_std"]
    ].copy()
    nn = nn.copy()
    nn["construct_name"] = nn["construct"].astype(str)
    # Preserve table ΔΔG as fallback when pepperfit has no row.
    nn = nn.rename(columns={"ddG_lig": "ddG_lig_tbl", "ddG_lig_std": "ddG_lig_std_tbl"})
    if "si_layer" in nn.columns:
        nn = nn.rename(columns={"si_layer": "si_layer_tbl"})

    fish = fisher.rename(
        columns={
            "ddG_lig": "ddG_lig_fish",
            "ddG_lig_std": "ddG_lig_std_fish",
            "si_layer": "si_layer_fish",
        }
    )
    pts = nn.merge(
        fish[
            [
                "construct_name",
                "display_name",
                "si_layer_fish",
                "color",
                "is_wt",
                "ddG_lig_fish",
                "ddG_lig_std_fish",
            ]
        ],
        on="construct_name",
        how="left",
    )
    pts["ddG_lig"] = pts["ddG_lig_fish"].where(
        pts["ddG_lig_fish"].notna(), pts.get("ddG_lig_tbl")
    )
    pts["ddG_lig_std"] = pts["ddG_lig_std_fish"].where(
        pts["ddG_lig_std_fish"].notna(), pts.get("ddG_lig_std_tbl")
    )
    if "si_layer_tbl" in pts.columns:
        pts["si_layer"] = pts["si_layer_fish"].where(
            pts["si_layer_fish"].notna() & (pts["si_layer_fish"].astype(str).str.len() > 0),
            pts["si_layer_tbl"],
        )
    else:
        pts["si_layer"] = pts["si_layer_fish"]
    pts["si_layer"] = pts["si_layer"].fillna("Other")
    pts["color"] = [
        CATEGORY_COLORS["WT"]
        if bool(w) or str(c) == "WT"
        else CATEGORY_COLORS.get(str(L), "gray")
        for L, c, w in zip(pts["si_layer"], pts["construct"], pts.get("is_wt", False))
    ]
    pts["label"] = pts["construct"].map(format_label)
    pts["panel"] = panel
    pts = pts.loc[pts["ddG_lig"].notna() & pts["ddGfold"].notna()].copy()
    return pts.reset_index(drop=True)


def _one_panel(ax, pts: pd.DataFrame, title: str) -> dict:
    x = pts["ddGfold"].to_numpy(float)
    y = pts["ddG_lig"].to_numpy(float)
    ye = pts["ddG_lig_std"].fillna(0.0).to_numpy(float)
    slope, intercept, r, p, _ = stats.linregress(x, y)
    r2 = float(r**2)

    publication_style_ax(ax, fsize=7, xtick_size=6, ytick_size=6)
    bar_panel_chrome(ax)
    y_ext = np.concatenate([y - ye, y + ye])
    lo, hi = nice_limits(x, y_ext, include=(0.0,), pad_frac=0.10, pad_abs=0.15)
    lo = min(lo, -0.4)
    hi = max(hi, 3.2)
    ax.plot(
        np.linspace(lo, hi, 100),
        slope * np.linspace(lo, hi, 100) + intercept,
        color="red",
        linewidth=1.0,
        zorder=2,
    )
    for _, row in pts.iterrows():
        ax.errorbar(
            float(row["ddGfold"]),
            float(row["ddG_lig"]),
            yerr=float(row["ddG_lig_std"]) if pd.notna(row["ddG_lig_std"]) else 0.0,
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
        if row["label"] != "WT":
            xytext = _ANNOT_OFFSET.get((str(row["panel"]), str(row["label"])), (3, 3))
            ax.annotate(
                str(row["label"]),
                (float(row["ddGfold"]), float(row["ddG_lig"])),
                textcoords="offset points",
                xytext=xytext,
                fontsize=4.5,
                color="black",
            )
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    maj, minor = choose_tick_step(hi - lo, target_ticks=6)
    publication_style_ax(
        ax, x_major_tick=maj, x_minor_tick=minor, y_major_tick=maj, y_minor_tick=minor
    )
    bar_panel_chrome(ax)
    ax.set_xlabel(r"Turner $\Delta\Delta G_{\mathrm{fold}}$ (kcal/mol)", fontsize=7)
    ax.set_ylabel(r"$\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)", fontsize=7)
    ax.axvline(0, color="#cccccc", linewidth=0.5, zorder=1)
    ax.axhline(0, color="#cccccc", linewidth=0.5, zorder=1)
    ax.set_title(title, fontsize=7, pad=2)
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
    return {"panel": title, "n": int(len(pts)), "R2": r2, "r": float(r), "p": float(p)}


def plot_figs25(
    constructs: pd.DataFrame,
    nn_p1_path: Path | str,
    nn_p3_path: Path | str,
    out_pdf: Path,
) -> dict:
    """Side-by-side P1 and P3 Turner NN vs ΔΔG_HBC (37 °C stored ddGfold)."""
    setup_matplotlib()
    p1 = _load_stem_points(constructs, nn_p1_path, panel="P1")
    p3 = _load_stem_points(constructs, nn_p3_path, panel="P3")
    if p1.empty or p3.empty:
        raise RuntimeError("No NN P1/P3 points for Fig S25")

    fig, axes = plt.subplots(1, 2, figsize=(5.0, 2.4), dpi=300)
    stats_out = [
        _one_panel(axes[0], p1, "P1"),
        _one_panel(axes[1], p3, "P3"),
    ]
    fig.tight_layout(w_pad=0.8)
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    save_pdf(fig, out_pdf)
    return {
        "file": str(out_pdf),
        "status": "ok",
        "n": int(len(p1) + len(p3)),
        "R2": float(np.mean([s["R2"] for s in stats_out])),
        "panels": stats_out,
    }
