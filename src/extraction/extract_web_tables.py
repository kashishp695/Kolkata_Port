'''
Author: Krishnam
Description: Uses pandas.read_html() or requests + BeautifulSoup 
to pull tables from https://smp.smportkolkata.in/smpk/kol/en/operation/

Inputs
https://smp.smportkolkata.in/smpk/kol/en/operation/

Outputs
Saves to data/raw/*.csv
cargo_traffic.csv: terminal, month (YYYY-MM), category, subcategory, value_tonnes, pct_change_yoy
container_traffic.csv: terminal, month, category, subcategory, value_teu, pct_change_yoy
commoditywise_cargo.csv:
ship_calls.csv: terminal, month, ship_type, calls, avg_turnaround_hr, avg_teu_loaded
'''