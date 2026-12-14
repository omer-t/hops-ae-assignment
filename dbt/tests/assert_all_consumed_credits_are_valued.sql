-- Oldest-first valuation must account for every consumed credit. A consumption with no lot
-- to draw from would silently be worth $0, so it fails here instead.
select entry_id, credits_used, credits_valued
from {{ ref('int_consumption_valued') }}
where credits_valued <> credits_used
union all
select l.entry_id, -l.credits, null
from {{ ref('stg_billing__credit_ledger') }} l
left join {{ ref('int_consumption_valued') }} c using (entry_id)
where l.entry_type = 'consumption' and c.entry_id is null
