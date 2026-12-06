-- Quarantine table for behavioral trials violating domain or temporal consistency rules
-- (e.g. response_time recorded after feedback_time).

with raw_normalized as (
    select
        cast(eid as varchar) as session_id,
        cast(trial_id as integer) as trial_id,
        cast(eid as varchar) || '_' || cast(trial_id as varchar) as trial_key,
        case when isnan(trial_duration) then null else trial_duration end as trial_duration,
        case when isnan(stimOn_times) then null else stimOn_times end as stim_on_time,
        case when isnan(firstMovement_times) then null else firstMovement_times end as first_movement_time,
        case when isnan(response_times) then null else response_times end as response_time,
        case when isnan(feedback_times) then null else feedback_times end as feedback_time,
        case when isnan(stimOff_times) then null else stimOff_times end as stim_off_time,
        case when isnan(contrastLeft) then null else contrastLeft end as contrast_left,
        case when isnan(contrastRight) then null else contrastRight end as contrast_right,
        case when isnan(probabilityLeft) then null else probabilityLeft end as probability_left,
        case when isnan(choice) then null else cast(choice as integer) end as choice_code,
        case when isnan(feedbackType) then null else cast(feedbackType as integer) end as feedback_code,
        _loaded_at,
        _run_id
    from {{ source('bronze', 'trials') }}
    qualify row_number() over (partition by eid, trial_id order by _loaded_at desc) = 1
),

flagged as (
    select
        *,
        concat_ws(
            '; ',
            case when not ((contrast_left is not null and contrast_right is null) or (contrast_right is not null and contrast_left is null)) then 'invalid_contrast_pair' end,
            case when coalesce(trial_duration, 0) <= 0 then 'non_positive_duration' end,
            case when choice_code not in (-1, 0, 1) or choice_code is null then 'invalid_choice' end,
            case when feedback_code not in (-1, 1) or feedback_code is null then 'invalid_feedback' end,
            case when probability_left not in (0.2, 0.5, 0.8) or probability_left is null then 'invalid_probability_left' end,
            case when coalesce(contrast_left, contrast_right) not in (0.0, 0.0625, 0.125, 0.25, 1.0) then 'invalid_contrast_value' end,
            case when stim_on_time > response_time then 'stim_after_response' end,
            case when first_movement_time > response_time then 'movement_after_response' end,
            case when response_time > feedback_time then 'response_after_feedback' end,
            case when feedback_time > stim_off_time then 'feedback_after_stim_off' end
        ) as quarantine_reason
    from raw_normalized
)

select
    trial_key,
    session_id,
    trial_id,
    stim_on_time,
    response_time,
    feedback_time,
    stim_off_time,
    quarantine_reason,
    _loaded_at,
    _run_id
from flagged
where quarantine_reason <> ''
