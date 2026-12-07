# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Colab-style multi-panel horizontal bar figures (PDF)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

from .data import HBC_CENSOR_KD_NM
from .style import (
    bar_panel_chrome,
    choose_tick_step,
    nice_limits,
    publication_style_ax,
    save_pdf,
    setup_matplotlib,
)

# Colab group-panel bar chrome (aidoo_pepper_ms_final.py Fig 2F/3E/3F/4B).
_BAR_HEIGHT = 0.8
_CAPSIZE = 2.0
_ERROR_KW = {"elinewidth": 0.5, "capthick": 0.5}
# Extra y-margin so end bars don't sit on the top/bottom spines.
_Y_PAD = 0.45
# Colab fixed axis windows; expand only when Fisher values exceed them.
_DDG_XLIM = (-0.55, 3.4)
_FIMAX_XLIM = (-10.0, 130.0)


def _panel_xlim(
    means: np.ndarray,
    stds: np.ndarray,
    is_nd: np.ndarray,
    *,
    include: tuple[float, ...] = (0.0,),
    floor: float | None = None,
    anchor_zero: bool = False,
) -> tuple[float, float, float, float]:
    """Return (xlo, xhi, major, minor) from finite bars ± error."""
    vals = []
    for m, s, nd in zip(means, stds, is_nd):
        if nd or not np.isfinite(m):
            continue
        err = s if np.isfinite(s) else 0.0
        vals.extend([m - err, m + err])
    lo, hi = nice_limits(np.asarray(vals, dtype=float), include=include, pad_frac=0.12, pad_abs=0.15)
    if floor is not None:
        lo = min(lo, floor)
    if anchor_zero and vals and min(vals) >= 0:
        lo = 0.0
    maj, minor = choose_tick_step(hi - lo)
    return lo, hi, maj, minor


def _nd_mask(df: pd.DataFrame, mean_col: str, means: np.ndarray) -> np.ndarray:
    if mean_col.endswith("_lig") or mean_col.startswith("ddG_lig") or mean_col.startswith("KD_fold_lig") or (
        "lig" in mean_col and "mg" not in mean_col
    ):
        return df["nd_lig"].astype(bool).to_numpy()
    if mean_col.endswith("_mg") or "mg" in mean_col:
        return df["nd_mg"].astype(bool).to_numpy()
    return ~np.isfinite(means)


def _wt_reference_x(df: pd.DataFrame, mean_col: str) -> float | None:
    """X position of the WT reference (gray dashed line) for a panel metric."""
    if "KD_fold" in mean_col:
        return 1.0
    if "rel_FImax" in mean_col:
        return 100.0
    if mean_col.startswith("ddG"):
        return 0.0
    # Absolute metrics: WT row value
    if "is_wt" in df.columns and df["is_wt"].any():
        v = pd.to_numeric(df.loc[df["is_wt"], mean_col], errors="coerce")
        if len(v) and np.isfinite(v.iloc[0]):
            return float(v.iloc[0])
    return None


def _draw_wt_ref(ax, x: float | None) -> None:
    """Light gray dashed vertical line at the WT reference value."""
    if x is None or not np.isfinite(x):
        return
    ax.axvline(x, color="#C8C8C8", linestyle="--", linewidth=0.7, zorder=1)


def _censor_mask(df: pd.DataFrame) -> np.ndarray:
    if "censor_unsaturated" not in df.columns:
        return np.zeros(len(df), dtype=bool)
    return df["censor_unsaturated"].fillna(False).astype(bool).to_numpy()


def _draw_gt_bar(ax, y_i: float, color: str, x_end: float, *, x_left: float) -> None:
    """HBC KD censored above the titration: bar flush to the right spine, no error bar."""
    ax.barh(
        y_i,
        max(x_end - x_left, 0.0),
        left=x_left,
        color=color,
        edgecolor="black",
        linewidth=0.5,
        height=_BAR_HEIGHT,
        zorder=2,
        align="center",
        clip_on=True,
    )


