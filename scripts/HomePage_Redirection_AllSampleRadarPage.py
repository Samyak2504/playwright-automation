
from playwright.sync_api import sync_playwright
import time


def get_temp_email_and_otp():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True,
            slow_mo=1000
        )

        custom_user_agent = "TenTimes internal Testing/tentimestesting10t112"

        context = browser.new_context(
            user_agent=custom_user_agent,
            extra_http_headers={
                "User-Agent": custom_user_agent
            }
        )

        # Step 1: Open login page using Hash
        page = context.new_page()

        page.goto(
            "https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE="
        )

        print("Open Home page and login via Hash successfully!")

        time.sleep(10)

        # Step 2: Open 10times Home page in new tab
        page2 = context.new_page()

        page2.goto("https://10times.com")

        print("Again Open Home page successfully!")

        page2.wait_for_load_state("domcontentloaded")

        time.sleep(3)

        # Step 3: Disable ticker animation
        page2.emulate_media(reduced_motion="reduce")

        page2.add_style_tag(content="""
            .motion-ticker-y {
                animation: none !important;
                transform: none !important;
                transition: none !important;
            }
        """)

        time.sleep(2)

        # Step 4: Locate PACK EXPO International card
        locator = page2.locator(
            'a[href="/radar?view=sample"]'
        ).filter(
            has_text="PACK EXPO International"
        ).first

        locator.wait_for(
            state="visible",
            timeout=15000
        )

        # Step 5: Click the card
        locator.click(timeout=30000)

        print("Clicked PACK EXPO International successfully!")

        # Step 6: Verify Radar Sample page redirection
        page2.wait_for_url(
            "**/radar?view=sample",
            timeout=15000
        )

        print("Successfully redirected to Radar Sample page!")
        print("Current URL:", page2.url)

        time.sleep(5)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
