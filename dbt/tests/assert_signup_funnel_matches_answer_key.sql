-- Metric 2 equals the answer key per signup week (expected/signup_funnel.csv). Returns differing rows.
with model as (
    select cohort_week_start, team_creator_signups, invited_signups, key_action_14d_users, paid_in_order_30d_users,
           paid_out_of_order_30d_users, is_cohort_complete
    from {{ ref('metric_signup_funnel') }}
),
expected as (
    select cohort_week_start::date, team_creator_signups, invited_signups, key_action_14d_users, paid_in_order_30d_users,
           paid_out_of_order_30d_users, is_cohort_complete
    from {{ ref('signup_funnel') }}
)

(select 'model only' as side, * from (select * from model except select * from expected))
union all
(select 'answer key only', * from (select * from expected except select * from model))
