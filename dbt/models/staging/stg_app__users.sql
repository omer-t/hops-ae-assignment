-- The app database is the source of truth for who signed up and when.
-- Only the email domain leaves staging (to flag internal users); the address and names do not.
select
    id                                  as user_id,
    team_id,
    role,                               -- owner (created the team) or member (invited)
    created_at                          as signup_at,
    lower(split_part(email, '@', 2))    as email_domain
from {{ source('app', 'users') }}
