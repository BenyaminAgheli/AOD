import asyncio
import json
import os
import re
from datetime import datetime

from playwright.async_api import async_playwright


# =========================
# Configuration
# =========================

ALL_ADS_FILE = "ads/all_ads.json"
OUTPUT_DIR = "details"

TODAY = datetime.now().strftime("%Y-%m-%d")

# -1 = All ads
ADS_LIMIT = 20

OUTPUT_FILE = os.path.join(OUTPUT_DIR, f"{TODAY}.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================
# Load Ads
# =========================

def load_today_ads():

    with open(ALL_ADS_FILE, "r", encoding="utf-8") as f:
        all_ads = json.load(f)

    today_ads = all_ads.get(TODAY, [])

    if ADS_LIMIT == -1:
        return today_ads

    return today_ads[:ADS_LIMIT]


# =========================
# Extract CPU Specifications
# =========================

async def extract_details(page):

    details = {
        "last_update": None,
        "title": None,
        "description": None,
        "cpu": None,
        "brand": None,
        "storage": None,
        "screen_size": None,
        "ram": None,
        "color": None,
        "price": None
    }

    title = await page.locator(
        "h1.kt-page-title__title.kt-page-title__title--responsive-sized"
    ).first.text_content()

    description = await page.locator(
        "p.kt-description-row__text.kt-description-row__text--primary"
    ).nth(1).first.text_content()

    details["title"] = title.strip() if title else None
    details["description"] = description.strip() if description else None

    # Extract specifications
    rows = page.locator(
        "div.kt-unexpandable-row"
    )

    count = await rows.count()

    field_mapping = {
        "پردازنده": "cpu",
        "برند": "brand",
        "حافظه داخلی": "storage",
        "اندازهٔ صفحه": "screen_size",
        "اندازه صفحه": "screen_size",
        "مقدار رم": "ram",
        "رنگ": "color",
        "قیمت": "price"
    }

    for i in range(count):

        row = rows.nth(i)

        title_locator = row.locator(
            ".kt-unexpandable-row__title"
        )

        if await title_locator.count() == 0:
            continue

        field_title = (await title_locator.first.inner_text()).strip()

        value_locator = row.locator(
            ".kt-unexpandable-row__value, "
            ".kt-unexpandable-row__action"
        )

        if await value_locator.count() == 0:
            continue

        value = (await value_locator.first.inner_text()).strip()

        key = field_mapping.get(field_title)

        if key:
            details[key] = value

    # Extract last update from hidden HTML
    update_section = page.locator(
        ".kt-description-row__text--primary"
    )

    if await update_section.count() > 0:

        texts = await update_section.all_inner_texts()

        for text in texts:

            match = re.search(
                r"آخرین به‌روز‌رسانی:\s*(.+)",
                text
            )

            if match:
                details["last_update"] = match.group(1).strip()
                break

    return details


# =========================
# Save Results
# =========================

def save_results(results):

    temp_file = OUTPUT_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(
            results,
            f,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temp_file, OUTPUT_FILE)


# =========================
# Main
# =========================

async def main():

    ads = load_today_ads()

    print(f"Today's ads: {len(ads)}")

    if not ads:
        print("No ads found.")
        return

    results = []

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=False,
            executable_path="/snap/bin/chromium"
        )

        page = await browser.new_page(
            viewport={"width": 1366, "height": 900}
        )

        for index, url in enumerate(ads, start=1):

            print(f"[{index}/{len(ads)}] Opening: {url}")

            try:

                await page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                await page.wait_for_timeout(2000)

                details = await extract_details(page)

                details["url"] = url

                results.append(details)

                save_results(results)

                print(
                    f"Title: {details['title']}"
                )

            except Exception as e:

                print(f"Error: {e}")

        await browser.close()

    print("\nScraping finished!")
    print(f"Total processed: {len(results)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
