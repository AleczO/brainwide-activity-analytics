# Data quality report – IBL Brain-Wide Map

Generated: 2026-12-06T14:40:53

## 1. Release catalog (all sessions in the local index)

- **sessions**: 480
- **labs**: 12
- **subjects**: 143
- **probes**: 699
- **date_min**: 2019-11-26
- **date_max**: 2023-10-20
- **total_size_tb**: 42.72


### Missing assets and flags

| check | count | of | pct |
| --- | --- | --- | --- |
| sessions without trials table | 21 | 480 | 4.38 |
| sessions without spike-sorted probe | 21 | 480 | 4.38 |
| sessions with CRITICAL-QC datasets | 62 | 480 | 12.9 |
| sessions with files flagged as missing | 0 | 480 | 0 |
| probes without clusters.metrics | 0 | 699 | 0 |
| probes without spikes | 0 | 699 | 0 |
| probes without electrodeSites (no histology) | 0 | 699 | 0 |
| probes with >1 spike-sorting revision | 109 | 699 | 15.6 |


### Spike-sorting revision used (latest per probe)

| revision | probes |
| --- | --- |
| 2024-05-06 | 699 |


### Sessions per lab

| lab | sessions | subjects | probes | no_trials |
| --- | --- | --- | --- | --- |
| hausserlab | 62 | 11 | 65 | 0 |
| churchlandlab_ucla | 52 | 23 | 51 | 11 |
| danlab | 47 | 9 | 70 | 1 |
| mainenlab | 45 | 19 | 66 | 1 |
| angelakilab | 44 | 13 | 73 | 3 |
| cortexlab | 42 | 17 | 77 | 0 |
| churchlandlab | 38 | 11 | 60 | 2 |
| zadorlab | 38 | 8 | 66 | 1 |
| wittenlab | 38 | 10 | 51 | 1 |
| steinmetzlab | 32 | 10 | 49 | 1 |
| mrsicflogellab | 25 | 7 | 44 | 0 |
| hoferlab | 17 | 5 | 27 | 0 |


## 2. Download

| kind | status | items |
| --- | --- | --- |
| clusters | ok | 19 |
| spikes | ok | 1 |
| trials | ok | 13 |


## 3. Trials (downloaded sessions)

- **sessions**: 13
- **trials**: 8241


NaN in `contrastLeft`/`contrastRight` is expected (stimulus on the other side). `firstMovement` before `stimOn` is valid behaviour (early movement) and is not checked.


### Consistency checks

| check | count | of | pct | sessions_affected | sessions |
| --- | --- | --- | --- | --- | --- |
| missing_firstMovement | 89 | 8241 | 1.08 | 12 | 13 |
| missing_any_event | 89 | 8241 | 1.08 | 12 | 13 |
| contrast_both_nan | 0 | 8241 | 0 | 0 | 13 |
| contrast_both_set | 0 | 8241 | 0 | 0 | 13 |
| contrast_out_of_domain | 0 | 8241 | 0 | 0 | 13 |
| choice_out_of_domain | 0 | 8241 | 0 | 0 | 13 |
| feedbackType_out_of_domain | 0 | 8241 | 0 | 0 | 13 |
| probabilityLeft_out_of_domain | 0 | 8241 | 0 | 0 | 13 |
| reward_feedback_mismatch | 0 | 8241 | 0 | 0 | 13 |
| no_go_but_correct | 0 | 8241 | 0 | 0 | 13 |
| order_stimOn>response | 0 | 8241 | 0 | 0 | 13 |
| order_firstMovement>response | 0 | 8241 | 0 | 0 | 13 |
| order_response>feedback | 1 | 8241 | 0.01 | 1 | 13 |
| order_feedback>stimOff | 0 | 8241 | 0 | 0 | 13 |
| stimOn_before_trigger | 0 | 8241 | 0 | 0 | 13 |
| goCue_before_trigger | 0 | 8241 | 0 | 0 | 13 |
| stimOff_before_trigger | 0 | 8241 | 0 | 0 | 13 |
| event_outside_interval | 0 | 8241 | 0 | 0 | 13 |
| overlaps_next_trial | 0 | 8241 | 0 | 0 | 13 |
| non_positive_duration | 0 | 8241 | 0 | 0 | 13 |
| duplicate_trial_id | 0 | 8241 | 0 | 0 | 13 |


### Column profile

