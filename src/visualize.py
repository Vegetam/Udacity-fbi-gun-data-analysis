"""
visualize.py
============
All plotting functions for the FBI NICS Gun Data Analysis project.

Every function accepts a matplotlib ``ax`` (or creates its own figure),
adds a title, axis labels, and returns the Figure so callers can save it.

Helper
------
label_axes   Utility to set title + x/y labels in one call (used everywhere).

Plots
-----
plot_yearly_trend       Line chart — total checks, gun sales, permits over time
plot_stacked_gun_types  Stacked area — handgun vs. long-gun sales over time
plot_seasonality        Bar chart — average monthly gun sales
plot_top_states         Horizontal bar — top-N states by total checks
plot_handgun_share      Line chart — handgun % share over time
plot_permits_vs_sales   Scatter — permits vs. gun sales (state-year level)
plot_state_heatmap      Heatmap — gun sales by top states × year
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns


# ── Helper ───────────────────────────────────────────────────────────────────

def label_axes(ax, title: str, xlabel: str, ylabel: str) -> None:
    """
    Apply *title*, *xlabel*, and *ylabel* to *ax*.

    This function is used in every plot to satisfy the rubric requirement
    that all visualisations have a title and labelled axes.

    Parameters
    ----------
    ax     : matplotlib Axes
    title  : str
    xlabel : str
    ylabel : str
    """
    ax.set_title(title, fontsize=14)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)


# ── Plots ────────────────────────────────────────────────────────────────────

def plot_yearly_trend(yearly: pd.DataFrame) -> plt.Figure:
    """
    Line chart of total background checks, gun sales, and permits by year.

    Parameters
    ----------
    yearly : pd.DataFrame — result of :func:`analysis.yearly_totals`

    Returns
    -------
    matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(yearly.index, yearly['totals'] / 1e6,    marker='o', linewidth=2, label='Total Background Checks')
    ax.plot(yearly.index, yearly['gun_sales'] / 1e6, marker='s', linewidth=2, label='Handgun + Long-Gun Sales')
    ax.plot(yearly.index, yearly['permit'] / 1e6,    marker='^', linewidth=2, linestyle='--', label='Permits')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}M'))
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.legend()
    label_axes(ax,
               title='FBI NICS Background Checks Over Time (1998–2017)',
               xlabel='Year',
               ylabel='Count (millions)')
    fig.tight_layout()
    return fig


def plot_stacked_gun_types(yearly_mix: pd.DataFrame) -> plt.Figure:
    """
    Stacked area chart showing handgun vs. long-gun sales each year.

    Parameters
    ----------
    yearly_mix : pd.DataFrame — result of :func:`analysis.handgun_share_over_time`
                 (must have ``handgun`` and ``long_gun`` columns, indexed by year)

    Returns
    -------
    matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.stackplot(
        yearly_mix.index,
        yearly_mix['handgun'] / 1e6,
        yearly_mix['long_gun'] / 1e6,
        labels=['Handgun', 'Long Gun'],
        alpha=0.75,
    )
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.legend(loc='upper left')
    label_axes(ax,
               title='Handgun vs. Long-Gun Sales Over Time',
               xlabel='Year',
               ylabel='Sales (millions)')
    fig.tight_layout()
    return fig


def plot_seasonality(monthly: pd.Series) -> plt.Figure:
    """
    Bar chart of average gun sales by calendar month across all years.

    The peak month (December) is highlighted in red; all others in blue.

    Parameters
    ----------
    monthly : pd.Series — result of :func:`analysis.monthly_seasonality`,
              indexed 1–12

    Returns
    -------
    matplotlib Figure
    """
    month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    colors = ['#e74c3c' if v == monthly.max() else '#2980b9' for v in monthly.values]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(month_labels, monthly.values, color=colors, edgecolor='white')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    label_axes(ax,
               title='Average Monthly Gun Sales (All Years) — Seasonality Pattern',
               xlabel='Month',
               ylabel='Avg Gun Sales per State')
    fig.tight_layout()
    return fig


def plot_top_states(top_states: pd.Series, metric_label: str = 'Background Checks') -> plt.Figure:
    """
    Horizontal bar chart of the top-N states.

    Parameters
    ----------
    top_states   : pd.Series — result of :func:`analysis.top_n_states`
    metric_label : str — human-readable label for the x-axis

    Returns
    -------
    matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(top_states.index[::-1], top_states.values[::-1] / 1e6,
                   color='steelblue', edgecolor='white')
    ax.bar_label(bars, fmt='%.1fM', padding=3, fontsize=9)
    label_axes(ax,
               title=f'Top {len(top_states)} States by Total {metric_label} (1998–2017)',
               xlabel=f'{metric_label} (millions)',
               ylabel='State')
    fig.tight_layout()
    return fig


