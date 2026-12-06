-- Fails if any unit in silver_units has a depth outside the Neuropixels 1.0 active shank (0..3840 um).
select
    unit_id,
    probe_id,
    depth_um
from {{ ref('silver_units') }}
where depth_um < 0
   or depth_um > 3840.0
