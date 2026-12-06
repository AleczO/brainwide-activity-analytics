-- Cleansed and standardized behavioral trials.
-- Normalizes IEEE NaN to SQL NULL, derives unified stimulus side/contrast
-- and human-readable labels, and routes consistency violations to quarantine_trials.

with raw_normalized as (
    select
        cast(eid as varchar) as session_id,
        cast(trial_id as integer) as trial_id,
        cast(eid as varchar) || '_' || cast(trial_id as varchar) as trial_key,
        case when isnan(interval_start) then null else interval_start end as interval_start,
        case when isnan(interval_end) then null else interval_end end as interval_end,
        case when isnan(trial_duration) then null else trial_duration end as trial_duration,
        case when isnan(quiescencePeriod) then null else quiescencePeriod end as quiescence_period,
        case when isnan(stimOn_times) then null else stimOn_times end as stim_on_time,
        case when isnan(goCue_times) then null else goCue_times end as go_cue_time,
        case when isnan(firstMovement_times) then null else firstMovement_times end as first_movement_time,
        case when isnan(response_times) then null else response_times end as response_time,
        case when isnan(feedback_times) then null else feedback_times end as feedback_time,
        case when isnan(stimOff_times) then null else stimOff_times end as stim_off_time,
        case when isnan(reaction_time) then null else reaction_time end as reaction_time,
        case when isnan(contrastLeft) then null else contrastLeft end as contrast_left,
        case when isnan(contrastRight) then null else contrastRight end as contrast_right,
        case when isnan(probabilityLeft) then null else probabilityLeft end as probability_left,
        case when isnan(choice) then null else cast(choice as integer) end as choice_code,
        case when isnan(feedbackType) then null else cast(feedbackType as integer) end as feedback_code,
        case when isnan(rewardVolume) then null else rewardVolume end as reward_volume_ul,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'trials') }}
    qualify row_number() over (partition by eid, trial_id order by _loaded_at desc) = 1
),

standardized as (
    select
        trial_key,
        session_id,
        trial_id,
        interval_start,
        interval_end,
        trial_duration,
        quiescence_period,
        stim_on_time,
        go_cue_time,
        first_movement_time,
        response_time,
        feedback_time,
        stim_off_time,
        reaction_time,
        case
            when contrast_left is not null and contrast_right is null then 'left'
            when contrast_right is not null and contrast_left is null then 'right'
            else 'invalid'
        end as stim_side,
        coalesce(contrast_left, contrast_right) as contrast,
        probability_left,
        case
            when probability_left = 0.5 then '50_50'
            when probability_left = 0.8 then '80_20_left'
            when probability_left = 0.2 then '20_80_right'
            else 'other'
        end as block_type,
        choice_code,
        case choice_code
            when -1 then 'right'
            when 1 then 'left'
            when 0 then 'no_go'
            else 'unknown'
        end as choice_label,
        feedback_code,
        case feedback_code
            when 1 then 'correct'
            when -1 then 'incorrect'
            else 'unknown'
        end as outcome,
        reward_volume_ul,
        (first_movement_time is null) as is_missing_movement,
        (first_movement_time is not null and stim_on_time is not null and first_movement_time < stim_on_time) as is_early_movement,
        _loaded_at,
        _run_id
    from raw_normalized
)

select *
from standardized
where stim_side in ('left', 'right')
  and trial_duration > 0
  and choice_code in (-1, 0, 1)
  and feedback_code in (-1, 1)
  and probability_left in (0.2, 0.5, 0.8)
  and contrast in (0.0, 0.0625, 0.125, 0.25, 1.0)
  and (stim_on_time is null or response_time is null or stim_on_time <= response_time)
  and (first_movement_time is null or response_time is null or first_movement_time <= response_time)
  and (response_time is null or feedback_time is null or response_time <= feedback_time)
  and (feedback_time is null or stim_off_time is null or feedback_time <= stim_off_time)
