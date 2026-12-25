CREATE OR REPLACE VIEW order_margin AS
SELECT o.*,
       0.22 * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
       rc.rider_cost_per_order AS rider_cost,
       7.0 AS packaging_cost
FROM orders_final o
JOIN read_csv('data/cost_rider_by_hour.csv') rc ON rc.hour = hour(o.created_at);

-- Every night-enabled store on every night since launch, even with no orders
CREATE OR REPLACE VIEW store_nights AS
SELECT s.store_id, s.city, n.night::DATE AS night, 2300.0 AS store_cost
FROM read_csv('data/stores.csv') s
CROSS JOIN generate_series(DATE '2026-09-28', DATE '2026-11-22', INTERVAL 1 DAY) n(night)
WHERE s.night_enabled;

CREATE OR REPLACE VIEW margin_by_city AS
WITH orders AS (
  SELECT city, period, COUNT(*) AS orders,
         SUM(net_revenue - rider_cost - packaging_cost) AS margin_before_store
  FROM order_margin WHERE since_launch GROUP BY city, period
),
store AS (
  SELECT city, 'night' AS period, SUM(store_cost) AS store_cost
  FROM store_nights GROUP BY city
)
SELECT o.city, o.period, o.orders,
       o.margin_before_store - COALESCE(s.store_cost, 0) AS margin
FROM orders o LEFT JOIN store s USING (city, period);

-- Q6
SELECT period, ROUND(SUM(margin) / SUM(orders), 2) AS margin_per_order
FROM margin_by_city GROUP BY period ORDER BY period;

-- Q7
SELECT city, ROUND(margin / orders, 2) AS night_margin_per_order
FROM margin_by_city WHERE period = 'night' ORDER BY night_margin_per_order;

-- Q8
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS n FROM orders_final
  WHERE since_launch AND period = 'night' GROUP BY customer_id
)
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE n >= 2) / COUNT(*), 2) AS night_repeat_pct
FROM per_customer;

-- Q9
SELECT period, ROUND(100.0 * SUM(refund) / SUM(gmv), 2) AS refund_rate_pct
FROM orders_final WHERE since_launch GROUP BY period ORDER BY period;

-- M2: margin per order by hour band and city since launch (night includes store cost)
WITH x AS (
  SELECT *, CASE WHEN hour(created_at) < 4 THEN '00-04'
                 WHEN hour(created_at) < 12 THEN '04-12'
                 WHEN hour(created_at) < 17 THEN '12-17'
                 WHEN hour(created_at) < 22 THEN '17-22'
                 ELSE '22-24' END AS hour_band
  FROM order_margin WHERE since_launch
),
b AS (
  SELECT city, hour_band, COUNT(*) AS orders,
         SUM(net_revenue - rider_cost - packaging_cost) AS margin
  FROM x GROUP BY city, hour_band
),
s AS (SELECT city, '00-04' AS hour_band, SUM(store_cost) AS store_cost FROM store_nights GROUP BY city)
SELECT b.hour_band, b.city, b.orders,
       ROUND((b.margin - COALESCE(s.store_cost, 0)) / b.orders, 2) AS margin_per_order
FROM b LEFT JOIN s USING (city, hour_band)
ORDER BY b.hour_band, b.city;
