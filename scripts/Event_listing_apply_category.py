import time
from playwright.sync_api import sync_playwright

def get_temp_email_and_otp():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=1000)

        #  Define custom user-agent
        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"

        #  Create context with user-agent
        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={"User-Agent": custom_user_agent}
        )

        #  Create page from context
        page = context.new_page()
        page.goto("https://10times.com/events")

        #  Slight scroll to load filters (scroll just 300px)
        page.evaluate("window.scrollBy(0, 450);")
        time.sleep(2)  # Wait for content to load

        #  Use exact XPath to click "Education & Training" filter
        locator = page.locator("//span[normalize-space()='Education & Training']")
        locator.first.click()  # Use .first in case of duplicates
        print(" Select category")

        #  Wait after click
        page.wait_for_timeout(2000)

        #  Close everything
        context.close()
        browser.close()

# Run the function
if __name__ == "__main__":
    get_temp_email_and_otp()
