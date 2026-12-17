-- One row per product event. RudderStack retries can deliver the same message id twice
-- (planted problem 1), so we keep the first arrival of each id.
-- event_at is RudderStack's `timestamp` = received_at - (sent_at - original_timestamp): it corrects
-- a wrong device clock at the cost of adding the network transit time (seconds).
-- Incremental (decision 0030): a run reads only rows received in the last 3 days before the
-- newest loaded row, and replaces rows with the same id, so a retried duplicate never doubles.
-- On BigQuery (only there) the partition and cluster settings let a query skip days and users it does not need.
{{ config(
    materialized='incremental',
    unique_key='event_id',
    incremental_strategy='delete+insert',
    partition_by=({'field': 'event_at', 'data_type': 'timestamp', 'granularity': 'day'} if target.type == 'bigquery' else none),
    cluster_by=(['user_id'] if target.type == 'bigquery' else none),
) }}
select
    id              as event_id,
    anonymous_id,
    user_id,
    event_text      as event_name,
    "timestamp"     as event_at,
    run_id,
    received_at
from {{ source('rudderstack', 'tracks') }}
{{ incremental_window('received_at') }}
qualify row_number() over (partition by id order by received_at) = 1
