from playwright.sync_api import sync_playwright

def fetch_company_details(profile_url: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Load page fully
        page.goto(profile_url, timeout=60000, wait_until="networkidle")

        data = {}

        # -----------------------
        # Company name (SAFE)
        # -----------------------
        # Title format: "Airbnb | Y Combinator"
        title = page.title()
        data["name"] = title.split("|")[0].strip()

        # -----------------------
        # Description (best-effort)
        # -----------------------
        try:
            data["description"] = page.locator("meta[name='description']").get_attribute("content")
        except:
            data["description"] = None

        # -----------------------
        # Metadata extraction
        # -----------------------
        page_text = page.inner_text("body")

        def extract_after(label):
            if label not in page_text:
                return None
            return page_text.split(label, 1)[1].split("\n")[0].strip()

        data["batch"] = extract_after("Batch")
        data["location"] = extract_after("Location")
        data["employee_range"] = extract_after("Company size")
        data["stage"] = extract_after("Stage")

        # -----------------------
        # Tags (industry links)
        # -----------------------
        tags = page.locator("a[href*='companies?']")
        data["tags"] = [
            tags.nth(i).inner_text().strip()
            for i in range(tags.count())
            if tags.nth(i).inner_text().strip()
        ]

        browser.close()

    return data


if __name__ == "__main__":
    test_url = "https://www.ycombinator.com/companies/airbnb"
    details = fetch_company_details(test_url)

    print("\n✅ Company details fetched:\n")
    for k, v in details.items():
        print(f"{k}: {v}")
