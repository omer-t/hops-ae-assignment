-- Credit top-ups from billing: the truth for "paid" and for bookings. The client
-- credits_purchased event is not used, because about 10 percent of them never arrive (planted problem 5).
select
    id                                          as purchase_id,
    team_id,
    created_at                                  as purchased_at,
    credits,
    amount_cents / 100.0                        as amount_usd,
    coalesce(amount_refunded, 0) / 100.0        as refunded_usd,
    refunded_at,
    -- Paid rule (decision 0020): a top-up refunded in full within 14 days does not count (planted problem 6).
    coalesce(amount_refunded, 0) >= amount_cents
        and refunded_at <= created_at + interval 14 day as is_refunded_in_full_within_14d
from {{ source('billing', 'credit_purchases') }}
where status = 'succeeded'
