# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
import numpy as np
import pytest

from pepperfit.fit import FitSettings, fit_curve
from pepperfit.models import hill_3pl, hill_4pl

CONC = 3.333e-6 / 3.0 ** np.arange(12)


def test_recovers_3pl_parameters():
    fi = hill_3pl(CONC, 50000.0, 2e-8, 1.4)
    r = fit_curve(CONC, fi, FitSettings(model="hill_3pl"), temperature_c=25.0)
    assert r.success and r.usable
    assert r.kd_molar == pytest.approx(2e-8, rel=1e-4)
    assert r.fimax == pytest.approx(50000.0, rel=1e-4)
    assert r.n == pytest.approx(1.4, rel=1e-4)
    assert r.r_squared == pytest.approx(1.0, abs=1e-9)


def test_recovers_4pl_with_negative_offset():
    conc = 0.05 / 2.5 ** np.arange(12)
    fi = hill_4pl(conc, -3000.0, 90000.0, 1e-4, 2.5)
    s = FitSettings(model="hill_4pl", n_min=0.05, n_max=5.0, allow_negative_fimin=True)
    r = fit_curve(conc, fi, s)
    assert r.success
    assert r.kd_molar == pytest.approx(1e-4, rel=1e-3)
    assert r.fimin == pytest.approx(-3000.0, rel=1e-2)
    assert r.n == pytest.approx(2.5, rel=1e-3)


def test_low_signal_curve_is_nd():
    fi = np.full(12, 100.0)
    r = fit_curve(CONC, fi, FitSettings(model="hill_3pl", low_signal_max_rfu=5000))
    assert r.low_signal and not r.success and not r.usable


def test_elevated_low_concentration_baseline_is_rejected():
    fi = hill_3pl(CONC, 50000.0, 2e-8, 1.0)
    fi[-2:] = 20000.0  # two lowest concentrations well above baseline
    s = FitSettings(model="hill_3pl", low_conc_baseline_max_rfu=5000, low_conc_baseline_n_points=2)
    r = fit_curve(CONC, fi, s)
    assert r.high_baseline_low_conc and not r.usable


def test_excluded_concentration_is_dropped():
    fi = hill_3pl(CONC, 50000.0, 2e-8, 1.0)
    fi[0] = 5e5  # a wild top point
    bad = fit_curve(CONC, fi, FitSettings(model="hill_3pl"))
    good = fit_curve(CONC, fi, FitSettings(model="hill_3pl"), exclude_conc_molar=[CONC[0]])
    assert good.excluded_conc_molar == [CONC[0]] and good.n_points == 11
    assert good.kd_molar == pytest.approx(2e-8, rel=1e-3)
    assert abs(bad.kd_molar - 2e-8) > abs(good.kd_molar - 2e-8)


def test_too_few_points():
    r = fit_curve(CONC[:3], [1e4, 2e4, 3e4], FitSettings())
    assert not r.success and "fewer than" in r.error


def test_nan_points_ignored():
    fi = hill_3pl(CONC, 50000.0, 2e-8, 1.0)
    fi[3] = np.nan
    r = fit_curve(CONC, fi, FitSettings())
    assert r.success and r.n_points == 11


def test_negative_r_squared_is_unusable():
    rng = np.random.default_rng(1)
    fi = rng.normal(8000.0, 6000.0, 12)  # structureless noise above the low-signal cutoff
    r = fit_curve(CONC, fi, FitSettings(model="hill_3pl", low_signal_max_rfu=None, min_r_squared=0.9))
    assert not r.usable


def test_settings_validation():
    with pytest.raises(ValueError):
        FitSettings(model="nonsense")
    with pytest.raises(ValueError):
        FitSettings(n_min=2.0, n_max=1.0)
