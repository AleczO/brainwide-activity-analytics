# Data sources and APIs – brainwide-activity-analytics

As of: 2026-12-06

## IBL Brain-Wide Map (2025 release) – primary source

Data are accessed via the ONE API from the IBL public server (ALF file formats: `.npy` NumPy arrays for spikes, unit features and channel-to-region mappings; `.pqt` Parquet tables for trials and cluster metrics; `.csv` for unit UUIDs; JSON/REST for session metadata). Spike sorting: `pykilosort`, pinned revision `2024-05-06`. Data license: CC-BY 4.0; IBL software: MIT.

| Resource | Purpose |
| --- | --- |
| [IBL data page](https://www.internationalbrainlab.com/data) | Entry point: documentation, ONE and NWB tutorials, example analyses |
| [ONE – quick start](https://docs.internationalbrainlab.org/notebooks_external/one_quickstart.html) | API installation and server connection |
| [Data download guide](https://docs.internationalbrainlab.org/notebooks_external/data_download.html) | Searching sessions, loading spikes, clusters and metadata |
| [Electrophysiology Data Explorer](https://viz.internationalbrainlab.org) | Browsing sessions, probes and neurons in the browser |
| [IBL Brain-Wide Map on AWS](https://registry.opendata.aws/ibl-brain-wide-map) | Public S3 bucket, no AWS account required |
| [Issue reporting (GitHub iblenv)](https://github.com/int-brain-lab/iblenv) | Bugs and data questions; alternatively Neurostars with the ibl tag |

**Citation:** International Brain Laboratory et al. (2025). A brain-wide map of neural activity during complex behaviour. *Nature*, 645(8079), 177–191. <https://doi.org/10.1038/s41586-025-09235-0> ([open access version in the CSHL repository](https://repository.cshl.edu/id/eprint/41978/))

## Blue Brain Cell Atlas – secondary source

Densities and counts of cell types in 737 regions of the Allen atlas, downloaded as a per-region `.csv` table. Role in the project: contextual attributes of the brain region dimension, joined with IBL via Allen CCF region acronyms. License: open scientific access / CC BY 4.0 (EPFL).

| Resource | Purpose |
| --- | --- |
| [Blue Brain Cell Atlas – project overview](https://portal.bluebrain.epfl.ch/resources/models/cell-atlas/) | Description of the resource and data scope |
| [Cell Atlas – application and downloads](https://bbp.epfl.ch/nexus/cell-atlas) | Browsing regions and downloading data |
| [Entry in the Allen Brain Map catalog](https://brain-map.org/support/community-tools/blue-brain-cell-atlas) | Short description of the resource and its relation to the Allen atlas |

**Citation:** Erö, C., Gewaltig, M.-O., Keller, D., & Markram, H. (2018). A Cell Atlas for the Mouse Brain. *Frontiers in Neuroinformatics*, 12, 84. <https://doi.org/10.3389/fninf.2018.00084>

## Tools and APIs

| Tool | Installation | Documentation |
| --- | --- | --- |
| ONE (IBL API) | `pip install ONE-api` | [ONE – quick start](https://docs.internationalbrainlab.org/notebooks_external/one_quickstart.html) |
| IBL Atlas (Allen/Beryl/Cosmos mapping) | `pip install iblatlas` | [IBL Atlas docs](https://int-brain-lab.github.io/iblenv/) |
| Dagster (orchestration) | `pip install dagster dagster-webserver` | [docs.dagster.io](https://docs.dagster.io) |
| dbt + DuckDB adapter (transformations, data quality tests) | `pip install dbt-duckdb` | [docs.getdbt.com](https://docs.getdbt.com) |
| Dagster integrations | `pip install dagster-dbt dagster-duckdb` | [docs.dagster.io](https://docs.dagster.io) |
| DuckDB (columnar warehouse) | `pip install duckdb` | [duckdb.org](https://duckdb.org) |
| Streamlit (presentation layer) | `pip install streamlit` | [docs.streamlit.io](https://docs.streamlit.io) |

Dagster runs locally with `dagster dev` (UI at http://localhost:3000).

## Related literature and licenses

- [Brain-wide organization of intrinsic timescales at single-neuron resolution](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12407892/) – study of intrinsic timescales using IBL data.

| Source | License |
| --- | --- |
| IBL – data | CC-BY 4.0 |
| IBL – software | MIT |
| Blue Brain Cell Atlas | CC BY 4.0 (EPFL) |
| Project code | MIT |
