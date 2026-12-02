

from playwright.sync_api import sync_playwright
import random
import time


def get_temp_email_and_otp():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False,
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

        # Step 3: Locate company cards
        company_locator = page2.locator(
            'div.motion-hover-scale'
        ).filter(
            has=page2.locator('img[alt]')
        )

        # Step 4: Get total company count
        count = company_locator.count()

        print("Total company cards found:", count)

        if count > 0:

            # Step 5: Select random company
            random_index = random.randrange(count)

            selected_company = company_locator.nth(random_index)

            company_name = selected_company.locator(
                'img[alt]'
            ).get_attribute("alt")

            print("Random Company Index:", random_index)
            print("Random Company Selected:", company_name)

            # Step 6: Click selected company
            selected_company.click(timeout=30000)

            print("Random company clicked successfully!")

            # Step 7: Wait for navigation
            page2.wait_for_load_state(
                "domcontentloaded",
                timeout=30000
            )

            time.sleep(3)

            # Step 8: Verify company page
            print("Current URL:", page2.url)

            if page2.url != "https://10times.com":
                print("PASS: Company page redirection successful!")
            else:
                print("FAIL: Company page redirection not detected!")

        else:

            print("No company cards found!")

        time.sleep(5)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
