from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    response = page.goto("https://clutch.co/ca/agencies/digital-marketing")
    print(f"Status: {response.status}")
    print(page.title())
    browser.close()
