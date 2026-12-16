-- One row per page view, deduplicated on the message id like tracks.
-- page_view_id is RudderStack's message id: the unique id of one page view, not of a page.
-- user_id is null before signup: those views are tied to a user by the identity map.
-- A view because the prototype has about 13,000 rows. On BigQuery this is an incremental table,
-- partitioned by event date and clustered by user id, that reprocesses the last 3 days
-- (decision 0005, "On BigQuery").
select
    id                          as page_view_id,
    anonymous_id,
    user_id,
    path,
    referrer,
    context_campaign_source     as utm_source,
    context_campaign_medium     as utm_medium,
    "timestamp"                 as viewed_at
from {{ source('rudderstack', 'pages') }}
qualify row_number() over (partition by id order by received_at) = 1
