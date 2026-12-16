-- One row per signed-up user with every fact the three metrics need. The metric models are
-- sums of this table, and it has the same grain as the answer key's user_truth.csv, so a
-- wrong number can be traced to the users behind it.
{% set as_of = "timestamp '" ~ var('as_of') ~ "'" %}

with users as (
    select
        u.user_id,
        u.team_id,
        u.signup_at,
        date_trunc('week', u.signup_at)::date                               as signup_week,
        -- Internal staff and QA sandbox teams are excluded from every metric (planted problem 4).
        u.email_domain = '{{ var("internal_email_domain") }}' or t.is_test  as is_internal,
        -- Team creator (role owner in the app) or invited member. Paying and revenue are team facts:
        -- they are credited once, to the creator, so an invited member never counts as a new paying
        -- signup and revenue is not counted twice. The funnel and channel table count creators only
        -- (decision 0020).
        u.role = 'owner'                                                    as is_team_creator
    from {{ ref('stg_app__users') }} u
    join {{ ref('stg_app__teams') }} t using (team_id)
),

key_actions as (
    select user_id, min(event_at) as key_action_at
    from {{ ref('fct_events') }}
    where is_key_action
    group by user_id
),

-- "Paid" is a team fact (the credit balance is shared): its first top-up that was not
-- refunded in full within 14 days.
team_paid as (
    select team_id, min(purchased_at) as paid_at
    from {{ ref('stg_billing__credit_purchases') }}
    where not is_refunded_in_full_within_14d
    group by team_id
),

week4 as (
    select distinct u.user_id
    from users u
    join {{ ref('fct_events') }} e using (user_id)
    where e.is_meaningful
      and e.event_at >= u.signup_at + interval 22 day
      and e.event_at <  u.signup_at + interval 29 day
),

bookings as (
    select u.user_id, sum(p.amount_usd - p.refunded_usd) as bookings_usd_30d
    from users u
    join {{ ref('stg_billing__credit_purchases') }} p using (team_id)
    where p.purchased_at >= u.signup_at and p.purchased_at < u.signup_at + interval 30 day
    group by u.user_id
),

usage as (
    select u.user_id, sum(c.usage_revenue_usd) as usage_revenue_usd_30d
    from users u
    join {{ ref('int_consumption_valued') }} c using (team_id)
    where c.occurred_at >= u.signup_at and c.occurred_at < u.signup_at + interval 30 day
    group by u.user_id
),

facts as (
    select
        u.*,
        f.channel,
        f.first_touch_at,
        k.key_action_at,
        coalesce(k.key_action_at <= u.signup_at + interval 14 day, false)  as has_key_action_14d,
        case when u.is_team_creator then p.paid_at end                    as paid_at,
        u.is_team_creator and coalesce(p.paid_at <= u.signup_at + interval 30 day, false) as is_paid_30d,
        -- Week 4 can only be judged once days 22 to 28 are over.
        u.signup_at + interval 29 day <= {{ as_of }}                       as is_week4_observable,
        u.signup_at + interval 29 day <= {{ as_of }} and w.user_id is not null as is_retained_w4,
        case when u.is_team_creator then coalesce(b.bookings_usd_30d, 0) else 0 end::decimal(12, 2) as bookings_usd_30d,
        case when u.is_team_creator then coalesce(r.usage_revenue_usd_30d, 0) else 0 end::decimal(12, 2) as usage_revenue_usd_30d
    from users u
    left join {{ ref('int_first_touch') }} f using (user_id)
    left join key_actions k using (user_id)
    left join team_paid p using (team_id)
    left join week4 w using (user_id)
    left join bookings b using (user_id)
    left join usage r using (user_id)
)

select
    *,
    -- Funnel order is strict: paying before the key action (or without one) is reported apart.
    case
        when is_paid_30d and has_key_action_14d and paid_at >= key_action_at then 'paid_in_order'
        when is_paid_30d                                                   then 'paid_out_of_order'
        when has_key_action_14d                                            then 'key_action'
        else 'signed_up'
    end as funnel_stage
from facts