def _draw_nd_marker(ax, y_i: float, color: str, x: float = 0.1) -> None:
    """Colab ND marker: colored × at a fixed x near zero (not the word 'ND')."""
    ax.scatter(
        x,
        y_i,
        color=color,
        s=10,
        zorder=4,
        marker="x",
        linewidths=0.75,
        clip_on=False,
    )


def _draw_hbar_panels(
    axs,
    df: pd.DataFrame,
    panels: list[tuple],
) -> None:
    """
    panels entries:
      (mean_col, std_col, xlabel, include_anchors, vline[, is_log])
    ``vline`` is unused for styling; WT reference is always a gray dashed line.
    """
    n = len(df)
    y = np.arange(n)
    labels = df["display_name"].astype(str).tolist()
    colors = df["color"].tolist()

    for ax, panel in zip(axs, panels):
        if len(panel) == 5:
            mean_col, std_col, xlabel, include, _vline = panel
            is_log = False
        else:
            mean_col, std_col, xlabel, include, _vline, is_log = panel

        publication_style_ax(ax)
        bar_panel_chrome(ax)
        ax.yaxis.set_minor_locator(ticker.NullLocator())

        means = pd.to_numeric(df[mean_col], errors="coerce").to_numpy(float)
        stds = pd.to_numeric(df[std_col], errors="coerce").fillna(0.0).to_numpy(float)
        is_nd = _nd_mask(df, mean_col, means)
        censor = _censor_mask(df)
        # HBC KD panels only: unsaturated constructs → bar flush to right xlim.
        # Fold (Fig 2A) and absolute KD both use this; Mg / FImax / ΔΔG stay NA gaps.
        show_gt = mean_col in {"KD_nM_lig", "KD_fold_lig"}
        # Expand axis to the titration ceiling only for absolute KD (nM), not fold.
        expand_gt_xlim = mean_col == "KD_nM_lig"
        wt_x = _wt_reference_x(df, mean_col)
        anchors = include if include is not None else (0.0,)
        if wt_x is not None:
            anchors = tuple(dict.fromkeys([*anchors, wt_x]))  # include WT in limits
        anchor_zero = ("rel_FImax" in mean_col or "FImax" in mean_col) and not is_log

        if is_log:
            keep = np.isfinite(means) & ~is_nd & ~censor & (means > 0)
            pos = means[keep]
            if len(pos):
                xlo = max(float(np.min(pos)) / 2.0, 0.1)
                hi_vals = (means + np.where(np.isfinite(stds), stds, 0.0))[keep]
                xhi = float(np.max(hi_vals)) * 2.0
            else:
                xlo, xhi = 0.1, 10.0
            if wt_x is not None and wt_x > 0:
                xlo = min(xlo, wt_x / 2.0)
                xhi = max(xhi, wt_x * 2.0)
            if expand_gt_xlim and censor.any():
                xhi = max(xhi, HBC_CENSOR_KD_NM)
            ax.set_xscale("log")
            ax.set_xlim(xlo, xhi)
            for i in range(n):
                if censor[i] and show_gt:
                    _draw_gt_bar(ax, y[i], colors[i], xhi, x_left=xlo)
                elif censor[i]:
                    continue
                elif is_nd[i] or not np.isfinite(means[i]) or means[i] <= 0:
                    _draw_nd_marker(ax, y[i], colors[i], x=max(xlo * 1.5, xlo + 0.05) if xlo > 0 else 0.1)
                else:
                    ax.barh(
                        y[i],
                        means[i] - xlo,
                        left=xlo,
                        color=colors[i],
                        edgecolor="black",
                        linewidth=0.5,
                        height=_BAR_HEIGHT,
                        zorder=2,
                        align="center",
                    )
                    err = stds[i] if np.isfinite(stds[i]) else 0.0
                    if err > 0:
                        ax.errorbar(
                            means[i],
                            y[i],
                            xerr=err,
                            fmt="none",
                            ecolor="black",
                            elinewidth=_ERROR_KW["elinewidth"],
                            capsize=_CAPSIZE,
                            capthick=_ERROR_KW["capthick"],
                            zorder=3,
                        )
        else:
            xlo, xhi, major, minor = _panel_xlim(
                means, stds, is_nd | censor, include=anchors, anchor_zero=anchor_zero
            )
            if expand_gt_xlim and censor.any():
                xhi = max(xhi, HBC_CENSOR_KD_NM)
            for i in range(n):
                if censor[i] and show_gt:
                    _draw_gt_bar(ax, y[i], colors[i], xhi, x_left=0.0)
                elif censor[i]:
                    continue
                elif is_nd[i] or not np.isfinite(means[i]):
                    _draw_nd_marker(ax, y[i], colors[i], x=0.1)
                else:
                    ax.barh(
                        y[i],
                        means[i],
                        left=0.0,
                        xerr=stds[i],
                        color=colors[i],
                        edgecolor="black",
                        linewidth=0.5,
                        height=_BAR_HEIGHT,
                        capsize=_CAPSIZE,
                        error_kw=_ERROR_KW,
                        zorder=2,
                        align="center",
                    )
            ax.set_xlim(xlo, xhi)
            ax.xaxis.set_major_locator(ticker.MultipleLocator(major))
            ax.xaxis.set_minor_locator(ticker.MultipleLocator(minor))

        _draw_wt_ref(ax, wt_x)

        ax.set_ylim(n - 0.5 + _Y_PAD, -0.5 - _Y_PAD)
        ax.set_yticks(y)
        ax.set_xlabel(xlabel, fontsize=6)
        ax.tick_params(axis="x", labelsize=5, direction="in", length=2.5, width=0.5)
        ax.tick_params(axis="y", labelsize=5, direction="in", length=2.5, width=0.5)

    axs[0].set_yticklabels(labels, fontsize=5)
    for tick, c in zip(axs[0].get_yticklabels(), colors):
        tick.set_color(c)
    for ax in axs[1:]:
        ax.tick_params(labelleft=False)


