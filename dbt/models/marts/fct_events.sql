-- One row per product event, deduplicated and tied to a user, with the event catalog's flags.
-- Events sent before sign-in carry only an anonymous_id; the identity map supplies the user.
select
    e.event_id,
    coalesce(e.user_id, m.user_id)          as user_id,
    e.anonymous_id,
    e.event_name,
    e.event_at,
    date_trunc('week', e.event_at)::date    as event_week,
    c.is_meaningful,
    c.is_key_action,
    c.is_lifecycle
from {{ ref('stg_rudderstack__tracks') }} e
left join {{ ref('int_identity_map') }} m using (anonymous_id)
left join {{ ref('event_catalog') }} c on c.event_text = e.event_name
