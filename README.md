# Zippto Night Owl: are late-night orders making or losing money?

Analysis of Zippto's midnight-to-4 AM delivery, launched in 4 cities with a randomised free-delivery experiment.

- **Live dashboard:** https://zipptonight-owldata-analytics-jf7jp3ztig9cgrgzdkvmoi.streamlit.app/
- **Report and CFO memo:** [report.pdf](report.pdf)
- **AI usage log:** [AI_LOG.md](AI_LOG.md)

## Key findings (since 28 September 2026)

| Metric | Night | Day |
|---|---|---|
| Contribution margin per order | −₹21.52 | ₹97.17 |
| Average order value (GMV) | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Refund rate | 2.72% | 1.81% |

- Night orders are 16.89% of orders, and lose money in all four cities after store cost.
- Free delivery raised night orders per assigned user by 14.86%, but the lift faded to about zero by week 8.
- Total margin per assigned user fell by ₹7.47 before store cost (95% CI ₹1.16 to ₹13.77).

**Recommendation:** end the night free-delivery waiver. Keep night delivery in Bengaluru and Mumbai while testing it without the waiver. Set Gurugram and Hyderabad a target of about 37 orders per store-night, reviewed after eight weeks, and close night delivery there if it is missed.

## Repository structure

| Path | Purpose |
|---|---|
| `sql/01_clean.sql` | Timezone and city fixes, test-order and duplicate removal |
| `sql/02_questions.sql` | Questions 2–5 and 10–12 |
| `sql/03_margin.sql` | Questions 6–9 and margin by hour band and city |
| `run_clean.py`, `run_questions.py`, `run_margin.py` | Run the SQL files and print results |
| `analysis/experiment.py` | Randomisation checks, effects, novelty, scenario and adjusted estimates |
| `analysis/extras.py` | Margin build-up and day-order comparison |
| `analysis/forecast.py` | 4-week night demand forecast |
| `my_checks.py` | Checks on refund IDs, UTC conversion and signup age |
| `export_data.py` | Builds the dashboard data file |
| `app.py` | Streamlit dashboard |
| `pages/Ask_the_data.py` | Rule-based question page |
| `app_data/orders.parquet` | Cleaned delivered orders used by the dashboard |

## How to reproduce

Unzip the dataset so that the CSV and JSON files are directly in `data/`. Then run from the project folder:

```bash
pip install -r requirements.txt duckdb scipy
python run_clean.py
python run_questions.py
python run_margin.py
python analysis/experiment.py
python analysis/extras.py
python analysis/forecast.py
python my_checks.py
python export_data.py
python -m streamlit run app.py
```

## Data cleaning

340,249 raw rows became 335,647 cleaned rows, of which 316,981 are delivered orders.

| Issue | Rows affected |
|---|---|
| `legacy_pos` timestamps in UTC, converted to IST | 102,224 |
| Non-standard city names | 102,359 |
| Test orders removed | 917 |
| Duplicate rows removed | 3,685 |
| Refund rows (ID ends in `-R`), netted against orders | 10,005 |

## Method and assumptions

- **Night:** 00:00 up to 04:00 IST.
- **Margin:** 22% × (GMV − discount) + delivery fee − rider cost − ₹7 packaging − night store cost.
- **Store cost:** ₹2,300 per store-night, spread over that store-night's orders.
- **Refunds:** not deducted from margin, following the cost sheet formula.
- **Experiment:** compared per assigned user, including users with no orders.

## Limitations

- Eight weeks of night data may not show long-term habit effects.
- Both experiment groups share stores and riders.
- Signup dates differ slightly between groups; adjusted estimates support the same conclusions.
- The no-waiver scenario is an estimate, not a tested outcome.
- The forecast assumes no trend, holidays or change in delivery fees.

## AI use

An AI assistant (Claude) wrote the code and drafted the report. Details of what was checked, and where the AI was wrong, are in [AI_LOG.md](AI_LOG.md).

## Ask the data
Open the **Ask the data** page in the dashboard sidebar. It is rule-based, not an AI model.
