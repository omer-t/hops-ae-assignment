-- First-touch channel per user (decision 0010): the user's earliest page view over all their
-- devices, signed in or not, classified by the channel_mapping seed the generator also uses:
-- a UTM rule first, then the referrer domain, else direct.
with pages as (
    select
        coalesce(p.user_id, m.user_id)  as user_id,
        p.page_view_id,
        p.viewed_at,
        lower(trim(p.utm_source))       as utm_source,
        lower(trim(p.utm_medium))       as utm_medium,
        regexp_replace(lower(split_part(p.referrer, '/', 3)), '^www\.', '') as referrer_domain
    from {{ ref('stg_rudderstack__pages') }} p
    left join {{ ref('int_identity_map') }} m using (anonymous_id)
),

first_page as (
    select *
    from pages
    where user_id is not null
    qualify row_number() over (partition by user_id order by viewed_at, page_view_id) = 1
)

select
    f.user_id,
    f.page_view_id                                  as first_page_view_id,
    f.viewed_at                                     as first_touch_at,
    coalesce(utm.channel, ref.channel, 'direct')    as channel
from first_page f
left join {{ ref('channel_mapping') }} utm
    on utm.match_type = 'utm' and utm.source = f.utm_source and utm.medium = f.utm_medium
left join {{ ref('channel_mapping') }} ref
    on ref.match_type = 'referrer_domain' and ref.source = f.referrer_domain
