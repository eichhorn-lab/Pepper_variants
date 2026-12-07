# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Reader for Supplementary Document 2 (raw titration curves)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Union

import numpy as np
import pandas as pd

PathLike = Union[str, Path]

_SIGNAL_RE = re.compile(r"^(?P<construct>.+)_rep_(?P<rep>\d+)$")
_ERROR_RE = re.compile(r"^(?P<construct>.+)_error_rep_(?P<rep>\d+)$")
_NUM = r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"
_PM_RE = re.compile(rf"^\s*(?P<mean>-?{_NUM})\s*(?:±\s*(?P<sd>{_NUM}))?\s*$")


@dataclass
class Curve:
    """One replicate titration curve read from Supplementary Document 2."""

    construct: str
    replicate: int
    conc_molar: np.ndarray
    signal: np.ndarray
    error: np.ndarray

    @property
    def key(self) -> tuple:
        return (self.construct, self.replicate)


def read_titrations(path: PathLike, sheet: str) -> List[Curve]:
    """Parse one worksheet of Supplementary Document 2.

    Expected layout (one row per concentration, descending):

    ``<titrant> (M) | <construct>_rep_1 | <construct>_error_rep_1 | ...``

    Empty cells (a concentration that was not measured for that replicate) are
    kept as NaN and ignored during fitting. Column order defines construct order.
    """
    df = pd.read_excel(path, sheet_name=sheet)
    conc = pd.to_numeric(df.iloc[:, 0], errors="coerce").to_numpy(dtype=float)

    signals: Dict[tuple, np.ndarray] = {}
    errors: Dict[tuple, np.ndarray] = {}
    order: List[tuple] = []
    for col in df.columns[1:]:
        name = str(col)
        # Check the error pattern first: "<name>_error_rep_<k>" also ends in "_rep_<k>".
        m_err = _ERROR_RE.match(name)
        if m_err:
            key = (m_err["construct"], int(m_err["rep"]))
            errors[key] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
            continue
        m_sig = _SIGNAL_RE.match(name)
        if m_sig:
            key = (m_sig["construct"], int(m_sig["rep"]))
            signals[key] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
            order.append(key)
            continue
        raise ValueError(f"Unrecognised column header in sheet {sheet!r}: {name!r}")

    curves: List[Curve] = []
    for key in order:
        err = errors.get(key, np.full(len(conc), np.nan))
        curves.append(Curve(key[0], key[1], conc.copy(), signals[key], err))
    return curves


def parse_pm(cell) -> dict:
    """Parse a formatted cell such as ``'7.95 ± 1.48'``, ``'ND'`` or ``'> 3.33 µM'``."""
    if cell is None or (isinstance(cell, float) and np.isnan(cell)):
        return {"kind": "NA"}
    if isinstance(cell, (int, np.integer)):
        return {"kind": "count", "mean": float(cell), "mean_dp": 0, "sd": None, "sd_dp": None}
    if isinstance(cell, float):
        return {"kind": "count", "mean": float(cell), "mean_dp": 0, "sd": None, "sd_dp": None}
    s = str(cell).strip()
    if s in {"ND", "NA"}:
        return {"kind": s}
    if s.startswith(">"):
        num = re.search(r"\d+(?:\.\d+)?", s)
        return {"kind": "limit", "text": s, "mean": float(num.group(0)) if num else np.nan}
    m = _PM_RE.match(s)
    if not m:
        return {"kind": "unparsed", "text": s}

    def dp(txt):
        if txt is None:
            return None
        return len(txt.split(".")[1]) if "." in txt and "e" not in txt.lower() else 0

    return {
        "kind": "value",
        "mean": float(m["mean"]),
        "sd": float(m["sd"]) if m["sd"] is not None else None,
        "mean_dp": dp(m["mean"]),
        "sd_dp": dp(m["sd"]),
    }
