# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Shared fixtures: the bundled example inputs."""

from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.fixture(scope="session")
def example_paths():
    return {
        "doc2": EXAMPLES / "SupplementalDocument_2_final.xlsx",
        "config": EXAMPLES / "config.yaml",
        "metadata": EXAMPLES / "replicate_metadata.csv",
    }


@pytest.fixture(scope="session")
def example_results(example_paths):
    from pepperfit import Config, run

    cfg = Config.from_yaml(example_paths["config"])
    return run(example_paths["doc2"], cfg, example_paths["metadata"])
