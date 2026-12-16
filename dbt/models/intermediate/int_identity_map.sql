-- Identity stitching (decision 0007): one row per anonymous_id with the user it belongs to.
-- An anonymous_id is one browser or app install (RudderStack keeps it in a cookie across visits),
-- called a device here for short. It is not a session: sessions have their own id.
-- A device is tied to a user by any row that carries both ids: identify calls, and events or
-- page views sent while signed in. Its anonymous history (pre-signup browsing, planted problem 2)
-- then belongs to that user. A user with two devices simply has two rows here (planted problem 3).
-- We never chain users together through a device; if one device ever showed two users
-- (a shared laptop), its anonymous rows go to the first user and the device is flagged.
with pairs as (
    select anonymous_id, user_id, identified_at as seen_at from {{ ref('stg_rudderstack__identifies') }}
    union all
    select anonymous_id, user_id, event_at from {{ ref('stg_rudderstack__tracks') }} where user_id is not null
    union all
    select anonymous_id, user_id, viewed_at from {{ ref('stg_rudderstack__pages') }} where user_id is not null
)

select
    anonymous_id,
    -- arg_min(a, b) returns a from the row with the smallest b: the first user ever seen on this
    -- device owns it (decision 0007, rule 3). BigQuery calls the same function min_by.
    arg_min(user_id, seen_at)       as user_id,
    min(seen_at)                    as first_identified_at,
    count(distinct user_id) > 1     as is_shared_device
from pairs
where anonymous_id is not null
group by anonymous_id
