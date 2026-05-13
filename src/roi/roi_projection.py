'''
Author: Lucy
Description: Reads baseline from simulation,
recalculates with +10 % and +15 % crane/berth utilisation,
then computes:

- extra TEU
- ₹10 000/TEU revenue
- idle-engine fuel cut (150 kW → active 200 kW)

Inputs:
configs/roi_scenarios.yaml

Outputs
data/roi_scenario.csv
'''

import yaml
from pathlib import Path
import pandas as pd

KOLKATA_DIR      = Path(__file__).parent.parent.parent

# Helper
def _percent_to_ratio(x: float) -> float:
    """Accept 0-1 or 0-100 and return 0-1."""
    return x if x <= 1.01 else x / 100.0

# Apply a scenario
def _apply_scenario(df: pd.DataFrame, sc: dict, econ: dict) -> pd.DataFrame:
    """Return a new DF with extra_teus, revenue_gain, fuel_savings, total_gain."""
    pct   = sc["percent_improvement"] / 100.0
    idle_power = econ["idle_power_kw"]

    out = df.copy()

    # extra TEUs
    # assume linear gain with utilisation
    out["extra_teus"]     = out["teus_handled"] * pct
    out["teus_after"]     = out["teus_handled"] + out["extra_teus"]

    # Revenue
    out["revenue_gain"]   = out["extra_teus"] * econ["revenue_per_teu"]

    # Fuel savings
    # assume idle hours drop by the same pct-improvement
    kwh_saved = out["idle_hours"] * pct * idle_power
    out["fuel_savings"]   = kwh_saved * econ["fuel_cost_per_kwh"]

    # Total ROI
    out["total_gain"]     = out["revenue_gain"] + out["fuel_savings"]

    # Cosmetic: bring scenario name along
    out.insert(0, "scenario", sc["name"])
    return out


# Main
def main() -> None:
    # Paths
    CFG_PATH   = Path(KOLKATA_DIR / "configs" / "roi_scenarios.yaml")

    # FIXME: Change to be real data
    DATA_PATH = Path(KOLKATA_DIR / "data" / "dummy_data.csv") 

    cfg  = yaml.safe_load(CFG_PATH.read_text())
    econ = cfg["economics"]

    # read simulation data
    df = pd.read_csv(DATA_PATH, parse_dates=["month"])

    # normalize utilisation cols to 0-1 just in case
    for col in ["berth_utilisation", "crane_utilisation"]:
        df[col] = df[col].apply(_percent_to_ratio)

    # run each scenario
    for sc in cfg["scenarios"]:
        res = _apply_scenario(df, sc, econ)
        out_file = KOLKATA_DIR / "data" / "roi_scenario.csv"
        res.to_csv(out_file, index=False)

if __name__ == "__main__":
    main()