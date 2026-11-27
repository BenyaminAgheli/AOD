import asyncio
import json
from urllib.parse import urljoin

from playwright.async_api import async_playwright

URL = "https://divar.ir/s/mashhad/laptop-notebook-macbook"
OUTPUT_FILE = "ads.json"

ads = set()


async def extract_links(page):
    links = await page.locator('a[href*="/v/"]').evaluate_all(
        """
        elements => elements.map(el => el.getAttribute('href'))
        """
    )

    for link in links:
        if link:
            full_url = urljoin("https://divar.ir", link.split("?")[0])
            ads.add(full_url)


def save_links():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(ads), f, ensure_ascii=False, indent=4)


async def main():
    async with async_playwright() as p:

        browser = await p.chromium.launch(
            executable_path="/snap/bin/chromium",
            headless=False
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
        previous_count = 0

        print("Starting automatic scrolling...\n")

        while no_new_ads < 6:

            await extract_links(page)

            current_count = len(ads)

            if current_count > previous_count:
                print(f"Found {current_count} ads")
                previous_count = current_count
                no_new_ads = 0
                save_links()
            else:
                no_new_ads += 1

            # Scroll to the bottom
            await page.evaluate(
                "window.scrollTo(0, document.body.scrollHeight)"
            )

            await page.wait_for_timeout(2000)

        # Final extraction
        await extract_links(page)
        save_links()

        print("\nFinished!")
        print(f"Total ads found: {len(ads)}")
        print(f"Saved to: {OUTPUT_FILE}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
