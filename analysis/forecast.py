import duckdb
import pandas as pd

con = duckdb.connect("zippto.db")
d = con.sql("""SELECT created_at::DATE AS day, COUNT(*) AS orders FROM orders_final
               WHERE since_launch AND period = 'night' GROUP BY 1 ORDER BY 1""").df()
d["day"] = pd.to_datetime(d.day)
s = d.set_index("day").orders


def forecast(history, dates):
    # level = average of the last 14 days; shape = each weekday's share over all history
    weekday = history.groupby(history.index.dayofweek).mean() / history.mean()
    return pd.Series(history.tail(14).mean() * weekday.reindex(dates.dayofweek).to_numpy(), index=dates)


# Backtest: hide the last two weeks and predict them
train, test = s[:-14], s[-14:]
mape = ((forecast(train, test.index) - test).abs() / test).mean() * 100
naive = ((train.tail(7).to_numpy().tolist() * 2 - test).abs() / test).mean() * 100
print(f"Backtest error (MAPE): model {mape:.1f}%, repeat-last-week {naive:.1f}%")

future = pd.date_range(s.index.max() + pd.Timedelta(days=1), periods=28)
f = forecast(s, future)
print("Night orders forecast by week:")
print(f.groupby((f.index - future[0]).days // 7 + 1).sum().round(0))
print("4-week total:", round(f.sum()))
