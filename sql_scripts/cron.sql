select cron.schedule(
	'agg_minute',
	'* * * * *',
	$$call analytics.aggregate_traffic_minute()$$
);

select cron.schedule(
	'agg_halfhour',
	'0,30 * * * *',
	$$call analytics.agg_traffic_halfhour()$$
);

select cron.schedule(
	'agg_week',
	'5 0 * * *',
	$$call analytics.agg_traffic_week()$$
);

select cron.schedule(
	'agg_direction',
	'* * * * *',
	$$call analytics.agg_traffic_direction()$$
);

select cron.schedule(
	'agg_travel_time',
	'* * * * *',
	$$call analytics.agg_traffic_travel_time()$$
);