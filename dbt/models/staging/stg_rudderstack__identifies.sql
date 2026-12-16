-- One row per identify call: the moment a device (anonymous_id) is tied to a signed-in user.
-- Email and names are dropped here: nothing downstream needs them (decision 0022).
-- Incremental (decision 0005): a run reads only rows received in the last 3 days before the
-- newest loaded row, and replaces rows with the same id, so a retried duplicate never doubles.
-- On BigQuery (only there) the partition and cluster settings let a query skip days and users it does not need.
{{ config(
    materialized='incremental',
    unique_key='identify_id',
    incremental_strategy='delete+insert',
    partition_by=({'field': 'identified_at', 'data_type': 'timestamp', 'granularity': 'day'} if target.type == 'bigquery' else none),
    cluster_by=(['user_id'] if target.type == 'bigquery' else none),
) }}
select
    id              as identify_id,
    anonymous_id,
    user_id,
    "timestamp"     as identified_at,
    received_at
from {{ source('rudderstack', 'identifies') }}
{{ incremental_window('received_at') }}
qualify row_number() over (partition by id order by received_at) = 1
