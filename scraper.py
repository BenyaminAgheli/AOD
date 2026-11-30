from urllib.parse import urljoin

from playwright.async_api import async_playwright

from config import (
    BROWSER_EXECUTABLE,
    EXCLUDED_TITLE_KEYWORDS,
    SEARCH_HEADLESS,
    DETAILS_HEADLESS,
    VIEWPORT,
    SEARCH_URL,
    SEARCH_INITIAL_WAIT_MS,
    SEARCH_SCROLL_WAIT_MS,
    LOAD_MORE_WAIT_MS,
    DETAIL_PAGE_WAIT_MS,
    NAVIGATION_TIMEOUT_MS,
    MAX_NO_NEW_ADS,
    ADS_LIMIT,
)
from cpu_extractor import extract_cpu_models
from storage import (
    save_discovered_link,
    save_final_link_files,
    save_laptop_results,
)


# =========================
# Search and collect links
# =========================

async def extract_links(page, today_ads, yesterday_ads, all_ads):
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

        if save_discovered_link(
            full_url,
            today_ads,
            yesterday_ads,
            all_ads
        ):
            new_count += 1

    return new_count


async def click_load_more(page):
    button = page.locator(
        "button.post-list__load-more-btn-be092"
    )

    if await button.count() > 0 and await button.first.is_visible():
        print("Load more button found. Clicking...")
        await button.first.click()
        await page.wait_for_timeout(LOAD_MORE_WAIT_MS)
        return True

    return False


async def collect_ad_links(today_ads, yesterday_ads, all_ads):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=SEARCH_HEADLESS,
            executable_path=BROWSER_EXECUTABLE
        )

        try:
            page = await browser.new_page(viewport=VIEWPORT)

            print("Opening Divar search page...")

            await page.goto(
                SEARCH_URL,
                wait_until="domcontentloaded",
                timeout=NAVIGATION_TIMEOUT_MS
            )

            await page.wait_for_timeout(SEARCH_INITIAL_WAIT_MS)

            no_new_ads = 0

            print("\nStarting link collection...\n")

            while True:
                new_links = await extract_links(
                    page, today_ads, yesterday_ads, all_ads
                )

                if new_links > 0:
                    print(
                        f"Found {new_links} new ads | "
                        f"Total today: {len(today_ads)}"
                    )
                    no_new_ads = 0
                else:
                    no_new_ads += 1

                # Scroll to bottom
                await page.evaluate(
                    "window.scrollTo(0, document.body.scrollHeight)"
                )

                await page.wait_for_timeout(SEARCH_SCROLL_WAIT_MS)

                # Extract links after scrolling
                new_links = await extract_links(
                    page, today_ads, yesterday_ads, all_ads
                )

                if new_links > 0:
                    print(
                        f"Found {new_links} new ads | "
                        f"Total today: {len(today_ads)}"
                    )
                    no_new_ads = 0
                else:
                    no_new_ads += 1

                # Check load-more button after unsuccessful scrolling
                if no_new_ads >= MAX_NO_NEW_ADS:
                    clicked = await click_load_more(page)

                    if clicked:
                        no_new_ads = 0
                        continue

                    print("\nNo more ads or scrolling possible.")
                    break

            # Final extraction and save
            await extract_links(page, today_ads, yesterday_ads, all_ads)
            save_final_link_files(today_ads, all_ads)

            print("\nLink collection finished!")
            print(f"Today's ads: {len(today_ads)}")
            print(f"Global archive date blocks: {len(all_ads)}")

        finally:
            await browser.close()


# =========================
# Extract details from ads
# =========================

async def extract_details(page):
    details = {
        "last_update": None,
        "title": None,
        "image": None,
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

    image_locator = page.locator("img.kt-image-block__image").first
    if await image_locator.count() > 0:
        details["image"] = await image_locator.get_attribute("src")

    # Extract specifications
    rows = page.locator("div.kt-unexpandable-row")
    count = await rows.count()

    field_mapping = {
        "پردازنده": "cpu",
        "برند": "brand",
        "حافظه داخلی": "storage",
        "اندازهٔ صفحه": "screen_size",
        #"اندازه صفحه": "screen_size",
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
        
        if key == "brand":
            if value:
                value = value.split(" - ")[0]

        if key == "price":
            value = value.replace("(مقطوع)", "").strip()

        #print(key,value)

        if key:
            details[key] = value

    # Extract last update from hidden HTML
    update_section = page.locator(
        ".kt-description-row__text--primary"
    )

    if await update_section.count() > 0:
        texts = await update_section.all_inner_texts()

        for text in texts:
            import re
            match = re.search(
                r"آخرین به‌روز‌رسانی:\s*(.+)",
                text
            )

            if match:
                details["last_update"] = (match.group(1).strip()).split("،")[0]
                break

    return details


async def scrape_ad_details(url, page):
    print(f"Opening: {url}")

    await page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=NAVIGATION_TIMEOUT_MS
    )

    await page.wait_for_timeout(DETAIL_PAGE_WAIT_MS)

    details = await extract_details(page)
    title = details.get("title") or ""
    matched_keyword = next(
        (
            keyword
            for keyword in EXCLUDED_TITLE_KEYWORDS
            if keyword.casefold() in title.casefold()
        ),
        None,
    )
    if matched_keyword:
        print(f"Skipped ad: title contains excluded keyword '{matched_keyword}': {title}")
        return None

    details["url"] = url

    # CPU extraction is performed directly from title and description.
    cpu_models = extract_cpu_models(
        details.get("title"),
        details.get("description")
    )

    details["cpu_models"] = cpu_models

    return details


async def scrape_all_details(ad_links):
    if not ad_links:
        print("No ads found to process.")
        return []

    ads_to_process = list(ad_links)

    if ADS_LIMIT != -1:
        ads_to_process = ads_to_process[:ADS_LIMIT]

    results = []

    print(f"\nTotal ads to process: {len(ads_to_process)}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=DETAILS_HEADLESS,
            executable_path=BROWSER_EXECUTABLE
        )

        try:
            page = await browser.new_page(viewport=VIEWPORT)

            for index, url in enumerate(ads_to_process, start=1):
                print(f"\n[{index}/{len(ads_to_process)}]")

                try:
                    details = await scrape_ad_details(url, page)
                    if details is None:
                        continue

                    results.append(details)

                    # Save after each successful ad, as in the original script.
                    save_laptop_results(results)

                    print(f"Title: {details['title']}")
                    print(f"CPU models: {details['cpu_models'] or 'Not found'}")

                except Exception as error:
                    print(f"Error scraping {url}: {error}")

        finally:
            await browser.close()

    print("\nScraping finished!")
    print(f"Total processed: {len(results)}")

    return results