def _save_panels(
    df: pd.DataFrame,
    panels: list[tuple],
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    panel_width: float = 2.0,
    fig_height: float | None = None,
    clear_ylabels: bool = False,
) -> None:
    setup_matplotlib()
    if df.empty:
        return
    n = len(df)
    ncols = len(panels)
    if figsize is None:
        h = fig_height if fig_height is not None else max(3.0, 0.5 * max(5.7, 0.155 * n + 1.0))
        figsize = (panel_width * ncols + 0.9, h)
    fig, axs = plt.subplots(nrows=1, ncols=ncols, figsize=figsize, dpi=300, sharey=True)
    if ncols == 1:
        axs = [axs]
    _draw_hbar_panels(axs, df, panels)
    if clear_ylabels:
        for ax in axs:
            ax.tick_params(labelleft=False)
    if title:
        fig.suptitle(title, fontsize=7, y=0.995)
        fig.tight_layout(rect=[0, 0, 1, 0.97])
    else:
        fig.tight_layout()
    save_pdf(fig, out_pdf)


def _save_three(fig, axs, df, panels, out_pdf, title, clear_ylabels) -> None:
    # Kept for callers that already created fig/axs
    _draw_hbar_panels(axs, df, panels)
    if clear_ylabels:
        for ax in axs:
            ax.tick_params(labelleft=False)
    if title:
        fig.suptitle(title, fontsize=7, y=0.995)
        fig.tight_layout(rect=[0, 0, 1, 0.97])
    else:
        fig.tight_layout()
    save_pdf(fig, out_pdf)


