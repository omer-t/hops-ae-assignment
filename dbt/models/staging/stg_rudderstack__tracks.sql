-- One row per product event. RudderStack retries can deliver the same message id twice
-- (planted problem 1), so we keep the first arrival of each id.
-- event_at is RudderStack's `timestamp` = received_at - (sent_at - original_timestamp): it corrects
-- a wrong device clock at the cost of adding the network transit time (seconds).
-- A view because the prototype has about 13,000 rows. On BigQuery this is an incremental table,
-- partitioned by event date and clustered by user id, that reprocesses the last 3 days
-- (decision 0005, "On BigQuery").
select
    id              as event_id,
    anonymous_id,
    user_id,
    event_text      as event_name,
    "timestamp"     as event_at,
    run_id
from {{ source('rudderstack', 'tracks') }}
qualify row_number() over (partition by id order by received_at) = 1
