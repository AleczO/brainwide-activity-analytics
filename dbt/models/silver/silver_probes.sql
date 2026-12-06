-- Cleansed and standardized Neuropixels probes catalog.

with deduplicated as (
    select
        cast(eid as varchar) as session_id,
        trim(cast(probe as varchar)) as probe_name,
        cast(eid as varchar) || '_' || trim(cast(probe as varchar)) as probe_id,
        trim(cast(revision as varchar)) as spike_sorting_revision,
        cast(n_revisions as integer) as n_revisions,
        cast(has_clusters_metrics as boolean) as has_clusters_metrics,
        cast(has_spikes as boolean) as has_spikes,
        round(cast(spikes_size_gb as double), 3) as spikes_size_gb,
        cast(has_electrode_sites as boolean) as has_electrode_sites,
        trim(cast(collection as varchar)) as collection_path,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'probes') }}
    qualify row_number() over (partition by eid, probe order by _loaded_at desc) = 1
)

select *
from deduplicated
