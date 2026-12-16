-- Metric 3 equals the answer key per signup week and channel (expected/retention_by_channel.csv).
with model as (
    select cohort_week_start, channel, team_creator_signups, retained_w4_users, paid_30d_users,
           bookings_usd_30d::decimal(12, 2), usage_revenue_usd_30d::decimal(12, 2),
           is_cohort_complete, is_small_cell
    from {{ ref('metric_retention_by_channel') }}
),
expected as (
    select cohort_week_start::date, channel, team_creator_signups, retained_w4_users, paid_30d_users,
           bookings_usd_30d::decimal(12, 2), usage_revenue_usd_30d::decimal(12, 2),
           is_cohort_complete, is_small_cell
    from {{ ref('retention_by_channel') }}
)

(select 'model only' as side, * from (select * from model except select * from expected))
union all
(select 'answer key only', * from (select * from expected except select * from model))
