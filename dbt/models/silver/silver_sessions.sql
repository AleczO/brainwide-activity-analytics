-- Cleansed and standardized sessions eligible for downstream analysis.
-- Sessions missing trials, missing probes, or flagged with CRITICAL wheel QC
-- are routed to quarantine_sessions.

with deduplicated as (
    select
        cast(eid as varchar) as session_id,
        trim(cast(lab as varchar)) as lab_name,
        trim(cast(subject as varchar)) as subject_id,
        cast(date as date) as session_date,
        cast(number as integer) as session_number,
        trim(cast(protocol as varchar)) as protocol,
        trim(cast(task_protocol as varchar)) as task_protocol_raw,
        cast(n_datasets as integer) as n_datasets,
        cast(size_gb as double) as size_gb,
        cast(has_trials_table as boolean) as has_trials_table,
        cast(n_critical_qc as integer) as n_critical_qc,
        cast(n_missing_files as integer) as n_missing_files,
        cast(n_probes as integer) as n_probes,
        _loaded_at,
        _run_id,
        _source_file
    from {{ source('bronze', 'sessions') }}
    qualify row_number() over (partition by eid order by _loaded_at desc) = 1
)

select
    session_id,
    lab_name,
    subject_id,
    session_date,
    session_number,
    protocol,
    task_protocol_raw,
    n_datasets,
    round(size_gb, 3) as size_gb,
    n_probes,
    n_missing_files,
    _loaded_at,
    _run_id
from deduplicated
where has_trials_table = true
  and n_probes > 0
  and coalesce(n_critical_qc, 0) = 0
