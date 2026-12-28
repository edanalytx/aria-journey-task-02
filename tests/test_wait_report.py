"""One test for each point, on 8 visits worked out by hand."""
from pathlib import Path

import pandas as pd
import pytest

from src.wait_report import by_department, by_hour, summary

F = Path(__file__).parent / 'fixtures'
VISITS, ASIDE = pd.read_csv(F / 'visits.csv'), pd.read_csv(F / 'set_aside.csv')
DEPARTMENTS = by_department(VISITS, ASIDE).set_index('department')


def test_ac1_one_row_per_department():
    assert list(DEPARTMENTS.loc['Eye']) == pytest.approx([3, 15, 59, 6, 2])      # 90th percentile: 15 + 0.8 x 55
    assert DEPARTMENTS.loc['ENT', 'not_seen'] == 0       # bad_times is not "not seen"


def test_ac2_median_and_90th_percentile():
    assert (DEPARTMENTS.loc['ENT', 'median_wait_min'], DEPARTMENTS.loc['ENT', 'p90_wait_min']) == (30.0, 76.0)


def test_ac3_one_row_per_hour():
    out = by_hour(VISITS)
    assert list(out['hour']) == [8, 9, 10, 11, 12, 13] and list(out['median_wait_min']) == [15, 35, 100, 5, 15, 70]


def test_ac4_summary_has_the_worst_department_and_share():
    text = summary(VISITS, DEPARTMENTS.reset_index(), by_hour(VISITS))
    assert 'ENT, median 30.0 minutes' in text and '25.0% of visits waited more than 60 minutes' in text
