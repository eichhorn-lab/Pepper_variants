# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Construct groups for Fig. 3F / 4E / 4G bar panels."""

from __future__ import annotations

GROUPS: dict[str, dict] = {
    "fig3f_layer12": {
        "title": "Fig. 3F — WT + binding pocket (Layer1–2)",
        "mode": "layers",
        "layers": ["Layer1", "Layer2"],
        "filename": "Fig3F_bars_layer12_binding_pocket",
        "fig_height": 2.5,
        "panel_width": 1.9,
        "ylabel_fontsize": 6.0,
        "bar_height": 0.8,
    },
    # Fig. 4E: P2/P1 G–C→G•U/A–U pairs + P2 length changes (from plot_fig_p2_p1_j12_bars).
    "fig4e_p2_pairs_indels": {
        "title": "Fig. 4E — P2/P1 pairs and P2 indels",
        "mode": "names",
        "constructs": [
            "WT",
            "G16U-C41G",
            "C15U",
            "C43U",
            "C44U",
            "C44U-G13A",
            "C5U",
            "ΔC15-ΔG42",
            "G14A-C43U/ΔC15-ΔG42",
            "C15.1G-C41.1C",
        ],
        "filename": "Fig4E_bars_P2_P1_pairs_and_indels",
        "fig_height": 2.2,
        "panel_width": 1.9,
        "ylabel_fontsize": 6.0,
        "bar_height": 0.8,
    },
    # Fig. 4G: J1/2 only (C6–U12).
    "fig4g_j12_only": {
        "title": "Fig. 4G — J1/2 (C6–U12)",
        "mode": "names",
        "constructs": [
            "WT",
            "C6U",
            "C6A",
            "C6G",
            "C6.1U",
            "ΔC6",
            "A7.1U",
            "ΔA7",
            "ΔA8",
            "ΔC6/ΔA7",
            "ΔU9",
            "U9A",
            "ΔC10",
            "C10G/G11U/U12A",
            "ΔG11",
            "U12A",
            "ΔU12",
            "C6.1U/U12A",
        ],
        "filename": "Fig4G_bars_J12_only",
        "fig_height": 2.8,
        "panel_width": 1.9,
        "ylabel_fontsize": 6.0,
        "bar_height": 0.8,
    },
}
