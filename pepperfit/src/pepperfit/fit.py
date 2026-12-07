# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Single-curve Hill fitting (bounded least-squares).

Uses ``scipy.optimize.curve_fit`` (trust-region reflective) with fixed initial
guesses, parameter bounds, and low-signal / elevated-baseline rejection rules.
Per-curve bootstrap confidence intervals are not computed; Document 3 means and
SDs are taken across independent replicates.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Optional

import numpy as np
from scipy.optimize import curve_fit

from .models import delta_g_kcal_mol, hill_3pl, hill_4pl

MODELS = ("hill_3pl", "hill_4pl")


@dataclass(frozen=True)
class FitSettings:
    """Fitting rules for one assay (HBC530 or Mg2+)."""

    model: str = "hill_3pl"
    n_min: float = 0.5
    n_max: float = 2.0
    #: Allow the 4PL offset (FImin) to go negative (used for Mg2+ titrations).
    allow_negative_fimin: bool = False
    fimin_lower_bound: float = 0.0
    #: Curves whose largest corrected signal is below this are called ND.
    low_signal_max_rfu: Optional[float] = 5000.0
    #: Reject a curve when the lowest ``low_conc_baseline_n_points`` points all
    #: exceed this signal (elevated baseline at low concentration).
    low_conc_baseline_max_rfu: Optional[float] = None
    low_conc_baseline_n_points: int = 2
    min_points: int = 4
    #: Fits with R^2 below this are unusable (worse than a constant-mean model).
    min_r_squared: Optional[float] = 0.0
    #: scipy ``maxfev``; ``None`` uses the original defaults (30000 for 3PL, 20000 for 4PL).
    maxfev: Optional[int] = None

    def __post_init__(self) -> None:
        if self.model not in MODELS:
            raise ValueError(f"model must be one of {MODELS}, got {self.model!r}")
        if not (0 < self.n_min < self.n_max):
            raise ValueError("require 0 < n_min < n_max")


@dataclass
class FitResult:
    """Outcome of fitting one replicate titration curve."""

    success: bool = False
    low_signal: bool = False
    high_baseline_low_conc: bool = False
    error: str = ""
    model: str = ""
    kd_molar: float = math.nan
    fimax: float = math.nan
    fimin: float = math.nan
    n: float = math.nan
    r_squared: float = math.nan
    delta_g_kcal_mol: float = math.nan
    n_points: int = 0
    max_corrected_rfu: float = math.nan
    temperature_c: float = math.nan
    excluded_conc_molar: list = field(default_factory=list)
    #: True if the fit may contribute to a construct mean (successful, finite,
    #: not low-signal / elevated-baseline, and R^2 >= ``min_r_squared``).
    usable: bool = False

    def as_dict(self) -> dict:
        return asdict(self)


def _geomean(x: np.ndarray) -> float:
    return float(np.exp(np.mean(np.log(x))))


def _fit_3pl(conc: np.ndarray, fi: np.ndarray, s: FitSettings):
    fi_lo, fi_hi = float(np.min(fi)), float(np.max(fi))
    span0 = max(fi_hi - fi_lo, 1.0)
    fi_min0 = max(0.0, fi_lo)
    fi_max0 = max(fi_hi, fi_min0 + 0.1 * span0)
    kd0 = _geomean(conc)
    span = max(fi_max0, 1.0)
    n0 = float(np.clip(1.0, s.n_min, s.n_max))
    p0 = (fi_max0, kd0, n0)
    lower = (fi_min0 + 0.05 * span, conc.min() * 1e-6, s.n_min)
    upper = (span * 3.0, conc.max() * 1e4, s.n_max)
    popt, _ = curve_fit(
        hill_3pl, conc, fi, p0=p0, bounds=(lower, upper), maxfev=s.maxfev or 30000
    )
    pred = hill_3pl(conc, *popt)
    return {"fimax": popt[0], "kd": popt[1], "n": popt[2], "fimin": math.nan}, pred


