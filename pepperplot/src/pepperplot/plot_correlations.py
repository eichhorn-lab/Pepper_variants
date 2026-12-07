# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Manuscript correlation scatters (compact PDF, Colab-like)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .style import (
    CATEGORY_COLORS,
    choose_tick_step,
    nice_limits,
    publication_style_ax,
    save_pdf,
    setup_matplotlib,
)

# Ordinal distance from HBC530 for Fig 6B (layer → Distal → Other).
_DISTANCE_X = {
    "WT": 0.0,
    "Layer1": 1.0,
    "Layer2": 2.0,
    "Layer3": 3.0,
    "Layer4": 4.0,
    "Layer5": 5.0,
    "Fragment": 5.5,
    "Distal": 6.0,
    "Other": 7.0,
}


def _fit_line(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Return slope, intercept, R²."""
    if len(x) < 3:
        return float("nan"), float("nan"), float("nan")
    slope, intercept, r, _, _ = stats.linregress(x, y)
    return float(slope), float(intercept), float(r**2)


def _finite_with_err(
    values: pd.Series, errors: pd.Series | None
) -> tuple[np.ndarray, np.ndarray]:
    v = pd.to_numeric(values, errors="coerce")
    e = pd.to_numeric(errors, errors="coerce").fillna(0.0) if errors is not None else 0.0 * v
    ok = np.isfinite(v)
    v = v.loc[ok].to_numpy(float)
    e = e.loc[ok].to_numpy(float) if hasattr(e, "loc") else np.asarray(e, dtype=float)[ok]
    return v, e


def _layer_scatter(
    ax,
    df: pd.DataFrame,
    xcol: str,
    ycol: str,
    xerr: str | None,
    yerr: str | None,
    *,
    nd_mask: pd.Series | None = None,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Plot points; return r2 and arrays (x, y, xerr, yerr) actually drawn."""
    sub = df.copy()
    if nd_mask is not None:
        sub = sub.loc[~nd_mask]
    x = pd.to_numeric(sub[xcol], errors="coerce")
    y = pd.to_numeric(sub[ycol], errors="coerce")
    ok = np.isfinite(x) & np.isfinite(y)
    sub = sub.loc[ok]
    x = x.loc[ok].to_numpy(float)
    y = y.loc[ok].to_numpy(float)
    xe = (
        pd.to_numeric(sub[xerr], errors="coerce").fillna(0).to_numpy(float)
        if xerr
        else np.zeros_like(x)
    )
    ye = (
        pd.to_numeric(sub[yerr], errors="coerce").fillna(0).to_numpy(float)
        if yerr
        else np.zeros_like(y)
    )

    r2 = float("nan")
    if len(x) >= 3:
        slope, intercept, r2 = _fit_line(x, y)
        x_line = np.linspace(x.min(), x.max(), 100)
        ax.plot(x_line, slope * x_line + intercept, color="red", linewidth=1, zorder=2)

    for _, row in sub.iterrows():
        layer = str(row["si_layer"])
        color = CATEGORY_COLORS.get(layer, "white")
        xi = float(row[xcol])
        yi = float(row[ycol])
        xei = float(row[xerr]) if xerr and pd.notna(row.get(xerr)) else 0.0
        yei = float(row[yerr]) if yerr and pd.notna(row.get(yerr)) else 0.0
        ax.errorbar(
            xi,
            yi,
            xerr=xei,
            yerr=yei,
            fmt="o",
            markersize=3,
            ecolor="black",
            markeredgecolor="black",
            markerfacecolor=color,
            capsize=1.5,
            elinewidth=0.5,
            markeredgewidth=0.4,
            zorder=3,
        )
    return r2, x, y, xe, ye


def _apply_xy_limits(
    ax,
    x: np.ndarray,
    y: np.ndarray,
    xe: np.ndarray,
    ye: np.ndarray,
    *,
    include_x: tuple[float, ...] | None = None,
    include_y: tuple[float, ...] | None = None,
    equal: bool = False,
) -> None:
    x_ext = np.concatenate([x - xe, x + xe]) if len(x) else np.array([0.0, 1.0])
    y_ext = np.concatenate([y - ye, y + ye]) if len(y) else np.array([0.0, 1.0])
    if equal:
        lo, hi = nice_limits(x_ext, y_ext, include=include_x or include_y, pad_frac=0.1)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        maj, minor = choose_tick_step(hi - lo)
        publication_style_ax(ax, x_major_tick=maj, x_minor_tick=minor, y_major_tick=maj, y_minor_tick=minor)
        return
    xlo, xhi = nice_limits(x_ext, include=include_x, pad_frac=0.1)
    ylo, yhi = nice_limits(y_ext, include=include_y, pad_frac=0.1)
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)
    xmaj, xmin = choose_tick_step(xhi - xlo)
    ymaj, ymin = choose_tick_step(yhi - ylo)
    publication_style_ax(
        ax, x_major_tick=xmaj, x_minor_tick=xmin, y_major_tick=ymaj, y_minor_tick=ymin
    )


