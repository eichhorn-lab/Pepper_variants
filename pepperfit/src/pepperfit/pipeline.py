# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Fit every replicate in Supplementary Document 2 and aggregate per construct.

* A replicate contributes to a construct mean only if its fit succeeded, it was
  not rejected as low-signal / elevated-baseline, and the construct is not on
  the curated ``force_nd`` list for that assay.
* Means are arithmetic means of per-replicate values; spreads are sample
  standard deviations (``ddof=1``; ``0`` for a single replicate).
* ``dG`` is the mean of per-replicate ``RT ln KD``; ``ddG`` is ``dG - dG(WT)``
  with uncorrelated errors added in quadrature. Fold change and relative FImax
  are expressed relative to WT with propagated errors.
* A construct with no usable replicate is ND. HBC530 curves listed under
  ``unsaturated_hbc`` rise without saturating within the titration and are
  reported as ``KD > top concentration`` with every derived quantity (and every
  Mg2+ value) NA.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from .config import AssayConfig, Config, ReplicateMeta, read_replicate_metadata
from .fit import fit_curve
from .io import read_titrations
from .models import delta_g_kcal_mol

PathLike = Union[str, Path]
FI_SCALE = 1e5  # FImax is reported in units of 1e5 AU
# summary columns that are counts / flags rather than fitted values
_FLAG_SUFFIXES = ("_n_included", "_n_usable", "_force_nd", "_nd", "_unsaturated", "_status", "_nd_reason")


@dataclass
class Results:
    replicate_fits: pd.DataFrame
    constructs: pd.DataFrame
    config: Config
    top_hbc_molar: float

    def classification_counts(self, assay: str = "hbc") -> Dict[str, int]:
        """Counts of constructs by status (determined / ND / unsaturated)."""
        col = f"{assay}_status"
        counts = self.constructs[col].value_counts().to_dict()
        return {k: int(counts.get(k, 0)) for k in ("determined", "ND", "unsaturated")}


def _sd(values: pd.Series) -> float:
    v = pd.to_numeric(values, errors="coerce").dropna()
    if len(v) > 1:
        return float(v.std(ddof=1))
    return 0.0 if len(v) == 1 else math.nan


def _mean(values: pd.Series) -> float:
    v = pd.to_numeric(values, errors="coerce").dropna()
    return float(v.mean()) if len(v) else math.nan


def fit_assay(
    doc2: PathLike,
    assay: AssayConfig,
    *,
    nominal_temperature_c: float,
    metadata: Dict[Tuple[str, str, int], ReplicateMeta],
) -> pd.DataFrame:
    """Fit all replicate curves on one worksheet; return one row per curve."""
    rows: List[dict] = []
    force_nd = set(assay.force_nd)
    for curve in read_titrations(doc2, assay.sheet):
        meta = metadata.get((assay.key, curve.construct, curve.replicate), ReplicateMeta())
        temp = meta.temperature_c if meta.temperature_c is not None else nominal_temperature_c
        fit = fit_curve(
            curve.conc_molar,
            curve.signal,
            assay.settings,
            temperature_c=temp,
            exclude_conc_molar=meta.excluded_conc_molar,
        )
        is_forced = curve.construct in force_nd
        rows.append(
            {
                "assay": assay.key,
                "construct": curve.construct,
                "replicate": curve.replicate,
                "force_nd": is_forced,
                "success": fit.success,
                "low_signal": fit.low_signal,
                "high_baseline_low_conc": fit.high_baseline_low_conc,
                "usable_for_means": bool(fit.usable and not is_forced),
                "kd_molar": fit.kd_molar,
                "kd": fit.kd_molar * assay.kd_scale_from_molar,
                "fimax": fit.fimax,
                "fimax_1e5": fit.fimax / FI_SCALE,
                "fimin": fit.fimin,
                "n": fit.n,
                "r_squared": fit.r_squared,
                "temperature_c": temp,
                "delta_g_kcal_mol": fit.delta_g_kcal_mol,
                "delta_g_nominal_kcal_mol": delta_g_kcal_mol(fit.kd_molar, nominal_temperature_c),
                "n_points": fit.n_points,
                "n_excluded_points": len(fit.excluded_conc_molar),
                "max_corrected_rfu": fit.max_corrected_rfu,
                "error": fit.error,
            }
        )
    return pd.DataFrame(rows)


