-- One row per page view, deduplicated on the message id like tracks.
-- page_view_id is RudderStack's message id: the unique id of one page view, not of a page.
-- user_id is null before signup: those views are tied to a user by the identity map.
-- Incremental (decision 0030): a run reads only rows received in the last 3 days before the
-- newest loaded row, and replaces rows with the same id, so a retried duplicate never doubles.
-- On BigQuery (only there) the partition and cluster settings let a query skip days and users it does not need.
{{ config(
    materialized='incremental',
    unique_key='page_view_id',
    incremental_strategy='delete+insert',
    partition_by=({'field': 'viewed_at', 'data_type': 'timestamp', 'granularity': 'day'} if target.type == 'bigquery' else none),
    cluster_by=(['user_id'] if target.type == 'bigquery' else none),
) }}
select
    id                          as page_view_id,
    anonymous_id,
    user_id,
    path,
    referrer,
    context_campaign_source     as utm_source,
    context_campaign_medium     as utm_medium,
    "timestamp"                 as viewed_at,
    received_at
from {{ source('rudderstack', 'pages') }}
{{ incremental_window('received_at') }}
qualify row_number() over (partition by id order by received_at) = 1
