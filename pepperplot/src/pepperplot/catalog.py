# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Figure catalog for quantitative main-text and SI panels.

Bar, correlation, ITC, NN, and overlay panels driven from pepperfit summary
tables (plus small ancillary CSVs). Structure cartoons, raw ITC thermograms,
titration-curve grids, and chemistry schemes are out of scope.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Section = Literal["maintext", "supplemental"]


@dataclass(frozen=True)
class FigureSpec:
    """One PDF+PNG written under output/<section>/."""

    figure_id: str
    section: Section
    filename: str
    kind: str
    title: str
    panel: str
    group_key: str | None = None
    correlation: str | None = None


# Main-text quantitative panels.
MAINTEXT: list[FigureSpec] = [
    FigureSpec(
        "Fig2A",
        "maintext",
        "Figure2A.pdf",
        "fold_all",
        "Fig. 2A — all constructs: fold KD, fold [Mg²⁺]₁/₂, rel FImax",
        "Fig. 2A",
    ),
    FigureSpec(
        "Fig2C",
        "maintext",
        "Figure2C.pdf",
        "itc",
        "Fig. 2C — ITC ΔΔG vs plate-reader ΔΔG (no U17A)",
        "Fig. 2C",
    ),
    FigureSpec(
        "Fig3F",
        "maintext",
        "Figure3F.pdf",
        "group",
        "Fig. 3F — WT + binding pocket (Layer1–2)",
        "Fig. 3F",
        group_key="fig3f_layer12",
    ),
    FigureSpec(
        "Fig4E",
        "maintext",
        "Figure4E.pdf",
        "group",
        "Fig. 4E — P2/P1 G–C substitutions and P2 indels",
        "Fig. 4E",
        group_key="fig4e_p2_pairs_indels",
    ),
    FigureSpec(
        "Fig4F",
        "maintext",
        "Figure4F.pdf",
        "fig4f",
        "Fig. 4F — Turner ΔΔG_fold vs ΔΔG_HBC (P2/P1 pair swaps)",
        "Fig. 4F",
    ),
    FigureSpec(
        "Fig4G",
        "maintext",
        "Figure4G.pdf",
        "group",
        "Fig. 4G — J1/2 (C6–U12) substitutions and indels",
        "Fig. 4G",
        group_key="fig4g_j12_only",
    ),
    FigureSpec(
        "Fig4H",
        "maintext",
        "Figure4H.pdf",
        "fig4h",
        "Fig. 4H — J1/2 indel positional ΔΔG_HBC",
        "Fig. 4H",
    ),
    FigureSpec(
        "Fig5A",
        "maintext",
        "Figure5A.pdf",
        "correlation",
        "Fig. 5A — ΔΔG_HBC vs rel FImax",
        "Fig. 5A",
        correlation="ddg_vs_rel_fimax_lig",
    ),
    FigureSpec(
        "Fig5B",
        "maintext",
        "Figure5B.pdf",
        "correlation",
        "Fig. 5B — ΔΔG_Mg vs ΔΔG_HBC",
        "Fig. 5B",
        correlation="ddg_lig_vs_mg",
    ),
    FigureSpec(
        "Fig5C",
        "maintext",
        "Figure5C.pdf",
        "fig5c",
        "Fig. 5C — near-WT HBC overlays (normalized FI)",
        "Fig. 5C",
    ),
    FigureSpec(
        "Fig5D",
        "maintext",
        "Figure5D.pdf",
        "fig5d",
        "Fig. 5D — near-WT HBC overlays (FI ×10⁵ RFU)",
        "Fig. 5D",
    ),
]

# Supplemental quantitative panels.
SUPPLEMENTAL: list[FigureSpec] = [
    FigureSpec(
        "FigS18",
        "supplemental",
        "FigureS18.pdf",
        "figs18",
        "Fig. S18 — replicate KD / Mg½ / FImax + HBC vs Mg FImax",
        "Fig. S18",
    ),
    FigureSpec(
        "FigS20",
        "supplemental",
        "FigureS20.pdf",
        "absolute_three",
        "Fig. S20 — absolute KD, [Mg²⁺]₁/₂, FImax",
        "Fig. S20",
    ),
    FigureSpec(
        "FigS21",
        "supplemental",
        "FigureS21.pdf",
        "ddg_all",
        "Fig. S21 — ΔΔG vs WT (HBC and Mg)",
        "Fig. S21",
    ),
    FigureSpec(
        "FigS25",
        "supplemental",
        "FigureS25.pdf",
        "figs25",
        "Fig. S25 — Turner ΔΔG_fold vs ΔΔG_HBC (P1 and P3 stems)",
        "Fig. S25",
    ),
    FigureSpec(
        "FigS26",
        "supplemental",
        "FigureS26.pdf",
        "correlation",
        "Fig. S26 — rel FImax vs ΔΔG_Mg",
        "Fig. S26",
        correlation="ddg_vs_rel_fimax_mg",
    ),
]


def all_specs() -> list[FigureSpec]:
    return list(MAINTEXT) + list(SUPPLEMENTAL)


def specs_for(section: Section | Literal["all"] = "all") -> list[FigureSpec]:
    if section == "all":
        return all_specs()
    if section == "maintext":
        return list(MAINTEXT)
    if section == "supplemental":
        return list(SUPPLEMENTAL)
    raise ValueError(f"unknown section: {section}")
