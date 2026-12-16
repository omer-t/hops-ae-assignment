-- One row per product event, deduplicated and tied to a user, with the event catalog's flags.
-- Events sent before sign-in carry only an anonymous_id; the identity map supplies the user.
-- An event missing from the catalog counts toward no metric (decision 0018): it is neither meaningful
-- nor a key action, and is treated like a lifecycle event so broad_wau ignores it too. The staging test
-- on event_name warns about it until it is added to the catalog.
select
    e.event_id,
    coalesce(e.user_id, m.user_id)          as user_id,
    e.anonymous_id,
    e.event_name,
    e.event_at,
    date_trunc('week', e.event_at)::date    as event_week,
    coalesce(c.is_meaningful, false)        as is_meaningful,
    coalesce(c.is_key_action, false)        as is_key_action,
    coalesce(c.is_lifecycle, true)          as is_lifecycle
from {{ ref('stg_rudderstack__tracks') }} e
left join {{ ref('int_identity_map') }} m using (anonymous_id)
left join {{ ref('event_catalog') }} c on c.event_text = e.event_name