| column | dtype | n | missing | missing_pct | unique | inf | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| goCueTrigger_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 9.44 |  |  |  | 5.76e+03 |
| quiescencePeriod | float64 | 8241 | 0 | 0 | 3795 | 0 | 0.528 | 0.0839 | 0.4 | 0.455 | 0.519 | 0.596 | 0.7 |
| stimOffTrigger_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 10.8 |  |  |  | 5.8e+03 |
| stimOff_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 10.8 |  |  |  | 5.8e+03 |
| stimOnTrigger_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 9.34 |  |  |  | 5.76e+03 |
| goCue_times | float64 | 8241 | 22 | 0.27 | 8219 | 0 |  |  | 9.44 |  |  |  | 5.76e+03 |
| response_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 9.76 |  |  |  | 5.8e+03 |
| choice | float64 | 8241 | 0 | 0 | 3 | 0 | 0.00231 | 0.996 | -1 | -1 | 0 | 1 | 1 |
| stimOn_times | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 9.53 |  |  |  | 5.76e+03 |
| contrastLeft | float64 | 8241 | 4149 | 50.4 | 5 | 0 | 0.321 | 0.37 | 0 | 0.0625 | 0.125 | 0.25 | 1 |
| contrastRight | float64 | 8241 | 4092 | 49.6 | 5 | 0 | 0.314 | 0.372 | 0 | 0.0625 | 0.125 | 0.25 | 1 |
| probabilityLeft | float64 | 8241 | 0 | 0 | 3 | 0 | 0.494 | 0.278 | 0.2 | 0.2 | 0.5 | 0.8 | 0.8 |
| feedback_times | float64 | 8241 | 2 | 0.02 | 8239 | 0 |  |  | 9.76 |  |  |  | 5.8e+03 |
| feedbackType | float64 | 8241 | 0 | 0 | 2 | 0 | 0.614 | 0.789 | -1 | 1 | 1 | 1 | 1 |
| rewardVolume | float64 | 8241 | 0 | 0 | 2 | 0 | 1.21 | 0.592 | 0 | 1.5 | 1.5 | 1.5 | 1.5 |
| firstMovement_times | float64 | 8241 | 89 | 1.08 | 8152 | 0 |  |  | 9.58 |  |  |  | 5.8e+03 |
| interval_start | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 8.71 |  |  |  | 5.76e+03 |
| interval_end | float64 | 8241 | 0 | 0 | 8241 | 0 |  |  | 11.3 |  |  |  | 5.8e+03 |
| trial_duration | float64 | 8241 | 0 | 0 | 8240 | 0 | 4.96 | 7.4 | 2.11 | 2.53 | 3.08 | 4.21 | 67.5 |


### Categorical fields

| field | value | trials | pct |
| --- | --- | --- | --- |
| choice | -1.0 | 4074 | 49.4 |
| choice | 0.0 | 74 | 0.9 |
| choice | 1.0 | 4093 | 49.7 |
| feedbackType | -1.0 | 1589 | 19.3 |
| feedbackType | 1.0 | 6652 | 80.7 |
| probabilityLeft | 0.2 | 3621 | 43.9 |
| probabilityLeft | 0.5 | 1170 | 14.2 |
| probabilityLeft | 0.8 | 3450 | 41.9 |
| contrast | 0.0 | 974 | 11.8 |
| contrast | 0.0625 | 1809 | 21.9 |
| contrast | 0.125 | 1776 | 21.6 |
| contrast | 0.25 | 1866 | 22.6 |
| contrast | 1.0 | 1816 | 22 |
| rewardVolume | 0.0 | 1589 | 19.3 |
| rewardVolume | 1.5 | 6652 | 80.7 |


### Per session (% of trials flagged)

