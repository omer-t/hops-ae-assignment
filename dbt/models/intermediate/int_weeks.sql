-- One row per ISO week (Monday, UTC) from the first signup to the last full week before as_of,
-- so weeks and cells with nobody in them still show as zero.
select unnest(generate_series(
    (select date_trunc('week', min(signup_at)) from {{ ref('stg_app__users') }}),
    date_trunc('week', timestamp '{{ var("as_of") }}') - interval 7 day,
    interval 7 day
))::date as week_start
