# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig. S18 — replicate KD / [Mg²⁺]½ / FImax + HBC vs Mg FImax."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .style import setup_matplotlib

_S18_ELINE = 0.6


def _si_ax(ax, *, fsize: float = 7, tick: float = 6) -> None:
    ax.set_facecolor("none")
    for spine in ax.spines.values():
        spine.set_color("black")
        spine.set_linewidth(0.6)
        spine.set_visible(True)
    ax.tick_params(
        axis="both",
        which="major",
        colors="black",
        labelsize=tick,
        width=0.7,
        length=3.5,
        direction="out",
    )
    ax.tick_params(
        axis="both", which="minor", colors="black", width=0.5, length=2.0, direction="out"
    )
    ax.xaxis.label.set_color("black")
    ax.yaxis.label.set_color("black")
    ax.xaxis.label.set_fontsize(fsize)
    ax.yaxis.label.set_fontsize(fsize)
    ax.xaxis.label.set_fontname("Arial")
    ax.yaxis.label.set_fontname("Arial")
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontname("Arial")
        label.set_color("black")
    for t in ax.texts:
        t.set_fontname("Arial")
        t.set_color("black")


def _shared_log_lims(
    x: np.ndarray,
    y: np.ndarray,
    xe: np.ndarray,
    ye: np.ndarray,
    *,
    pad_frac: float = 0.12,
) -> tuple[float, float]:
    parts = []
    for v, e in ((x, xe), (y, ye)):
        e = np.maximum(np.asarray(e, dtype=float), 0.0)
        v = np.asarray(v, dtype=float)
        parts.append(v)
        parts.append(v + e)
        lo_err = v - e
        parts.append(np.where(lo_err > 0, lo_err, v * 0.5))
    vals = np.concatenate(parts)
    vals = vals[np.isfinite(vals) & (vals > 0)]
    lo = float(np.min(vals))
    hi = float(np.max(vals))
    if hi <= lo:
        hi = lo * 10.0
    log_lo = np.log10(lo)
    log_hi = np.log10(hi)
    span = max(log_hi - log_lo, 0.3)
    pad = span * pad_frac
    return float(10 ** (log_lo - pad)), float(10 ** (log_hi + pad))


def _apply_square_log_axes(ax: plt.Axes, lo: float, hi: float) -> None:
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal", adjustable="box")
    ax.set_box_aspect(1)


def _errorbar(ax: plt.Axes, x, y, xe, ye, *, markersize: float = 3.5) -> None:
    ax.errorbar(
        x,
        y,
        xerr=xe,
        yerr=ye,
        fmt="o",
        markersize=markersize,
        color="black",
        ecolor="black",
        elinewidth=_S18_ELINE,
        capsize=1.5,
        capthick=_S18_ELINE,
        markeredgewidth=_S18_ELINE,
        zorder=3,
    )


def _scatter(ax: plt.Axes, x, y, *, markersize: float = 3.0) -> None:
    ax.plot(
        x,
        y,
        "o",
        markersize=markersize,
        color="black",
        markeredgewidth=_S18_ELINE,
        zorder=3,
    )


