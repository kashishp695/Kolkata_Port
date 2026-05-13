'''
Author: Swetha
Description: Implements discrete-time simulation for each berth.
Berth capacity:
- 3-4 cranes x 120 containers x 8 hours
- Turnaround: ~36 hrs per ship vs 11 hrs benchmark
- TEU capacity per ship: ~2,000, but actual ~1,200 used
Account for:
- Tidal window constraints: Only high-tide entries
- No night ops → idle hours = ~12/day
Estimate:
- Berth idle time vs active time over a month
- Lost TEU opportunity
- Cargo dwell time implications

Inputs:
data/processed/ship_calls_clean.csv

Outputs
data/processed/throughput_daily.csv
'''