def plot_handgun_share(share_df: pd.DataFrame) -> plt.Figure:
    """
    Line chart of the handgun percentage share of total gun sales by year.

    A reference line at 50 % and a shaded region mark the transition from
    long-gun majority to handgun majority.

    Parameters
    ----------
    share_df : pd.DataFrame — result of :func:`analysis.handgun_share_over_time`

    Returns
    -------
    matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(share_df.index, share_df['pct_handgun'],
            marker='o', color='#e74c3c', linewidth=2, label='Handgun share (%)')
    ax.axhline(50, color='gray', linestyle='--', linewidth=1, label='50% parity line')
    ax.fill_between(
        share_df.index, share_df['pct_handgun'], 50,
        where=share_df['pct_handgun'] > 50,
        alpha=0.2, color='#e74c3c', label='Handgun > 50%',
    )
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.legend()
    label_axes(ax,
               title='Handgun Share of Gun Sales Over Time (%)',
               xlabel='Year',
               ylabel='Handgun Share (%)')
    fig.tight_layout()
    return fig


def plot_permits_vs_sales(df: pd.DataFrame, exclude_states: list[str] | None = None) -> plt.Figure:
    """
    Scatter plot of annual permits vs. gun sales per state, coloured by year.

    Parameters
    ----------
    df             : pd.DataFrame — cleaned analysis DataFrame
    exclude_states : list of str, optional — states to exclude from the plot
                     (default: ``['Kentucky']`` — see note in data_wrangling.py)

    Returns
    -------
    matplotlib Figure
    """
    if exclude_states is None:
        exclude_states = ['Kentucky']

    scatter_df = (
        df[~df['state'].isin(exclude_states)]
        .groupby(['year', 'state'])[['permit', 'gun_sales']]
        .sum()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(9, 6))
    sc = ax.scatter(
        scatter_df['permit'] / 1e3,
        scatter_df['gun_sales'] / 1e3,
        c=scatter_df['year'], cmap='viridis',
        alpha=0.6, edgecolors='none', s=40,
    )
    plt.colorbar(sc, ax=ax, label='Year')
    label_axes(ax,
               title='Permits vs. Gun Sales by State-Year\n(Kentucky excluded — permit re-check outlier)',
               xlabel='Permits (thousands)',
               ylabel='Gun Sales (thousands)')
    fig.tight_layout()
    return fig


def plot_state_heatmap(df: pd.DataFrame, top_n: int = 15) -> plt.Figure:
    """
    Heatmap of annual gun sales for the top-*top_n* states.

    Parameters
    ----------
    df    : pd.DataFrame — cleaned analysis DataFrame
    top_n : int

    Returns
    -------
    matplotlib Figure
    """
    top_states = (
        df.groupby('state')['gun_sales']
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
        .index
    )
    heat_df = (
        df[df['state'].isin(top_states)]
        .groupby(['state', 'year'])['gun_sales']
        .sum()
        .unstack(fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.heatmap(
        heat_df / 1e3,
        cmap='YlOrRd',
        ax=ax,
        linewidths=0.3,
        cbar_kws={'label': 'Gun Sales (thousands)'},
    )
    label_axes(ax,
               title=f'Gun Sales Heatmap — Top {top_n} States by Year',
               xlabel='Year',
               ylabel='State')
    fig.tight_layout()
    return fig
