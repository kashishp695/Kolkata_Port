import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

KOLKATA_DIR      = Path(__file__).parent.parent.parent

# Create a dummy DataFrame covering the last 6 months
start_month = datetime(2024, 9, 1)  # example start date
months = pd.date_range(start=start_month, periods=6, freq='MS')

data = {
    "month": months.strftime("%Y-%m"),
    "teus_handled": [48000, 51000, 49500, 52000, 50500, 51500],
    "berth_utilisation": [0.62, 0.65, 0.63, 0.66, 0.64, 0.67],
    "crane_utilisation": [0.58, 0.6, 0.59, 0.61, 0.6, 0.62],
    "idle_hours": [190, 182, 185, 178, 180, 175],
}

df_dummy = pd.DataFrame(data)

# Save to a CSV in the /mnt/data directory (mimics repo_root/data/processed/)
output_path = Path(KOLKATA_DIR / "data" / "dummy_data.csv")
print(output_path)
df_dummy.to_csv(output_path, index=False)

