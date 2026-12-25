# Zippto Night Owl: are late-night orders making money?

## How to run
1. Unzip the dataset into `data/`.
2. `pip install -r requirements.txt duckdb scipy`
3. Run in order: `python run_clean.py`, `python run_questions.py`, `python run_margin.py`,
   `python analysis/experiment.py`, `python export_data.py`
4. `streamlit run app.py`

## Assumptions
- Margin follows the cost sheet formula and does not deduct refunds.
- Night store cost is spread over each store-night's orders.
- `legacy_pos` timestamps are UTC; refund IDs are the order ID plus `-R`.

## Live dashboard
https://zipptonight-owldata-analytics-jf7jp3ztig9cgrgzdkvmoi.streamlit.app/

## Margin build-up and bonus
Run `python analysis/extras.py` after `run_margin.py`.
