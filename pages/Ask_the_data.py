import re

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ask the data", layout="wide")
st.title("Ask the data")
st.caption("A rule-based question box (no AI model): it matches keywords, then computes the "
           "answer from the cleaned delivered orders. Since launch (28 Sep) unless you say otherwise.")

METRICS = {   # name: (pattern, calculation)
    "Net GMV (₹)": (r"net gmv", lambda d: (d.gmv - d.refund).sum()),
    "GMV (₹)": (r"(?<!net )gmv(?! minus)", lambda d: d.gmv.sum()),
    "AOV (₹)": (r"\baov\b|average order value", lambda d: d.gmv.mean()),
    "Total margin (₹)": (r"total (margin|profit|loss)", lambda d: d.margin.sum()),
    "Margin per order (₹)": (r"(?<!total )(margin|profit|loss|los[ei]|mak(e|ing) money)", lambda d: d.margin.mean()),
    "On-time %": (r"on[- ]?time", lambda d: 100 * d.on_time.mean()),
    "Refund rate %": (r"refund", lambda d: 100 * d.refund.sum() / d.gmv.sum()),
    "Repeat rate %": (r"repeat", lambda d: 100 * (d.customer_id.value_counts() >= 2).mean()),
    "Night share of orders %": (r"(share|percent(age)?|%) of (orders )?.*night|night (order )?share",
                                lambda d: 100 * (d.period == "night").mean()),
    "Orders": (r"how many .*orders|number of orders|order count|^orders\b|\borders (by|in|for)\b",
               lambda d: len(d)),
}
CITIES = {"Bengaluru": r"bengaluru|bangalore|\bblr\b", "Mumbai": r"mumbai|bombay",
          "Gurugram": r"gurugram|gurgaon", "Hyderabad": r"hyderabad|\bhyd\b"}
UNSUPPORTED = (r"\bwhy\b|forecast|predict|lift|conversion|per (user|customer|day|store)|store|rider|"
               r"yesterday|today|month|week \d|\b(january|august|september|october|november)\b|"
               r"\bnot\b|except|exclud|\d{1,2} ?(am|pm)")
HELP = ("I can't answer that. Try: *margin per order by city at night*, *AOV night vs day*, "
        "*on-time % in Mumbai*, *orders by week*, *repeat rate at night*, or *net GMV by city*.")


@st.cache_data
def load():
    return pd.read_parquet("app_data/orders.parquet")


def answer(question):
    q = question.lower().strip()
    if re.search(UNSUPPORTED, q):
        return HELP, None
    names = [n for n, (pattern, _) in METRICS.items() if re.search(pattern, q)]
    if not names:
        return HELP, None

    d, notes, by = load(), [], []
    if re.search(r"before (the )?launch", q):
        d, notes = d[~d.since_launch], ["before launch"]
    elif re.search(r"all (16 weeks|data|time)|overall", q):
        notes = ["all 16 weeks"]
    else:
        d, notes = d[d.since_launch], ["since launch"]

    cities = [c for c, pattern in CITIES.items() if re.search(pattern, q)]
    if cities:
        d, notes = d[d.city.isin(cities)], notes + cities
    if len(cities) > 1 or re.search(r"(by|per|each|which|every) city|city[- ]wise|cities", q):
        by.append("city")

    night = bool(re.search(r"\b(night|overnight|midnight)", q))
    day = bool(re.search(r"\b(day|daytime)\b", q))
    if "Night share of orders %" not in names:
        if (night and day) or "by period" in q:
            by.append("period")
        elif night or day:
            d = d[d.period == ("night" if night else "day")]
            notes.append("night" if night else "day")

    free, control = "free" in q, "control" in q
    if (free and control) or re.search(r"by (experiment )?group", q):
        by.append("experiment_group")
    elif free or control:
        d = d[d.experiment_group == ("free_delivery" if free else "control")]
        notes.append("free delivery" if free else "control")

    for word, column in [("week", "week"), ("hour", "hour_band")]:
        if re.search(rf"(by|per|each|every) {word}|{word}ly", q):
            by.append(column)

    if d.empty:
        return "No orders match that question.", None

    def calc(x):
        return pd.Series({n: round(float(METRICS[n][1](x)), 2) for n in names})

    if by:
        table = pd.DataFrame([{**dict(zip(by, key)), **calc(group)}
                              for key, group in d.groupby(by)])
    else:
        table = calc(d).to_frame().T
    scope = ", ".join(notes) + (f"; split by {', '.join(by)}" if by else "")
    return f"**Interpreted as:** {', '.join(names)} ({scope})", table


question = st.chat_input("Ask about orders, GMV, AOV, margin, on-time, refunds or repeat rate")
st.markdown("Examples: *margin per order by city at night* · *AOV night vs day* · *net GMV by city*")
if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        text, table = answer(question)
        st.markdown(text)
        if table is not None:
            st.dataframe(table, hide_index=True)
