"""Two charts for the OPD review, drawn from the report files."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

REPORTS = Path('reports/opd')
OUT = Path('reports/charts')
SOURCE = 'Source: OPD visit log, November 2025, clean visits only'


def finish(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def department_chart(waits):
    w = waits.sort_values('median_wait_min', ascending=False)
    x = range(len(w))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar_label(ax.bar([i - 0.2 for i in x], w['median_wait_min'], 0.4, color='#3b5b7a', label='Median wait'), fmt='%.0f')
    ax.bar_label(ax.bar([i + 0.2 for i in x], w['p90_wait_min'], 0.4, color='#a9bccd', label='90th percentile wait'), fmt='%.0f')
    ax.axhline(60, color='#b5452c', linestyle='--', label='60 minutes')
    ax.set_xticks(list(x), w['department'], rotation=20)
    top, second = w['median_wait_min'].iloc[0], w['median_wait_min'].iloc[1]
    ax.set_title(f"Half of {w['department'].iloc[0]} patients wait over {top:.0f} minutes; no other median is above {second:.0f}")
    ax.set_xlabel('Department')
    ax.set_ylabel('Wait (minutes)')
    ax.legend()
    return finish(fig)


def hour_chart(hours):
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar([f'{h}:00' for h in hours['hour']], hours['median_wait_min'], color='#3b5b7a')
    ax.bar_label(bars, fmt='%.0f')
    worst = hours.loc[hours['median_wait_min'].idxmax()]
    ax.set_title(f"Patients who register at {int(worst['hour'])} to {int(worst['hour']) + 1} wait longest")
    ax.set_xlabel('Registration hour')
    ax.set_ylabel('Median wait (minutes)')
    return finish(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    department_chart(pd.read_csv(REPORTS / 'department_waits.csv')).savefig(OUT / 'wait_by_department.png', dpi=120)
    hour_chart(pd.read_csv(REPORTS / 'hourly_waits.csv')).savefig(OUT / 'wait_by_hour.png', dpi=120)
    print(f'Charts saved in {OUT}')


if __name__ == '__main__':
    main()
