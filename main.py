import asyncio

from config import TODAY, RESULTS_FILE
from storage import initialize_ad_storage
from scraper import collect_ad_links, scrape_all_details
from telegram import publish_results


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
    #         "https://divar.ir/v/%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%D8%A7%DB%8C%D8%B3%D8%B1-acer-%D9%86%D8%B3%D9%84-%DB%B1%DB%B0/ga0qxodh",
    #         "https://divar.ir/v/%D9%84%D9%BE%D8%AA%D8%A7%D9%BE-lenovo-ideapad-slim-3-corei5-13400h-16g-ddr5/waMsHLn-",
    #         "https://divar.ir/v/asus-tuf-gaming-f15-fx506hf-%D8%A8%D9%87-%D9%87%D9%85%D8%B1%D8%A7%D9%87-%D9%85%D9%88%D8%B3/waG8cgzr",
    #         "https://divar.ir/v/%D9%84%D9%86%D9%88%D9%88-%DB%B2%DB%B0%DB%B2%DB%B3-%D8%A2%DA%A9%D8%A8%D9%86%D8%AF-%D8%A7%D9%82%D8%B3%D8%A7%D8%B7%DB%8C-%D8%A8%D8%AF%D9%88%D9%86-%D8%B3%D9%88%D8%AF-%D8%AF%D8%A7%D9%86%D8%B4%D8%AC%D9%88%DB%8C%DB%8C/QaBdBZEj",
    #         "https://divar.ir/v/%D9%86%D9%88%DB%8C-%D9%86%D9%88-lenovo-v15-%D9%86%D8%B3%D9%84-11-%DA%AF%D8%B1%D8%A7%D9%81%DB%8C%DA%A9%DB%B2%DA%AF%DB%8C%DA%AF-%D9%87%D8%A7%D8%B1%D8%AF-128-%D8%A7%D8%B3/ga8vDFdA",
    #         "https://divar.ir/v/%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%D9%84%D9%85%D8%B3%DB%8C-%D8%AA%DB%8C%D9%86%DA%A9-%D9%BE%D8%AF-%D9%84%D9%86%D9%88%D9%88-i7-%D9%86%D8%B3%D9%8410-%D8%B3%D8%A8%DA%A9-%D9%88-%D8%A8%D8%A7%D8%B1%DB%8C%DA%A9-%D9%85%D8%B4%D9%87%D8%AF/gaVbRtRP",
    #         "https://divar.ir/v/%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%D9%84%D9%85%D8%B3%DB%8C-hp-elitebook-%DB%B2%D8%AF%D8%B1%DB%B1-i5-%D9%86%D8%B3%D9%84-%DB%B8-%D8%B1%D9%85-%DB%B1%DB%B6/ga1z4bXj",
    #         "https://divar.ir/v/%D8%B7%D8%B1%D8%AD-%D9%81%D8%B1%D9%88%D8%B4-%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%DA%A9%D8%A7%D8%B1%D9%85%D9%86%D8%AF%D8%A7%D9%86-%D9%88-%D8%A8%D8%A7%D8%B2%D9%86%D8%B4%D8%B3%D8%AA%DA%AF%D8%A7%D9%86-%D8%B4%D8%B1%D8%A7%DB%8C%D8%B7-%D8%A2%D8%B3%D8%A7%D9%86/QaaZpPqA",
    #         "https://divar.ir/v/%D8%A8%D8%B2%D8%B1%DA%AF%D8%AA%D8%B1%DB%8C%D9%86-%D8%AC%D8%B4%D9%86%D9%88%D8%A7%D8%B1%D9%87-%D9%81%D8%B1%D9%88%D8%B4-%D9%84%D9%BE-%D8%AA%D8%A7%D9%BE-%D9%81%D8%B1%D8%B5%D8%AA-%D9%85%D8%AD%D8%AF%D9%88%D8%AF-%D8%A7%D8%B2-%D8%AF%D8%B3%D8%AA-%D9%86%D8%AF%D9%87/QaaZ5Pt1",
    # ]

    # Also include today's links that were already present in the daily
    # file but were excluded from the global block because they existed
    # yesterday, matching the previous details script's input behavior
    # only where the global block contains them.
    await scrape_all_details(links_to_process)
    publish_results()

    print("\n" + "=" * 60)
    print("ALL TASKS COMPLETED")
    print(f"Laptop results: {RESULTS_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
