set search_path = analytics;

create table if not exists traffic_minute_aggregates (
	traffic_time timestamp not null,
	avg_speed float not null,
	max_speed float not null,
	min_speed float not null,
	avg_trajectory_length float not null,
	max_trajectory_length float not null,
	min_trajectory_length float not null,
	track_count int not null,
	class_id int not null,
	video_id int not null,
	primary key (video_id, class_id, traffic_time)
) partition by range(traffic_time);

create table if not exists traffic_halfhour_aggregates (
	traffic_time timestamp not null,
	avg_speed float not null,
	max_speed float not null,
	min_speed float not null,
	avg_trajectory_length float not null,
	max_trajectory_length float not null,
	min_trajectory_length float not null,
	track_count int not null,
	class_id int not null,
	video_id int not null,
	primary key (video_id, class_id, traffic_time)
) partition by range(traffic_time);

create table if not exists traffic_week_aggregates (
	traffic_time date not null,
	date_name text not null,
	avg_speed float not null,
	max_speed float not null,
	min_speed float not null,
	avg_trajectory_length float not null,
	max_trajectory_length float not null,
	min_trajectory_length float not null,
	track_count int not null,
	class_id int not null,
	video_id int not null,
	primary key (video_id, class_id, traffic_time)
) partition by range(traffic_time);

create type direction_sectors as enum (
	'north',
	'north-east',
	'east',
	'south-east',
	'sourth',
	'sourth-west',
	'west',
	'north-west'
);

create table if not exists traffic_direction_stats (
	traffic_time timestamp not null,
	direction direction_sectors default null,
	class_id int not null,
	video_id int not null,
	avg_speed float not null,
	primary key (video_id, class_id, direction, traffic_time)
) partition by range(traffic_time);

create table if not exists traffic_travel_time (
	traffic_time timestamp not null,
	video_id int not null,
    class_id int not null,
    avg_travel_time float not null,
    median_travel_time float not null,
	primary key (video_id, class_id, traffic_time)
) partition by range(traffic_time);

select partman.create_parent(
	p_parent_table := 'analytics.traffic_minute_aggregates',
	p_control := 'traffic_time',
	p_interval := '1 week',
	p_premake := 4,
	p_default_table := true,
	p_automatic_maintenance := 'on',
	p_jobmon := true
);

select partman.create_parent(
	p_parent_table := 'analytics.traffic_halfhour_aggregates',
	p_control := 'traffic_time',
	p_interval := '1 week',
	p_premake := 4,
	p_default_table := true,
	p_automatic_maintenance := 'on',
	p_jobmon := true
);

select partman.create_parent(
	p_parent_table := 'analytics.traffic_week_aggregates',
	p_control := 'traffic_time',
	p_interval := '1 week',
	p_premake := 4,
	p_default_table := true,
	p_automatic_maintenance := 'on',
	p_jobmon := true
);

select partman.create_parent(
	p_parent_table := 'analytics.traffic_direction_stats',
	p_control := 'traffic_time',
	p_interval := '1 week',
	p_premake := 4,
	p_default_table := true,
	p_automatic_maintenance := 'on',
	p_jobmon := true
);

select partman.create_parent(
	p_parent_table := 'analytics.traffic_travel_time',
	p_control := 'traffic_time',
	p_interval := '1 week',
	p_premake := 4,
	p_default_table := true,
	p_automatic_maintenance := 'on',
	p_jobmon := true
);

