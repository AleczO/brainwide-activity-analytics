-- Master data / conformed lookup table of Allen CCF brain regions
-- observed in the dataset, with Beryl and Cosmos parcellations.

with distinct_regions as (
    select
        cast(region_id as bigint) as region_id,
        trim(cast(acronym as varchar)) as region_acronym,
        trim(cast(region_name as varchar)) as region_name,
        cast(region_level as integer) as region_level,
        case when isnan(region_parent_id) then null else cast(region_parent_id as bigint) end as region_parent_id,
        trim(cast(beryl as varchar)) as beryl_acronym,
        trim(cast(cosmos as varchar)) as cosmos_acronym,
        _loaded_at
    from {{ source('bronze', 'units') }}
    where region_id is not null
    qualify row_number() over (partition by region_id order by _loaded_at desc) = 1
)

select
    region_id,
    region_acronym,
    region_name,
    region_level,
    region_parent_id,
    beryl_acronym,
    cosmos_acronym,
    (lower(region_acronym) in ('root', 'void')) as is_unassigned_region
from distinct_regions
