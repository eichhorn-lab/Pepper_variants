# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig. 5C / 5D — near-WT HBC530 titration overlays (normalized | RFU×10⁵).

Near-WT selection from pepperfit summary; raw curves from Supplementary Document 2.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import LogFormatterSciNotation, LogLocator
from scipy.optimize import curve_fit

from .doc2_curves import Curve, read_titrations
from .style import LAYER_RANK, publication_style_ax, save_pdf, setup_matplotlib

FI_SCALE = 1e5
KD_FOLD_LO, KD_FOLD_HI = 0.5, 2.0
_HBC_SHEET = "HBC530 titration"


def hill_4pl(x, fi_min, fi_max, kd, n):
    x = np.asarray(x, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(x > 0, kd / x, np.inf)
        return fi_min + (fi_max - fi_min) / (1.0 + np.power(ratio, n))


def fit_hill(conc: np.ndarray, fi: np.ndarray) -> np.ndarray | None:
    m = np.isfinite(conc) & np.isfinite(fi) & (conc > 0)
    conc, fi = conc[m], fi[m]
    if len(conc) < 5:
        return None
    ymin0, ymax0 = float(np.nanmin(fi)), float(np.nanmax(fi))
    if ymax0 <= ymin0:
        ymax0 = ymin0 + 1.0
    mid = 0.5 * (ymin0 + ymax0)
    order = np.argsort(conc)
    kd0 = float(conc[order][np.argmin(np.abs(fi[order] - mid))])
    kd0 = max(kd0, float(np.nanmin(conc)) * 0.5)
    p0 = [max(ymin0, 0.0), ymax0, kd0, 1.5]
    lo = [-0.2 * abs(ymax0), ymin0, float(np.nanmin(conc) * 0.01), 0.2]
    hi = [ymax0, ymax0 * 1.5 + 1.0, float(np.nanmax(conc) * 50), 8.0]
    try:
        popt, _ = curve_fit(hill_4pl, conc, fi, p0=p0, bounds=(lo, hi), maxfev=20000)
        return popt
    except Exception:
        return None


def select_near_wt(df: pd.DataFrame) -> pd.DataFrame:
    near = df.loc[
        ~df["nd_lig"].astype(bool)
        & df["KD_fold_lig"].notna()
        & (df["KD_fold_lig"] >= KD_FOLD_LO)
        & (df["KD_fold_lig"] <= KD_FOLD_HI)
    ].copy()
    near["layer_rank"] = near["si_layer"].map(lambda L: LAYER_RANK.get(L, 50))
    return near.sort_values(["layer_rank", "apt_num"]).reset_index(drop=True)


def _curve_to_frame(curve: Curve) -> pd.DataFrame:
    m = np.isfinite(curve.conc_molar) & np.isfinite(curve.signal)
    return pd.DataFrame(
        {
            "conc_M": curve.conc_molar[m],
            "fi_mean": curve.signal[m],
            "fi_sem": np.where(np.isfinite(curve.error[m]), curve.error[m], 0.0),
        }
    ).sort_values("conc_M", ascending=False).reset_index(drop=True)


def _pick_representative(
    reps: list[Curve],
    target_fimax: float,
) -> tuple[pd.DataFrame, int, np.ndarray | None] | tuple[None, None, None]:
    """Pick the Doc2 replicate whose fitted FImax is closest to the construct mean."""
    best = None
    best_score = np.inf
    best_popt = None
    best_rep = None
    best_frame = None
    for curve in reps:
        frame = _curve_to_frame(curve)
        if frame.empty or len(frame) < 5:
            continue
        popt = fit_hill(frame["conc_M"].to_numpy(), frame["fi_mean"].to_numpy())
        if popt is not None:
            fimax = float(popt[1])
        else:
            fimax = float(np.nanmax(frame["fi_mean"]))
        score = abs(fimax - target_fimax) if np.isfinite(target_fimax) else 0.0
        if score < best_score:
            best_score = score
            best = curve
            best_popt = popt
            best_rep = curve.replicate
            best_frame = frame
    if best is None:
        return None, None, None
    return best_frame, best_rep, best_popt


def load_near_wt_curves(constructs: pd.DataFrame, doc2_path: Path | str) -> list[dict]:
    near = select_near_wt(constructs)
    all_curves = read_titrations(doc2_path, _HBC_SHEET)
    by_name: dict[str, list[Curve]] = {}
    for c in all_curves:
        by_name.setdefault(str(c.construct), []).append(c)

    out: list[dict] = []
    for _, row in near.iterrows():
        name = str(row["construct_name"])
        reps = by_name.get(name) or []
        # de-dupe by replicate id
        seen = {}
        for r in reps:
            seen[r.replicate] = r
        reps = list(seen.values())
        if not reps:
            continue
        target = float(row["FImax_lig"]) if pd.notna(row.get("FImax_lig", np.nan)) else np.nan
        frame, rep, popt = _pick_representative(reps, target)
        if frame is None:
            continue
        out.append(
            {
                "apt_num": int(row["apt_num"]) if pd.notna(row["apt_num"]) else -1,
                "construct_name": name,
                "display_name": str(row["display_name"]),
                "si_layer": str(row["si_layer"]),
                "color": str(row["color"]),
                "is_wt": bool(row["is_wt"]),
                "replicate": rep,
                "KD_fold_lig": float(row["KD_fold_lig"]),
                "rel_FImax_lig": float(row["rel_FImax_lig"]) if pd.notna(row["rel_FImax_lig"]) else np.nan,
                "curve": frame,
                "popt": popt,
            }
        )
    return out


def plot_order(curves: list[dict]) -> list[dict]:
    return [c for c in curves if not c["is_wt"]] + [c for c in curves if c["is_wt"]]


def norm_ylim(curves: list[dict]) -> tuple[float, float]:
    ymax_n = 1.0
    for c in curves:
        curve = c["curve"]
        y = curve["fi_mean"].to_numpy(dtype=float)
        yerr = curve["fi_sem"].to_numpy(dtype=float)
        popt = c["popt"]
        if popt is not None:
            fmin, fmax = float(popt[0]), float(popt[1])
            amp = max(fmax - fmin, abs(fmax) + 1.0)
            top = np.nanmax((y - fmin) / amp + yerr / amp)
        else:
            fmax = float(np.nanmax(y)) if np.nanmax(y) > 0 else 1.0
            top = np.nanmax(y / fmax + yerr / fmax)
        if np.isfinite(top):
            ymax_n = max(ymax_n, float(top))
    return -0.05, max(1.15, min(ymax_n * 1.08, 1.4))


def rfu_ylim(curves: list[dict]) -> tuple[float, float]:
    ymax_r = max(float(np.nanmax(c["curve"]["fi_mean"]) / FI_SCALE) for c in curves)
    return -0.05 * max(ymax_r, 1.0), ymax_r * 1.08


def draw_curves(ax, curves: list[dict], *, kind: str, title: str | None = None) -> None:
    for c in plot_order(curves):
        curve = c["curve"]
        x = curve["conc_M"].to_numpy(dtype=float)
        y = curve["fi_mean"].to_numpy(dtype=float)
        yerr = curve["fi_sem"].to_numpy(dtype=float)
        color = c["color"]
        z = 5 if c["is_wt"] else 3
        lw = 1.2 if c["is_wt"] else 0.8
        ms = 3.5 if c["is_wt"] else 2.8
        popt = c["popt"]
        if popt is not None:
            fmin, fmax = float(popt[0]), float(popt[1])
            amp = max(fmax - fmin, abs(fmax) + 1.0)
            x_fit = np.logspace(np.log10(np.nanmin(x[x > 0])), np.log10(np.nanmax(x)), 200)
            y_fit = hill_4pl(x_fit, *popt)
            if kind == "norm":
                yp = np.clip((y - fmin) / amp, -np.inf, None)
                ye = yerr / amp
                yf = (y_fit - fmin) / amp
            else:
                yp = y / FI_SCALE
                ye = yerr / FI_SCALE
                yf = y_fit / FI_SCALE
        else:
            fmax = float(np.nanmax(y)) if np.nanmax(y) > 0 else 1.0
            x_fit = yf = None
            if kind == "norm":
                yp, ye = y / fmax, yerr / fmax
            else:
                yp, ye = y / FI_SCALE, yerr / FI_SCALE

        ax.errorbar(
            x,
            yp,
            yerr=ye,
            fmt="none",
            ecolor="black",
            elinewidth=0.5,
            capsize=1.2,
            capthick=0.5,
            zorder=z - 0.2,
        )
        ax.plot(
            x,
            yp,
            linestyle="none",
            marker="o",
            markersize=ms,
            markerfacecolor=color,
            markeredgecolor="black",
            markeredgewidth=0.5,
            label=c["display_name"],
            zorder=z,
            clip_on=False,
        )
        if x_fit is not None and yf is not None:
            ax.plot(x_fit, yf, "-", color=color, linewidth=lw, zorder=z - 0.5, solid_capstyle="round")

    if kind == "norm":
        publication_style_ax(ax, fsize=10, ytick_size=8, xtick_size=8, y_major_tick=0.2, y_minor_tick=0.1)
        ax.set_ylim(*norm_ylim(curves))
        ax.set_ylabel(r"Normalized FI ($F/F_{\mathrm{max}}$)", fontsize=10)
    else:
        publication_style_ax(ax, fsize=10, ytick_size=8, xtick_size=8)
        ax.set_ylim(*rfu_ylim(curves))
        ax.set_ylabel(r"FI$_{corr}$ ($\times 10^{5}$ RFU)", fontsize=10)

    ax.set_xscale("log")
    ax.xaxis.set_major_locator(LogLocator(base=10.0))
    ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))
    ax.xaxis.set_major_formatter(LogFormatterSciNotation())
    ax.set_xlabel(r"HBC530 (M)", fontsize=10)
    if title:
        ax.set_title(title, fontsize=10)
    ax.tick_params(axis="both", which="major", labelsize=8)
    ax.tick_params(axis="both", which="minor", labelsize=8)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontsize(8)
        lab.set_fontname("Arial")


