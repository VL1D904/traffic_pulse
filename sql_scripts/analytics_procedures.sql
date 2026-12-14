create or replace procedure analytics.aggregate_traffic_minute()
language plpgsql
as $$
declare
    v_target_minute timestamptz := date_trunc('minute', now() - interval '1 minute');
begin
    insert into analytics.traffic_minute_aggregates (
        traffic_time,
        avg_speed,
        max_speed,
        min_speed,
        avg_trajectory_length,
        max_trajectory_length,
        min_trajectory_length,
        track_count,
        class_id,
        video_id
    )
    select 
        date_trunc('minute', last_seen),
        coalesce(avg(sum_speed_norm / nullif(trajectory_length_norm, 0)), 0),
        max(max_speed_norm),
        min(min_speed_norm),
        avg(trajectory_length_norm),
        max(trajectory_length_norm),
        min(trajectory_length_norm),
        count(distinct track_id),
        class_id,
        video_id
    from core.tracks
    where last_seen >= v_target_minute 
      and last_seen < v_target_minute + interval '1 minute'
    group by video_id, class_id, date_trunc('minute', last_seen)
    on conflict (video_id, class_id, traffic_time) do update set
        avg_speed = excluded.avg_speed,
        max_speed = excluded.max_speed,
        min_speed = excluded.min_speed,
        avg_trajectory_length = excluded.avg_trajectory_length,
        max_trajectory_length = excluded.max_trajectory_length,
        min_trajectory_length = excluded.min_trajectory_length,
        track_count = excluded.track_count;
end;
$$;

create or replace procedure analytics.agg_traffic_halfhour()
language plpgsql
as $$
declare
    v_now timestamptz := now() - interval '30 minutes';
    v_start timestamptz := date_trunc('hour', v_now) + floor(extract(minute from v_now) / 30) * interval '30 minutes';
begin
    insert into analytics.traffic_halfhour_aggregates (
        traffic_time,
        avg_speed,
        max_speed,
        min_speed,
        avg_trajectory_length,
        max_trajectory_length,
        min_trajectory_length,
        track_count,
        class_id,
        video_id
    )
    select 
        date_trunc('hour', last_seen) + floor(extract(minute from last_seen) / 30) * interval '30 minutes' as traffic_time,
        coalesce(avg(sum_speed_norm / nullif(trajectory_length_norm, 0)), 0),
        max(max_speed_norm),
        min(min_speed_norm),
        avg(trajectory_length_norm),
        max(trajectory_length_norm),
        min(trajectory_length_norm),
        count(distinct track_id),
        class_id,
        video_id
    from core.tracks
    where last_seen >= v_start 
      and last_seen < v_start + interval '30 minutes'
    group by video_id, class_id, traffic_time
    on conflict (video_id, class_id, traffic_time) do update set
        avg_speed = excluded.avg_speed,
        max_speed = excluded.max_speed,
        min_speed = excluded.min_speed,
        avg_trajectory_length = excluded.avg_trajectory_length,
        max_trajectory_length = excluded.max_trajectory_length,
        min_trajectory_length = excluded.min_trajectory_length,
        track_count = excluded.track_count;
end;
$$;

create or replace procedure analytics.agg_traffic_week()
language plpgsql
as $$
declare
    v_target_date date := (now() - interval '1 day')::date;
begin
    insert into analytics.traffic_week_aggregates (
        traffic_time,
        date_name,
        avg_speed,
        max_speed,
        min_speed,
        avg_trajectory_length,
        max_trajectory_length,
        min_trajectory_length,
        track_count,
        class_id,
        video_id
    )
    select 
        last_seen::date as traffic_date,
        to_char(last_seen::date, 'FMDay') as day_name,
        coalesce(avg(sum_speed_norm / nullif(trajectory_length_norm, 0)), 0),
        max(max_speed_norm),
        min(min_speed_norm),
        avg(trajectory_length_norm),
        max(trajectory_length_norm),
        min(trajectory_length_norm),
        count(distinct track_id),
        class_id,
        video_id
    from core.tracks
    where last_seen >= v_target_date::timestamptz
      and last_seen < (v_target_date + interval '1 day')::timestamptz
    group by video_id, class_id, last_seen::date
    on conflict (video_id, class_id, traffic_time) do update set
        date_name = excluded.date_name,
        avg_speed = excluded.avg_speed,
        max_speed = excluded.max_speed,
        min_speed = excluded.min_speed,
        avg_trajectory_length = excluded.avg_trajectory_length,
        max_trajectory_length = excluded.max_trajectory_length,
        min_trajectory_length = excluded.min_trajectory_length,
        track_count = excluded.track_count;
end;
$$;

create or replace procedure analytics.agg_traffic_direction()
language plpgsql
as $$
declare
    v_start timestamptz := date_trunc('minute', now() - interval '1 minute');
begin
    with normalized_tracks as (
        select
            video_id,
            class_id,
            date_trunc('minute', last_seen) as traffic_time,
            sum_speed_norm,
            trajectory_length_norm,
            floor(mod((degrees(direction_rad) + 382.5)::numeric, 360) / 45)::int as sector_idx
        from core.tracks
        where last_seen >= v_start
          and last_seen < v_start + interval '1 minute'
          and direction_rad is not null
          and trajectory_length_norm > 0
    )
    insert into analytics.traffic_direction_stats (
        traffic_time,
        direction,
        class_id,
        video_id,
        avg_speed
    )
    select
        traffic_time,
        (case sector_idx
            when 0 then 'east'
            when 1 then 'south-east'
            when 2 then 'sourth'
            when 3 then 'sourth-west'
            when 4 then 'west'
            when 5 then 'north-west'
            when 6 then 'north'
            when 7 then 'north-east'
        end)::analytics.direction_sectors as direction,
        class_id,
        video_id,
        coalesce(avg(sum_speed_norm / nullif(trajectory_length_norm, 0)), 0) as avg_speed
    from normalized_tracks
    group by video_id, class_id, sector_idx, traffic_time
    on conflict (video_id, class_id, direction, traffic_time) do update set
        avg_speed = excluded.avg_speed;
end;
$$;

create or replace procedure analytics.agg_traffic_travel_time()
language plpgsql
as $$
declare
    v_start timestamptz := date_trunc('minute', now() - interval '1 minute');
begin
    insert into analytics.traffic_travel_time (
        traffic_time,
        video_id,
        class_id,
        avg_travel_time,
        median_travel_time
    )
    select
        date_trunc('minute', last_seen) as traffic_time,
        video_id,
        class_id,
        avg(duration_seconds) as avg_travel_time,
        percentile_cont(0.5) within group (order by duration_seconds) as median_travel_time
    from core.tracks
    where last_seen >= v_start 
      and last_seen < v_start + interval '1 minute'
    group by video_id, class_id, date_trunc('minute', last_seen)
    on conflict (video_id, class_id, traffic_time) do update set
        avg_travel_time = excluded.avg_travel_time,
        median_travel_time = excluded.median_travel_time;
end;
$$;
