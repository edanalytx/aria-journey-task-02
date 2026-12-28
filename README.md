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

## How to rebuild

Run `make data describe`. It makes the clean log, the tables in `reports/opd/` and the charts in `reports/charts/` again. The note `reports/opd_review.md` is written by hand from those numbers.
