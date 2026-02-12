from playwright.sync_api import sync_playwright
import time

YC_URL = "https://www.ycombinator.com/companies"

def fetch_company_index():
    companies = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(YC_URL, timeout=60000)

        # Scroll to load more companies
        for _ in range(20):  # increase if needed
            page.mouse.wheel(0, 5000)
            time.sleep(1)

        page.wait_for_selector("a[href^='/companies/']", timeout=60000)

        cards = page.query_selector_all("a[href^='/companies/']")

        for card in cards:
            href = card.get_attribute("href")
            if not href:
                continue

            slug = href.split("/")[-1]

            # Company name is the FIRST line of text
            text = card.inner_text().strip()
            name = text.split("\n")[0]

            companies[slug] = {
                "yc_company_id": slug,
                "name": name,
                "profile_url": f"https://www.ycombinator.com{href}"
            }

        browser.close()

    return list(companies.values())


if __name__ == "__main__":
    companies = fetch_company_index()
    print(f"\n✅ Found {len(companies)} companies\n")

    for c in companies[:10]:
        print(c)
