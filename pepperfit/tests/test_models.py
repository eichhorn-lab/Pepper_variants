# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
import math

import numpy as np
import pytest

from pepperfit.models import delta_g_kcal_mol, hill_3pl, hill_4pl


def test_hill_half_max_at_kd():
    for n in (0.5, 1.0, 2.0):
        assert hill_3pl(np.array([1e-8]), 100.0, 1e-8, n)[0] == pytest.approx(50.0)
        assert hill_4pl(np.array([1e-8]), 10.0, 110.0, 1e-8, n)[0] == pytest.approx(60.0)


def test_hill_limits():
    c = np.array([0.0, 1e-30, 1e30])
    out = hill_3pl(c, 100.0, 1e-8, 1.5)
    assert out[0] == 0.0 and out[1] == pytest.approx(0.0, abs=1e-6) and out[2] == pytest.approx(100.0)


def test_delta_g_known_value():
    # RT ln(1 nM) at 298.15 K with the pipeline's R = 1.987204e-3 kcal/(mol K)
    assert delta_g_kcal_mol(1e-9, 25.0) == pytest.approx(-12.2776, abs=1e-3)
    assert delta_g_kcal_mol(1e-9, 26.0) < delta_g_kcal_mol(1e-9, 25.0)  # more negative when warmer


@pytest.mark.parametrize("bad", [0.0, -1.0, float("nan"), float("inf")])
def test_delta_g_invalid(bad):
    assert math.isnan(delta_g_kcal_mol(bad))
