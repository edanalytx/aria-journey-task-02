"""One test for each point, on 7 registrations worked out by hand."""
from pathlib import Path

import pandas as pd

from src.join_visits import build, read_registrations

F = Path(__file__).parent / 'fixtures'
CLEAN, ASIDE, COUNTS = build(read_registrations(F / 'registrations.csv'), pd.read_csv(F / 'consultations.csv', dtype=str),
                             pd.read_csv(F / 'doctors.csv', dtype=str))
REASON = ASIDE.set_index('visit_id')['reason'].to_dict()


def test_ac1_dates_and_12_hour_times():
    v = CLEAN.set_index('visit_id')
    assert (v.loc['V1', 'visit_date'], v.loc['V1', 'registered_at']) == ('2025-11-05', '13:15')
    assert v.loc['V2', 'registered_at'] == '12:10'
    assert (v.loc['V1', 'wait_min'], v.loc['V1', 'consult_min']) == (25, 8)


def test_ac2_problem_visits_have_a_reason():
    assert REASON['V3'] == 'unknown_doctor'
    assert REASON['V4'] == 'bad_times'      # seen before registration
    assert REASON['V5'] == 'bad_times'      # ended before it started


def test_ac3_a_visit_with_no_consultation_is_not_lost():
    assert REASON['V6'] == 'not_seen'


def test_ac4_the_counts_add_up():
    assert COUNTS == {'registrations_read': 7, 'repeats_removed': 1, 'set_aside': 4, 'kept': 2}
