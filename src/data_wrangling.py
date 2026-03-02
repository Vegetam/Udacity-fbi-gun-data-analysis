"""
data_wrangling.py
=================
Data loading, cleaning, and feature-engineering functions for the
FBI NICS Gun-Purchase Background Check dataset.

Functions
---------
load_data               Load raw CSV, parse dates, add derived columns
fill_missing_values     Fill NaN with 0 for numeric transaction columns
add_gun_sales_column    Create composite gun_sales = handgun + long_gun
get_summary_stats       Return a concise descriptive-statistics table
drop_outlier_states     Optionally remove administrative outliers (e.g. Kentucky)
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# ── Constants ────────────────────────────────────────────────────────────────

# Columns that represent transactional counts — NaN means "not reported / zero"
TRANSACTION_COLS = [
    'permit', 'permit_recheck', 'handgun', 'long_gun', 'other', 'multiple',
    'admin', 'prepawn_handgun', 'prepawn_long_gun', 'prepawn_other',
    'redemption_handgun', 'redemption_long_gun', 'redemption_other',
    'returned_handgun', 'returned_long_gun', 'returned_other',
    'rentals_handgun', 'rentals_long_gun',
    'private_sale_handgun', 'private_sale_long_gun', 'private_sale_other',
    'return_to_seller_handgun', 'return_to_seller_long_gun', 'return_to_seller_other',
]

# States/territories to flag as administrative outliers
OUTLIER_STATES = ['Kentucky']


# ── Loading ──────────────────────────────────────────────────────────────────

def load_data(path: str) -> pd.DataFrame:
    """
    Load the FBI NICS CSV file and add derived time columns.

    The ``month`` column is stored as ``YYYY-MM`` strings in the raw file.
    This function converts it to a proper datetime and extracts ``year``
    and ``month_num`` for easier grouping.

    Parameters
    ----------
    path : str
        File path to ``gun_data.csv``.

    Returns
    -------
    pd.DataFrame
        Raw DataFrame with added columns: ``year``, ``month_num``.
    """
    df = pd.read_csv(path)
    df['month']     = pd.to_datetime(df['month'])
    df['year']      = df['month'].dt.year
    df['month_num'] = df['month'].dt.month
    return df


# ── Cleaning ─────────────────────────────────────────────────────────────────

def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill NaN values in all transaction-count columns with 0.

    Rationale: Missing entries in the NICS dataset represent "no checks
    reported for that category in that month" rather than truly unknown
    values. Treating them as zero is consistent with the data dictionary.

    Parameters
    ----------
    df : pd.DataFrame

    Returns
    -------
    pd.DataFrame  (copy — original not modified)
    """
    df = df.copy()
    cols_to_fill = [c for c in TRANSACTION_COLS if c in df.columns]
    df[cols_to_fill] = df[cols_to_fill].fillna(0)
    return df


def add_gun_sales_column(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add a ``gun_sales`` column as the sum of ``handgun`` and ``long_gun``.

    This composite variable serves as the primary dependent variable
    throughout the analysis because it represents the most direct proxy
    for firearm purchases (as opposed to permits, rentals, or pre-pawn checks).

    Parameters
    ----------
    df : pd.DataFrame  (must already have ``handgun`` and ``long_gun``)

    Returns
    -------
    pd.DataFrame  (copy with new column)
    """
    df = df.copy()
    df['gun_sales'] = df['handgun'] + df['long_gun']
    return df


def drop_outlier_states(df: pd.DataFrame, states: list[str] | None = None) -> pd.DataFrame:
    """
    Remove specific states/territories from the DataFrame.

    Kentucky is the canonical outlier: its state police run a monthly
    re-check of all active concealed-carry permit holders, inflating its
    totals dramatically (~29 M checks vs. ~19 M for Texas despite having
    a far smaller population).

    Parameters
    ----------
    df     : pd.DataFrame
    states : list of str, optional — defaults to ``OUTLIER_STATES``

    Returns
    -------
    pd.DataFrame  (filtered copy)
    """
    if states is None:
        states = OUTLIER_STATES
    return df[~df['state'].isin(states)].copy()


# ── Summary ──────────────────────────────────────────────────────────────────

def get_summary_stats(df: pd.DataFrame, cols: list[str] | None = None) -> pd.DataFrame:
    """
    Return a formatted descriptive-statistics table for selected columns.

    Parameters
    ----------
    df   : pd.DataFrame
    cols : list of str, optional — defaults to key analysis columns

    Returns
    -------
    pd.DataFrame  (transpose of describe() with rounded values)
    """
    if cols is None:
        cols = ['gun_sales', 'handgun', 'long_gun', 'permit', 'totals']
    cols = [c for c in cols if c in df.columns]
    return df[cols].describe().T.round(2)