| eid | lab | subject | n_trials | missing_firstMovement_pct | missing_any_event_pct | order_stimOn>response_pct | order_firstMovement>response_pct | order_response>feedback_pct | order_feedback>stimOff_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3f859b5c-e73a-4044-b49e-34bb81e96715 | cortexlab | KS094 | 490 | 0.2 | 0.2 | 0 | 0 | 0 | 0 |
| 46794e05-3f6a-4d35-afb3-9165091a5a74 | churchlandlab | CSHL045 | 807 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5b49aca6-a6f4-4075-931a-617ad64c219c | steinmetzlab | NR_0020 | 773 | 0.26 | 0.26 | 0 | 0 | 0 | 0 |
| 72cb5550-43b4-4ef0-add5-e4adfdfb5e02 | mainenlab | ZFM-02369 | 733 | 0.68 | 0.68 | 0 | 0 | 0 | 0 |
| 75b6b132-d998-4fba-8482-961418ac957d | mrsicflogellab | SWC_053 | 471 | 2.97 | 2.97 | 0 | 0 | 0 | 0 |
| 7bee9f09-a238-42cf-b499-f51f765c6ded | danlab | DY_011 | 449 | 5.57 | 5.57 | 0 | 0 | 0.22 | 0 |
| 88d24c31-52e4-49cc-9f32-6adbeb9eba87 | hoferlab | SWC_043 | 547 | 0.18 | 0.18 | 0 | 0 | 0 | 0 |
| 91bac580-76ed-41ab-ac07-89051f8d7f6e | churchlandlab_ucla | UCLA044 | 699 | 0.29 | 0.29 | 0 | 0 | 0 | 0 |
| a405053a-eb13-4aa4-850c-5a337e5dc7fd | angelakilab | NYU-48 | 615 | 1.14 | 1.14 | 0 | 0 | 0 | 0 |
| a82800ce-f4e3-4464-9b80-4c3d6fade333 | zadorlab | CSH_ZAD_022 | 672 | 0.15 | 0.15 | 0 | 0 | 0 | 0 |
| a9138924-4395-4981-83d1-530f6ff7c8fc | wittenlab | ibl_witten_26 | 884 | 0.79 | 0.79 | 0 | 0 | 0 | 0 |
| c16d3557-b2c1-4545-93d0-112ac0915d93 | hausserlab | PL030 | 532 | 0.19 | 0.19 | 0 | 0 | 0 | 0 |
| ebce500b-c530-47de-8cb1-963c552703ea | churchlandlab_ucla | MFD_09 | 569 | 4.04 | 4.04 | 0 | 0 | 0 | 0 |


## 4. Units / clusters (downloaded probes)

- **probes**: 19
- **units**: 18802
- **good_units**: 2521


### Consistency checks

| check | count | of | pct | sessions_affected | sessions |
| --- | --- | --- | --- | --- | --- |
| any_metric_nan | 665 | 18802 | 3.54 | 13 | 13 |
| label_missing | 0 | 18802 | 0 | 0 | 13 |
| region_missing | 0 | 18802 | 0 | 0 | 13 |
| region_root_or_void | 712 | 18802 | 3.79 | 7 | 13 |
| depth_out_of_range | 0 | 18802 | 0 | 0 | 13 |
| duplicate_uuid | 0 | 18802 | 0 | 0 | 13 |


### Quality label (`label` = fraction of IBL metrics passed)

| label | units | pct |
| --- | --- | --- |
| 0.0 | 3865 | 20.6 |
| 0.333 | 6978 | 37.1 |
| 0.667 | 5438 | 28.9 |
| 1.0 | 2521 | 13.4 |


### Per probe

