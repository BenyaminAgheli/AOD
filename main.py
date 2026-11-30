import asyncio

from config import TODAY, RESULTS_FILE
from storage import initialize_ad_storage
from scraper import collect_ad_links, scrape_all_details


async def main():
    print("=" * 60)
    print("DIVAR LAPTOP SCRAPER")
    print("=" * 60)

    # Load the existing link history once.
    today_ads, yesterday_ads, all_ads = initialize_ad_storage()

    # Search Divar and collect links. Links are passed directly to the
    # detail-scraping stage; no intermediate JSON read is required.
    await collect_ad_links(
        today_ads,
        yesterday_ads,
        all_ads
    )

    # Preserve the previous behavior: process today's links that are
    # included in the global archive block for the current date.
    links_to_process = all_ads.get(TODAY, [])
    # links_to_process = [
    #     "https://divar.ir/v/%D9%81%D8%B1%D9%88%D8%B4-%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%D8%AD%D8%B1%D9%81%D9%87-%D8%A7%DB%8C-asus-transformer-3-pro/waNET0mG",
    #     "https://divar.ir/v/%D9%84%D9%BE%D8%AA%D8%A7%D9%BE-%D8%AF%D9%84-%D8%AA%D8%A7%DA%86-dell-5420-%D8%B3%D8%A8%DA%A9-%D9%88-%D8%AE%D9%88%D8%B4-%D8%B3%D8%A7%D8%AE%D8%AA/gavf0Cno",
    #     "https://divar.ir/v/%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE/waNAzmXW",
    # ]
    # Also include today's links that were already present in the daily
    # file but were excluded from the global block because they existed
    # yesterday, matching the previous details script's input behavior
    # only where the global block contains them.
    await scrape_all_details(links_to_process)

    print("\n" + "=" * 60)
    print("ALL TASKS COMPLETED")
    print(f"Laptop results: {RESULTS_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
