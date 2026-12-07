# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Minimal Supplementary Document 2 titration reader (HBC curves for Fig 5C/D)."""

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


@dataclass
class Curve:
    construct: str
    replicate: int
    conc_molar: np.ndarray
    signal: np.ndarray
    error: np.ndarray


def read_titrations(path: PathLike, sheet: str) -> List[Curve]:
    """Parse one worksheet of Supplementary Document 2."""
    df = pd.read_excel(path, sheet_name=sheet)
    conc = pd.to_numeric(df.iloc[:, 0], errors="coerce").to_numpy(dtype=float)

    signals: Dict[tuple, np.ndarray] = {}
    errors: Dict[tuple, np.ndarray] = {}
    order: List[tuple] = []
    for col in df.columns[1:]:
        name = str(col)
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
