-- KPI queries behind the command center. Runs in DuckDB directly on the CSV:
--   duckdb -c ".read sql/bid_kpis.sql"

create or replace view bids as select * from read_csv_auto('data/bids.csv');

-- 1. Health check: win rate and awarded value by year
select year(submitted_date)                                   as year,
       count(*) filter (where status <> 'Open')               as closed_bids,
       round(100.0 * avg(case when status = 'Won' then 1 else 0 end)
             filter (where status <> 'Open'), 1)              as win_rate_pct,
       sum(bid_value_usd) filter (where status = 'Won')       as awarded_value_usd
from bids group by 1 order by 1;

-- 2. Markets worth the fight: win rate vs. value
select market,
       count(*)                                                as bids,
       round(100.0 * avg(case when status = 'Won' then 1 else 0 end), 1) as win_rate_pct,
       round(sum(bid_value_usd) filter (where status = 'Won') / 1e6, 1)   as awarded_musd
from bids where status <> 'Open'
group by 1 order by win_rate_pct desc;

-- 3. The margin leak: average margin by number of estimate revisions
select revisions,
       count(*)                                     as bids,
       round(100 * avg(first_estimate_margin), 1)   as first_margin_pct,
       round(100 * avg(final_margin), 1)            as final_margin_pct
from bids group by 1 order by 1;

-- 4. The stalled pipeline: share of open value stuck 90+ days in one stage
select round(100.0 * sum(bid_value_usd) filter (where days_in_stage >= 90)
             / sum(bid_value_usd), 1)               as stalled_value_pct,
       count(*) filter (where days_in_stage >= 90)  as stalled_bids
from bids where status = 'Open';
