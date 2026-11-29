
    
  
"""
Test selected Divar ads using the project's original scraping functions.

Run this file from anywhere:
    python test_cpu_links.py

Add the ad URLs to AD_LINKS below.
Results are saved separately to results/cpu_test_results.json.
"""

import asyncio
import sys
from pathlib import Path

# Ensure imports resolve from the original project directory.
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from playwright.async_api import async_playwright

from config import BROWSER_EXECUTABLE, DETAILS_HEADLESS, VIEWPORT
from scraper import scrape_ad_details
from storage import save_json


# Put the Divar ad URLs you want to test here.
AD_LINKS =  [
    "",
    ]

# Separate test output; does not overwrite the regular daily results file.
OUTPUT_FILE = Path(__file__).resolve().parent / "results" / "cpu_test_results.json"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

async def main():
    if not AD_LINKS:
        print("No ad links provided. Add URLs to AD_LINKS first.")
        return

    results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=DETAILS_HEADLESS,
            executable_path=BROWSER_EXECUTABLE,
        )

        try:
            page = await browser.new_page(viewport=VIEWPORT)

            for index, url in enumerate(AD_LINKS, start=1):
                print(f"\n[{index}/{len(AD_LINKS)}]")

                try:
                    # Reuse the original project's detail extraction and CPU detection.
                    details = await scrape_ad_details(url, page)
                    results.append(details)

                    # Reuse the project's JSON writer with a separate test filename.
                    save_json(OUTPUT_FILE, results)

                    print(f"Title: {details.get('title')}")
                    print(f"CPU spec: {details.get('cpu')}")
                    print(f"Detected CPU models: {details.get('cpu_models')}")
                    print(f"Selected CPU model: {details.get('cpu_model')}")

                except Exception as error:
                    print(f"Error scraping {url}: {error}")

        finally:
            await browser.close()

    print("\nTest finished.")
    print(f"Successful ads: {len(results)}")
    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(main())

