"""Join the registration desk's list with the doctors' rooms into one clean visit log."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
NAMES = {'Visit No': 'visit_id', 'Date': 'visit_date', 'Department': 'department', 'Patient Type': 'patient_type',
         'Doctor': 'doctor_id', 'Registered At': 'registered_at'}
COLUMNS = ['visit_id', 'visit_date', 'department', 'patient_type', 'doctor_id', 'registered_at', 'consult_start',
           'consult_end', 'wait_min', 'consult_min']


def read_registrations(path):
    desk = pd.read_csv(path, dtype=str).rename(columns=NAMES)
    desk['visit_date'] = pd.to_datetime(desk['visit_date'], format='%d/%m/%Y').dt.strftime('%Y-%m-%d')
    desk['registered_at'] = pd.to_datetime(desk['registered_at'], format='%I:%M %p').dt.strftime('%H:%M')
    return desk


def minutes(times):
    """'13:15' becomes 795, minutes after midnight."""
    t = pd.to_datetime(times, format='%H:%M')
    return t.dt.hour * 60 + t.dt.minute


def reasons(visits, doctors):
    reason = pd.Series('', index=visits.index)
    reason[(visits['wait_min'] < 0) | (visits['consult_min'] < 0)] = 'bad_times'
    reason[~visits['doctor_id'].isin(doctors['doctor_id'])] = 'unknown_doctor'
    reason[visits['consult_start'].isna()] = 'not_seen'
    return reason


def build(desk, rooms, doctors):
    once = desk.drop_duplicates('visit_id')
    visits = once.merge(rooms, on='visit_id', how='left', validate='one_to_one')
    start = minutes(visits['consult_start'])
    visits['wait_min'] = (start - minutes(visits['registered_at'])).astype('Int64')
    visits['consult_min'] = (minutes(visits['consult_end']) - start).astype('Int64')
    reason = reasons(visits, doctors)
    clean, aside = visits[reason == ''], visits[reason != ''].assign(reason=reason[reason != ''])
    counts = {'registrations_read': len(desk), 'repeats_removed': len(desk) - len(once), 'set_aside': len(aside),
              'kept': len(clean)}
    return clean[COLUMNS], aside[COLUMNS + ['reason']], counts


def main():
    clean, aside, counts = build(read_registrations(RAW / 'desk_exports/registrations.csv'),
                                 pd.read_csv(RAW / 'desk_exports/consultations.csv', dtype=str),
                                 pd.read_csv(RAW / 'doctors.csv', dtype=str))
    OUT.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT / 'visits.csv', index=False)
    aside.to_csv(OUT / 'set_aside_visits.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(counts, aside['reason'].value_counts().to_dict())


if __name__ == '__main__':
    main()
