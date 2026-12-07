# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Run configuration (YAML) and optional per-replicate metadata (CSV)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import pandas as pd
import yaml

from .fit import FitSettings

PathLike = Union[str, Path]

DEFAULT_HBC = dict(
    model="hill_3pl",
    n_min=0.5,
    n_max=2.0,
    allow_negative_fimin=False,
    low_signal_max_rfu=5000.0,
    low_conc_baseline_max_rfu=5000.0,
    low_conc_baseline_n_points=2,
)
DEFAULT_MG = dict(
    model="hill_4pl",
    n_min=0.05,
    n_max=5.0,
    allow_negative_fimin=True,
    low_signal_max_rfu=5000.0,
    low_conc_baseline_max_rfu=None,
)


@dataclass
class AssayConfig:
    """One titration type (a worksheet of Supplementary Document 2)."""

    key: str  # "hbc" or "mg"
    sheet: str
    label: str  # human readable, e.g. "HBC530"
    settings: FitSettings
    #: KD is reported in this unit in the summary tables.
    kd_unit: str = "nM"
    #: Constructs forced to ND for this assay (curated flat / unreliable curves).
    force_nd: List[str] = field(default_factory=list)

    @property
    def kd_scale_from_molar(self) -> float:
        return {"M": 1.0, "mM": 1e3, "uM": 1e6, "µM": 1e6, "nM": 1e9}[self.kd_unit]


@dataclass
class Config:
    wt: str = "WT"
    nominal_temperature_c: float = 25.0
    assays: Dict[str, AssayConfig] = field(default_factory=dict)
    #: HBC curves that rise but do not saturate (reported as KD > top concentration).
    unsaturated_hbc: List[str] = field(default_factory=list)

    @classmethod
    def from_yaml(cls, path: PathLike) -> "Config":
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        return cls.from_dict(raw)

    @classmethod
    def from_dict(cls, raw: dict) -> "Config":
        assays_raw = raw.get("assays") or {}
        assays: Dict[str, AssayConfig] = {}
        for key, defaults, kd_unit, sheet, label in (
            ("hbc", DEFAULT_HBC, "nM", "HBC530 titration", "HBC530"),
            ("mg", DEFAULT_MG, "mM", "MgCl2 titration", "Mg2+"),
        ):
            a = assays_raw.get(key) or {}
            fit_kwargs = {**defaults, **(a.get("fit") or {})}
            assays[key] = AssayConfig(
                key=key,
                sheet=a.get("sheet", sheet),
                label=a.get("label", label),
                settings=FitSettings(**fit_kwargs),
                kd_unit=a.get("kd_unit", kd_unit),
                force_nd=[str(x) for x in (a.get("force_nd") or [])],
            )
        return cls(
            wt=str(raw.get("wt", "WT")),
            nominal_temperature_c=float(raw.get("nominal_temperature_c", 25.0)),
            assays=assays,
            unsaturated_hbc=[str(x) for x in (raw.get("unsaturated_hbc") or [])],
        )


@dataclass
class ReplicateMeta:
    """Information that is not stored in Document 2 but affects the fit."""

    temperature_c: Optional[float] = None
    excluded_conc_molar: Tuple[float, ...] = ()


def read_replicate_metadata(path: Optional[PathLike]) -> Dict[Tuple[str, str, int], ReplicateMeta]:
    """Read ``replicate_metadata.csv``.

    Columns: ``assay`` (``hbc``/``mg``), ``construct``, ``replicate``,
    ``temperature_c`` (optional), ``excluded_conc_molar`` (optional,
    semicolon-separated concentrations in molar that were dropped from the fit).
    """
    meta: Dict[Tuple[str, str, int], ReplicateMeta] = {}
    if path is None:
        return meta
    df = pd.read_csv(path, dtype={"construct": str})
    for r in df.itertuples(index=False):
        temp = getattr(r, "temperature_c", None)
        temp = None if temp is None or pd.isna(temp) else float(temp)
        ex_raw = getattr(r, "excluded_conc_molar", None)
        ex: Tuple[float, ...] = ()
        if ex_raw is not None and not pd.isna(ex_raw) and str(ex_raw).strip():
            ex = tuple(float(x) for x in str(ex_raw).split(";") if x.strip())
        meta[(str(r.assay), str(r.construct), int(r.replicate))] = ReplicateMeta(temp, ex)
    return meta
