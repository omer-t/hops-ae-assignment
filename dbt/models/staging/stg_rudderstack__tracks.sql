-- One row per product event. RudderStack retries can deliver the same message id twice
-- (planted problem 1), so we keep the first arrival of each id.
-- event_at is RudderStack's `timestamp` = received_at - (sent_at - original_timestamp): it corrects
-- a wrong device clock at the cost of adding the network transit time (seconds).
select
    id              as event_id,
    anonymous_id,
    user_id,
    event_text      as event_name,
    "timestamp"     as event_at,
    run_id
from {{ source('rudderstack', 'tracks') }}
qualify row_number() over (partition by id order by received_at) = 1
