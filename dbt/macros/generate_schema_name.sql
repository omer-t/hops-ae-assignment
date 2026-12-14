{# Use the configured schema name as is (staging, marts, metrics...) instead of dbt's default
   "<target>_<schema>", so agents and people see short, stable names. Standard dbt override. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name if custom_schema_name else target.schema }}
{%- endmacro %}
