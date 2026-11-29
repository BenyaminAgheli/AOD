import json
import os

from config import (
    ADS_DIR,
    RESULTS_DIR,
    TODAY,
    TODAY_ADS_FILE,
    YESTERDAY_ADS_FILE,
    ALL_ADS_FILE,
    RESULTS_FILE,
)


def load_json(path, default):
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print(f"Warning: Could not read {path}")

    return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_file = path.with_suffix(path.suffix + ".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    os.replace(temp_file, path)


def initialize_ad_storage():
    ADS_DIR.mkdir(parents=True, exist_ok=True)

    today_ads = set(load_json(TODAY_ADS_FILE, []))
    yesterday_ads = set(load_json(YESTERDAY_ADS_FILE, []))
    all_ads = load_json(ALL_ADS_FILE, {})

    if not isinstance(all_ads, dict):
        all_ads = {}

    if not isinstance(all_ads.get(TODAY), list):
        all_ads[TODAY] = []

    # Keep the previous synchronization behavior:
    # links already present in today's file are synchronized to all_ads.json.
    global_today_ads = set(all_ads[TODAY])

    for link in today_ads:
        if link not in yesterday_ads and link not in global_today_ads:
            all_ads[TODAY].append(link)

    save_json(ALL_ADS_FILE, all_ads)
    save_json(TODAY_ADS_FILE, sorted(today_ads))

    return today_ads, yesterday_ads, all_ads


def save_discovered_link(link, today_ads, yesterday_ads, all_ads):
    if link in today_ads:
        return False

    today_ads.add(link)
    save_json(TODAY_ADS_FILE, sorted(today_ads))

    # Preserve the previous rule: yesterday's links are not added again
    # to today's block in the global archive.
    if link not in yesterday_ads and link not in all_ads[TODAY]:
        all_ads[TODAY].append(link)
        save_json(ALL_ADS_FILE, all_ads)

    return True


def save_final_link_files(today_ads, all_ads):
    save_json(TODAY_ADS_FILE, sorted(today_ads))
    save_json(ALL_ADS_FILE, all_ads)


def save_laptop_results(results):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    save_json(RESULTS_FILE, results)
