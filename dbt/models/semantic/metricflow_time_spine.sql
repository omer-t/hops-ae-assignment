-- One row per day: MetricFlow needs a calendar to roll days up to weeks and months (decision 0006).
select unnest(generate_series(date '2025-01-01', date '2027-12-31', interval 1 day))::date as date_day
