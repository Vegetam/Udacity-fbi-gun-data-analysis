"""
analysis.py
===========
Statistical analysis and aggregation functions for the
FBI NICS Gun-Purchase Background Check dataset.

Functions
---------
yearly_totals               Aggregate key metrics by year
monthly_seasonality         Average gun sales by calendar month
state_totals                Total checks / gun sales per state
handgun_share_over_time     Annual handgun-to-longgun ratio
state_growth                Percentage growth in gun sales between two years
correlation_matrix          Pearson correlations among key variables
top_n_states                Return top-N states by a chosen metric
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def yearly_totals(
    df: pd.DataFrame,
    cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Aggregate selected columns by year.

    Parameters
    ----------
    df   : pd.DataFrame  (must have ``year`` column)
    cols : list of str   — defaults to ``['totals','gun_sales','permit','handgun','long_gun']``

    Returns
    -------
    pd.DataFrame indexed by year
    """
    if cols is None:
        cols = ['totals', 'gun_sales', 'permit', 'handgun', 'long_gun']
    cols = [c for c in cols if c in df.columns]
    return df.groupby('year')[cols].sum()


def monthly_seasonality(df: pd.DataFrame, col: str = 'gun_sales') -> pd.Series:
    """
    Compute the mean of *col* by calendar month (averaged over all years
    and all states).

    Parameters
    ----------
    df  : pd.DataFrame  (must have ``month_num`` column)
    col : str — column to average

    Returns
    -------
    pd.Series indexed 1–12
    """
    return df.groupby('month_num')[col].mean()


def state_totals(
    df: pd.DataFrame,
    metric: str = 'totals',
) -> pd.Series:
    """
    Sum *metric* for each state over the entire date range.

    Parameters
    ----------
    df     : pd.DataFrame
    metric : str — column to aggregate

    Returns
    -------
    pd.Series indexed by state, sorted descending
    """
    return df.groupby('state')[metric].sum().sort_values(ascending=False)


def handgun_share_over_time(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute the annual percentage share of handguns vs. long guns.

    Returns
    -------
    pd.DataFrame with columns ``handgun``, ``long_gun``, ``pct_handgun``
    """
    agg = df.groupby('year')[['handgun', 'long_gun']].sum()
    agg['pct_handgun'] = (agg['handgun'] / (agg['handgun'] + agg['long_gun'])) * 100
    return agg


def state_growth(
    df: pd.DataFrame,
    start_year: int,
    end_year: int,
    metric: str = 'gun_sales',
) -> pd.Series:
    """
    Compute percentage growth in *metric* per state between *start_year*
    and *end_year*.

    States that had zero sales in *start_year* are assigned NaN.

    Parameters
    ----------
    df         : pd.DataFrame
    start_year : int
    end_year   : int
    metric     : str

    Returns
    -------
    pd.Series — % growth per state, sorted descending
    """
    s0 = df[df['year'] == start_year].groupby('state')[metric].sum()
    s1 = df[df['year'] == end_year  ].groupby('state')[metric].sum()
    growth = ((s1 - s0) / s0.replace(0, np.nan)) * 100
    return growth.sort_values(ascending=False)


def correlation_matrix(
    df: pd.DataFrame,
    cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Pearson correlation matrix for *cols*.

    Parameters
    ----------
    df   : pd.DataFrame
    cols : list of str — defaults to ``['permit','gun_sales','handgun','long_gun','totals']``

    Returns
    -------
    pd.DataFrame (correlation matrix, rounded to 3 d.p.)
    """
    if cols is None:
        cols = ['permit', 'gun_sales', 'handgun', 'long_gun', 'totals']
    cols = [c for c in cols if c in df.columns]
    return df[cols].corr().round(3)


def top_n_states(
    df: pd.DataFrame,
    n: int = 10,
    metric: str = 'totals',
) -> pd.Series:
    """
    Return the top-*n* states by total *metric*.

    Parameters
    ----------
    df     : pd.DataFrame
    n      : int
    metric : str

    Returns
    -------
    pd.Series  (top-n states, descending)
    """
    return state_totals(df, metric=metric).head(n)
