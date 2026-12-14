-- One row per page view, deduplicated on the message id like tracks.
-- user_id is null before signup: those views are tied to a user by the identity map.
select
    id                          as page_id,
    anonymous_id,
    user_id,
    path,
    referrer,
    context_campaign_source     as utm_source,
    context_campaign_medium     as utm_medium,
    "timestamp"                 as viewed_at
from {{ source('rudderstack', 'pages') }}
qualify row_number() over (partition by id order by received_at) = 1