def _fit_4pl(conc: np.ndarray, fi: np.ndarray, s: FitSettings):
    fi_lo, fi_hi = float(np.min(fi)), float(np.max(fi))
    span = max(fi_hi - fi_lo, 1.0)
    fi_min0 = fi_lo if s.allow_negative_fimin else max(0.0, fi_lo)
    fi_max0 = max(fi_hi, fi_min0 + 1.0)
    kd0 = _geomean(conc)
    if s.allow_negative_fimin:
        fimin_lo = fi_lo - span
    else:
        fimin_lo = float(s.fimin_lower_bound)
    fimin_hi = fi_hi * 0.99
    fimax_lo = max(fimin_lo + 1.0, fi_lo + 0.05 * span)
    lower = (fimin_lo, fimax_lo, conc.min() * 1e-6, s.n_min)
    upper = (fimin_hi, fi_hi + 2.0 * span, conc.max() * 1e4, s.n_max)
    p0 = (fi_min0, fi_max0, kd0, 1.0)
    p0 = tuple(max(lo, min(hi, v)) for v, lo, hi in zip(p0, lower, upper))
    popt, _ = curve_fit(
        hill_4pl, conc, fi, p0=p0, bounds=(lower, upper), maxfev=s.maxfev or 20000
    )
    pred = hill_4pl(conc, *popt)
    return {"fimin": popt[0], "fimax": popt[1], "kd": popt[2], "n": popt[3]}, pred


def _r_squared(fi: np.ndarray, pred: np.ndarray) -> float:
    ss_res = float(np.sum((fi - pred) ** 2))
    ss_tot = float(np.sum((fi - np.mean(fi)) ** 2))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else math.nan


def fit_curve(
    conc_molar,
    signal,
    settings: FitSettings,
    *,
    temperature_c: float = 25.0,
    exclude_conc_molar=(),
    rtol: float = 1e-4,
) -> FitResult:
    """Fit one titration curve.

    Parameters
    ----------
    conc_molar, signal:
        Titrant concentration (M) and baseline-corrected signal (RFU).
        Non-finite pairs are ignored.
    settings:
        Assay-specific :class:`FitSettings`.
    temperature_c:
        Temperature used to convert ``KD`` to ``RT ln KD``.
    exclude_conc_molar:
        Concentrations (M) to drop from the fit (matched with relative tolerance
        ``rtol``). This is how curated point exclusions are applied.
    """
    c_all = np.asarray(conc_molar, dtype=float)
    f_all = np.asarray(signal, dtype=float)
    ok = np.isfinite(c_all) & np.isfinite(f_all) & (c_all > 0)
    c_all, f_all = c_all[ok], f_all[ok]

    keep = np.ones(len(c_all), dtype=bool)
    dropped = []
    for ex in exclude_conc_molar:
        hit = np.abs(c_all - ex) <= rtol * max(abs(ex), 1e-30)
        if hit.any():
            dropped.append(float(ex))
        keep &= ~hit
    conc, fi = c_all[keep], f_all[keep]

    res = FitResult(
        model=settings.model,
        n_points=int(len(conc)),
        temperature_c=float(temperature_c),
        excluded_conc_molar=dropped,
    )
    if len(conc) < settings.min_points:
        res.error = f"fewer than {settings.min_points} points ({len(conc)})"
        return res

    res.max_corrected_rfu = float(np.max(fi))
    thr = settings.low_signal_max_rfu
    if thr is not None and res.max_corrected_rfu < thr:
        res.low_signal = True
        res.error = f"max corrected RFU {res.max_corrected_rfu:.6g} below low-signal threshold {thr:g}"
        return res

    base = settings.low_conc_baseline_max_rfu
    if base is not None and len(c_all) >= settings.low_conc_baseline_n_points:
        lowest = np.argsort(c_all)[: settings.low_conc_baseline_n_points]
        if np.all(f_all[lowest] > base):
            res.high_baseline_low_conc = True
            res.error = "lowest-concentration points all above elevated-baseline cutoff"
            return res

    try:
        if settings.model == "hill_3pl":
            p, pred = _fit_3pl(conc, fi, settings)
        else:
            p, pred = _fit_4pl(conc, fi, settings)
    except Exception as exc:  # scipy raises RuntimeError / ValueError on failure
        res.error = str(exc)
        return res

    res.success = True
    res.kd_molar = float(p["kd"])
    res.fimax = float(p["fimax"])
    res.fimin = float(p["fimin"])
    res.n = float(p["n"])
    res.r_squared = _r_squared(fi, pred)
    res.delta_g_kcal_mol = delta_g_kcal_mol(res.kd_molar, temperature_c)
    r2_ok = settings.min_r_squared is None or (
        math.isfinite(res.r_squared) and res.r_squared >= settings.min_r_squared
    )
    res.usable = bool(
        math.isfinite(res.kd_molar) and math.isfinite(res.fimax) and r2_ok
    )
    return res
