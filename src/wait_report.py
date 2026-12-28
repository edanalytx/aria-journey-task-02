"""Waiting times by department and registration hour. Medians, because a few very long waits pull an average up."""
from pathlib import Path

import pandas as pd

CLEAN = Path('data/processed/visits.csv')
ASIDE = Path('data/processed/set_aside_visits.csv')
OUT = Path('reports/opd')
LONG = 60


def by_department(visits, aside):
    g = visits.groupby('department')
    out = pd.DataFrame({'visits': g.size(), 'median_wait_min': g['wait_min'].median(),
                        'p90_wait_min': g['wait_min'].quantile(0.9), 'median_consult_min': g['consult_min'].median()})
    left = aside[aside['reason'] == 'not_seen'].groupby('department').size()
    out['not_seen'] = left.reindex(out.index, fill_value=0)
    return out.round(1).reset_index()


def by_hour(visits):
    hour = visits['registered_at'].str[:2].astype(int).rename('hour')
    out = visits.groupby(hour).agg(visits=('visit_id', 'size'), median_wait_min=('wait_min', 'median'))
    return out.round(1).reset_index()


def summary(visits, departments, hours):
    worst = departments.loc[departments['median_wait_min'].idxmax()]
    hour = hours.loc[hours['median_wait_min'].idxmax()]
    share = 100 * (visits['wait_min'] > LONG).mean()
    return '\n'.join(['# OPD waiting times, November 2025', '',
                      f"- **Longest wait:** {worst['department']}, median {worst['median_wait_min']:.1f} minutes.",
                      f"- **Worst hour:** patients registering at {int(hour['hour'])}:00 to {int(hour['hour'])}:59, "
                      f"median {hour['median_wait_min']:.1f} minutes.",
                      f'- **Over an hour:** {share:.1f}% of visits waited more than {LONG} minutes.', ''])


def main():
    visits, aside = pd.read_csv(CLEAN), pd.read_csv(ASIDE)
    departments, hours = by_department(visits, aside), by_hour(visits)
    OUT.mkdir(parents=True, exist_ok=True)
    departments.to_csv(OUT / 'department_waits.csv', index=False)
    hours.to_csv(OUT / 'hourly_waits.csv', index=False)
    text = summary(visits, departments, hours)
    (OUT / 'summary.md').write_text(text, encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