| eid | lab | subject | probe | revision | region_source | n_units | n_regions | n_good | good_pct | region_missing_pct | region_root_or_void_pct | any_metric_nan_pct | depth_out_of_range_pct | duplicate_uuid_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3f859b5c-e73a-4044-b49e-34bb81e96715 | cortexlab | KS094 | probe00 | 2024-05-06 | electrodeSites | 864 | 14 | 109 | 12.6 | 0 | 0 | 3.24 | 0 | 0 |
| 3f859b5c-e73a-4044-b49e-34bb81e96715 | cortexlab | KS094 | probe01 | 2024-05-06 | electrodeSites | 996 | 16 | 164 | 16.5 | 0 | 0.1 | 2.91 | 0 | 0 |
| 46794e05-3f6a-4d35-afb3-9165091a5a74 | churchlandlab | CSHL045 | probe01 | 2024-05-06 | electrodeSites | 1324 | 14 | 131 | 9.9 | 0 | 0 | 7.1 | 0 | 0 |
| 5b49aca6-a6f4-4075-931a-617ad64c219c | steinmetzlab | NR_0020 | probe01 | 2024-05-06 | electrodeSites | 736 | 10 | 49 | 6.7 | 0 | 0 | 5.3 | 0 | 0 |
| 72cb5550-43b4-4ef0-add5-e4adfdfb5e02 | mainenlab | ZFM-02369 | probe00 | 2024-05-06 | electrodeSites | 618 | 17 | 131 | 21.2 | 0 | 0.16 | 3.72 | 0 | 0 |
| 72cb5550-43b4-4ef0-add5-e4adfdfb5e02 | mainenlab | ZFM-02369 | probe01 | 2024-05-06 | electrodeSites | 1246 | 9 | 343 | 27.5 | 0 | 2.57 | 1.85 | 0 | 0 |
| 75b6b132-d998-4fba-8482-961418ac957d | mrsicflogellab | SWC_053 | probe00 | 2024-05-06 | electrodeSites | 690 | 11 | 16 | 2.3 | 0 | 0 | 7.25 | 0 | 0 |
| 75b6b132-d998-4fba-8482-961418ac957d | mrsicflogellab | SWC_053 | probe01 | 2024-05-06 | electrodeSites | 1021 | 19 | 60 | 5.9 | 0 | 3.82 | 2.45 | 0 | 0 |
| 7bee9f09-a238-42cf-b499-f51f765c6ded | danlab | DY_011 | probe00 | 2024-05-06 | electrodeSites | 615 | 9 | 83 | 13.5 | 0 | 0 | 1.79 | 0 | 0 |
| 88d24c31-52e4-49cc-9f32-6adbeb9eba87 | hoferlab | SWC_043 | probe00 | 2024-05-06 | electrodeSites | 910 | 7 | 165 | 18.1 | 0 | 0 | 1.32 | 0 | 0 |
| 91bac580-76ed-41ab-ac07-89051f8d7f6e | churchlandlab_ucla | UCLA044 | probe00 | 2024-05-06 | electrodeSites | 981 | 20 | 78 | 8 | 0 | 0.92 | 4.89 | 0 | 0 |
| a405053a-eb13-4aa4-850c-5a337e5dc7fd | angelakilab | NYU-48 | probe00 | 2024-05-06 | electrodeSites | 748 | 8 | 20 | 2.7 | 0 | 0 | 4.81 | 0 | 0 |
| a405053a-eb13-4aa4-850c-5a337e5dc7fd | angelakilab | NYU-48 | probe01 | 2024-05-06 | electrodeSites | 1203 | 8 | 59 | 4.9 | 0 | 0 | 4.41 | 0 | 0 |
| a82800ce-f4e3-4464-9b80-4c3d6fade333 | zadorlab | CSH_ZAD_022 | probe00 | 2024-05-06 | electrodeSites | 582 | 17 | 54 | 9.3 | 0 | 0.34 | 3.09 | 0 | 0 |
| a82800ce-f4e3-4464-9b80-4c3d6fade333 | zadorlab | CSH_ZAD_022 | probe01 | 2024-05-06 | electrodeSites | 994 | 18 | 165 | 16.6 | 0 | 2.31 | 2.01 | 0 | 0 |
| a9138924-4395-4981-83d1-530f6ff7c8fc | wittenlab | ibl_witten_26 | probe00 | 2024-05-06 | electrodeSites | 1050 | 19 | 93 | 8.9 | 0 | 0 | 4.19 | 0 | 0 |
| a9138924-4395-4981-83d1-530f6ff7c8fc | wittenlab | ibl_witten_26 | probe01 | 2024-05-06 | electrodeSites | 1364 | 5 | 51 | 3.7 | 0 | 44.3 | 4.11 | 0 | 0 |
| c16d3557-b2c1-4545-93d0-112ac0915d93 | hausserlab | PL030 | probe00 | 2024-05-06 | electrodeSites | 1303 | 7 | 459 | 35.2 | 0 | 0 | 1.92 | 0 | 0 |
| ebce500b-c530-47de-8cb1-963c552703ea | churchlandlab_ucla | MFD_09 | probe00 | 2024-05-06 | electrodeSites | 1557 | 16 | 291 | 18.7 | 0 | 0.06 | 1.99 | 0 | 0 |


### Metric profile

