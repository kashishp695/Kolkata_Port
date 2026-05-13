"""
Author : Lucy
Task   : Extracts the SMP Kolkata “Performacne of KDS Railway” PDFs,
         converts them to CSV with Camelot, then tidies each table.

Run from repo root:
    python3 src/cleaning/extract_pdf_tables_railway.py
"""
from __future__ import annotations
import re
from pathlib import Path
import camelot
import pandas as pd


# Paths
KOLKATA_DIR      = Path(__file__).parent.parent.parent
SUBDIR           = "performance_of_KDS_railway"

RAW_PDF_DIR      = KOLKATA_DIR / "data" / "raw"       / f"{SUBDIR}_pdf"
INTERIM_CSV_DIR  = KOLKATA_DIR / "data" / "interim"   / f"{SUBDIR}_csv"
PROCESSED_DIR    = KOLKATA_DIR / "data" / "processed" / f"{SUBDIR}_csv"

INTERIM_CSV_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

BLOCKS = {
    r"TOTAL RAILWAY TRAFFIC":     "total_railway_traffic.csv",
    r"INWARD TRAFFIC":              "inward_traffic.csv",
    r"MAJOR INWARD TRAFFIC":        "major_inward_traffic.csv",
    r"OUTWARD TRAFFIC":             "outward_traffic.csv",
    r"MAJOR OUTWARD TRAFFIC":       "major_outward_traffic.csv",
    r"CONTAINERS HANDLED":          "containers_handled.csv",
}

# Read csvs
def extract_pdf_tables() -> None:
    for pdf in RAW_PDF_DIR.glob("*.pdf"):
        tables = camelot.read_pdf(
            pdf.as_posix(),
            pages="1",
            flavor="stream",
            strip_text="\n",
        )
        # Concatenate all tables into one DataFrame
        dfs = [tbl.df for tbl in tables]
        if not dfs:
            continue
        df = pd.concat(dfs, ignore_index=True)

        # Sort BLOCKS keys by length (longest first) to match specific headers first
        block_patterns = sorted(BLOCKS, key=len, reverse=True)

        split_tables = []
        current_table = []
        matched_blocks = []
        for idx, row in df.iterrows():
            row_text = " ".join(str(cell) for cell in row if pd.notna(cell)).strip().upper()
            matched = next((pat for pat in block_patterns if re.search(pat, row_text, re.I)), None)
            if matched:
                # Only split if current_table is not empty and the header is not the same as the last one
                if current_table:
                    split_tables.append(current_table)
                    matched_blocks.append(BLOCKS[matched])
                    current_table = []
                print(f"found a match: {matched} in '{row_text}'")
            current_table.append(row)
        if current_table:
            split_tables.append(current_table)
            matched_blocks.append("unknown_block")

        # Deduplicate split_tables here if needed
        unique_tables = []
        seen_hashes = set()
        for rows in split_tables:
            table_str = pd.DataFrame(rows).to_csv(index=False)
            table_hash = hash(table_str)
            if table_hash not in seen_hashes:
                unique_tables.append(rows)
                seen_hashes.add(table_hash)

        # Save each split table
        for idx, (block_name, rows) in enumerate(zip(matched_blocks, unique_tables), start=1):
            out = INTERIM_CSV_DIR / f"{pdf.stem}_{block_name}.csv"
            split_df = pd.DataFrame(rows)
            split_df.to_csv(out, index=False)
            print(f"✔︎ saved {out.relative_to(KOLKATA_DIR)}")

def _flush(pdf_stem: str, base_name: str, rows: list[pd.Series]) -> None:
    if not rows:
        return
    outfile = PROCESSED_DIR / f"{pdf_stem}_{base_name}"
    pd.DataFrame(rows).to_csv(outfile, index=False)
    print(f"✔︎ wrote {outfile.relative_to(KOLKATA_DIR)}")


# Main
if __name__ == "__main__":
    print("STEP 1/1: Camelot extraction")
    extract_pdf_tables()
