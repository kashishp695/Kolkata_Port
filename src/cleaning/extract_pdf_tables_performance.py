"""
Author : Lucy
Task   : Extracts the SMP Kolkata “Highlights of Performance” PDFs,
         converts them to CSV with Camelot, then tidies each table.

Run from repo root:
    python3 src/cleaning/extract_pdf_tables_performance.py
"""

from __future__ import annotations
import re
from pathlib import Path
import camelot
import pandas as pd

# Paths
KOLKATA_DIR = Path(__file__).parent.parent.parent
SUBDIR      = "highlights_of_performance"
RAW_PDF_DIR     = KOLKATA_DIR / "data" / "raw"      / f"{SUBDIR}_pdf"
INTERIM_CSV_DIR = KOLKATA_DIR / "data" / "interim"  / f"{SUBDIR}_csv"
PROCESSED_DIR   = KOLKATA_DIR / "data" / "processed" / f"{SUBDIR}_csv"

INTERIM_CSV_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# PDF -> interim/*.csv
def extract_pdf_tables() -> None:
    """Walk RAW_PDF_DIR and dump every table to INTERIM_CSV_DIR."""
    for pdf in RAW_PDF_DIR.glob("*.pdf"):
        tables = camelot.read_pdf(
            pdf.as_posix(),
            pages="1", # Only read the first page
            flavor="stream", 
            strip_text="\n",
        )
        for i, tbl in enumerate(tables, start=1):
            out = INTERIM_CSV_DIR / f"{pdf.stem}_table{i}.csv"
            tbl.df.to_csv(out, index=False)
            print(f"✔︎ saved {out.relative_to(KOLKATA_DIR)}")

# Final csv names
BLOCKS = {
    r"^1\.\s*CARGO TRAFFIC":         "cargo_traffic.csv",
    r"^2\.\s*CONTAINER TRAFFIC":     "container_traffic.csv",
    r"^3\.\s*COMMODITYWISE TRAFFIC": "commoditywise_traffic.csv",
    r"^4\.\s*SHIP CALL":             "ship_calls.csv",
}

def tidy_interim_tables() -> None:
    """Split numbered sections into clean CSVs in PROCESSED_DIR."""

    for raw_csv in INTERIM_CSV_DIR.glob("*.csv"):
        df = (
            pd.read_csv(raw_csv, header=None, dtype=str)
              .dropna(how="all", axis=1)
        )

        # Find the row with the date range
        # Find the cell with the date range (search all cells)
        mask = df.apply(lambda col: col.str.contains(r"vis[-‐‑‒–—―]à[-‐‑‒–—―]vis", na=False, case=False))
        found = df[mask].stack()
        if not found.empty:
            cell_val = found.iloc[0]
            match = re.search(r"([A-Za-z'0-9\s\-]+)\s+vis[-‐‑‒–—―]à[-‐‑‒–—―]vis\s+([A-Za-z'0-9\s\-]+)", cell_val)
            if match:
                col1 = match.group(1).strip()
                col2 = match.group(2).strip()
            else:
                col1, col2 = "current_period", "previous_period"
        else:
            col1, col2 = "current_period", "previous_period"
        
        meta  = df.index[df[0].str.contains(r"Period.*vis-à-vis", na=False)]
        tonnes = df.index[df[0].str.contains(r"000 tonnes",  na=False)]
        df = df.drop(meta.union(tonnes)).reset_index(drop=True)

        if df.shape[1] == 5:
            df.columns = ["metric", col1, col2, "absolute", "pct_change"]

        # iterate & split into blocks
        cur_pat, rows = None, []
        source_name = raw_csv.stem
        for _, row in df.iterrows():
            heading = _find_block_pattern(str(row.metric).strip())
            if heading:
                # If we were collecting a previous block, flush it
                if cur_pat and rows:
                    _flush_block(cur_pat, rows, source_name)
                cur_pat = heading
                rows = [row]  # Start new block with this heading row
            elif cur_pat:
                rows.append(row)
        # After the loop, flush the last block if any
        if cur_pat and rows:
            _flush_block(cur_pat, rows, source_name)

def _find_block_pattern(metric: str) -> str | None:
    """Return the first matching block pattern for a given metric string."""
    for pat in BLOCKS:
        if re.match(pat, metric):
            return pat
    return None

def _flush_block(pattern: str | None, rows: list[pd.Series], source_name: str) -> None:
    if pattern and rows:
        outfile = PROCESSED_DIR / (source_name + "_" + BLOCKS[pattern])
        pd.DataFrame(rows).to_csv(outfile, index=False)
        print(f"✔︎ wrote {outfile.relative_to(KOLKATA_DIR)}")

if __name__ == "__main__":
    extract_pdf_tables()
    tidy_interim_tables()