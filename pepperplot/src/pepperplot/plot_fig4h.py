# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fig. 4H — J1/2 insertions & deletions positional phenotype (ΔΔG_HBC only)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from scipy import stats

from .style import CATEGORY_COLORS, publication_style_ax, save_pdf, setup_matplotlib

_CLASS_MARKER = {
    "single_del": "^",
    "insert": "D",
    "di_del": "^",
}
_DI_DEL_POSITIONS = (6.0, 7.0)

SINGLE_DELS: list[tuple[str, float, str]] = [
    ("ΔC6", 6.0, "C6"),
    ("ΔA7", 7.0, "A7"),
    ("ΔA8", 8.0, "A8"),
    ("ΔU9", 9.0, "U9"),
    ("ΔC10", 10.0, "C10"),
    ("ΔG11", 11.0, "G11"),
    ("ΔU12", 12.0, "U12"),
]
INSERTS: list[tuple[str, float, str]] = [
    ("C6.1U", 6.5, "C6.1"),
    ("A7.1U", 7.5, "A7.1"),
]
DI_DEL = ("ΔC6/ΔA7", 6.5, "ΔC6/ΔA7")


def _row(df: pd.DataFrame, name: str) -> pd.Series:
    hit = df.loc[df["construct_name"] == name]
    if hit.empty:
        raise KeyError(name)
    return hit.iloc[0]


def build_indel_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, pos, label in SINGLE_DELS:
        r = _row(df, name)
        rows.append(
            {
                "construct": name,
                "label": label,
                "class": "single_del",
                "position": pos,
                "ddG_lig": float(r["ddG_lig"]) if pd.notna(r["ddG_lig"]) else np.nan,
                "ddG_lig_std": float(r["ddG_lig_std"]) if pd.notna(r["ddG_lig_std"]) else np.nan,
                "color": r["color"],
                "si_layer": r["si_layer"],
            }
        )
    for name, pos, label in INSERTS:
        r = _row(df, name)
        rows.append(
            {
                "construct": name,
                "label": label,
                "class": "insert",
                "position": pos,
                "ddG_lig": float(r["ddG_lig"]) if pd.notna(r["ddG_lig"]) else np.nan,
                "ddG_lig_std": float(r["ddG_lig_std"]) if pd.notna(r["ddG_lig_std"]) else np.nan,
                "color": r["color"],
                "si_layer": r["si_layer"],
            }
        )
    r = _row(df, DI_DEL[0])
    rows.append(
        {
            "construct": DI_DEL[0],
            "label": DI_DEL[2],
            "class": "di_del",
            "position": DI_DEL[1],
            "ddG_lig": float(r["ddG_lig"]) if pd.notna(r["ddG_lig"]) else np.nan,
            "ddG_lig_std": float(r["ddG_lig_std"]) if pd.notna(r["ddG_lig_std"]) else np.nan,
            "color": r["color"],
            "si_layer": r["si_layer"],
        }
    )
    return pd.DataFrame(rows)


def _corr(x: np.ndarray, y: np.ndarray) -> dict:
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    if len(x) < 3:
        return {"n": int(len(x)), "r": np.nan, "p": np.nan, "rho": np.nan, "p_spearman": np.nan}
    r, p = stats.pearsonr(x, y)
    rho, ps = stats.spearmanr(x, y)
    return {"n": int(len(x)), "r": float(r), "p": float(p), "rho": float(rho), "p_spearman": float(ps)}