def plot_ddg_vs_rel_fimax(df: pd.DataFrame, out_pdf: Path, *, assay: str) -> dict:
    setup_matplotlib()
    fig, ax = plt.subplots(figsize=(2, 2), dpi=300)
    if assay.upper() == "LIG":
        xcol, ycol, xerr, yerr = "ddG_lig", "rel_FImax_lig", "ddG_lig_std", "rel_FImax_lig_std"
        nd = df["nd_lig"]
        xlab, ylab = r"ΔΔG($K_D$) (kcal/mol)", r"rel. FI$_{max}$ (%)"
    else:
        xcol, ycol, xerr, yerr = "ddG_mg", "rel_FImax_mg", "ddG_mg_std", "rel_FImax_mg_std"
        nd = df["nd_mg"]
        xlab, ylab = r"ΔΔG(Mg$_{1/2}$) (kcal/mol)", r"rel. FI$_{max}$ (%)"

    r2, x, y, xe, ye = _layer_scatter(ax, df, xcol, ycol, xerr, yerr, nd_mask=nd)
    ax.set_xlabel(xlab)
    ax.set_ylabel(ylab)
    _apply_xy_limits(ax, x, y, xe, ye, include_x=(0.0,), include_y=(0.0, 100.0))
    ax.text(0.95, 0.95, f"R² = {r2:.2f}", transform=ax.transAxes, fontsize=6, va="top", ha="right")
    save_pdf(fig, out_pdf)
    return {"assay": assay, "r2": r2, "file": str(out_pdf)}


def plot_ddg_lig_vs_mg(df: pd.DataFrame, out_pdf: Path) -> dict:
    setup_matplotlib()
    fig, ax = plt.subplots(figsize=(2, 2), dpi=300)
    usable = ~(df["nd_lig"] | df["nd_mg"])
    r2, x, y, xe, ye = _layer_scatter(
        ax, df.loc[usable], "ddG_lig", "ddG_mg", "ddG_lig_std", "ddG_mg_std"
    )
    _apply_xy_limits(ax, x, y, xe, ye, include_x=(0.0,), include_y=(0.0,), equal=True)
    lo, hi = ax.get_xlim()
    ax.plot([lo, hi], [lo, hi], color="lightgray", linestyle="--", linewidth=0.8, zorder=1)
    ax.set_xlabel(r"ΔΔG $K_D$ (kcal/mol)")
    ax.set_ylabel(r"ΔΔG [Mg$^{2+}$]$_{1/2}$ (kcal/mol)")
    ax.text(0.05, 0.95, f"R² = {r2:.2f}", transform=ax.transAxes, fontsize=6, va="top", ha="left")
    save_pdf(fig, out_pdf)
    return {"r2": r2, "file": str(out_pdf)}


