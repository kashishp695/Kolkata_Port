'''
Author: Lucy
Description: Fixes up some of the 
problems with the railway files.

Inputs
data/interim/performance_of_KDS_railway_csv
Outputs
data/processed/performance_of_KDS_railway_csv
'''

# FIXME: This does not work

import pandas as pd
import re
from pathlib import Path

# Paths
KOLKATA_DIR      = Path(__file__).parent.parent.parent
SUBDIR           = "performance_of_KDS_railway"

INTERIM_CSV_DIR  = KOLKATA_DIR / "data" / "interim"   / f"{SUBDIR}_csv"
PROCESSED_DIR    = KOLKATA_DIR / "data" / "processed" / f"{SUBDIR}_csv"
IN_DIR = INTERIM_CSV_DIR
OUT_DIR = PROCESSED_DIR
OUT_DIR.mkdir(parents=True, exist_ok=True)

def is_table_header(row):
    # Join cells, remove numbers and punctuation, check if all uppercase and at least 2 words
    text = " ".join(str(cell) for cell in row if pd.notna(cell)).strip()
    text_alpha = re.sub(r"[^A-Z ]", "", text.upper())
    return text_alpha.isupper() and len(text_alpha.split()) > 1 and text_alpha

def compress_row(row):
    # Remove empty cells, keep only first 5
    return [cell for cell in row if str(cell).strip()][:5]

def clean_and_split_csv(filepath):
    df = pd.read_csv(filepath, header=None, dtype=str)
    tables = []
    current_table = []
    for _, row in df.iterrows():
        compressed = compress_row(row)
        if is_table_header(compressed) and current_table:
            tables.append(current_table)
            current_table = []
        current_table.append(compressed)
    if current_table:
        tables.append(current_table)
    # Write out each table
    for idx, table in enumerate(tables, 1):
        outname = f"{filepath.stem}_table{idx}.csv"
        outpath = OUT_DIR / outname
        pd.DataFrame(table).to_csv(outpath, index=False, header=False)
        print(f"✔︎ wrote {outpath}")

def main():
    for csvfile in IN_DIR.glob("*.csv"):
        clean_and_split_csv(csvfile)

if __name__ == "__main__":
    main()