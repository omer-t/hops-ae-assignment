-- Duplicate delivery: after deduplication each event name has exactly the number of distinct
-- events that arrived (expected/event_gaps.csv), so nothing was double counted or lost.
with model as (
    select event_name, count(*) as n from {{ ref('stg_rudderstack__tracks') }} group by event_name
)
select k.event, k.delivered_distinct, m.n
from {{ ref('event_gaps') }} k
full join model m on m.event_name = k.event
where m.n is distinct from k.delivered_distinct
