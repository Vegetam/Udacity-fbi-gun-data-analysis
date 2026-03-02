"""
Unit tests for src/data_wrangling.py
"""

import numpy as np
import pandas as pd
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_wrangling import (
    fill_missing_values,
    add_gun_sales_column,
    drop_outlier_states,
    get_summary_stats,
    TRANSACTION_COLS,
)


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'month':    pd.to_datetime(['2015-01', '2015-02', '2015-03']),
        'year':     [2015, 2015, 2015],
        'month_num':[1, 2, 3],
        'state':    ['Texas', 'Kentucky', 'California'],
        'handgun':  [1000.0, np.nan, 2000.0],
        'long_gun': [500.0,  300.0,  np.nan],
        'permit':   [np.nan, 5000.0, 1000.0],
        'totals':   [2000,   6000,   3500],
    })


# ── fill_missing_values ───────────────────────────────────────────────────────

class TestFillMissingValues:
    def test_replaces_nan_with_zero(self, sample_df):
        result = fill_missing_values(sample_df)
        assert result['handgun'].isna().sum()  == 0
        assert result['long_gun'].isna().sum() == 0
        assert result['permit'].isna().sum()   == 0

    def test_does_not_modify_original(self, sample_df):
        _ = fill_missing_values(sample_df)
        assert sample_df['handgun'].isna().sum() == 1  # original still has NaN

    def test_preserves_non_nan_values(self, sample_df):
        result = fill_missing_values(sample_df)
        assert result.loc[0, 'handgun'] == 1000.0
        assert result.loc[1, 'long_gun'] == 300.0

    def test_fills_zero_not_other_value(self, sample_df):
        result = fill_missing_values(sample_df)
        assert result.loc[1, 'handgun'] == 0.0


# ── add_gun_sales_column ──────────────────────────────────────────────────────

class TestAddGunSalesColumn:
    def test_column_added(self, sample_df):
        df = fill_missing_values(sample_df)
        result = add_gun_sales_column(df)
        assert 'gun_sales' in result.columns

    def test_correct_sum(self, sample_df):
        df = fill_missing_values(sample_df)
        result = add_gun_sales_column(df)
        # Row 0: 1000 + 500 = 1500
        assert result.loc[0, 'gun_sales'] == 1500.0
        # Row 1: 0 (was NaN) + 300 = 300
        assert result.loc[1, 'gun_sales'] == 300.0
        # Row 2: 2000 + 0 (was NaN) = 2000
        assert result.loc[2, 'gun_sales'] == 2000.0

    def test_does_not_modify_original(self, sample_df):
        _ = add_gun_sales_column(fill_missing_values(sample_df))
        assert 'gun_sales' not in sample_df.columns


# ── drop_outlier_states ───────────────────────────────────────────────────────

class TestDropOutlierStates:
    def test_drops_kentucky_by_default(self, sample_df):
        result = drop_outlier_states(sample_df)
        assert 'Kentucky' not in result['state'].values

    def test_retains_other_states(self, sample_df):
        result = drop_outlier_states(sample_df)
        assert 'Texas'      in result['state'].values
        assert 'California' in result['state'].values

    def test_custom_states(self, sample_df):
        result = drop_outlier_states(sample_df, states=['Texas'])
        assert 'Texas'    not in result['state'].values
        assert 'Kentucky'     in result['state'].values

    def test_row_count_reduced(self, sample_df):
        result = drop_outlier_states(sample_df)
        assert len(result) == len(sample_df) - 1

    def test_does_not_modify_original(self, sample_df):
        _ = drop_outlier_states(sample_df)
        assert len(sample_df) == 3


# ── get_summary_stats ─────────────────────────────────────────────────────────

class TestGetSummaryStats:
    def test_returns_dataframe(self, sample_df):
        df = add_gun_sales_column(fill_missing_values(sample_df))
        result = get_summary_stats(df)
        assert isinstance(result, pd.DataFrame)

    def test_contains_expected_stats(self, sample_df):
        df = add_gun_sales_column(fill_missing_values(sample_df))
        result = get_summary_stats(df)
        for stat in ['mean', 'std', 'min', 'max']:
            assert stat in result.columns

    def test_custom_cols(self, sample_df):
        df = add_gun_sales_column(fill_missing_values(sample_df))
        result = get_summary_stats(df, cols=['handgun'])
        assert 'handgun' in result.index