| column | dtype | n | missing | missing_pct | unique | inf | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| channel | int64 | 18802 | 0 | 0 | 384 | 0 |  |  | 0 |  |  |  | 383 |
| depth_um | float32 | 18802 | 0 | 0 | 192 | 0 | 1.85e+03 | 1.14e+03 | 20 | 820 | 1.82e+03 | 2.84e+03 | 3.84e+03 |
| amp | float64 | 18802 | 0 | 0 | 18802 | 0 | 0.000154 | 0.00097 | 2.49e-06 | 3.86e-05 | 6.99e-05 | 0.000118 | 0.0732 |
| peak_to_trough | float64 | 18802 | 0 | 0 | 381 | 0 | 0.136 | 0.433 | -2.1 | -0.167 | 0.2 | 0.467 | 2.57 |
| amp_max | float64 | 18802 | 0 | 0 | 18802 | 0 | 0.000355 | 0.00218 | 2.49e-06 | 9.25e-05 | 0.000161 | 0.000268 | 0.129 |
| amp_min | float64 | 18802 | 0 | 0 | 18802 | 0 | 0.000105 | 0.000673 | 1.86e-06 | 2.88e-05 | 4.81e-05 | 7.65e-05 | 0.0604 |
| amp_median | float64 | 18802 | 0 | 0 | 18802 | 0 | 0.000149 | 0.000919 | 2.49e-06 | 3.68e-05 | 6.76e-05 | 0.000116 | 0.0698 |
| amp_std_dB | float64 | 18802 | 18 | 0.1 | 18784 | 0 | 1.52 | 0.503 | 0.0639 | 1.2 | 1.46 | 1.77 | 7.51 |
| contamination | float64 | 18802 | 0 | 0 | 15875 | 0 | 13.9 | 359 | 0 | 0.0538 | 0.25 | 0.836 | 3.38e+04 |
| contamination_alt | float64 | 18802 | 0 | 0 | 16003 | 0 | 0.781 | 3 | 0 | 0.0497 | 0.198 | 0.512 | 144 |
| drift | float64 | 18802 | 528 | 2.81 | 18257 | 0 | 5.485e+05 | 1.011e+06 | 0 | 3.06e+04 | 2.333e+05 | 6.964e+05 | 3.242e+07 |
| missed_spikes_est | float64 | 18802 | 1908 | 10.2 | 9319 | 0 | 0.279 | 0.223 | 2.42e-07 | 0.0145 | 0.336 | 0.5 | 0.5 |
| noise_cutoff | float64 | 18802 | 137 | 0.73 | 18524 | 0 | 222 | 1.58e+03 | -2.24 | 2.02 | 32.2 | 138 | 9.82e+04 |
| presence_ratio | float64 | 18802 | 0 | 0 | 4600 | 0 | 0.795 | 0.279 | 0.00139 | 0.624 | 0.976 | 0.998 | 1 |
| presence_ratio_std | float64 | 18802 | 0 | 0 | 18754 | 0 | 38.3 | 53.7 | 0.0372 | 7.33 | 23.5 | 45.6 | 1.31e+03 |
| slidingRP_viol | float64 | 18802 | 0 | 0 | 2 | 0 | 0.412 | 0.492 | 0 | 0 | 0 | 1 | 1 |
| spike_count | float64 | 18802 | 0 | 0 | 15001 | 0 | 3.46e+04 | 5.47e+04 | 1 | 3.23e+03 | 1.96e+04 | 4.67e+04 | 1.152e+06 |
| slidingRP_viol_forced | float64 | 18802 | 0 | 0 | 2 | 0 | 0.0106 | 0.103 | 0 | 0 | 0 | 0 | 1 |
| max_confidence | float64 | 18802 | 0 | 0 | 11793 | 0 | 49.4 | 45.9 | 0 | 0.116 | 41 | 100 | 100 |
| min_contamination | float64 | 18802 | 6258 | 33.3 | 69 | 0 | 10 | 9.1 | 0.5 | 2.5 | 7 | 15.5 | 34.5 |
| n_spikes_below2 | int64 | 18802 | 0 | 0 | 2789 | 0 | 756 | 4.1e+03 | 0 | 8 | 133 | 545 | 2.240e+05 |
| firing_rate | float64 | 18802 | 0 | 0 | 18324 | 0 | 6.5 | 9.6 | 0.000139 | 0.651 | 3.96 | 8.89 | 194 |
| label | float64 | 18802 | 0 | 0 | 4 | 0 |  |  | 0 |  |  |  | 1 |
| bitwise_fail | uint8 | 18802 | 0 | 0 | 8 | 0 |  |  | 0 |  |  |  | 7 |
| ks2_label | str | 18802 | 0 | 0 | 2 |  |  |  |  |  |  |  |  |
| region_id | int64 | 18802 | 0 | 0 | 141 | 0 |  |  | 0 |  |  |  | 5.895e+08 |
| acronym | str | 18802 | 0 | 0 | 141 |  |  |  |  |  |  |  |  |
| region_name | str | 18802 | 0 | 0 | 141 |  |  |  |  |  |  |  |  |
| region_level | uint16 | 18802 | 0 | 0 | 10 | 0 |  |  | 0 |  |  |  | 9 |
| region_parent_id | float64 | 18802 | 712 | 3.79 | 82 | 0 |  |  | 4 |  |  |  | 3.128e+08 |
| beryl | str | 18802 | 0 | 0 | 68 |  |  |  |  |  |  |  |  |
| cosmos | str | 18802 | 0 | 0 | 12 |  |  |  |  |  |  |  |  |


