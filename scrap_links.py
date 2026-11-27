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

    old_count = len(ads)

    for link in links:
        if link:
            full_url = urljoin("https://divar.ir", link.split("?")[0])
            ads.add(full_url)

    return len(ads) - old_count


def save_links():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(ads), f, ensure_ascii=False, indent=4)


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
        max_no_new_ads = 3

        print("Starting scraping...\n")

        while True:

            # Extract current visible/loaded links
            new_links = await extract_links(page)

            if new_links > 0:
                print(
                    f"Found {new_links} new ads | "
                    f"Total: {len(ads)}"
                )

                save_links()
                no_new_ads = 0

            else:
                no_new_ads += 1

            # Scroll down
            await page.evaluate(
                "window.scrollTo(0, document.body.scrollHeight)"
            )

            await page.wait_for_timeout(2500)

            # Extract links after scrolling
            new_links = await extract_links(page)

            if new_links > 0:

                print(
                    f"Found {new_links} new ads | "
                    f"Total: {len(ads)}"
                )

                save_links()
                no_new_ads = 0

            else:
                no_new_ads += 1

            # If scrolling does not load new ads, check load-more button
            if no_new_ads >= max_no_new_ads:

                clicked = await click_load_more(page)

                if clicked:
                    no_new_ads = 0
                    continue

                print("No more ads or scrolling possible.")
                break

        # Final save
        await extract_links(page)
        save_links()

        print("\nScraping finished!")
        print(f"Total ads: {len(ads)}")
        print(f"Output: {OUTPUT_FILE}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
