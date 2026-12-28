import pandas as pd

from src.charts import department_chart, hour_chart

WAITS = pd.DataFrame({'department': ['Eye', 'ENT'], 'median_wait_min': [5.0, 80.0], 'p90_wait_min': [12.0, 150.0]})
HOURS = pd.DataFrame({'hour': range(8, 14), 'median_wait_min': [20.0, 12.0, 6.0, 5.0, 5.0, 5.0]})


def test_ac1_both_measures_longest_first_with_the_hour_line():
    ax = department_chart(WAITS).axes[0]
    assert [b.get_height() for b in ax.patches] == [80, 5, 150, 12] and list(ax.lines[0].get_ydata()) == [60, 60]
    assert [t.get_text() for t in ax.get_xticklabels()] == ['ENT', 'Eye']


def test_ac2_six_hours_in_minutes():
    ax = hour_chart(HOURS).axes[0]
    assert len(ax.patches) == 6 and 'minutes' in ax.get_ylabel() and ax.get_xlabel() and ax.get_title()
