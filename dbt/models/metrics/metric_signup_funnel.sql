-- Metric 2, signup -> first key action -> paid, per signup week (decision 0020).
-- Signup: a team creator in the app users table. An invited member joins an existing team, so is not
-- a new signup here (they do count as active users). Key action: first agent_run or skill_run within 14 days.
-- Paid: the team's first top-up not refunded in full within 14 days, within 30 days of signup.
-- Users who paid before the key action are counted apart, not dropped.
-- A cohort is complete once 30 days have passed since the end of its signup week.
select
    w.week_start                                                    as cohort_week_start,
    count(u.user_id)                                                as signups,
    count(u.user_id) filter (where u.has_key_action_14d)            as key_action_14d_users,
    count(u.user_id) filter (where u.funnel_stage = 'paid_in_order')     as paid_in_order_30d_users,
    count(u.user_id) filter (where u.funnel_stage = 'paid_out_of_order') as paid_out_of_order_30d_users,
    w.week_start + interval 37 day <= timestamp '{{ var("as_of") }}' as is_cohort_complete
from {{ ref('int_weeks') }} w
left join {{ ref('dim_users') }} u
    on u.signup_week = w.week_start and not u.is_internal and u.is_team_creator
group by w.week_start
order by w.week_start
