import asyncio
import json
from datetime import datetime

from playwright.async_api import async_playwright


# =========================
# Configuration
# =========================

ALL_ADS_FILE = "ads/all_ads.json"

TODAY = datetime.now().strftime("%Y-%m-%d")

# Number of ads to open
# -1 = All ads
ADS_LIMIT = 4


# =========================
# Load Today's Ads
# =========================

def load_today_ads():

    with open(ALL_ADS_FILE, "r", encoding="utf-8") as f:
        all_ads = json.load(f)

    today_ads = all_ads.get(TODAY, [])

    if ADS_LIMIT == -1:
        return today_ads

    return today_ads[:ADS_LIMIT]


# =========================
# Main
# =========================

async def main():

    ads = load_today_ads()

    print(f"Today's ads: {len(ads)}")

    if not ads:
        print("No ads found.")
        return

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

            except Exception as e:
                print(f"Error opening ad: {e}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