def correlation_table(tab: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    single = tab[tab["class"] == "single_del"].copy()
    avg_rows = []
    for pos, g in single.groupby("position"):
        avg_rows.append(
            {
                "position": pos,
                "ddG_lig": g["ddG_lig"].mean(),
                "n_at_pos": len(g),
                "constructs": ",".join(g["construct"]),
            }
        )
    pos_df = pd.DataFrame(avg_rows)
    c = _corr(pos_df["position"].to_numpy(float), pos_df["ddG_lig"].to_numpy(float))
    rows = [{"comparison": "single_del position vs ΔΔG_HBC", **c}]
    return pd.DataFrame(rows), pos_df


def _expand_plot_rows(tab: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in tab.iterrows():
        if r["class"] == "di_del":
            for pos, lab in zip(_DI_DEL_POSITIONS, ("C6", "A7")):
                rr = r.copy()
                rr["position"] = pos
                rr["label"] = lab
                rr["x_span"] = True
                rows.append(rr)
        else:
            rr = r.copy()
            rr["x_span"] = False
            rows.append(rr)
    return pd.DataFrame(rows)


def plot_fig4h(constructs: pd.DataFrame, out_pdf: Path) -> dict:
    """Render Fig. 4H: J1/2 indel position vs ΔΔG_HBC."""
    setup_matplotlib()
    tab = build_indel_table(constructs)
    corr, _pos = correlation_table(tab)

    fig, ax = plt.subplots(1, 1, figsize=(2.6, 2.35), dpi=300)
    pts = _expand_plot_rows(tab)
    single = pts[pts["class"] == "single_del"]
    ycol, ecol = "ddG_lig", "ddG_lig_std"
    ylab = r"$\Delta\Delta G_{\mathrm{HBC530}}$ (kcal/mol)"
    ylim = (-0.2, 3.4)

    publication_style_ax(ax, fsize=7, xtick_size=6, ytick_size=6)
    ax.axhline(0.0, color="#C8C8C8", ls="--", lw=0.7, zorder=1)

    by_pos = single.groupby("position", as_index=False)[ycol].mean().sort_values("position")
    ax.plot(by_pos["position"], by_pos[ycol], color="#B0B0B0", lw=0.8, alpha=0.7, zorder=2)

    di = pts[pts["class"] == "di_del"].sort_values("position")
    if len(di) >= 2:
        ax.plot(
            di["position"],
            di[ycol],
            color=di.iloc[0]["color"],
            lw=1.0,
            alpha=0.85,
            zorder=2.5,
            solid_capstyle="round",
        )

    for cls, marker in _CLASS_MARKER.items():
        sub = pts[pts["class"] == cls]
        for _, r in sub.iterrows():
            if isinstance(r["color"], str):
                face = r["color"]
            else:
                face = CATEGORY_COLORS.get(str(r["si_layer"]), "gray")
            ax.errorbar(
                r["position"],
                r[ycol],
                yerr=r[ecol] if np.isfinite(r[ecol]) else 0.0,
                fmt=marker,
                ms=5.5,
                mfc=face,
                mec="black",
                mew=0.4,
                ecolor="black",
                elinewidth=0.5,
                capsize=1.5,
                lw=0,
                zorder=3,
            )

    for _, r in pts.iterrows():
        if r["class"] == "insert":
            ax.annotate(
                r["construct"],
                (r["position"], r[ycol]),
                textcoords="offset points",
                xytext=(0, -10),
                ha="center",
                fontsize=5,
                color="black",
            )
        elif r["class"] == "di_del" and r["position"] == _DI_DEL_POSITIONS[0]:
            ax.annotate(
                r["construct"],
                (r["position"], r[ycol]),
                textcoords="offset points",
                xytext=(4, 7),
                ha="left",
                fontsize=5,
                color="black",
            )

    ax.set_xlim(5.6, 12.4)
    ax.set_xticks([6, 7, 8, 9, 10, 11, 12])
    ax.set_xticklabels(["C6", "A7", "A8", "U9", "C10", "G11", "U12"], fontsize=6)
    ax.set_ylim(*ylim)
    ax.set_xlabel("J1/2 position (5′→3′ toward P2)", fontsize=6)
    ax.set_ylabel(ylab, fontsize=6)

    row = corr.loc[corr["comparison"] == "single_del position vs ΔΔG_HBC"].iloc[0]
    ax.text(
        0.04,
        0.96,
        f"single Δ: ρ={row['rho']:.2f}\np={row['p_spearman']:.3f}, n={int(row['n'])}",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=5.5,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#888888", linewidth=0.5),
    )

    shape_handles = [
        Line2D(
            [0],
            [0],
            marker="^",
            color="none",
            markerfacecolor="#888888",
            markeredgecolor="black",
            markeredgewidth=0.4,
            markersize=5.5,
            linestyle="None",
            label="deletion",
        ),
        Line2D(
            [0],
            [0],
            marker="D",
            color="none",
            markerfacecolor="#888888",
            markeredgecolor="black",
            markeredgewidth=0.4,
            markersize=5.5,
            linestyle="None",
            label="insertion",
        ),
        Line2D(
            [0],
            [0],
            marker="^",
            color=CATEGORY_COLORS.get("Layer4", "#00A89C"),
            markerfacecolor=CATEGORY_COLORS.get("Layer4", "#00A89C"),
            markeredgecolor="black",
            markeredgewidth=0.4,
            markersize=5.5,
            linestyle="-",
            linewidth=1.0,
            label="ΔC6/ΔA7",
        ),
    ]
    layers_present = sorted(
        {str(x) for x in pts["si_layer"].unique()},
        key=lambda L: {"Layer1": 1, "Layer2": 2, "Layer3": 3, "Layer4": 4, "Layer5": 5}.get(L, 99),
    )
    layer_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=CATEGORY_COLORS.get(L, "gray"),
            markeredgecolor="black",
            markeredgewidth=0.4,
            markersize=5.5,
            linestyle="None",
            label=L,
        )
        for L in layers_present
    ]
    leg1 = ax.legend(
        handles=shape_handles, fontsize=5, loc="upper right", frameon=False, title="class", title_fontsize=5
    )
    ax.add_artist(leg1)
    ax.legend(
        handles=layer_handles, fontsize=5, loc="center right", frameon=False, title="layer", title_fontsize=5
    )

    fig.tight_layout()
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    save_pdf(fig, out_pdf)
    return {
        "file": str(out_pdf),
        "n": int(len(tab)),
        "rho_position_ddG": float(row["rho"]),
        "status": "ok",
    }
