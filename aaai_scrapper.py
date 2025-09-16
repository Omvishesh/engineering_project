# File: fetch_papers.py

import json
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import argparse
import re

def fetch_and_save_html(url: str, conference: str, year: str, index: int, wait: int = 5) -> str:
    """
    Fetch a dynamic HTML page using Selenium and save it to a structured directory.
    """
    print(f"[INFO] Fetching dynamic HTML from: {url}")

    options = Options()
    options.add_argument("--headless")  # Run in headless mode
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    driver = webdriver.Chrome(options=options)
    driver.get(url)
    time.sleep(wait)  # wait for dynamic content to load

    html_content = driver.page_source
    driver.quit()

    # sanitize names for folders
    conf_name = re.sub(r"[^\w\s-]", "", conference).strip().replace(" ", "_")
    year = re.sub(r"[^\w\s-]", "", year).strip().replace(" ", "_")

    save_dir = Path("paper/html") / conf_name / year
    save_dir.mkdir(parents=True, exist_ok=True)

    save_path = save_dir / f"paper{index}.html"
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[INFO] HTML saved to: {save_path.resolve()}")
    return str(save_path.resolve())


if __name__ == "__main__":
    
    input_json = "aaai_2021.json"
    input_file = Path(input_json)
    if not input_file.exists():
        raise FileNotFoundError(f"[ERROR] Input file not found: {input_file}")

    with open(input_file, "r", encoding="utf-8") as f:
        paper_list = json.load(f)

    # Expected JSON structure:
    # [
    #   {"url": "https://aaai.org/papers/00497...", "conference": "AAAI", "year": "2021"},
    #   {"url": "...", "conference": "AAAI", "year": "2022"}
    # ]

    for idx, paper in enumerate(paper_list, start=1):
        url = paper.get("url")
        conference = paper.get("conference", "AAAI")
        year = paper.get("year", "2021")

        if not url:
            print(f"[WARN] Skipping entry {idx}, missing URL.")
            continue

        fetch_and_save_html(url, conference, year, idx,)
