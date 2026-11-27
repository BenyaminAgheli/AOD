import asyncio
import json
import os
from datetime import datetime, timedelta
from urllib.parse import urljoin

from playwright.async_api import async_playwright


# =========================
# Configuration
# =========================

URL = "https://divar.ir/s/mashhad/laptop-notebook-macbook?recent_ads=1d"

OUTPUT_DIR = "ads"

TODAY = datetime.now().strftime("%Y-%m-%d")
YESTERDAY = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

TODAY_FILE = os.path.join(OUTPUT_DIR, f"{TODAY}.json")
YESTERDAY_FILE = os.path.join(OUTPUT_DIR, f"{YESTERDAY}.json")
ALL_ADS_FILE = os.path.join(OUTPUT_DIR, "all_ads.json")

BROWSER_HEADLESS = True

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================
# JSON Functions
# =========================

def load_json(filename, default):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            print(f"Warning: Could not read {filename}")

    return default


def save_json(filename, data):
    temp_file = filename + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    os.replace(temp_file, filename)


# =========================
# Load Existing Data
# =========================

ads = set(load_json(TODAY_FILE, []))

yesterday_ads = set(load_json(YESTERDAY_FILE, []))

all_ads = load_json(ALL_ADS_FILE, {})

if TODAY not in all_ads:
    all_ads[TODAY] = []

# Synchronize today's existing links with global file
global_today_ads = set(all_ads[TODAY])

for link in ads:
    if link not in yesterday_ads and link not in global_today_ads:
        all_ads[TODAY].append(link)

save_json(ALL_ADS_FILE, all_ads)


# =========================
# Save Functions
# =========================

def save_daily():
    save_json(TODAY_FILE, sorted(ads))


def save_global(link):

    # Ignore links already found yesterday
    if link in yesterday_ads:
        return

    # Prevent duplicates in today's global block
    if link not in all_ads[TODAY]:

        all_ads[TODAY].append(link)

        save_json(ALL_ADS_FILE, all_ads)


# =========================
# Extract Links
# =========================

async def extract_links(page):

    links = await page.locator('a[href*="/v/"]').evaluate_all(
        """
        elements => elements.map(el => el.getAttribute('href'))
        """
    )

    new_count = 0

    for link in links:

        if not link:
            continue

        full_url = urljoin(
            "https://divar.ir",
            link.split("?")[0]
        )

        if full_url not in ads:

            ads.add(full_url)

            # Save all discovered links in today's file
            save_daily()

            # Save only links not found yesterday in global file
            save_global(full_url)

            new_count += 1

    return new_count


# =========================
# Load More Button
# =========================

async def click_load_more(page):

    button = page.locator(
        "button.post-list__load-more-btn-be092"
    )

    if await button.count() > 0 and await button.first.is_visible():

        print("Load more button found. Clicking...")

        await button.first.click()

        await page.wait_for_timeout(3000)

        return True

    return False


# =========================
# Main
# =========================

async def main():

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=BROWSER_HEADLESS,
            executable_path="/snap/bin/chromium"
        )

        page = await browser.new_page(
            viewport={"width": 1366, "height": 900}
        )

        print("Opening Divar...")

        await page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(5000)

        no_new_ads = 0
        max_no_new_ads = 3

        print("\nStarting scraping...\n")

        while True:

            new_links = await extract_links(page)

            if new_links > 0:

                print(
                    f"Found {new_links} new ads | "
                    f"Total today: {len(ads)}"
                )

                no_new_ads = 0

            else:
                no_new_ads += 1

            # Scroll to bottom
            await page.evaluate(
                "window.scrollTo(0, document.body.scrollHeight)"
            )

            await page.wait_for_timeout(2500)

            # Extract links after scrolling
            new_links = await extract_links(page)

            if new_links > 0:

                print(
                    f"Found {new_links} new ads | "
                    f"Total today: {len(ads)}"
                )

                no_new_ads = 0

            else:
                no_new_ads += 1

            # Check load-more button after unsuccessful scrolling
            if no_new_ads >= max_no_new_ads:

                clicked = await click_load_more(page)

                if clicked:
                    no_new_ads = 0
                    continue

                print("\nNo more ads or scrolling possible.")
                break

        # Final save
        await extract_links(page)

        save_daily()
        save_json(ALL_ADS_FILE, all_ads)

        print("\nScraping finished!")
        print(f"Today's ads: {len(ads)}")
        print(f"New ads added to global file: {len(all_ads[TODAY])}")
        print(f"Daily file: {TODAY_FILE}")
        print(f"Global file: {ALL_ADS_FILE}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
