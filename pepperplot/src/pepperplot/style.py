# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Publication style (Arial, PDF fonttype 42)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import LogLocator, MultipleLocator

# Colab / Aidoo MS layer palette (exact)
CATEGORY_COLORS = {
    "WT": "black",
    "Layer1": "#F290BC",
    "Layer2": "#D31C5B",
    "Layer3": "#F17E5A",
    "Layer4": "#00A89C",
    "Layer5": "#2D3084",
    "Distal": "gray",
    "Other": "#BE2ED6",
    "Fragment": "#FFD700",
}

LAYER_RANK = {
    "WT": 0,
    "Layer1": 1,
    "Layer2": 2,
    "Layer3": 3,
    "Layer4": 4,
    "Layer5": 5,
    "Distal": 99,
    "Other": 100,
    "Fragment": 50,
}

_ARIAL = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
_ARIAL_BOLD = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
_ARIAL_ITALIC = Path("/System/Library/Fonts/Supplemental/Arial Italic.ttf")
_ARIAL_BOLD_ITALIC = Path("/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf")
_FONT_READY = False


def setup_matplotlib() -> None:
    """Force Arial everywhere + PDF fonttype 42 (editable text in PDF editors)."""
    global _FONT_READY
    if _FONT_READY:
        return
    for path in (_ARIAL, _ARIAL_BOLD, _ARIAL_ITALIC, _ARIAL_BOLD_ITALIC):
        if path.is_file():
            fm.fontManager.addfont(str(path))
    mpl.rcParams["font.family"] = "Arial"
    mpl.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
    # Keep math (subscripts / Δ / superscripts) on Arial too
    mpl.rcParams["mathtext.fontset"] = "custom"
    mpl.rcParams["mathtext.rm"] = "Arial"
    mpl.rcParams["mathtext.it"] = "Arial"
    mpl.rcParams["mathtext.bf"] = "Arial"
    mpl.rcParams["mathtext.default"] = "rm"
    # 42 = TrueType embedded (not Type 3 paths)
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["ps.fonttype"] = 42
    mpl.rcParams["svg.fonttype"] = "none"
    mpl.rcParams["axes.unicode_minus"] = False
    _FONT_READY = True


def publication_style_ax(
    ax,
    fsize: int = 8,
    ytick_size: int = 6,
    xtick_size: int = 6,
    log_minor_ticks: bool = True,
    x_major_tick: float | None = None,
    x_minor_tick: float | None = None,
    y_major_tick: float | None = None,
    y_minor_tick: float | None = None,
) -> None:
    setup_matplotlib()
    for spine in ax.spines.values():
        spine.set_linewidth(0.5)
    ax.tick_params(axis="both", which="major", width=0.75, length=2.5, pad=1)
    ax.tick_params(axis="both", which="minor", width=0.75, size=1.5, pad=1)

    ax.xaxis.label.set_fontsize(fsize)
    ax.yaxis.label.set_fontsize(fsize)
    ax.title.set_fontsize(fsize)
    ax.xaxis.label.set_fontname("Arial")
    ax.yaxis.label.set_fontname("Arial")
    ax.title.set_fontname("Arial")
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontname("Arial")
    for label in ax.get_yticklabels():
        label.set_fontsize(ytick_size)
    for label in ax.get_xticklabels():
        label.set_fontsize(xtick_size)
    for text in ax.texts:
        text.set_fontname("Arial")
        text.set_fontsize(max(fsize - 2, 4))

    if ax.get_xscale() == "linear":
        if x_major_tick is not None:
            ax.xaxis.set_major_locator(MultipleLocator(base=x_major_tick))
        if x_minor_tick is not None:
            ax.xaxis.set_minor_locator(MultipleLocator(base=x_minor_tick))
    if ax.get_yscale() == "linear":
        if y_major_tick is not None:
            ax.yaxis.set_major_locator(MultipleLocator(base=y_major_tick))
        if y_minor_tick is not None:
            ax.yaxis.set_minor_locator(MultipleLocator(base=y_minor_tick))

    if log_minor_ticks:
        if ax.get_xscale() == "log":
            ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=10))
        if ax.get_yscale() == "log":
            ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=10))


def nice_limits(
    *arrays: Any,
    pad_frac: float = 0.08,
    pad_abs: float = 0.0,
    include: float | tuple[float, ...] | None = None,
    symmetric_zero: bool = False,
) -> tuple[float, float]:
    """Data-driven axis limits with padding; optionally force inclusion of anchors (e.g. 0, 100)."""
    vals: list[float] = []
    for a in arrays:
        if a is None:
            continue
        x = np.asarray(a, dtype=float).ravel()
        x = x[np.isfinite(x)]
        vals.extend(x.tolist())
    if include is not None:
        if isinstance(include, (int, float)):
            vals.append(float(include))
        else:
            vals.extend(float(v) for v in include)
    if not vals:
        return 0.0, 1.0
    lo, hi = float(np.min(vals)), float(np.max(vals))
    if symmetric_zero:
        m = max(abs(lo), abs(hi))
        lo, hi = -m, m
    span = hi - lo
    if span <= 0:
        span = max(abs(hi), 1.0) * 0.1
    pad = max(span * pad_frac, pad_abs)
    return lo - pad, hi + pad


def choose_tick_step(span: float, target_ticks: int = 5) -> tuple[float, float]:
    """Return (major, minor) tick steps for a linear axis span."""
    if not np.isfinite(span) or span <= 0:
        return 1.0, 0.5
    raw = span / max(target_ticks, 2)
    exp = np.floor(np.log10(raw))
    base = 10**exp
    major = 10 * base
    for mult in (1.0, 2.0, 2.5, 5.0, 10.0):
        candidate = mult * base
        if candidate >= raw * 0.8:
            major = candidate
            break
    if np.isclose(major / base, 2.5):
        minor = 0.5 * base
    elif np.isclose(major / base, 2.0):
        minor = 0.5 * base
    elif np.isclose(major / base, 5.0):
        minor = base
    else:
        minor = major / 2.0
    return float(major), float(minor)


def save_pdf(fig: plt.Figure, path: Path, *, also_png: bool = True, png_dpi: int = 300) -> None:
    """Write PDF (and matching PNG unless ``also_png=False``)."""
    setup_matplotlib()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="pdf", bbox_inches="tight")
    if also_png:
        png = path.with_suffix(".png")
        fig.savefig(png, format="png", dpi=png_dpi, bbox_inches="tight")
    plt.close(fig)


def bar_panel_chrome(ax) -> None:
    """Top/right spines + inward ticks (Colab bar / 3-stack style)."""
    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)
    ax.tick_params(top=True, right=True)
    ax.tick_params(axis="x", which="both", top=True, bottom=True)
    ax.tick_params(axis="y", which="both", right=True, left=True)
    ax.tick_params(axis="both", which="major", direction="in", length=2.5, width=0.75)
    ax.tick_params(axis="both", which="minor", direction="in", length=1.5, width=0.75)
