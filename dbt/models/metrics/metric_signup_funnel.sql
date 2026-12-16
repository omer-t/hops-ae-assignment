-- Metric 2, signup -> first key action -> paid, per signup week (decision 0020).
-- Two kinds of signup, from the app users table: a team-creator signup starts a new team; an invited signup
-- joins an existing team. The funnel steps follow team-creator signups, because paying is a team fact:
-- counting invited signups too would credit one team's payment to every member (decision 0020).
-- Key action: first agent_run or skill_run within 14 days.
-- Paid: the team's first top-up not refunded in full within 14 days, within 30 days of signup.
-- Users who paid before the key action are counted apart, not dropped.
-- A cohort is complete once 30 days have passed since the end of its signup week.
select
    w.week_start                                                    as cohort_week_start,
    count(u.user_id) filter (where u.is_team_creator)               as team_creator_signups,
    count(u.user_id) filter (where not u.is_team_creator)           as invited_signups,
    count(u.user_id) filter (where u.is_team_creator and u.has_key_action_14d)                  as key_action_14d_users,
    count(u.user_id) filter (where u.is_team_creator and u.funnel_stage = 'paid_in_order')     as paid_in_order_30d_users,
    count(u.user_id) filter (where u.is_team_creator and u.funnel_stage = 'paid_out_of_order') as paid_out_of_order_30d_users,
    w.week_start + interval 37 day <= timestamp '{{ var("as_of") }}' as is_cohort_complete
from {{ ref('int_weeks') }} w
left join {{ ref('dim_users') }} u
    on u.signup_week = w.week_start and not u.is_internal
group by w.week_start
order by w.week_start
