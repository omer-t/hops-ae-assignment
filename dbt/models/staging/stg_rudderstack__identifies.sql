-- One row per identify call: the moment a device (anonymous_id) is tied to a signed-in user.
-- Email and names are dropped here: nothing downstream needs them (decision 0022).
-- A view because the prototype has about 13,000 rows. On BigQuery this is an incremental table,
-- partitioned by identify date and clustered by user id, that reprocesses the last 3 days
-- (decision 0005, "On BigQuery").
select
    id              as identify_id,
    anonymous_id,
    user_id,
    "timestamp"     as identified_at
from {{ source('rudderstack', 'identifies') }}
qualify row_number() over (partition by id order by received_at) = 1
