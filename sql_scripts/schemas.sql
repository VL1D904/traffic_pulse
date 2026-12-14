#create schema if not exists reference;
create schema if not exists raw;
create schema if not exists core;
create schema if not exists analytics;
create schema if not exists admin;
create schema if not exists partman;

create extension pg_partman schema partman;
create extension pg_cron;