-- Master data / conformed lookup table of Allen CCF brain regions
-- observed in IBL, enriched with Blue Brain Cell Atlas cell densities and counts.

with distinct_regions as (
    select
        cast(region_id as bigint) as region_id,
        trim(cast(acronym as varchar)) as region_acronym,
        trim(cast(region_name as varchar)) as region_name,
        lower(trim(cast(region_name as varchar))) as region_name_key,
        cast(region_level as integer) as region_level,
        case when isnan(region_parent_id) then null else cast(region_parent_id as bigint) end as region_parent_id,
        trim(cast(beryl as varchar)) as beryl_acronym,
        trim(cast(cosmos as varchar)) as cosmos_acronym,
        _loaded_at
    from {{ source('bronze', 'units') }}
    where region_id is not null
    qualify row_number() over (partition by region_id order by _loaded_at desc) = 1
),

atlas as (
    select * from {{ ref('silver_cell_atlas') }}
)

select
    r.region_id,
    r.region_acronym,
    r.region_name,
    r.region_level,
    r.region_parent_id,
    r.beryl_acronym,
    r.cosmos_acronym,
    (lower(r.region_acronym) in ('root', 'void')) as is_unassigned_region,
    (a.region_name_key is not null) as has_cell_atlas_match,
    a.cells_count,
    a.neurons_count,
    a.glia_count,
    a.excitatory_count,
    a.inhibitory_count,
    a.cells_density_mm3,
    a.neurons_density_mm3,
    a.excitatory_density_mm3,
    a.inhibitory_density_mm3,
    a.inhibitory_neuron_share
from distinct_regions r
left join atlas a
    on r.region_name_key = a.region_name_key
