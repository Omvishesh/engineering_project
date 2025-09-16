# File: parser.py

import json
import re
from bs4 import BeautifulSoup
from pathlib import Path
import argparse

def parse_html_file(file_path: str) -> dict:
    """
    Parses a local HTML file from aaai.org to extract paper metadata.
    """
    print(f"[INFO] Reading and parsing HTML from: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except FileNotFoundError:
        print(f"[ERROR] The file '{file_path}' was not found.")
        return {}

    soup = BeautifulSoup(html_content, 'lxml')
    paper_data = {}
    
    # --- Strategy 1: Extract from JSON-LD Schema (Most Robust) ---
    json_ld_data = {}
    try:
        script_tag = soup.find('script', class_='yoast-schema-graph')
        if script_tag:
            graph = json.loads(script_tag.string)['@graph']
            for item in graph:
                if item.get('@type') == 'WebPage':
                    json_ld_data['title'] = item.get('name', '').replace(' - AAAI', '').strip()
                if item.get('@type') == 'BreadcrumbList':
                    crumbs = [i.get('name') for i in item.get('itemListElement', [])]
                    if len(crumbs) > 3:
                        json_ld_data['conference_title'] = crumbs[2]
                        json_ld_data['issue'] = crumbs[3]
            print("[INFO] Successfully parsed JSON-LD structured data.")
    except (json.JSONDecodeError, TypeError, KeyError) as e:
        print(f"[WARN] Could not parse JSON-LD data. Falling back to HTML scraping. Reason: {e}")

    article = soup.find('article', class_='entry')
    if not article:
        print("[ERROR] Could not find <article class='entry'> in:", file_path)
        return {}

    def safe_get_text(element):
        return element.get_text(strip=True) if element else None

    title = safe_get_text(article.find('h1', class_='entry-title'))

    authors_list = []
    author_wrap = article.find('div', class_='author-wrap')
    if author_wrap:
        author_tags = author_wrap.select('.author-output > p')
        for i in range(0, len(author_tags), 2):
            name_tag = author_tags[i]
            affil_tag = author_tags[i+1] if (i+1) < len(author_tags) else None
            if name_tag and affil_tag and 'bold' in name_tag.get('class', []):
                authors_list.append({
                    'name': safe_get_text(name_tag),
                    'affiliation': safe_get_text(affil_tag)
                })

    other_data = {}
    section_wraps = article.find_all('div', class_='paper-section-wrap')
    for section in section_wraps:
        key_tag = section.find('h4')
        key = safe_get_text(key_tag).lower().replace(':', '') if key_tag else ''
        if 'abstract' in key:
            other_data['abstract'] = safe_get_text(section.find('div', class_='attribute-output'))
        elif 'doi' in key:
            other_data['doi'] = safe_get_text(section.find('div', class_='attribute-output'))
        elif 'downloads' in key:
            pdf_link = section.find('a')
            if pdf_link and pdf_link.has_attr('href'):
                other_data['pdf_download_link'] = pdf_link['href']
        elif 'proceedings' in key:
            other_data['issue'] = safe_get_text(section.find('div', class_='attribute-output'))
        elif 'track' in key:
            other_data['track'] = safe_get_text(section.find('div', class_='attribute-output'))
        elif 'issue' in key:
            other_data['conference_title'] = safe_get_text(section.find('div', class_='attribute-output'))

    topics = []
    tags_span = article.find('span', class_='entry-tags')
    if tags_span:
        topic_links = tags_span.find_all('a')
        topics = [safe_get_text(link) for link in topic_links]

    paper_data['title'] = json_ld_data.get('title') or title
    paper_data['authors'] = authors_list
    paper_data['abstract'] = other_data.get('abstract')
    paper_data['doi'] = other_data.get('doi')
    paper_data['pdf_download_link'] = other_data.get('pdf_download_link')
    paper_data['topics'] = topics
    paper_data['proceedings'] = {
        'conference_title': other_data.get('conference_title') or json_ld_data.get('conference_title'),
        'issue': other_data.get('issue') or json_ld_data.get('issue'),
        'track': other_data.get('track'),
    }

    return paper_data


def save_paper_data(paper_data: dict, output_dir: Path, index: int):
    """Save paper data to a JSON file under conference/year structure."""
    if not paper_data:
        return
    
    conf_name = paper_data.get("proceedings", {}).get("conference_title", "AAAI")
    issue = paper_data.get("proceedings", {}).get("issue", "2021")

    # sanitize names for folders
    conf_name = re.sub(r'[^\w\s-]', '', conf_name).strip().replace(" ", "_")
    issue = re.sub(r'[^\w\s-]', '', issue).strip().replace(" ", "_")

    save_dir = output_dir / conf_name / issue
    save_dir.mkdir(parents=True, exist_ok=True)

    file_path = save_dir / f"paper{index}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(paper_data, f, indent=4, ensure_ascii=False)
    
    print(f"[INFO] Saved: {file_path}")


if __name__ == "__main__":
    # parser = argparse.ArgumentParser(description="Parse multiple AAAI HTML files into structured JSON.")
    # parser.add_argument("input_dir", help="Directory containing HTML files")
    # parser.add_argument("output_dir", help="Directory to save JSON files")
    # args = parser.parse_args()

    input_dir = "paper/html/AAAI/2021"
    output_dir = "paper_data"
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)

    html_files = sorted(input_dir.glob("*.html"))

    for idx, html_file in enumerate(html_files, start=1):
        data = parse_html_file(html_file)
        if data:
            save_paper_data(data, output_dir, idx)
