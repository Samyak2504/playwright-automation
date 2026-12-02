
from playwright.sync_api import sync_playwright
import random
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

        # Step 1: Login using Hash
        page = context.new_page()

        page.goto(
            "https://10times.com/registeruser?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE="
        )

        print("Open Home page and login via Hash successfully!")

        time.sleep(10)

        # Step 2: Open Home page in new tab
        page2 = context.new_page()

        page2.goto("https://10times.com")

        print("Again Open Home page successfully!")

        page2.wait_for_load_state("domcontentloaded")

        time.sleep(3)

        # Step 3: Locate featured events
        event_locator = page2.locator(
            'div.motion-fade-rise-group > div > div > a.c-ga'
        )

        event_locator.first.wait_for(
            state="attached",
            timeout=15000
        )

        # Step 4: Count events
        count = event_locator.count()

        print("Total events found:", count)

        if count > 0:

            # Step 5: Select random event
            random_index = random.randrange(count)

            selected_event = event_locator.nth(random_index)

            event_name = selected_event.get_attribute("aria-label")
            event_url = selected_event.get_attribute("href")

            print("Random Event Index:", random_index)
            print("Random Event Selected:", event_name)
            print("Event URL:", event_url)

            # Step 6: Click event and wait for navigation
            with page2.expect_navigation(
                wait_until="domcontentloaded",
                timeout=30000
            ):
                selected_event.click(timeout=30000)

            print("Random event clicked successfully!")

            # Step 7: Verify actual URL
            current_url = page2.url

            print("Current URL:", current_url)

            if current_url.rstrip("/").endswith(event_url.lstrip("/")):
                print("PASS: Successfully redirected to Event Details page!")
            else:
                print("FAIL: Event page redirection URL does not match!")

        else:

            print("No featured events found!")

        time.sleep(5)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
