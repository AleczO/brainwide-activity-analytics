-- Cleansed and standardized spike-sorted units.
-- Keeps all units (for quality/representativeness reporting) and exposes
-- explicit quality and region-assignment flags for downstream Gold filtering.

with deduplicated as (
    select
        cast(uuid as varchar) as unit_id,
        cast(eid as varchar) as session_id,
        trim(cast(probe as varchar)) as probe_name,
        cast(eid as varchar) || '_' || trim(cast(probe as varchar)) as probe_id,
        trim(cast(revision as varchar)) as spike_sorting_revision,
        cast(cluster_id as integer) as cluster_id,
        cast(channel as integer) as channel,
        case when isnan(depth_um) then null else cast(depth_um as double) end as depth_um,
        case when isnan(amp) then null else amp end as amplitude,
        case when isnan(peak_to_trough) then null else peak_to_trough end as peak_to_trough,
        case when isnan(firing_rate) then null else firing_rate end as firing_rate_hz,
        case when isnan(spike_count) then null else cast(spike_count as bigint) end as total_spike_count,
        case when isnan(presence_ratio) then null else presence_ratio end as presence_ratio,
        case when isnan(drift) then null else drift end as drift,
        case when isnan(missed_spikes_est) then null else missed_spikes_est end as missed_spikes_est,
        case when isnan(min_contamination) then null else min_contamination end as min_contamination,
        case when isnan(slidingRP_viol) then null else slidingRP_viol end as sliding_rp_viol,
        case when isnan(label) then null else round(label, 4) end as quality_label,
        trim(cast(ks2_label as varchar)) as ks2_label,
        cast(region_id as bigint) as region_id,
        trim(cast(acronym as varchar)) as region_acronym,
        trim(cast(beryl as varchar)) as beryl_acronym,
        trim(cast(cosmos as varchar)) as cosmos_acronym,
        trim(cast(region_source as varchar)) as region_source,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'units') }}
    qualify row_number() over (partition by uuid order by _loaded_at desc) = 1
)

select
    *,
    (quality_label = 1.0) as is_good_unit,
    (
        region_acronym is null
        or lower(region_acronym) in ('root', 'void')
        or lower(coalesce(beryl_acronym, 'void')) in ('root', 'void')
    ) as is_unassigned_region
from deduplicated
