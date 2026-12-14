-- Metric 1, weekly active users (decision 0008). Active: at least one meaningful event
-- (event_catalog.is_meaningful) in the ISO week, Monday to Sunday UTC, by a non-internal user.
-- broad_wau counts any non-lifecycle event (logins, app opens too), so the gap is visible.
with events as (
    select e.event_week, e.user_id, e.is_meaningful, e.is_lifecycle
    from {{ ref('fct_events') }} e
    join {{ ref('dim_users') }} u using (user_id)
    where not u.is_internal
)

select
    w.week_start,
    count(distinct e.user_id) filter (where e.is_meaningful)    as wau,
    count(distinct e.user_id) filter (where not e.is_lifecycle) as broad_wau
from {{ ref('int_weeks') }} w
left join events e on e.event_week = w.week_start
group by w.week_start
order by w.week_start
