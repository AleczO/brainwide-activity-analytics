-- Quarantine table for sessions failing ingestion or QC gates:
-- missing trials table, no spike-sorted probe, or CRITICAL wheel QC status.

with deduplicated as (
    select
        cast(eid as varchar) as session_id,
        trim(cast(lab as varchar)) as lab_name,
        trim(cast(subject as varchar)) as subject_id,
        cast(date as date) as session_date,
        cast(has_trials_table as boolean) as has_trials_table,
        cast(n_probes as integer) as n_probes,
        cast(n_critical_qc as integer) as n_critical_qc,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'sessions') }}
    qualify row_number() over (partition by eid order by _loaded_at desc) = 1
),

flagged as (
    select
        *,
        concat_ws(
            '; ',
            case when not coalesce(has_trials_table, false) then 'missing_trials_table' end,
            case when coalesce(n_probes, 0) = 0 then 'no_sorted_probes' end,
            case when coalesce(n_critical_qc, 0) > 0 then 'critical_wheel_qc' end
        ) as quarantine_reason
    from deduplicated
)

select
    session_id,
    lab_name,
    subject_id,
    session_date,
    has_trials_table,
    n_probes,
    n_critical_qc,
    quarantine_reason,
    _loaded_at,
    _run_id
from flagged
where quarantine_reason <> ''
