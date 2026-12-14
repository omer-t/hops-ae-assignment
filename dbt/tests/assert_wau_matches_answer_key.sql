-- Metric 1 equals the answer key week by week (expected/wau.csv). Returns differing rows.
with model as (select week_start, wau, broad_wau from {{ ref('metric_wau') }}),
expected as (select week_start::date, wau, broad_wau from {{ ref('wau') }})

(select 'model only' as side, * from (select * from model except select * from expected))
union all
(select 'answer key only', * from (select * from expected except select * from model))
