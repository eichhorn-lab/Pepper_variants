# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Binding isotherms and thermodynamic helpers.


* ``hill_3pl``  - binding-only Hill isotherm, ``F = FImax / (1 + (KD/c)^n)``.
  Used for HBC530 titrations (baseline already subtracted, no offset term).
* ``hill_4pl``  - four-parameter Hill, ``F = FImin + (FImax-FImin)/(1+(KD/c)^n)``.
  Used for Mg2+ titrations (offset may be negative).
"""

from __future__ import annotations

import math

import numpy as np

#: Gas constant in kcal / (mol K), identical to the original pipeline.
R_KCAL_MOL_K: float = 1.987204e-3

#: 0 degrees C in kelvin, identical to the original pipeline.
KELVIN_OFFSET: float = 273.15


def hill_3pl(c: np.ndarray, fimax: float, kd: float, n: float) -> np.ndarray:
    """Binding-only Hill isotherm (no offset term)."""
    c = np.asarray(c, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(c > 0, kd / c, np.inf)
        return fimax / (1.0 + np.power(ratio, n))


def hill_4pl(c: np.ndarray, fimin: float, fimax: float, kd: float, n: float) -> np.ndarray:
    """Four-parameter Hill isotherm."""
    c = np.asarray(c, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(c > 0, kd / c, np.inf)
        return fimin + (fimax - fimin) / (1.0 + np.power(ratio, n))


def delta_g_kcal_mol(kd_molar: float, temperature_c: float = 25.0) -> float:
    """Apparent free energy ``RT ln(KD)`` with KD in molar (negative = favourable)."""
    if not kd_molar or kd_molar <= 0 or not math.isfinite(kd_molar):
        return float("nan")
    return R_KCAL_MOL_K * (temperature_c + KELVIN_OFFSET) * math.log(kd_molar)
