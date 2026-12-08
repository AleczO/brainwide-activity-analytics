-- Cleansed and standardized Blue Brain Cell Atlas (Ero et al., 2018)
-- combining cell counts and densities [mm-3] per Allen CCF region name.

with counts as (
    select
        trim(cast("Regions" as varchar)) as atlas_region_name,
        lower(trim(cast("Regions" as varchar))) as region_name_key,
        cast("Cells" as bigint) as cells_count,
        cast("Neurons" as bigint) as neurons_count,
        cast("Glia" as bigint) as glia_count,
        cast("Excitatory" as bigint) as excitatory_count,
        cast("Inhibitory" as bigint) as inhibitory_count,
        cast("Modulatory" as bigint) as modulatory_count,
        cast("Astrocytes" as bigint) as astrocytes_count,
        cast("Oligodendrocytes" as bigint) as oligodendrocytes_count,
        cast("Microglia" as bigint) as microglia_count,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'cell_atlas_counts') }}
    qualify row_number() over (partition by lower(trim("Regions")) order by _loaded_at desc) = 1
),

densities as (
    select
        lower(trim(cast("Regions" as varchar))) as region_name_key,
        cast("Cells [mm-3]" as double) as cells_density_mm3,
        cast("Neurons [mm-3]" as double) as neurons_density_mm3,
        cast("Glia [mm-3]" as double) as glia_density_mm3,
        cast("Excitatory [mm-3]" as double) as excitatory_density_mm3,
        cast("Inhibitory [mm-3]" as double) as inhibitory_density_mm3,
        cast("Modulatory [mm-3]" as double) as modulatory_density_mm3,
        cast("Astrocytes [mm-3]" as double) as astrocytes_density_mm3,
        cast("Oligodendrocytes [mm-3]" as double) as oligodendrocytes_density_mm3,
        cast("Microglia [mm-3]" as double) as microglia_density_mm3
    from {{ source('bronze', 'cell_atlas_densities') }}
    qualify row_number() over (partition by lower(trim("Regions")) order by _loaded_at desc) = 1
)

select
    c.region_name_key,
    c.atlas_region_name,
    c.cells_count,
    c.neurons_count,
    c.glia_count,
    c.excitatory_count,
    c.inhibitory_count,
    c.modulatory_count,
    c.astrocytes_count,
    c.oligodendrocytes_count,
    c.microglia_count,
    round(d.cells_density_mm3, 2) as cells_density_mm3,
    round(d.neurons_density_mm3, 2) as neurons_density_mm3,
    round(d.glia_density_mm3, 2) as glia_density_mm3,
    round(d.excitatory_density_mm3, 2) as excitatory_density_mm3,
    round(d.inhibitory_density_mm3, 2) as inhibitory_density_mm3,
    round(d.modulatory_density_mm3, 2) as modulatory_density_mm3,
    round(d.astrocytes_density_mm3, 2) as astrocytes_density_mm3,
    round(d.oligodendrocytes_density_mm3, 2) as oligodendrocytes_density_mm3,
    round(d.microglia_density_mm3, 2) as microglia_density_mm3,
    round(c.inhibitory_count::double / nullif(c.neurons_count, 0), 4) as inhibitory_neuron_share,
    c._loaded_at,
    c._run_id
from counts c
left join densities d using (region_name_key)
