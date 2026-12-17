-- One row per product event, deduplicated and tied to a user, with the event catalog's flags.
-- Events sent before sign-in carry only an anonymous_id; the identity map supplies the user.
-- An event missing from the catalog counts toward no metric (decision 0018): it is neither meaningful
-- nor a key action, and is treated like a lifecycle event so broad_wau ignores it too. The staging test
-- on event_name warns about it until it is added to the catalog.
--
-- Incremental (decision 0030). A run rebuilds two kinds of rows, replacing them by event_id:
-- events received in the lookback window, and older anonymous events whose device was first
-- identified in that window, because their user only became known now. Without the second part,
-- pre-signup events would keep a null user forever.
{{ config(
    materialized='incremental',
    unique_key='event_id',
    incremental_strategy='delete+insert',
    partition_by=({'field': 'event_at', 'data_type': 'timestamp', 'granularity': 'day'} if target.type == 'bigquery' else none),
    cluster_by=(['user_id'] if target.type == 'bigquery' else none),
) }}
{% if is_incremental() %}
{% set since %}(select max(received_at) from {{ this }}) - interval '{{ var("lookback_days") }} days'{% endset %}
{% endif %}
select
    e.event_id,
    coalesce(e.user_id, m.user_id)          as user_id,
    e.anonymous_id,
    e.event_name,
    e.event_at,
    date_trunc('week', e.event_at)::date    as event_week,
    coalesce(c.is_meaningful, false)        as is_meaningful,
    coalesce(c.is_key_action, false)        as is_key_action,
    coalesce(c.is_lifecycle, true)          as is_lifecycle,
    e.received_at
from {{ ref('stg_rudderstack__tracks') }} e
left join {{ ref('int_identity_map') }} m using (anonymous_id)
left join {{ ref('event_catalog') }} c on c.event_text = e.event_name
{% if is_incremental() %}
where e.received_at >= {{ since }}
   or m.first_identified_at >= {{ since }}
{% endif %}
