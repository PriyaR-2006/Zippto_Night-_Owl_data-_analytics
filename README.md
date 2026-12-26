# Zippto Night Owl: are late-night orders making money?

Live dashboard: https://zipptonight-owldata-analytics-jf7jp3ztig9cgrgzdkvmoi.streamlit.app/

Report and CFO memo: report.pdf

## How to run
1. Unzip the dataset so that the CSV and JSON files are directly in `data/`.
2. `pip install -r requirements.txt duckdb scipy`
3. Run in this order from the project folder:
   - `python run_clean.py`
   - `python run_questions.py`
   - `python run_margin.py`
   - `python analysis/experiment.py`
   - `python analysis/extras.py` (margin build-up and day-order bonus)
   - `python analysis/forecast.py` (4-week night demand forecast)
   - `python my_checks.py` (verification checks)
   - `python export_data.py`
4. `python -m streamlit run app.py`

## Assumptions
- Margin follows the cost sheet formula and does not deduct refunds.
- Night store cost is spread over each store-night's orders.
- `legacy_pos` timestamps are UTC; refund IDs are the order ID plus `-R`.

## AI use
See AI_LOG.md.
