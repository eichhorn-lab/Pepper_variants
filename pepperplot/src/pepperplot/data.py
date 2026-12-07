# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Load pepperfit construct_summary + layer map into the manuscript plot frame."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from .style import CATEGORY_COLORS, LAYER_RANK

# HBC curves that rise but do not plateau inside the titration (top = 3.33 µM).
# Reported as KD > 3.33 µM; drawn with a '>' bar on KD / fold panels.
HBC_CENSOR_KD_NM = 3.33e3

# pepperfit construct_summary.csv → plot-frame column names
_SUMMARY_RENAME = {
    "construct": "construct_name",
    "hbc_kd": "KD_nM_lig",
    "hbc_kd_sd": "KD_nM_lig_std",
    "hbc_fimax": "FImax_lig",
    "hbc_fimax_sd": "FImax_lig_std",
    "hbc_fimax_1e5": "FImax_1e5_lig",
    "hbc_fimax_1e5_sd": "FImax_1e5_lig_std",
    "hbc_dG": "dG_lig",
    "hbc_dG_sd": "dG_lig_std",
    "hbc_n_hill": "n_lig",
    "hbc_n_hill_sd": "n_lig_std",
    "hbc_n_usable": "n_reps_lig",
    "hbc_force_nd": "force_nd_lig",
    "hbc_nd": "nd_lig",
    "hbc_ddG": "ddG_lig",
    "hbc_ddG_sd": "ddG_lig_std",
    "hbc_fold": "KD_fold_lig",
    "hbc_fold_sd": "KD_fold_lig_std",
    "hbc_rel_fimax": "rel_FImax_lig",
    "hbc_rel_fimax_sd": "rel_FImax_lig_std",
    "hbc_unsaturated": "censor_unsaturated",
    "mg_kd": "KD_mM_mg",
    "mg_kd_sd": "KD_mM_mg_std",
    "mg_fimax": "FImax_mg",
    "mg_fimax_sd": "FImax_mg_std",
    "mg_fimax_1e5": "FImax_1e5_mg",
    "mg_fimax_1e5_sd": "FImax_1e5_mg_std",
    "mg_dG": "dG_mg",
    "mg_dG_sd": "dG_mg_std",
    "mg_n_hill": "n_mg",
    "mg_n_hill_sd": "n_mg_std",
    "mg_n_usable": "n_reps_mg",
    "mg_force_nd": "force_nd_mg",
    "mg_nd": "nd_mg",
    "mg_ddG": "ddG_mg",
    "mg_ddG_sd": "ddG_mg_std",
    "mg_fold": "KD_fold_mg",
    "mg_fold_sd": "KD_fold_mg_std",
    "mg_rel_fimax": "rel_FImax_mg",
    "mg_rel_fimax_sd": "rel_FImax_mg_std",
}


def format_label(construct: object) -> str:
    """Display label: del→Δ, underscore→slash. Names already match Supp Doc 2."""
    s = re.sub(r"(?i)del", "Δ", str(construct))
    return s.replace("_", "/")


def extract_numeric_part(construct_name: object) -> float:
    m = re.search(r"\d+", str(construct_name))
    return float(m.group(0)) if m else float("inf")


def colab_layer_sort_key(layer: str) -> int:
    return int(LAYER_RANK.get(layer, 50))


def assign_color(layer: str, is_wt: bool = False) -> str:
    if is_wt or layer == "WT":
        return CATEGORY_COLORS["WT"]
    return CATEGORY_COLORS.get(layer, "gray")


def load_layers(path: Path | str) -> pd.DataFrame:
    """SI layer map: construct_name, display_name, si_layer, apt_num."""
    df = pd.read_csv(path)
    need = {"construct_name", "si_layer", "apt_num"}
    missing = need - set(df.columns)
    if missing:
        raise ValueError(f"construct_layers.csv missing columns: {sorted(missing)}")
    out = df.copy()
    out["construct_name"] = out["construct_name"].astype(str)
    if "display_name" not in out.columns:
        out["display_name"] = out["construct_name"].map(format_label)
    else:
        out["display_name"] = out["display_name"].map(
            lambda x: format_label(x) if pd.notna(x) else x
        )
    out["apt_num"] = pd.to_numeric(out["apt_num"], errors="coerce").astype("Int64")
    return out


def load_construct_table(
    summary_path: Path | str,
    layers_path: Path | str,
) -> pd.DataFrame:
    """One row per construct in the manuscript plot schema, values from pepperfit."""
    raw = pd.read_csv(summary_path)
    if "construct" not in raw.columns:
        raise ValueError("construct_summary.csv must have a 'construct' column (pepperfit output)")
    layers = load_layers(layers_path)

    df = raw.rename(columns=_SUMMARY_RENAME).copy()
    df["construct_name"] = df["construct_name"].astype(str)

    layer_cols = layers[["construct_name", "si_layer", "apt_num", "display_name"]].drop_duplicates(
        "construct_name"
    )
    df = df.merge(layer_cols, on="construct_name", how="left")
    df["display_name"] = df["display_name"].where(
        df["display_name"].notna(), df["construct_name"].map(format_label)
    )
    df["display_name"] = df["display_name"].map(format_label)

    df["si_layer"] = df["si_layer"].fillna("Other")
    df["is_wt"] = df["construct_name"].astype(str).eq("WT") | (df["apt_num"] == 4)
    df.loc[df["is_wt"], "si_layer"] = "WT"
    df["color"] = [assign_color(str(L), bool(w)) for L, w in zip(df["si_layer"], df["is_wt"])]

    for col in ("nd_lig", "nd_mg", "force_nd_lig", "force_nd_mg", "censor_unsaturated"):
        if col in df.columns:
            df[col] = df[col].fillna(False).astype(bool)
        else:
            df[col] = False

    # Unsaturated: never draw ND ×; values already blanked by pepperfit
    df.loc[df["censor_unsaturated"], "nd_lig"] = False
    df.loc[df["censor_unsaturated"], "nd_mg"] = False

    return df.reset_index(drop=True)


