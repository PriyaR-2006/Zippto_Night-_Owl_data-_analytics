import duckdb

con = duckdb.connect("zippto.db")

print("Check 1: refund rows that match a delivered order")
print(con.sql("""
SELECT COUNT(*) AS refunds,
       COUNT(*) FILTER (WHERE r.order_id IN
           (SELECT order_id FROM clean WHERE status='DELIVERED')) AS match_raw_id,
       COUNT(*) FILTER (WHERE replace(r.order_id,'-R','') IN
           (SELECT order_id FROM clean WHERE status='DELIVERED')) AS match_without_R
FROM clean r WHERE r.status='REFUNDED'
"""))

print("Check 2: one order recorded in both UTC and IST")
print(con.sql("""
SELECT order_id, source_system, created_at FROM raw
WHERE order_id = (
    SELECT order_id FROM raw WHERE status='DELIVERED' AND lower(is_test)='false'
    GROUP BY order_id HAVING COUNT(DISTINCT source_system)=2
    ORDER BY order_id LIMIT 1)
ORDER BY source_system
"""))

print("Check 3: average signup age (days) by experiment group")
print(con.sql("""
SELECT e.experiment_group,
       ROUND(AVG(date_diff('day', c.signup_date::DATE, DATE '2026-09-28')), 1) AS signup_age_days
FROM read_csv('data/experiment_assignment.csv') e
JOIN read_csv('data/customers.csv') c USING (customer_id)
GROUP BY 1 ORDER BY 1
"""))
