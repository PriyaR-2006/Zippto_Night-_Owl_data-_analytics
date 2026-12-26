import duckdb
import numpy as np
import pandas as pd
from scipy import stats

con = duckdb.connect("zippto.db")
a = pd.read_csv("data/experiment_assignment.csv").merge(pd.read_csv("data/customers.csv"), on="customer_id")
o = con.sql("""
    SELECT customer_id, period, since_launch, gmv, created_at,
           net_revenue - rider_cost - packaging_cost AS margin
    FROM order_margin
""").df()

post = o[o.since_launch]
night = post[post.period == "night"]

def per_user(values):
    """One value for every assigned customer; 0 if they have no orders."""
    return a.customer_id.map(values).fillna(0).to_numpy(float)

metrics = {
    "night_conversion": per_user(night.groupby("customer_id").size().clip(upper=1)),
    "night_orders": per_user(night.groupby("customer_id").size()),
    "all_orders": per_user(post.groupby("customer_id").size()),
    "night_margin": per_user(night.groupby("customer_id").margin.sum()),
    "all_margin": per_user(post.groupby("customer_id").margin.sum()),
    "pre_launch_orders": per_user(o[~o.since_launch].groupby("customer_id").size()),
}
free = (a.experiment_group == "free_delivery").to_numpy()

print("1. Randomisation")
n = a.experiment_group.value_counts()
print(n.to_dict(), "sample ratio p =", round(stats.chisquare(n).pvalue, 3))
city = pd.crosstab(a.city, a.experiment_group)
print("city balance p =", round(stats.chi2_contingency(city)[1], 3))

print("\n2. Effects (per assigned user, 95% CI, Welch t-test)")
rows = []
for name, v in metrics.items():
    t, c = v[free], v[~free]
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    rows.append([name, c.mean(), t.mean(), diff, diff - 1.96 * se, diff + 1.96 * se,
                 100 * diff / c.mean(), stats.ttest_ind(t, c, equal_var=False).pvalue])
print(pd.DataFrame(rows, columns=["metric", "control", "free", "diff", "ci_low", "ci_high", "lift_pct", "p"])
      .round(4).to_string(index=False))

print("\n3. Night AOV (per order, bootstrap over users)")
u = night.groupby("customer_id").gmv.agg(["sum", "count"]).join(a.set_index("customer_id").experiment_group)
rng = np.random.default_rng(42)
g = {k: d[["sum", "count"]].to_numpy() for k, d in u.groupby("experiment_group")}

def aov(x):
    return x[:, 0].sum() / x[:, 1].sum()

boot = [aov(g["free_delivery"][rng.integers(0, len(g["free_delivery"]), len(g["free_delivery"]))])
        - aov(g["control"][rng.integers(0, len(g["control"]), len(g["control"]))])
        for _ in range(2000)]
print("control", round(aov(g["control"]), 2), "free", round(aov(g["free_delivery"]), 2),
      "diff CI", np.percentile(boot, [2.5, 97.5]).round(2))

print("\n4. Novelty: night orders per user by week")
w = night.merge(a[["customer_id", "experiment_group"]], on="customer_id")
w["week"] = (w.created_at - pd.Timestamp("2026-09-28")).dt.days // 7 + 1
weekly = w.groupby(["week", "experiment_group"]).size().unstack() / n
weekly["lift_pct"] = 100 * (weekly.free_delivery / weekly.control - 1)
print(weekly.round(4))

print("\n5. Is the novelty drop significant? Night orders per user, weeks 1-2 vs 7-8")
week = (night.created_at - pd.Timestamp("2026-09-28")).dt.days // 7 + 1
early = per_user(night[week <= 2].groupby("customer_id").size())
late = per_user(night[week >= 7].groupby("customer_id").size())
for name, v in [("weeks 1-2 effect", early), ("weeks 7-8 effect", late), ("change", late - early)]:
    t, c = v[free], v[~free]
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    print(f"{name}: {diff:.4f}  95% CI [{diff - 1.96 * se:.4f}, {diff + 1.96 * se:.4f}]")

print("\n6. Scenario: night margin per order if everyone behaved like control")
control_ids = a[a.experiment_group == "control"].customer_id
k = night[night.customer_id.isin(control_ids)].merge(a[["customer_id", "city"]], on="customer_id")
scale = len(a) / len(control_ids)
stores = pd.read_csv("data/stores.csv")
store_cost = stores[stores.night_enabled].groupby("city").size() * 56 * 2300
g = k.groupby("city").margin.agg(["sum", "size"]) * scale
print(((g["sum"] - store_cost) / g["size"]).round(2))
print("all cities:", round((g["sum"].sum() - store_cost.sum()) / g["size"].sum(), 2))

print("\n7. Signup-age balance, and effects adjusted for it")
age = (pd.Timestamp("2026-09-28") - pd.to_datetime(a.signup_date)).dt.days.to_numpy(float)
smd = (age[free].mean() - age[~free].mean()) / age.std()
print(f"signup age days: free {age[free].mean():.1f}, control {age[~free].mean():.1f}, "
      f"p = {stats.ttest_ind(age[free], age[~free], equal_var=False).pvalue:.4f}, std diff = {smd:.3f}")

# Regression adjustment for signup age, pre-launch orders and city
cov = np.column_stack([age, metrics["pre_launch_orders"],
                       pd.get_dummies(a.city, drop_first=True).to_numpy(float)])
cov = cov - cov.mean(axis=0)
X = np.column_stack([np.ones(len(a)), free, cov, cov * free[:, None]])
inv = np.linalg.inv(X.T @ X)
for name in ["night_conversion", "night_orders", "all_orders", "night_margin", "all_margin"]:
    y = metrics[name]
    b = inv @ X.T @ y
    e = y - X @ b
    V = inv @ (X.T * e**2) @ X @ inv          # robust standard errors
    se = np.sqrt(V[1, 1])
    print(f"{name}: {b[1]:.4f}  95% CI [{b[1] - 1.96 * se:.4f}, {b[1] + 1.96 * se:.4f}]")
