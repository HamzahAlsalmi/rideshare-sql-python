# Rideshare Data Analysis (SQL + Python)

I built this to practice using SQL and Python together. It’s a simple fake rideshare setup with drivers, cars, riders, trips, and payments.

**What I did**
- Wrote SQL to join tables and answer basic questions:
  - busiest hours
  - revenue by city
  - which drivers make the most money
  - trips and revenue per car
- Used Python (pandas + matplotlib) to run the queries and make quick charts.

## How to run it

```bash
python scripts/build_db.py   # creates rideshare.db with fake data
python scripts/analysis.py   # runs queries and saves CSVs + charts under figures/
```

## What’s in here
- `sql/ddl.sql` – sets up the database
- `sql/analysis.sql` – main queries
- `scripts/build_db.py` – data generator
- `scripts/analysis.py` – runs queries + charts
- `figures/` – outputs (created after running analysis)

## Notes
This is practice data. I kept it simple on purpose (one car per driver, a few surge levels, ~80–120 trips/day).