def order_all_constructs_colab(df: pd.DataFrame) -> pd.DataFrame:
    """Match Colab full bar sort: layer rank, numeric name, Other last; WT top after invert."""
    out = df.copy()
    out["sort_layer"] = out["si_layer"].map(colab_layer_sort_key)
    out["sort_num"] = out["construct_name"].map(extract_numeric_part)
    other = out[out["si_layer"] == "Other"].sort_values(["construct_name", "apt_num"])
    non = out[out["si_layer"] != "Other"].sort_values(["sort_layer", "sort_num", "apt_num"])
    return pd.concat([non, other], ignore_index=True).reset_index(drop=True)


def select_by_construct_names(df: pd.DataFrame, names: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """Select rows in the given construct_name order; return (frame, missing names)."""
    by_name = {str(n): r for n, r in zip(df["construct_name"], df.to_dict("records"))}
    by_disp = {str(n): r for n, r in zip(df["display_name"], df.to_dict("records"))}
    rows: list[dict] = []
    missing: list[str] = []
    for name in names:
        rec = by_name.get(name) or by_disp.get(name)
        if rec is None:
            missing.append(name)
            continue
        rows.append(rec)
    if not rows:
        return df.iloc[0:0].copy(), missing
    return pd.DataFrame(rows).reset_index(drop=True), missing


def select_layers(df: pd.DataFrame, layers: list[str], *, include_wt: bool = True) -> pd.DataFrame:
    """Layer subset with WT first, then Colab-like within-layer numeric sort."""
    want = set(layers)
    sub = df[df["si_layer"].isin(want) | (include_wt & df["is_wt"])].copy()
    sub["sort_layer"] = sub["si_layer"].map(colab_layer_sort_key)
    sub.loc[sub["is_wt"], "sort_layer"] = -1
    sub["sort_num"] = sub["construct_name"].map(extract_numeric_part)
    return sub.sort_values(["sort_layer", "sort_num", "apt_num"]).reset_index(drop=True)


def load_itc_points(
    itc_path: Path | str,
    constructs: pd.DataFrame,
    *,
    exclude_u17a: bool = True,
) -> pd.DataFrame:
    """ITC ΔΔG points with Fisher ΔΔG taken from the pepperfit construct table."""
    pts = pd.read_csv(itc_path)
    need = {"construct_name", "ITC_ddG"}
    missing = need - set(pts.columns)
    if missing:
        raise ValueError(f"ITC points CSV missing columns: {sorted(missing)}")

    pts = pts.copy()
    fisher = constructs[
        ["construct_name", "si_layer", "color", "display_name", "is_wt", "ddG_lig", "ddG_lig_std", "nd_lig"]
    ].copy()
    fisher = fisher.rename(columns={"ddG_lig": "Fisher_ddG", "ddG_lig_std": "Fisher_ddG_std"})
    keep = [
        "construct_name",
        "si_layer",
        "color",
        "display_name",
        "is_wt",
        "Fisher_ddG",
        "Fisher_ddG_std",
        "nd_lig",
    ]
    pts = pts.merge(fisher[keep], on="construct_name", how="left")
    pts["si_layer"] = pts["si_layer"].fillna("Other")
    pts["color"] = [
        CATEGORY_COLORS["WT"]
        if bool(w)
        else CATEGORY_COLORS.get(str(L), "gray")
        for L, w in zip(pts["si_layer"], pts.get("is_wt", False))
    ]
    pts["label"] = pts["construct_name"].map(format_label)
    # WT ΔΔG is 0 by definition, but still report method replicate variance as the
    # ΔΔG error (ITC: SD of absolute ΔG; Fisher: already in Fisher_ddG_std).
    if "ITC_dG_std" in pts.columns:
        wt = pts["construct_name"].astype(str).eq("WT")
        if "is_wt" in pts.columns:
            wt = wt | pts["is_wt"].fillna(False).astype(bool)
        need = wt & (pts["ITC_ddG_std"].isna() | (pd.to_numeric(pts["ITC_ddG_std"], errors="coerce") == 0.0))
        pts.loc[need, "ITC_ddG_std"] = pd.to_numeric(pts.loc[need, "ITC_dG_std"], errors="coerce")
    if exclude_u17a:
        pts = pts.loc[~pts["construct_name"].astype(str).isin(["U17A", "u17a"])].copy()
    # drop ND Fisher points (no ΔΔG)
    pts = pts.loc[pts["Fisher_ddG"].notna()].copy()
    return pts.reset_index(drop=True)
