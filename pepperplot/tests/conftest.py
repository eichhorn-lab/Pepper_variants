# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
from __future__ import annotations

import os
from pathlib import Path

import pytest

# Headless CI / local smoke tests
os.environ.setdefault("MPLBACKEND", "Agg")

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "data"


@pytest.fixture(scope="session")
def summary_csv() -> Path:
    return EXAMPLES / "construct_summary.csv"


@pytest.fixture(scope="session")
def layers_csv() -> Path:
    return EXAMPLES / "construct_layers.csv"


@pytest.fixture(scope="session")
def itc_csv() -> Path:
    return EXAMPLES / "ITC_ddG_points.csv"
