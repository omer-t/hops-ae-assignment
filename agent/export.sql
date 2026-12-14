-- The agent's database: the only tables an agent may read (decision 0025).
-- It plays the role of the production agent service account that IAM limits to the
-- metrics and marts datasets. Written only after every dbt test has passed (make agent).
-- Internal users are removed and no column holds PII: ids are pseudonymous, and the
-- device id (anonymous_id) is left out.
-- storage_version keeps the file readable by the DuckDB inside the MCP server, which can be
-- older than the one that builds the warehouse.
attach 'data/warehouse.duckdb' as wh (read_only);
attach 'data/agent.duckdb' as agent (storage_version 'v1.2.0');
use agent;

create schema metrics;
create table metrics.metric_wau                  as from wh.metrics.metric_wau;
create table metrics.metric_signup_funnel        as from wh.metrics.metric_signup_funnel;
create table metrics.metric_retention_by_channel as from wh.metrics.metric_retention_by_channel;

-- For follow-up questions the metric tables cannot answer (feature usage, a user's journey).
create schema marts;
create table marts.dim_users as
    select * exclude (is_internal) from wh.marts.dim_users where not is_internal;
create table marts.fct_events as
    select e.* exclude (anonymous_id)
    from wh.marts.fct_events e
    join wh.marts.dim_users u using (user_id)
    where not u.is_internal;

use memory;
detach wh;
detach agent;
