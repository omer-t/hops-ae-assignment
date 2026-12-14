select
    id              as team_id,
    created_at,
    is_test
from {{ source('app', 'teams') }}
