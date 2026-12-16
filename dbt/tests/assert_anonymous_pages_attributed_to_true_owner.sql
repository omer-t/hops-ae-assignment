-- Every page view made before sign-in is credited to the person who really made it
-- (expected/anonymous_page_owner.csv). This is what first-touch channel rests on.
select k.page_id, k.true_user_id, m.user_id as stitched_user_id
from {{ ref('anonymous_page_owner') }} k
left join {{ ref('stg_rudderstack__pages') }} p on p.page_view_id = k.page_id
left join {{ ref('int_identity_map') }} m on m.anonymous_id = p.anonymous_id
where m.user_id is distinct from k.true_user_id
