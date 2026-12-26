# AI log: Zippto Night Owl

## Where AI helped
An AI assistant (Claude) planned the steps and wrote the cleaning SQL, question and margin queries, experiment analysis, dashboard code, report and CFO memo. It also drafted this log.

## How the work was checked
- I ran the scripts on my machine and shared the printed results, which the AI checked.
- I deployed the dashboard and tried its filters and drill-down.
- AI recomputed the main figures in pandas, separately from the SQL, and reran the repo from a fresh clone.

## Where AI was wrong or missed something
1. **Refund IDs.** It first said a refund has the same `order_id` as its delivery. Refund IDs end in `-R`, so a direct join would have matched none of the 10,005 refunds. Testing the query on the data exposed this.
2. **Randomisation.** It first called the groups balanced after checking group size, city and pre-launch orders only. A later review found signup date differs (p = 0.009). Effects were then adjusted for it; the conclusions did not change.
3. **Dashboard chart.** With one week selected, the axis showed odd timestamps, and the margin axis exaggerated small changes. My screen recording showed this and the axes were fixed.

## What I did
- Ran the cleaning, question, margin and experiment scripts on my machine.
- Deployed the dashboard and recorded myself using the city, week and experiment-group filters and the drill-down.
- Asked for an accuracy check of the work up to the dashboard.
- Asked for reviews of the whole project against the brief, to find gaps and loopholes.

## Changes made after those reviews (made by AI)
- Added the margin build-up and the hour band by city table.
- Put each query next to its answer.
- Added the day-order comparison (bonus).
- Added the signup-date balance check and adjusted experiment estimates.
- Added a store-night order target for Gurugram and Hyderabad.

## Technical checks I ran (script written by AI)
- Confirmed that none of the 10,005 refund IDs match a delivery directly, and all match after removing `-R`.
- Compared one order recorded by both systems and saw the 5 h 30 m UTC to IST difference.
- Checked average signup age by experiment group (256.6 vs 253.6 days).
## Forecast (bonus, written by AI)
- AI added a 4-week night demand forecast: the last 14 days' average, shaped by weekday.
- It was tested by hiding the last two weeks: 2.8% error, against 3.9% for repeating the last week.
- Limit: it assumes no trend, so all four forecast weeks are identical.
- I ran the forecast script and confirmed the 4-week total of 14,210.

## Key technical decisions (implemented with AI)
- **Time before deduplication:** UTC rows are converted to IST first, so whichever copy is kept has the correct hour.
- **Safe refund join:** the `-R` suffix is removed and refunds are summed per order before a left join, so deliveries are not multiplied or dropped.
- **Store cost:** a store x night calendar includes any empty nights; in the dashboard a window function splits each night's cost across its orders.
- **Intention to treat:** the experiment compares all assigned users, counting zero for those without orders.
- **Imbalance control:** regression adjustment for signup age, pre-launch orders and city, with robust standard errors.
- **Forecast validation:** backtested on a two-week holdout against a repeat-last-week baseline.

## Ask the data page (bonus, written by AI)
A rule-based question box that matches keywords and computes from the cleaned orders. It uses no AI model and refuses questions it cannot map.