### Brain divisions (Cosmos parcellation)

| cosmos | units | good_units | probes | sessions |
| --- | --- | --- | --- | --- |
| Isocortex | 3029 | 335 | 11 | 9 |
| HPF | 2831 | 164 | 9 | 8 |
| TH | 2501 | 551 | 5 | 5 |
| CB | 2499 | 401 | 6 | 5 |
| root | 2283 | 429 | 17 | 13 |
| HB | 2002 | 280 | 5 | 4 |
| CNU | 1474 | 211 | 4 | 4 |
| void | 687 | 7 | 6 | 5 |
| MB | 687 | 57 | 4 | 3 |
| CTXsp | 368 | 47 | 3 | 3 |
| OLF | 291 | 24 | 3 | 3 |
| HY | 150 | 15 | 1 | 1 |


### Brain areas (Beryl parcellation, top 40 by number of units)

| beryl | units | good_units | probes | sessions |
| --- | --- | --- | --- | --- |
| root | 3047 | 582 | 17 | 13 |
| PO | 1423 | 276 | 3 | 3 |
| CP | 1087 | 160 | 3 | 3 |
| CA1 | 979 | 60 | 8 | 7 |
| CUL4 5 | 833 | 213 | 4 | 4 |
| void | 687 | 7 | 6 | 5 |
| CENT3 | 568 | 92 | 3 | 3 |
| CA3 | 559 | 51 | 6 | 6 |
| SSp-tr | 543 | 103 | 2 | 2 |
| DG | 500 | 16 | 6 | 5 |
| ENTm | 415 | 25 | 1 | 1 |
| MOs | 406 | 7 | 2 | 2 |
| VISl | 383 | 21 | 1 | 1 |
| ANcr2 | 377 | 26 | 1 | 1 |
| LGd | 333 | 88 | 2 | 2 |
| SUT | 306 | 17 | 1 | 1 |
| MOp | 302 | 43 | 2 | 2 |
| ENTl | 292 | 10 | 1 | 1 |
| GRN | 276 | 31 | 2 | 2 |
| PA | 257 | 38 | 2 | 2 |
| LP | 250 | 104 | 2 | 2 |
| MRN | 248 | 26 | 1 | 1 |
| PRM | 246 | 19 | 1 | 1 |
| ACB | 237 | 33 | 2 | 2 |
| NOD | 224 | 20 | 1 | 1 |
| PB | 222 | 11 | 1 | 1 |
| VISa | 212 | 29 | 3 | 3 |
| APN | 197 | 12 | 1 | 1 |
| TR | 185 | 18 | 1 | 1 |
| AUDp | 179 | 26 | 1 | 1 |
| SSs | 173 | 19 | 1 | 1 |
| LD | 173 | 43 | 1 | 1 |
| PRP | 168 | 27 | 2 | 2 |
| VCO | 166 | 45 | 1 | 1 |
| MV | 166 | 21 | 3 | 3 |
| ZI | 150 | 15 | 1 | 1 |
| VISp | 146 | 17 | 2 | 2 |
| RT | 143 | 16 | 1 | 1 |
| SSp-bfd | 138 | 3 | 1 | 1 |
| P5 | 136 | 14 | 1 | 1 |

_… 28 more rows in the CSV file_


Full Allen-level table: `tables/regions.csv`.


## 5. Spike trains (integrity)

| eid | probe | n_spikes | t_min | t_max | nan_times | negative_times | non_monotonic_times | nan_depths | depth_out_of_range | invalid_cluster_refs | clusters_without_spikes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ebce500b-c530-47de-8cb1-963c552703ea | probe00 | 80867860 | 0.001 | 7.2e+03 | 0 | 0 | 0 | 737 | 0 | 0 | 0 |
