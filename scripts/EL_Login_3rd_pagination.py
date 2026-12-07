
from playwright.sync_api import sync_playwright
import random

def get_temp_email_and_otp():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            slow_mo=1000
        )

        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"

        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={"User-Agent": custom_user_agent}
        )

        page = context.new_page()

        page.goto(
            "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
            wait_until="domcontentloaded"
        )

        print("Open Event listing page and login via Hash successfully!")
        page.wait_for_timeout(10000)

        page2 = context.new_page()

        page2.goto(
            "https://10times.com/events",
            wait_until="domcontentloaded"
        )

        print("Open Event listing successfully!")

        # 3rd pagination
        page2.locator(
            '//a[@class="tc-page" and @href="/events?page=3"]'
        ).click()

        page.wait_for_timeout(10000)

        # Print URL only after data is loaded
        print("Current URL:", page2.url)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
