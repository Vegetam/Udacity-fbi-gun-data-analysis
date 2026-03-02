"""
Unit tests for src/analysis.py
"""

import numpy as np
import pandas as pd
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.analysis import (
    yearly_totals,
    monthly_seasonality,
    state_totals,
    handgun_share_over_time,
    state_growth,
    correlation_matrix,
    top_n_states,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def base_df():
    """Multi-year, multi-state synthetic DataFrame."""
    rows = []
    for year in [2010, 2011, 2012]:
        for state, mult in [('Texas', 3), ('California', 2), ('Florida', 1)]:
            rows.append({
                'year':      year,
                'month_num': (year - 2010) % 12 + 1,
                'state':     state,
                'handgun':   1000 * mult,
                'long_gun':  500  * mult,
                'permit':    200  * mult,
                'totals':    2000 * mult,
                'gun_sales': 1500 * mult,
            })
    return pd.DataFrame(rows)


# ── yearly_totals ─────────────────────────────────────────────────────────────

class TestYearlyTotals:
    def test_returns_one_row_per_year(self, base_df):
        result = yearly_totals(base_df)
        assert len(result) == base_df['year'].nunique()

    def test_correct_sum(self, base_df):
        result = yearly_totals(base_df, cols=['gun_sales'])
        # 2010: Texas(4500) + Cali(3000) + Florida(1500) = 9000
        assert result.loc[2010, 'gun_sales'] == 9000

    def test_indexed_by_year(self, base_df):
        result = yearly_totals(base_df)
        assert result.index.name == 'year'


# ── monthly_seasonality ───────────────────────────────────────────────────────

class TestMonthlySeasonality:
    def test_returns_series_length_12_or_less(self, base_df):
        result = monthly_seasonality(base_df)
        assert len(result) <= 12

    def test_indexed_by_month_num(self, base_df):
        result = monthly_seasonality(base_df)
        assert result.index.name == 'month_num'

    def test_values_are_positive(self, base_df):
        result = monthly_seasonality(base_df)
        assert (result.values > 0).all()


# ── state_totals ──────────────────────────────────────────────────────────────

class TestStateTotals:
    def test_returns_one_entry_per_state(self, base_df):
        result = state_totals(base_df)
        assert len(result) == base_df['state'].nunique()

    def test_sorted_descending(self, base_df):
        result = state_totals(base_df)
        assert result.iloc[0] >= result.iloc[-1]

    def test_correct_state_total(self, base_df):
        result = state_totals(base_df, metric='gun_sales')
        # Texas: 3 years × 4500 = 13500
        assert result['Texas'] == 13500


# ── handgun_share_over_time ───────────────────────────────────────────────────

class TestHandgunShareOverTime:
    def test_returns_pct_handgun_column(self, base_df):
        result = handgun_share_over_time(base_df)
        assert 'pct_handgun' in result.columns

    def test_pct_between_0_and_100(self, base_df):
        result = handgun_share_over_time(base_df)
        assert (result['pct_handgun'] >= 0).all()
        assert (result['pct_handgun'] <= 100).all()

    def test_correct_pct(self, base_df):
        result = handgun_share_over_time(base_df)
        # handgun=6000 (sum across states), long_gun=3000 → 66.7%
        # All years have same ratio, so any year should work
        assert abs(result['pct_handgun'].iloc[0] - 66.67) < 0.1


# ── state_growth ──────────────────────────────────────────────────────────────

class TestStateGrowth:
    def test_returns_series_with_state_index(self, base_df):
        result = state_growth(base_df, start_year=2010, end_year=2012)
        assert isinstance(result, pd.Series)

    def test_zero_growth_when_equal(self, base_df):
        # All states have same per-year values in our fixture → 0% growth
        result = state_growth(base_df, start_year=2010, end_year=2012, metric='gun_sales')
        for state in ['Texas', 'California', 'Florida']:
            assert result[state] == pytest.approx(0.0)

    def test_sorted_descending(self, base_df):
        result = state_growth(base_df, start_year=2010, end_year=2012)
        vals = result.dropna().values
        assert all(vals[i] >= vals[i+1] for i in range(len(vals)-1))


# ── correlation_matrix ────────────────────────────────────────────────────────

class TestCorrelationMatrix:
    def test_symmetric(self, base_df):
        result = correlation_matrix(base_df, cols=['handgun', 'long_gun', 'permit'])
        # corr matrix should be symmetric
        assert np.allclose(result.values, result.values.T)

    def test_diagonal_is_one(self, base_df):
        result = correlation_matrix(base_df, cols=['handgun', 'long_gun', 'permit'])
        assert np.allclose(np.diag(result.values), 1.0)

    def test_values_between_minus1_and_1(self, base_df):
        result = correlation_matrix(base_df, cols=['handgun', 'long_gun'])
        assert (result.values >= -1).all() and (result.values <= 1).all()


# ── top_n_states ──────────────────────────────────────────────────────────────

class TestTopNStates:
    def test_returns_n_states(self, base_df):
        result = top_n_states(base_df, n=2)
        assert len(result) == 2

    def test_first_state_is_highest(self, base_df):
        result = top_n_states(base_df, n=3, metric='totals')
        assert result.index[0] == 'Texas'   # mult=3 → highest

    def test_n_capped_at_available_states(self, base_df):
        result = top_n_states(base_df, n=100)
        assert len(result) == base_df['state'].nunique()