def plot_rel_fimax_lig_vs_mg(df: pd.DataFrame, out_pdf: Path) -> dict:
    setup_matplotlib()
    fig, ax = plt.subplots(figsize=(2, 2), dpi=300)
    usable = ~(df["nd_lig"] | df["nd_mg"])
    r2, x, y, xe, ye = _layer_scatter(
        ax, df.loc[usable], "rel_FImax_lig", "rel_FImax_mg", "rel_FImax_lig_std", "rel_FImax_mg_std"
    )
    _apply_xy_limits(ax, x, y, xe, ye, include_x=(0.0, 100.0), include_y=(0.0, 100.0), equal=True)
    lo, hi = ax.get_xlim()
    ax.plot([lo, hi], [lo, hi], color="lightgray", linestyle="--", linewidth=0.8, zorder=1)
    ax.set_xlabel(r"rel. FI$_{max}$ LIG (% WT)")
    ax.set_ylabel(r"rel. FI$_{max}$ MG (% WT)")
    ax.text(0.05, 0.95, f"R² = {r2:.2f}", transform=ax.transAxes, fontsize=6, va="top", ha="left")
    save_pdf(fig, out_pdf)
    return {"r2": r2, "file": str(out_pdf)}


def plot_fimax_lig_vs_mg(df: pd.DataFrame, out_pdf: Path) -> dict:
    """Fig S3-style absolute FImax correlation (log–log)."""
    setup_matplotlib()
    fig, ax = plt.subplots(figsize=(2, 2), dpi=300)
    usable = ~(df["nd_lig"] | df["nd_mg"])
    sub = df.loc[usable].copy()
    x = pd.to_numeric(sub["FImax_lig"], errors="coerce")
    y = pd.to_numeric(sub["FImax_mg"], errors="coerce")
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    sub = sub.loc[ok]
    x = x.loc[ok].to_numpy(float)
    y = y.loc[ok].to_numpy(float)
    xe = pd.to_numeric(sub["FImax_lig_std"], errors="coerce").fillna(0).to_numpy(float)
    ye = pd.to_numeric(sub["FImax_mg_std"], errors="coerce").fillna(0).to_numpy(float)

    ax.errorbar(
        x, y, xerr=xe, yerr=ye, fmt="o", markersize=3, color="black", ecolor="black", capsize=2, zorder=3
    )
    ax.set_xscale("log")
    ax.set_yscale("log")

    x_lo = max(np.min(x - xe), np.min(x) * 0.5, 1.0)
    x_hi = max(np.max(x + xe), np.max(x) * 1.5)
    y_lo = max(np.min(y - ye), np.min(y) * 0.5, 1.0)
    y_hi = max(np.max(y + ye), np.max(y) * 1.5)
    lo = min(x_lo, y_lo)
    hi = max(x_hi, y_hi)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel(r"FI$_{max}$, LIG (AU)")
    ax.set_ylabel(r"FI$_{max}$, MG (AU)")

    log_x = np.log10(x)
    log_y = np.log10(y)
    slope, intercept, r2 = _fit_line(log_x, log_y)
    x_line = np.logspace(np.log10(x.min()), np.log10(x.max()), 100)
    ax.plot(x_line, 10 ** (slope * np.log10(x_line) + intercept), color="red", linewidth=1)
    publication_style_ax(ax)
    ax.text(0.05, 0.95, f"R² = {r2:.2f}", transform=ax.transAxes, fontsize=6, va="top", ha="left")
    save_pdf(fig, out_pdf)
    return {"r2": r2, "file": str(out_pdf)}


