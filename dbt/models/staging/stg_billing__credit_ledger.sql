-- Every credit movement per team: grant_free, purchase, consumption (negative), refund (negative).
select
    id              as entry_id,
    team_id,
    entry_type,
    credits,
    occurred_at,
    source_id       -- purchase id for purchases and refunds, the event's run_id for consumption
from {{ source('billing', 'credit_ledger') }}
