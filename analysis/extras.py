import duckdb
import numpy as np
import pandas as pd
from scipy import stats

con = duckdb.connect("zippto.db")

print("M2: margin build-up per delivered order since launch (rupees)")
print(con.sql("""
WITH t AS (
  SELECT period, COUNT(*) n, AVG(gmv) gmv, AVG(discount) discount,
         AVG(0.22 * (gmv - discount)) goods_margin, AVG(delivery_fee) delivery_fee,
         AVG(net_revenue) net_revenue, AVG(rider_cost) rider, AVG(packaging_cost) packaging
  FROM order_margin WHERE since_launch GROUP BY period)
SELECT *, net_revenue - rider - packaging - store AS margin
FROM (SELECT t.*, CASE WHEN period = 'night' THEN total.cost / n ELSE 0 END AS store
      FROM t CROSS JOIN (SELECT SUM(store_cost) AS cost FROM store_nights) total)
ORDER BY period
""").df().set_index("period").T.round(2))

o = con.sql("SELECT customer_id, period, since_launch FROM orders_final").df()
ids = pd.read_csv("data/customers.csv").customer_id
night_users = ids.isin(o[o.since_launch & (o.period == "night")].customer_id).to_numpy()


def day_orders(mask):
    return ids.map(o[mask & (o.period == "day")].groupby("customer_id").size()).fillna(0).to_numpy()


pre, post = day_orders(~o.since_launch), day_orders(o.since_launch)
print("\nBonus: day orders per customer, 8 weeks before vs 8 weeks after launch")
for name, m in [("night users", night_users), ("others", ~night_users)]:
    print(f"{name}: n={m.sum()} before={pre[m].mean():.3f} after={post[m].mean():.3f}")
change = post - pre
x, y = change[night_users], change[~night_users]
d = x.mean() - y.mean()
se = np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
print(f"difference in change: {d:.3f}  95% CI [{d - 1.96 * se:.3f}, {d + 1.96 * se:.3f}]")
