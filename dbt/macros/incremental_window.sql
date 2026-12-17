{#- Incremental event models (decision 0030). A full build reads every row; an incremental run reads
    only rows received within `lookback_days` before the newest row already loaded, so late events and
    retried duplicates inside that window are still caught.
    `received_before` exists only for `make incremental`, which loads the data in two parts to prove
    that an incremental run gives the same answers as a full build. -#}
{% macro incremental_window(column) -%}
where {{ column }} < '{{ var("received_before", "9999-12-31") }}'
{%- if is_incremental() %}
  and {{ column }} >= (select max({{ column }}) from {{ this }}) - interval '{{ var("lookback_days") }} days'
{%- endif %}
{%- endmacro %}