def inset_colored_text_legend(ax, curves: list[dict], *, fontsize: float = 6) -> None:
    ordered = plot_order(curves)
    handles = [
        Line2D([], [], linestyle="none", marker="", color=c["color"], label=c["display_name"])
        for c in ordered
    ]
    labels = [c["display_name"] for c in ordered]
    colors = [c["color"] for c in ordered]
    leg = ax.legend(
        handles,
        labels,
        loc="upper left",
        frameon=False,
        fontsize=fontsize,
        handlelength=0.0,
        handletextpad=0.0,
        borderpad=0.15,
        labelspacing=0.18,
        borderaxespad=0.25,
    )
    for text, color in zip(leg.get_texts(), colors):
        text.set_color(color)
        text.set_fontsize(fontsize)


def plot_fig5c(constructs: pd.DataFrame, doc2_path: Path | str, out_pdf: Path) -> dict:
    """Fig. 5C — near-WT overlays, normalized FI."""
    setup_matplotlib()
    curves = load_near_wt_curves(constructs, doc2_path)
    if not curves:
        raise RuntimeError("No near-WT curves available for Fig 5C")
    fig, ax = plt.subplots(figsize=(3.0, 3.0), dpi=300)
    draw_curves(ax, curves, kind="norm", title=None)
    inset_colored_text_legend(ax, curves, fontsize=6)
    fig.tight_layout()
    save_pdf(fig, out_pdf)
    return {
        "file": str(out_pdf),
        "n": len(curves),
        "constructs": [c["construct_name"] for c in curves],
        "status": "ok",
    }


def plot_fig5d(constructs: pd.DataFrame, doc2_path: Path | str, out_pdf: Path) -> dict:
    """Fig. 5D — near-WT overlays, absolute FI (×10⁵ RFU)."""
    setup_matplotlib()
    curves = load_near_wt_curves(constructs, doc2_path)
    if not curves:
        raise RuntimeError("No near-WT curves available for Fig 5D")
    fig, ax = plt.subplots(figsize=(3.0, 3.0), dpi=300)
    draw_curves(ax, curves, kind="rfu", title=None)
    inset_colored_text_legend(ax, curves, fontsize=6)
    fig.tight_layout()
    save_pdf(fig, out_pdf)
    return {
        "file": str(out_pdf),
        "n": len(curves),
        "constructs": [c["construct_name"] for c in curves],
        "status": "ok",
    }
