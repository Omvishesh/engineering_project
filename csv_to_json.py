# File: csv_to_json.py

import pandas as pd
import json
import argparse
from pathlib import Path

def csv_to_json(input_csv: str, output_json: str):
    # Read CSV
    df = pd.read_csv(input_csv)

    if "Paper Link" not in df.columns:
        raise ValueError(f"[ERROR] Column 'Paper Link' not found in {input_csv}")

    # Convert to list of dicts
    papers = [{"url": link} for link in df["Paper Link"].dropna().tolist()]

    # Save JSON
    output_path = Path(output_json)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(papers, f, indent=4, ensure_ascii=False)

    print(f"[INFO] Extracted {len(papers)} links and saved to {output_path.resolve()}")


if __name__ == "__main__":
    input_csv= "aaai_2021.csv"
    output_json = "aaai_2021.json"
    csv_to_json(input_csv, output_json)