def _summarise_assay(fits: pd.DataFrame, prefix: str, wt: str, order: List[str]) -> pd.DataFrame:
    rows = []
    for name in order:
        g = fits[fits["construct"] == name]
        usable = g[g["usable_for_means"]]
        row = {
            "construct": name,
            f"{prefix}_n_included": int(len(g)),
            f"{prefix}_n_usable": int(len(usable)),
            f"{prefix}_force_nd": bool(g["force_nd"].any()),
        }
        for col, out in (
            ("kd", "kd"),
            ("fimax", "fimax"),
            ("fimax_1e5", "fimax_1e5"),
            ("n", "n_hill"),
            ("delta_g_kcal_mol", "dG"),
        ):
            row[f"{prefix}_{out}"] = _mean(usable[col])
            row[f"{prefix}_{out}_sd"] = _sd(usable[col])
        rows.append(row)
    df = pd.DataFrame(rows)

    nd = df[f"{prefix}_force_nd"] | (df[f"{prefix}_n_usable"] <= 0) | ~np.isfinite(df[f"{prefix}_kd"])
    df[f"{prefix}_nd"] = nd

    wt_row = df.loc[df["construct"] == wt]
    if wt_row.empty:
        raise ValueError(f"WT construct {wt!r} not found in worksheet")
    w = wt_row.iloc[0]

    def zero(s: pd.Series) -> pd.Series:
        return pd.to_numeric(s, errors="coerce").fillna(0.0)

    dg, dg_sd = df[f"{prefix}_dG"], zero(df[f"{prefix}_dG_sd"])
    wt_dg, wt_dg_sd = w[f"{prefix}_dG"], 0.0 if pd.isna(w[f"{prefix}_dG_sd"]) else w[f"{prefix}_dG_sd"]
    df[f"{prefix}_ddG"] = dg - wt_dg
    df[f"{prefix}_ddG_sd"] = np.sqrt(dg_sd**2 + wt_dg_sd**2)

    kd, kd_sd = df[f"{prefix}_kd"], zero(df[f"{prefix}_kd_sd"])
    wt_kd, wt_kd_sd = w[f"{prefix}_kd"], 0.0 if pd.isna(w[f"{prefix}_kd_sd"]) else w[f"{prefix}_kd_sd"]
    df[f"{prefix}_fold"] = kd / wt_kd
    with np.errstate(divide="ignore", invalid="ignore"):
        df[f"{prefix}_fold_sd"] = np.abs(df[f"{prefix}_fold"]) * np.sqrt(
            (kd_sd / kd) ** 2 + (wt_kd_sd / wt_kd) ** 2
        )

    fi, fi_sd = df[f"{prefix}_fimax"], zero(df[f"{prefix}_fimax_sd"])
    wt_fi = w[f"{prefix}_fimax"]
    df[f"{prefix}_rel_fimax"] = 100.0 * fi / wt_fi
    df[f"{prefix}_rel_fimax_sd"] = 100.0 * fi_sd / wt_fi

    derived = [c for c in df.columns if c.startswith(prefix + "_") and c.split(prefix + "_", 1)[1] in {
        "kd", "kd_sd", "fimax", "fimax_sd", "fimax_1e5", "fimax_1e5_sd", "n_hill", "n_hill_sd",
        "dG", "dG_sd", "ddG", "ddG_sd", "fold", "fold_sd", "rel_fimax", "rel_fimax_sd",
    }]
    df.loc[df[f"{prefix}_nd"], derived] = np.nan
    return df


def run(
    doc2: PathLike,
    config: Config,
    metadata: Optional[PathLike] = None,
) -> Results:
    """Fit Document 2 and return replicate fits plus the construct summary."""
    meta = read_replicate_metadata(metadata)
    fits = {
        key: fit_assay(doc2, a, nominal_temperature_c=config.nominal_temperature_c, metadata=meta)
        for key, a in config.assays.items()
    }
    order = list(dict.fromkeys(fits["hbc"]["construct"]))
    tables = []
    for key in ("hbc", "mg"):
        t = _summarise_assay(fits[key], key, config.wt, order)
        tables.append(t.set_index("construct"))
    constructs = pd.concat(tables, axis=1).reset_index()

    unsat = set(config.unsaturated_hbc)
    missing = unsat - set(constructs["construct"])
    if missing:
        raise ValueError(f"unsaturated_hbc names not found in Document 2: {sorted(missing)}")
    constructs["hbc_unsaturated"] = constructs["construct"].isin(unsat)
    value_cols = [
        c for c in constructs.columns
        if (c.startswith("hbc_") or c.startswith("mg_"))
        and not c.endswith(_FLAG_SUFFIXES)
    ]
    constructs.loc[constructs["hbc_unsaturated"], value_cols] = np.nan
    for key in ("hbc", "mg"):
        constructs.loc[constructs["hbc_unsaturated"], f"{key}_nd"] = False

    def status(row, key: str) -> str:
        if row["hbc_unsaturated"]:
            return "unsaturated"
        return "ND" if row[f"{key}_nd"] else "determined"

    def nd_reason(row, key: str) -> str:
        if row[f"{key}_status"] != "ND":
            return ""
        if row[f"{key}_force_nd"]:
            return "curated force_nd"
        return "all replicates rejected (low signal / failed fit / R2 < 0)"

    for key in ("hbc", "mg"):
        constructs[f"{key}_status"] = constructs.apply(lambda r, k=key: status(r, k), axis=1)
        constructs[f"{key}_nd_reason"] = constructs.apply(lambda r, k=key: nd_reason(r, k), axis=1)

    top = float(np.nanmax(read_titrations(doc2, config.assays["hbc"].sheet)[0].conc_molar))
    all_fits = pd.concat(fits.values(), ignore_index=True)
    return Results(all_fits, constructs, config, top)
