# OPD waiting-time review for a district hospital

Joins the registration desk and the consultation records for November 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean visits to `data/processed/visits.csv`, the others with a reason to `data/processed/set_aside_visits.csv` and the counts to `reports/data_quality.json`.

`make describe` writes the waiting time tables and a short summary to `reports/opd/`.