def _fit_and_r2(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    slope, intercept, r, *_ = stats.linregress(np.log10(x), np.log10(y))
    return float(slope), float(intercept), float(r**2)


def _draw_fit(ax: plt.Axes, x: np.ndarray, y: np.ndarray, slope: float, intercept: float) -> None:
    x_line = np.logspace(np.log10(x.min()), np.log10(x.max()), 100)
    ax.plot(
        x_line,
        10 ** (slope * np.log10(x_line) + intercept),
        color="red",
        linewidth=1.2,
        zorder=2,
    )


def _usable(df: pd.DataFrame, exclude_apts: set[int] | None = None) -> pd.DataFrame:
    usable = ~(df["nd_lig"] | df["nd_mg"])
    sub = df.loc[usable].copy()
    if exclude_apts:
        sub = sub.loc[~sub["apt_num"].astype(int).isin(exclude_apts)]
    x = pd.to_numeric(sub["FImax_mg"], errors="coerce")
    y = pd.to_numeric(sub["FImax_lig"], errors="coerce")
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    return sub.loc[ok]


def _pairwise_replicate_param(
    fits_path: Path,
    value_col: str,
    *,
    positive_only: bool = True,
    exclude_apts: set[int] | None = None,
) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(fits_path)
    if "usable_for_means" not in df.columns:
        raise KeyError(f"usable_for_means missing in {fits_path}")
    if value_col not in df.columns:
        raise KeyError(f"{value_col} missing in {fits_path}")
    u = df.loc[df["usable_for_means"] == True].copy()  # noqa: E712
    u["_val"] = pd.to_numeric(u[value_col], errors="coerce")
    ok = np.isfinite(u["_val"])
    if positive_only:
        ok &= u["_val"] > 0
    u = u.loc[ok]
    rows: list[dict] = []
    n_by_construct: list[int] = []
    for (apt, name), g in u.groupby(["apt_num", "construct_name"], sort=False):
        if exclude_apts and int(apt) in exclude_apts:
            continue
        sort_cols = [c for c in ("replicate_num", "panel_key") if c in g.columns]
        g = g.sort_values(sort_cols, kind="mergesort") if sort_cols else g
        n_by_construct.append(len(g))
        recs = g.to_dict("records")
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                a, b = recs[i], recs[j]
                rows.append(
                    {
                        "apt_num": int(apt),
                        "construct_name": str(name),
                        "n_usable": len(recs),
                        "x": float(a["_val"]),
                        "y": float(b["_val"]),
                        "rep_x": a.get("replicate"),
                        "rep_y": b.get("replicate"),
                    }
                )
    pairs = pd.DataFrame(rows)
    counts = pd.Series(n_by_construct)
    summary = {
        "n_constructs": int(counts.size),
        "n_with_2": int((counts == 2).sum()),
        "n_with_3plus": int((counts >= 3).sum()),
        "n_pairs": int(len(pairs)),
        "n_rep_hist": counts.value_counts().sort_index().to_dict(),
    }
    return pairs, summary


def _panel_rep(
    ax: plt.Axes,
    x: np.ndarray,
    y: np.ndarray,
    *,
    xlabel: str,
    ylabel: str,
    panel_letter: str,
    log_scale: bool = True,
    xe: np.ndarray | None = None,
    ye: np.ndarray | None = None,
    lims: tuple[float, float] | None = None,
    panel_fs: float = 12,
    label_fs: float = 10,
    tick_fs: float = 8,
    r2_fs: float = 8,
) -> float:
    slope, intercept, r2 = _fit_and_r2(x, y)
    if xe is not None and ye is not None:
        _errorbar(ax, x, y, xe, ye, markersize=3.0)
        if lims is None:
            lo, hi = _shared_log_lims(x, y, xe, ye, pad_frac=0.08)
        else:
            lo, hi = lims
    else:
        _scatter(ax, x, y, markersize=3.0)
        if lims is None:
            lo, hi = _shared_log_lims(
                x, y, np.zeros_like(x), np.zeros_like(y), pad_frac=0.08
            )
        else:
            lo, hi = lims
    _draw_fit(ax, x, y, slope, intercept)
    if log_scale:
        _apply_square_log_axes(ax, lo, hi)
        ax.tick_params(axis="both", which="major", labelsize=tick_fs)

    ax.set_xlabel(xlabel, fontsize=label_fs, fontname="Arial")
    ax.set_ylabel(ylabel, fontsize=label_fs, fontname="Arial")
    ax.text(
        0.05,
        0.95,
        f"R² = {r2:.2f}",
        transform=ax.transAxes,
        fontsize=r2_fs,
        va="top",
        ha="left",
        color="black",
        fontname="Arial",
    )
    ax.text(
        -0.18,
        1.05,
        panel_letter,
        transform=ax.transAxes,
        fontsize=panel_fs,
        fontweight="bold",
        fontname="Arial",
        va="bottom",
        ha="left",
        color="black",
        clip_on=False,
    )
    _si_ax(ax, fsize=label_fs, tick=tick_fs)
    if log_scale:
        _apply_square_log_axes(ax, lo, hi)
        ax.tick_params(axis="both", which="major", labelsize=tick_fs)
        ax.xaxis.label.set_fontsize(label_fs)
        ax.yaxis.label.set_fontsize(label_fs)
    return r2


def plot_figs18(
    constructs: pd.DataFrame,
    lig_fits_path: Path | str,
    mg_fits_path: Path | str,
    out_pdf: Path,
    *,
    exclude_apts: set[int] | None = None,
) -> dict:
    """Fig S18: A–D replicate pairwise params; E HBC vs Mg FImax means."""
    setup_matplotlib()
    panel_fs, label_fs, tick_fs, r2_fs = 12, 10, 8, 8
    fig_w_in = 182.0 / 25.4

    lig_kd, sum_kd = _pairwise_replicate_param(
        Path(lig_fits_path), "KD_nM", positive_only=True, exclude_apts=exclude_apts
    )
    mg_half, sum_mg = _pairwise_replicate_param(
        Path(mg_fits_path), "KD_mM", positive_only=True, exclude_apts=exclude_apts
    )
    lig_fi, sum_lfi = _pairwise_replicate_param(
        Path(lig_fits_path), "FImax", positive_only=True, exclude_apts=exclude_apts
    )
    mg_fi, sum_mfi = _pairwise_replicate_param(
        Path(mg_fits_path), "FImax", positive_only=True, exclude_apts=exclude_apts
    )
    cross = _usable(constructs, exclude_apts=exclude_apts)
    cx = pd.to_numeric(cross["FImax_mg"], errors="coerce").to_numpy(float)
    cy = pd.to_numeric(cross["FImax_lig"], errors="coerce").to_numpy(float)
    cxe = pd.to_numeric(cross["FImax_mg_std"], errors="coerce").fillna(0).to_numpy(float)
    cye = pd.to_numeric(cross["FImax_lig_std"], errors="coerce").fillna(0).to_numpy(float)

    fi_lo, fi_hi = _shared_log_lims(
        np.concatenate([lig_fi["x"], mg_fi["x"], cx]),
        np.concatenate([lig_fi["y"], mg_fi["y"], cy]),
        np.concatenate([np.zeros(len(lig_fi)), np.zeros(len(mg_fi)), cxe]),
        np.concatenate([np.zeros(len(lig_fi)), np.zeros(len(mg_fi)), cye]),
        pad_frac=0.05,
    )
    fi_lo = max(fi_lo, 5e3)

    name_col = "construct_name" if "construct_name" in cross.columns else "display_name"
    panels = [
        (
            "A",
            lig_kd["x"].to_numpy(float),
            lig_kd["y"].to_numpy(float),
            None,
            None,
            None,
            r"$K_{\mathrm{D}}$ replicate $i$ (nM)",
            r"$K_{\mathrm{D}}$ replicate $j$ (nM)",
            sum_kd,
        ),
        (
            "B",
            mg_half["x"].to_numpy(float),
            mg_half["y"].to_numpy(float),
            None,
            None,
            None,
            r"[Mg$^{2+}$]$_{1/2}$ replicate $i$ (mM)",
            r"[Mg$^{2+}$]$_{1/2}$ replicate $j$ (mM)",
            sum_mg,
        ),
        (
            "C",
            lig_fi["x"].to_numpy(float),
            lig_fi["y"].to_numpy(float),
            None,
            None,
            (fi_lo, fi_hi),
            r"FI$_{\mathrm{max}}$ replicate $i$ (HBC530, AU)",
            r"FI$_{\mathrm{max}}$ replicate $j$ (HBC530, AU)",
            sum_lfi,
        ),
        (
            "D",
            mg_fi["x"].to_numpy(float),
            mg_fi["y"].to_numpy(float),
            None,
            None,
            (fi_lo, fi_hi),
            r"FI$_{\mathrm{max}}$ replicate $i$ (MgCl$_{2}$, AU)",
            r"FI$_{\mathrm{max}}$ replicate $j$ (MgCl$_{2}$, AU)",
            sum_mfi,
        ),
        (
            "E",
            cx,
            cy,
            cxe,
            cye,
            (fi_lo, fi_hi),
            r"FI$_{\mathrm{max}}$, MgCl$_{2}$ (AU)",
            r"FI$_{\mathrm{max}}$, HBC530 (AU)",
            {"n_pairs": len(cross), "n_constructs": len(cross)},
        ),
    ]

    fig_h_in = fig_w_in * (2 / 3) * 1.05 + 0.35
    fig, axes = plt.subplots(2, 3, figsize=(fig_w_in, fig_h_in), dpi=300)
    axes_flat = list(axes.ravel())
    r2s: dict[str, float] = {}

    for ax, panel in zip(axes_flat, panels):
        lab, x, y, xe, ye, lims, xlab, ylab, summary = panel
        r2 = _panel_rep(
            ax,
            x,
            y,
            xlabel=xlab,
            ylabel=ylab,
            panel_letter=lab,
            log_scale=True,
            xe=xe,
            ye=ye,
            lims=lims,
            panel_fs=panel_fs,
            label_fs=label_fs,
            tick_fs=tick_fs,
            r2_fs=r2_fs,
        )
        r2s[lab] = r2

    axes_flat[5].set_facecolor("none")
    axes_flat[5].axis("off")

    fig.tight_layout()
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    fig.patch.set_facecolor("none")
    # Keep fixed 182 mm width (no bbox_inches='tight').
    fig.savefig(
        out_pdf.with_suffix(".png"),
        dpi=300,
        facecolor="none",
        edgecolor="none",
        transparent=True,
    )
    fig.savefig(
        out_pdf,
        facecolor="none",
        edgecolor="none",
        transparent=True,
    )
    plt.close(fig)
    return {
        "file": str(out_pdf),
        "status": "ok",
        "n_cross": int(len(cross)),
        "R2_A": r2s.get("A"),
        "R2_B": r2s.get("B"),
        "R2_C": r2s.get("C"),
        "R2_D": r2s.get("D"),
        "R2_E": r2s.get("E"),
        "name_col_used": name_col,
    }
