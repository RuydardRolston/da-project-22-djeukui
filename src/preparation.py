"""Data preparation: load, clean and check the contingency table."""
from pathlib import Path

import pandas as pd

MIN_ROWS, MIN_COLS, MIN_TOTAL = 4, 4, 200   # AFC minimum size (course rules)
MIN_MARGIN_SHARE = 0.01                      # no row/column under 1% of the total


def clean_table(df: pd.DataFrame) -> pd.DataFrame:
    """Clean a raw table of counts (rows = neighbourhoods, columns = incidents)."""
    df = df.copy()
    df.index = df.index.astype(str).str.strip()          # tidy labels
    df.columns = df.columns.astype(str).str.strip()
    df = df.loc[~df.index.duplicated(keep="first")]      # duplicate neighbourhoods
    df = df.apply(pd.to_numeric, errors="coerce")        # text -> NaN
    df = df.fillna(0)                                    # missing count = no incident recorded
    if (df < 0).any().any():
        raise ValueError("Negative counts found: a count cannot be negative.")
    df = df.round().astype(int)                          # counts are integers
    df = df.loc[df.sum(axis=1) > 0, df.sum(axis=0) > 0]  # drop empty rows/columns
    return df


def check_afc_requirements(df: pd.DataFrame) -> None:
    """Raise ValueError if the table is too small or has an almost empty margin."""
    rows, cols = df.shape
    total = int(df.values.sum())
    if rows < MIN_ROWS or cols < MIN_COLS:
        raise ValueError(f"Table too small: {rows}x{cols}, at least {MIN_ROWS}x{MIN_COLS} needed.")
    if total < MIN_TOTAL:
        raise ValueError(f"Grand total is {total}, at least {MIN_TOTAL} needed.")
    small_rows = df.index[df.sum(axis=1) < MIN_MARGIN_SHARE * total].tolist()
    small_cols = df.columns[df.sum(axis=0) < MIN_MARGIN_SHARE * total].tolist()
    if small_rows or small_cols:
        raise ValueError(f"Almost empty margins: rows {small_rows}, columns {small_cols}.")


def load_and_prepare(path) -> pd.DataFrame:
    """Read the CSV, clean it and check the AFC requirements."""
    raw = pd.read_csv(Path(path), index_col=0)
    table = clean_table(raw)
    check_afc_requirements(table)
    return table
