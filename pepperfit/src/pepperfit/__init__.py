# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""pepperfit: fit Pepper-HBC530 titrations from Supplementary Document 2 and write
Supplementary Document 3."""

from .config import Config
from .doc3 import doc3_tables, write_doc3_xlsx
from .fit import FitResult, FitSettings, fit_curve
from .models import delta_g_kcal_mol, hill_3pl, hill_4pl
from .pipeline import Results, run

__version__ = "1.0.0"

__all__ = [
    "Config",
    "FitResult",
    "FitSettings",
    "Results",
    "delta_g_kcal_mol",
    "doc3_tables",
    "fit_curve",
    "hill_3pl",
    "hill_4pl",
    "run",
    "write_doc3_xlsx",
    "__version__",
]
