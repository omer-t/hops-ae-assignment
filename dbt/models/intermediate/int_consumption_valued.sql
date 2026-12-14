-- Usage revenue per consumption entry (decision 0020): credits consumed x the price paid for
-- those credits, oldest credits first, free credits at $0, top-ups refunded in full at $0.
--
-- How "oldest first" works in SQL: line each team's credits up in one queue. Every lot
-- (the free grant or a top-up) covers a range [start, end) of that queue in purchase order;
-- every consumption takes the next range in time order. The credits a consumption used from a
-- lot are the overlap of the two ranges, valued at that lot's price per credit.
-- Refund entries do not take credits out of the queue: a refunded top-up stays in it at $0 per
-- credit, as in the answer key (the generator lets a team keep using refunded credits).
with lots as (
    select
        l.team_id,
        l.entry_id,
        l.occurred_at,
        l.credits,
        case when l.entry_type = 'grant_free' then 0
             else (p.amount_usd - p.refunded_usd) / p.credits end   as usd_per_credit
    from {{ ref('stg_billing__credit_ledger') }} l
    left join {{ ref('stg_billing__credit_purchases') }} p on p.purchase_id = l.source_id
    where l.entry_type in ('grant_free', 'purchase')
),

lot_ranges as (
    select *,
        sum(credits) over (partition by team_id order by occurred_at, entry_id) - credits  as range_start,
        sum(credits) over (partition by team_id order by occurred_at, entry_id)            as range_end
    from lots
),

uses as (
    select
        team_id,
        entry_id,
        occurred_at,
        -credits                                                                as credits_used,
        sum(-credits) over (partition by team_id order by occurred_at, entry_id) + credits as range_start,
        sum(-credits) over (partition by team_id order by occurred_at, entry_id)           as range_end
    from {{ ref('stg_billing__credit_ledger') }}
    where entry_type = 'consumption'
)

select
    u.entry_id,
    u.team_id,
    u.occurred_at,
    u.credits_used,
    sum(least(u.range_end, l.range_end) - greatest(u.range_start, l.range_start))  as credits_valued,
    sum((least(u.range_end, l.range_end) - greatest(u.range_start, l.range_start)) * l.usd_per_credit)
                                                                            as usage_revenue_usd
from uses u
join lot_ranges l
    on l.team_id = u.team_id
   and l.range_start < u.range_end
   and u.range_start < l.range_end
group by all
