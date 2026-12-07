# Generated 2026-12-07 with AI assistance (Cursor Auto / Composer).
"""Render fitted results in the layout of Supplementary Document 3.

``format_pm`` reproduces the number formatting of the original document
builder (``build_si_documents_2_3.py``).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Union

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from .pipeline import Results

PathLike = Union[str, Path]

HBC_SHEET = "HBC Summary"
MG_SHEET = "Mg²⁺ Summary"

HBC_HEADERS = [
    "Construct Name",
    "HBC530 KD (nM)",
    "HBC530 N (sites)",
    "HBC530 FImax (AU, 1x105)",
    "ΔG HBC530 (kcal/mol)",
    "ΔΔG HBC530 (kcal/mol)",
    "HBC530 Fold Change (vs WT)",
    "HBC530 Relative FImax (%)",
    "N replicates",
]
MG_HEADERS = [
    "Construct Name",
    "[Mg2+]1/2 (mM)",
    "[Mg2+]1/2 N (sites)",
    "[Mg2+]1/2 FImax (AU, 1x105)",
    "ΔG [Mg2+]1/2 (kcal/mol)",
    "ΔΔG [Mg2+]1/2 (kcal/mol)",
    "[Mg2+]1/2 Fold Change (vs WT)",
    "[Mg2+]1/2 Relative FImax (%)",
    "N replicates",
]
# (summary-table suffix, number format) for the eight data columns, in order.
_COLUMNS = [
    ("kd", "kd"),
    ("n_hill", "n"),
    ("fimax_1e5", "fimax"),
    ("dG", "dG"),
    ("ddG", "ddG"),
    ("fold", "fold"),
    ("rel_fimax", "rel"),
]


def _finite(x) -> bool:
    return x is not None and isinstance(x, (int, float, np.floating)) and math.isfinite(float(x))


def format_pm(mean, sd, kind: str, *, kd_kind: str) -> str:
    """Format ``mean ± sd`` in the Document 3 style."""
    if not _finite(mean):
        return "ND"
    m = float(mean)
    s = float(sd) if _finite(sd) else float("nan")
    ok = math.isfinite(s)
    if kind == "kd":
        if kd_kind == "nM":
            if abs(m) >= 100:
                ms, ss = f"{m:.0f}", f"{s:.0f}"
            elif abs(m) >= 10:
                ms, ss = f"{m:.1f}", f"{s:.1f}"
            else:
                ms, ss = f"{m:.2f}", f"{s:.2f}"
        else:  # mM
            if abs(m) >= 10:
                ms, ss = f"{m:.2f}", f"{s:.2f}"
            else:
                ms, ss = f"{m:.3f}", f"{s:.3f}"
    elif kind == "fimax":
        ms, ss = f"{m:.3g}", f"{s:.3g}"
    elif kind in {"dG", "ddG"}:
        ms, ss = f"{m:.2f}", f"{s:.2f}"
    elif kind == "fold":
        if abs(m) >= 100:
            ms, ss = f"{m:.1f}", f"{s:.1f}"
        else:
            ms, ss = f"{m:.2f}", f"{s:.2f}"
    elif kind in {"rel", "n"}:
        ms, ss = f"{m:.1f}", f"{s:.1f}"
    else:
        ms, ss = f"{m:.3g}", f"{s:.3g}"
    return f"{ms} ± {ss}" if ok else ms


def _limit_text(top_molar: float) -> str:
    return f"> {top_molar * 1e6:.2f} µM"


def doc3_records(results: Results) -> pd.DataFrame:
    """Long table of every Document-3 cell: sheet, construct, column, text, numbers."""
    recs: List[dict] = []
    cfg = results.config
    for key, sheet, headers in (("hbc", HBC_SHEET, HBC_HEADERS), ("mg", MG_SHEET, MG_HEADERS)):
        kd_unit = cfg.assays[key].kd_unit
        for _, r in results.constructs.iterrows():
            status = r[f"{key}_status"]
            n_inc = int(r[f"{key}_n_included"])
            n_use = int(r[f"{key}_n_usable"])
            n_rep = n_use if status == "determined" else n_inc
            for header, (suffix, kind) in zip(headers[1:8], _COLUMNS):
                mean = r.get(f"{key}_{suffix}")
                sd = r.get(f"{key}_{suffix}_sd")
                if status == "ND":
                    text = "ND"
                elif status == "unsaturated":
                    text = _limit_text(results.top_hbc_molar) if (key == "hbc" and suffix == "kd") else "NA"
                else:
                    text = format_pm(mean, sd, kind, kd_kind=kd_unit)
                recs.append(
                    dict(
                        sheet=sheet,
                        construct=r["construct"],
                        column=header,
                        text=text,
                        status=status,
                        mean=mean if status == "determined" else np.nan,
                        sd=sd if status == "determined" else np.nan,
                    )
                )
            recs.append(
                dict(
                    sheet=sheet,
                    construct=r["construct"],
                    column=headers[8],
                    text=str(n_rep),
                    status=status,
                    mean=float(n_rep),
                    sd=np.nan,
                )
            )
    return pd.DataFrame(recs)


def doc3_tables(results: Results) -> Dict[str, pd.DataFrame]:
    """Document 3 as ``{sheet name: DataFrame of strings}``."""
    rec = doc3_records(results)
    out: Dict[str, pd.DataFrame] = {}
    for sheet, headers in ((HBC_SHEET, HBC_HEADERS), (MG_SHEET, MG_HEADERS)):
        sub = rec[rec["sheet"] == sheet]
        wide = sub.pivot(index="construct", columns="column", values="text")
        order = list(dict.fromkeys(sub["construct"]))
        wide = wide.loc[order, headers[1:]].reset_index().rename(columns={"construct": headers[0]})
        wide["N replicates"] = wide["N replicates"].astype(int)
        out[sheet] = wide
    return out


def write_doc3_xlsx(results: Results, path: PathLike) -> Path:
    """Write the fitted summary as an ``.xlsx`` in the Document 3 layout."""
    wb = Workbook()
    wb.remove(wb.active)
    bold = Font(name="Arial", size=11, bold=True)
    body = Font(name="Arial", size=11)
    for sheet, df in doc3_tables(results).items():
        ws = wb.create_sheet(sheet)
        ws.append(list(df.columns))
        for row in df.itertuples(index=False):
            ws.append(list(row))
        for cell in ws[1]:
            cell.font = bold
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = body
        ws.freeze_panes = "B2"
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path