def plot_dg_lig_vs_mg(df: pd.DataFrame, out_pdf: Path) -> dict:
    setup_matplotlib()
    fig, ax = plt.subplots(figsize=(2, 2), dpi=300)
    usable = ~(df["nd_lig"] | df["nd_mg"])
    r2, x, y, xe, ye = _layer_scatter(
        ax, df.loc[usable], "dG_lig", "dG_mg", "dG_lig_std", "dG_mg_std"
    )
    _apply_xy_limits(ax, x, y, xe, ye)
    ax.set_xlabel(r"ΔG $K_D$ (kcal/mol)")
    ax.set_ylabel(r"ΔG [Mg$^{2+}$]$_{1/2}$ (kcal/mol)")
    ax.text(0.05, 0.95, f"R² = {r2:.2f}", transform=ax.transAxes, fontsize=6, va="top", ha="left")
    save_pdf(fig, out_pdf)
    return {"r2": r2, "file": str(out_pdf)}


def plot_nearwt_fimax_vs_distance(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    kd_fold_lo: float = 0.5,
    kd_fold_hi: float = 2.0,
    jitter: float = 0.12,
    seed: int = 0,
) -> dict:
    """Fig 6B — rel FImax vs distance-from-pocket for KD within 2-fold of WT."""
    setup_matplotlib()
    rng = np.random.default_rng(seed)
    near = df.loc[
        ~df["nd_lig"].astype(bool)
        & df["KD_fold_lig"].notna()
        & (df["KD_fold_lig"] >= kd_fold_lo)
        & (df["KD_fold_lig"] <= kd_fold_hi)
        & df["rel_FImax_lig"].notna()
    ].copy()
    near["dist"] = near["si_layer"].map(_DISTANCE_X)
    near = near.loc[near["dist"].notna()].copy()
    near["x"] = near["dist"] + rng.normal(0.0, jitter, size=len(near))

    fig, ax = plt.subplots(figsize=(2.0, 2.0), dpi=300)
    publication_style_ax(ax, y_major_tick=20, y_minor_tick=5)
    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)

    x = near["dist"].to_numpy(float)
    y = near["rel_FImax_lig"].to_numpy(float)
    ye = pd.to_numeric(near["rel_FImax_lig_std"], errors="coerce").fillna(0.0).to_numpy(float)
    r2 = float("nan")
    if len(near) >= 3:
        slope, intercept, r2 = _fit_line(x, y)
        x_line = np.linspace(float(np.nanmin(x)), float(np.nanmax(x)), 100)
        ax.plot(x_line, slope * x_line + intercept, color="red", linewidth=1.0, zorder=2)

    for _, row in near.iterrows():
        color = CATEGORY_COLORS.get(str(row["si_layer"]), "gray")
        ax.errorbar(
            float(row["x"]),
            float(row["rel_FImax_lig"]),
            yerr=float(row["rel_FImax_lig_std"]) if pd.notna(row.get("rel_FImax_lig_std")) else 0.0,
            fmt="o",
            markersize=3.2,
            ecolor="black",
            markeredgecolor="black",
            markerfacecolor=color,
            capsize=1.5,
            elinewidth=0.5,
            markeredgewidth=0.4,
            zorder=3,
        )

    y_hi = max(120.0, float(np.nanmax(y + ye)) * 1.05 if len(y) else 120.0)
    ax.set_ylim(-5, y_hi)
    ax.set_xlim(-0.4, max(_DISTANCE_X.values()) + 0.6)
    ax.set_xticks([])
    ax.set_xlabel(r"Distance from HBC530 $\longrightarrow$", fontsize=6)
    ax.set_ylabel(r"rel. FI$_{max}$ (%)", fontsize=7)
    ax.text(
        0.04,
        0.96,
        f"R$^2$ = {r2:.2f}\nConstructs with $K_D$ within 2-fold of WT",
        transform=ax.transAxes,
        fontsize=5.5,
        va="top",
        ha="left",
    )
    fig.tight_layout()
    save_pdf(fig, out_pdf)
    png = out_pdf.with_suffix(".png")
    fig.savefig(png, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return {
        "r2": r2,
        "n": int(len(near)),
        "file": str(out_pdf),
        "constructs": near[["display_name", "si_layer", "KD_fold_lig", "rel_FImax_lig"]].to_dict("records"),
    }
