from pathlib import Path
import duckdb

Path("app_data").mkdir(exist_ok=True)
con = duckdb.connect("zippto.db")
con.execute("""
COPY (
  SELECT m.order_id, m.customer_id, m.store_id, m.city,
         e.experiment_group, m.created_at, m.period, m.since_launch,
         date_trunc('week', m.created_at)::DATE AS week,
         CASE WHEN hour(m.created_at) < 4 THEN '00-04 Night'
              WHEN hour(m.created_at) < 12 THEN '04-12 Morning'
              WHEN hour(m.created_at) < 17 THEN '12-17 Afternoon'
              WHEN hour(m.created_at) < 22 THEN '17-22 Evening'
              ELSE '22-24 Late' END AS hour_band,
         m.gmv, m.refund,
         (m.delivered_minutes <= m.promised_minutes)::INT AS on_time,
         -- night store cost, spread over that store-night's orders
         m.net_revenue - m.rider_cost - m.packaging_cost
           - CASE WHEN m.period = 'night' AND m.since_launch
                  THEN 2300.0 / COUNT(*) OVER (
                       PARTITION BY m.store_id, m.created_at::DATE, m.period)
                  ELSE 0 END AS margin
  FROM order_margin m
  LEFT JOIN read_csv('data/experiment_assignment.csv') e USING (customer_id)
) TO 'app_data/orders.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)
""")
print("Saved app_data/orders.parquet")
