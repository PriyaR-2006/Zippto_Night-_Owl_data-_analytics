-- One row per delivered order, with its refund attached
CREATE OR REPLACE VIEW orders_final AS
WITH refunds AS (
  SELECT regexp_replace(order_id, '-R$', '') AS order_id, SUM(ABS(gmv::DOUBLE)) AS refund
  FROM clean WHERE status = 'REFUNDED' GROUP BY 1
)
SELECT c.order_id, c.customer_id, c.store_id, c.city, c.created_at,
       c.gmv::DOUBLE AS gmv,
       c.discount::DOUBLE AS discount,
       c.delivery_fee::DOUBLE AS delivery_fee,
       c.promised_minutes::DOUBLE AS promised_minutes,
       c.delivered_minutes::DOUBLE AS delivered_minutes,
       COALESCE(r.refund, 0) AS refund,
       CASE WHEN hour(c.created_at) < 4 THEN 'night' ELSE 'day' END AS period,
       c.created_at >= TIMESTAMP '2026-09-28' AS since_launch
FROM clean c LEFT JOIN refunds r USING (order_id)
WHERE c.status = 'DELIVERED';

-- Q2
SELECT city, ROUND(SUM(gmv - refund), 2) AS net_gmv
FROM orders_final WHERE since_launch
GROUP BY city ORDER BY net_gmv DESC;

-- Q3
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE period = 'night') / COUNT(*), 2) AS night_share_pct
FROM orders_final WHERE since_launch;

-- Q4 and Q5
SELECT period,
       ROUND(AVG(gmv), 2) AS aov,
       ROUND(100.0 * AVG((delivered_minutes <= promised_minutes)::INT), 2) AS on_time_pct,
       COUNT(*) AS orders,
       COUNT(*) - COUNT(delivered_minutes) AS missing_delivery_time
FROM orders_final WHERE since_launch
GROUP BY period ORDER BY period;

-- Q10: duplicate rows removed (after test orders)
SELECT (SELECT COUNT(*) FROM no_test) - (SELECT COUNT(*) FROM clean) AS duplicates_removed;

-- Q11: raw rows stamped in UTC
SELECT COUNT(*) AS utc_rows FROM raw WHERE source_system = 'legacy_pos';

-- Q12: night orders per assigned user since launch
SELECT e.experiment_group,
       COUNT(o.order_id) / COUNT(DISTINCT e.customer_id) AS night_orders_per_user
FROM read_csv('data/experiment_assignment.csv') e
LEFT JOIN orders_final o
  ON o.customer_id = e.customer_id AND o.since_launch AND o.period = 'night'
GROUP BY e.experiment_group;
