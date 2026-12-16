-- The core proof: every user's facts equal the generator's truth (expected/user_truth.csv),
-- which was computed from the clean world before any noise was planted. Returns the rows that
-- differ, from either side; dbt fails the test if any come back.
-- The key action time is checked separately below with a 5 second tolerance: RudderStack's
-- `timestamp` (received_at - (sent_at - original_timestamp)) corrects device clock skew but adds
-- the network transit time, under 4 seconds in the generator (sub-second jitter plus up to 2.5 s).
with model as (
    select
        user_id, team_id, is_internal, is_team_creator,
        channel,
        has_key_action_14d,
        epoch(paid_at)::bigint                              as paid_at,
        is_paid_30d,
        funnel_stage,
        is_retained_w4,
        bookings_usd_30d::decimal(12, 2)                    as bookings_usd_30d,
        usage_revenue_usd_30d::decimal(12, 2)               as usage_revenue_usd_30d
    from {{ ref('dim_users') }}
),

expected as (
    select
        user_id, team_id, is_internal, is_team_creator,
        nullif(channel, '')                                 as channel,
        key_action_within_14d,
        paid_at::bigint,
        paid_within_30d,
        funnel_stage,
        retained_w4,
        bookings_usd_30d::decimal(12, 2),
        usage_revenue_usd_30d::decimal(12, 2)
    from {{ ref('user_truth') }}
)

(select 'model only' as side, * from (select * from model except select * from expected))
union all
(select 'answer key only', * from (select * from expected except select * from model))
union all
select 'key action time off by more than 5 s', d.*
from {{ ref('dim_users') }} k
join {{ ref('user_truth') }} t using (user_id)
join model d using (user_id)
where (k.key_action_at is null) <> (t.key_action_ts is null)
   or abs(epoch(k.key_action_at) - t.key_action_ts) > 5
