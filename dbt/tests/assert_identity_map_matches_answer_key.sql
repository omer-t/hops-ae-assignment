-- Identity stitching: every device maps to its true owner (expected/identity_map.csv),
-- including the second device of users who signed up on one device and used another.
with model as (select anonymous_id, user_id from {{ ref('int_identity_map') }}),
expected as (select anonymous_id, user_id from {{ ref('identity_map') }})

(select 'model only' as side, * from (select * from model except select * from expected))
union all
(select 'answer key only', * from (select * from expected except select * from model))
