-- Metric 3, week-4 retention and revenue by first-touch channel, per signup week (decision 0010).
-- Retained: a meaningful event 22 to 28 days after signup. Paid: as in the funnel, any order.
-- Revenue (decision 0020): bookings = top-up cash in the first 30 days net of refunds;
-- usage revenue = credits consumed in the first 30 days x price paid, oldest credits first.
-- Cells under 20 team-creator signups are flagged so nobody over-reads them.
-- Team-creator signups only: an invited signup came from a teammate, not a marketing channel (decision 0020).
with channels as (
    select distinct channel from {{ ref('channel_mapping') }}
    where channel <> 'invite'  -- only invited signups arrive by invite link, and they are not in this metric
    union
    select 'direct'
)

select
    w.week_start                                                    as cohort_week_start,
    c.channel,
    count(u.user_id)                                                as team_creator_signups,
    count(u.user_id) filter (where u.is_retained_w4)                as retained_w4_users,
    count(u.user_id) filter (where u.is_paid_30d)                   as paid_30d_users,
    coalesce(sum(u.bookings_usd_30d), 0)                            as bookings_usd_30d,
    coalesce(sum(u.usage_revenue_usd_30d), 0)                       as usage_revenue_usd_30d,
    w.week_start + interval 37 day <= timestamp '{{ var("as_of") }}' as is_cohort_complete,
    count(u.user_id) < 20                                           as is_small_cell
from {{ ref('int_weeks') }} w
cross join channels c
left join {{ ref('dim_users') }} u
    on u.signup_week = w.week_start and u.channel = c.channel and not u.is_internal and u.is_team_creator
group by all
order by cohort_week_start, channel
