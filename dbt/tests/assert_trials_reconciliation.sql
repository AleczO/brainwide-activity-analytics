-- Fails if silver_trials + quarantine_trials does not account for every deduplicated trial in bronze.trials.
with bronze_cnt as (
    select count(distinct eid || '_' || cast(trial_id as varchar)) as n
    from {{ source('bronze', 'trials') }}
),
silver_cnt as (
    select count(*) as n from {{ ref('silver_trials') }}
),
quarantine_cnt as (
    select count(*) as n from {{ ref('quarantine_trials') }}
)
select
    bronze_cnt.n as bronze_rows,
    silver_cnt.n as silver_rows,
    quarantine_cnt.n as quarantine_rows
from bronze_cnt, silver_cnt, quarantine_cnt
where bronze_cnt.n <> (silver_cnt.n + quarantine_cnt.n)