def plot_all_absolute(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """Absolute fitted values: KD LIG, KD MG, FImax LIG, FImax MG."""
    panels = [
        ("KD_nM_lig", "KD_nM_lig_std", r"$K_D$ (nM)", None, None, True),
        ("KD_mM_mg", "KD_mM_mg_std", r"[Mg$^{2+}$]$_{1/2}$ (mM)", None, None, True),
        ("FImax_1e5_lig", "FImax_1e5_lig_std", r"FI$_{max}$ LIG (×10$^5$)", (0.0,), None, False),
        ("FImax_1e5_mg", "FImax_1e5_mg_std", r"FI$_{max}$ Mg (×10$^5$)", (0.0,), None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=1.9)


def plot_si_absolute_three(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """Fig. S20 — absolute HBC KD, [Mg²⁺]₁/₂, HBC FImax (three panels)."""
    panels = [
        ("KD_nM_lig", "KD_nM_lig_std", r"$K_D$ (nM)", None, None, True),
        ("KD_mM_mg", "KD_mM_mg_std", r"[Mg$^{2+}$]$_{1/2}$ (mM)", None, None, True),
        ("FImax_1e5_lig", "FImax_1e5_lig_std", r"FI$_{max}$ ($\times 10^{5}$)", (0.0,), None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=1.9)


def plot_all_fold(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """Fold change KD (LIG), fold [Mg²⁺]₁/₂, rel FImax %."""
    panels = [
        ("KD_fold_lig", "KD_fold_lig_std", r"fold change $K_D$ (vs WT)", (1.0,), None, True),
        (
            "KD_fold_mg",
            "KD_fold_mg_std",
            r"fold change [Mg$^{2+}$]$_{1/2}$ (vs WT)",
            (1.0,),
            None,
            True,
        ),
        ("rel_FImax_lig", "rel_FImax_lig_std", r"rel. FI$_{max}$ (% of WT)", (0.0, 100.0), None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=2.2)


def plot_all_dg(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """Absolute ΔG for LIG and Mg."""
    panels = [
        ("dG_lig", "dG_lig_std", r"ΔG $K_D$ (kcal/mol)", None, None, False),
        ("dG_mg", "dG_mg_std", r"ΔG [Mg$^{2+}$]$_{1/2}$ (kcal/mol)", None, None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=2.4)


def plot_all_ddg(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """ΔΔG (vs WT) for LIG and Mg."""
    panels = [
        ("ddG_lig", "ddG_lig_std", r"ΔΔG $K_D$ (kcal/mol)", (0.0,), None, False),
        ("ddG_mg", "ddG_mg_std", r"ΔΔG [Mg$^{2+}$]$_{1/2}$ (kcal/mol)", (0.0,), None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=2.4)


def plot_three_panel_fold(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    panel_width: float = 2.2,
    fig_height: float | None = None,
    clear_ylabels: bool = False,
) -> None:
    """Fold KD (LIG), fold [Mg²⁺]₁/₂, rel FImax % — all-construct fold series."""
    if figsize is None and fig_height is not None:
        figsize = (panel_width * 3 + 0.9, fig_height)
    plot_all_fold(df, out_pdf, title=title, figsize=figsize)


def _colab_xlim(
    means: np.ndarray,
    stds: np.ndarray,
    is_nd: np.ndarray,
    *,
    default: tuple[float, float],
    major: float,
    pad: float = 0.05,
) -> tuple[float, float]:
    """Start from Colab fixed window; expand to fit finite bars ± error."""
    lo, hi = float(default[0]), float(default[1])
    for m, s, nd in zip(means, stds, is_nd):
        if nd or not np.isfinite(m):
            continue
        err = float(s) if np.isfinite(s) else 0.0
        lo = min(lo, m - err - pad)
        hi = max(hi, m + err + pad)
    # Snap outward onto the major-tick grid when expanded past defaults.
    if lo < default[0]:
        lo = float(np.floor(lo / major) * major)
    else:
        lo = float(default[0])
    if hi > default[1]:
        hi = float(np.ceil(hi / major) * major)
    else:
        hi = float(default[1])
    return lo, hi


def _draw_colab_group_panel(
    ax,
    df: pd.DataFrame,
    *,
    mean_col: str,
    std_col: str,
    xlabel: str,
    nd_col: str,
    xlim_default: tuple[float, float],
    major: float,
    minor: float,
    vline: float | None = 0.0,
    refline: float | None = None,
    show_ylabels: bool = True,
    ylabel_fontsize: float | None = None,
    bar_height: float | None = None,
    y_pad: float | None = None,
) -> None:
    """One Colab-style horizontal bar panel (ΔΔG or rel FImax)."""
    n = len(df)
    y = np.arange(n)
    labels = df["display_name"].astype(str).tolist()
    colors = df["color"].tolist()
    means = pd.to_numeric(df[mean_col], errors="coerce").to_numpy(float)
    stds = pd.to_numeric(df[std_col], errors="coerce").fillna(0.0).to_numpy(float)
    censor = _censor_mask(df)
    is_nd = df[nd_col].astype(bool).to_numpy() | ~np.isfinite(means)
    bh = float(bar_height) if bar_height is not None else _BAR_HEIGHT
    pad = float(y_pad) if y_pad is not None else _Y_PAD

    publication_style_ax(ax)
    bar_panel_chrome(ax)
    ax.yaxis.set_minor_locator(ticker.NullLocator())

    xlo, xhi = _colab_xlim(means, stds, is_nd | censor, default=xlim_default, major=major)
    for i in range(n):
        if censor[i]:
            continue
        if is_nd[i]:
            _draw_nd_marker(ax, y[i], colors[i], x=0.1)
            continue
        ax.barh(
            y[i],
            means[i],
            left=0.0,
            xerr=stds[i] if np.isfinite(stds[i]) else 0.0,
            color=colors[i],
            edgecolor="black",
            linewidth=0.5,
            height=bh,
            capsize=_CAPSIZE,
            error_kw=_ERROR_KW,
            zorder=2,
            align="center",
        )

    if vline is not None:
        ax.axvline(vline, color="black", linewidth=0.5, zorder=1)
    if refline is not None:
        ax.axvline(refline, color="gray", linestyle="--", linewidth=0.5, zorder=1)

    ax.set_xlim(xlo, xhi)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(major))
    ax.xaxis.set_minor_locator(ticker.MultipleLocator(minor))
    ax.set_ylim(n - 0.5 + pad, -0.5 - pad)
    ax.set_yticks(y)
    ax.set_xlabel(xlabel, fontsize=6)
    ax.tick_params(axis="x", labelsize=5, direction="in", length=2.5, width=0.5)
    ax.tick_params(axis="y", labelsize=5, direction="in", length=2.5, width=0.5)
    # With sharey, never call set_yticklabels([]) on siblings — that clears the shared labels.
    if show_ylabels:
        # Slightly larger labels when the panel is tall enough to host them
        ylab_fs = ylabel_fontsize if ylabel_fontsize is not None else (7 if n >= 18 else 6)
        ax.set_yticklabels(labels, fontsize=ylab_fs, color="black")
        ax.tick_params(axis="y", labelleft=True, labelsize=ylab_fs)
    else:
        ax.tick_params(axis="y", labelleft=False)


def plot_three_panel_affinity(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    panel_width: float = 1.9,
    fig_height: float | None = None,
    clear_ylabels: bool = False,
    ylabel_fontsize: float | None = None,
    bar_height: float | None = None,
    y_pad: float | None = None,
) -> None:
    """Main-text group bars: ΔΔG_HBC | ΔΔG_Mg | rel FImax — Colab/v7 style, 1×3.

    Matches ``aidoo_pepper_ms_final.py`` Fig 2F/3E/3F/4B metrics and chrome;
    laid out side-by-side (left / center / right).
    """
    setup_matplotlib()
    if df.empty:
        return
    n = len(df)
    if figsize is None:
        # Height scales with construct count so y-labels stay readable and the
        # overall 1×3 triad is nearer square for large groups (e.g. Layer1–2).
        # Small groups keep a compact footprint close to published v7 panels.
        if fig_height is not None:
            h = fig_height
        elif n >= 18:
            h = min(7.0, max(4.8, 0.22 * n + 0.6))  # ~0.22"/row
        elif n >= 9:
            h = 2.55
        else:
            h = 2.0
        # Auto-widen only for large-n default sizing
        # (not when height/width are set to match a published panel).
        if n >= 18 and fig_height is None and panel_width == 1.9:
            pw = 2.15
        else:
            pw = panel_width
        figsize = (pw * 3 + (1.55 if not clear_ylabels else 0.35), h)
    else:
        h = float(figsize[1])
    if ylabel_fontsize is not None:
        ylab_fs = float(ylabel_fontsize)
    elif n >= 18 and h / max(n, 1) < 0.18:
        ylab_fs = 5.0
    elif n >= 18:
        ylab_fs = 7.0
    else:
        ylab_fs = 6.0
    # Dense panels: thin bars a bit so rows stay separable.
    bh = bar_height
    if bh is None and n >= 18 and h / max(n, 1) < 0.14:
        bh = 0.55
    fig, axs = plt.subplots(nrows=1, ncols=3, figsize=figsize, dpi=300, sharey=True)

    _draw_colab_group_panel(
        axs[0],
        df,
        mean_col="ddG_lig",
        std_col="ddG_lig_std",
        xlabel=r"$\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)",
        nd_col="nd_lig",
        xlim_default=_DDG_XLIM,
        major=1.0,
        minor=0.5,
        vline=0.0,
        show_ylabels=not clear_ylabels,
        ylabel_fontsize=ylab_fs,
        bar_height=bh,
        y_pad=y_pad,
    )
    _draw_colab_group_panel(
        axs[1],
        df,
        mean_col="ddG_mg",
        std_col="ddG_mg_std",
        xlabel=r"$\Delta\Delta G_{\mathrm{Mg}^{2+}}$ (kcal/mol)",
        nd_col="nd_mg",
        xlim_default=_DDG_XLIM,
        major=1.0,
        minor=0.5,
        vline=0.0,
        show_ylabels=False,
        bar_height=bh,
        y_pad=y_pad,
    )
    _draw_colab_group_panel(
        axs[2],
        df,
        mean_col="rel_FImax_lig",
        std_col="rel_FImax_lig_std",
        xlabel=r"rel. FI$_{max}$ (%)",
        nd_col="nd_lig",
        xlim_default=_FIMAX_XLIM,
        major=20.0,
        minor=5.0,
        vline=0.0,
        refline=100.0,
        show_ylabels=False,
        bar_height=bh,
        y_pad=y_pad,
    )

    if title:
        fig.suptitle(title, fontsize=7, y=0.995)
        fig.tight_layout(rect=[0, 0, 1, 0.97])
    else:
        fig.tight_layout()
    save_pdf(fig, out_pdf)


# Back-compat alias
def plot_three_panel_ddg(*args, **kwargs):
    return plot_three_panel_affinity(*args, **kwargs)


def plot_three_panel_lig_params(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """LIG absolute params: affinity ($K_D$), ΔG, FI$_{max}$."""
    panels = [
        ("KD_nM_lig", "KD_nM_lig_std", r"$K_D$ (nM)", None, None, True),
        ("dG_lig", "dG_lig_std", r"ΔG $K_D$ (kcal/mol)", None, None, False),
        ("FImax_1e5_lig", "FImax_1e5_lig_std", r"FI$_{max}$ (×10$^5$)", (0.0,), None, False),
    ]
    _save_panels(df, panels, out_pdf, title=title, figsize=figsize, panel_width=2.0)


def plot_four_panel_params(
    df: pd.DataFrame,
    out_pdf: Path,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
) -> None:
    """Deprecated name — writes affinity / ΔG / FImax 1×3."""
    plot_three_panel_lig_params(df, out_pdf, title=title, figsize=figsize)
