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
ADS_LIMIT = 5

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
# Extract Information
# =========================

async def extract_details(page):

    details = {
        "last_update": None,
        "cpu": None,
        "brand": None,
        "storage": None,
        "screen_size": None,
        "ram": None,
        "color": None,
        "price": None
    }

    rows = page.locator("div.kt-unexpandable-row")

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

        title = await row.locator(
            ".kt-unexpandable-row__title"
        ).inner_text()

        value_locator = row.locator(
            ".kt-unexpandable-row__value, "
            ".kt-unexpandable-row__action"
        )

        if await value_locator.count() == 0:
            continue

        value = (await value_locator.first.inner_text()).strip()

        key = field_mapping.get(title.strip())

        if key:
            details[key] = value

    # Extract last update from hidden HTML section
    description = page.locator(
        ".kt-description-row__text--primary"
    )

    if await description.count() > 0:

        text = await description.first.inner_text()

        match = re.search(
            r"آخرین به‌روز‌رسانی:\s*(.+)",
            text
        )

        if match:
            details["last_update"] = match.group(1).strip()

    return details


# =========================
# Save Results
# =========================

def save_results(results):

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            results,
            f,
            ensure_ascii=False,
            indent=4
        )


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

                print(f"Extracted: {details}")

            except Exception as e:

                print(f"Error: {e}")

        await browser.close()

    print("\nScraping finished!")
    print(f"Total processed: {len(results)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
