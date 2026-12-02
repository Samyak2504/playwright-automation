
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

        # Step 3: Locate only city cards
        city_locator = page2.locator(
            'div.motion-fade-rise-group.grid > a[data-ga-action="City"]'
        )

        # Step 4: Count city cards
        count = city_locator.count()

        print("Total city cards found:", count)

        if count > 0:

            # Step 5: Select random city
            random_index = random.randrange(count)

            selected_city = city_locator.nth(random_index)

            city_name = selected_city.get_attribute("aria-label")
            city_url = selected_city.get_attribute("href")

            print("Random City Index:", random_index)
            print("Random City Selected:", city_name)
            print("City URL:", city_url)

            # Step 6: Click selected city
            selected_city.click(timeout=30000)

            print("Random city clicked successfully!")

            # Step 7: Verify redirection
            if city_url:

                page2.wait_for_url(
                    lambda url: url.rstrip("/").endswith(
                        city_url.rstrip("/")
                    ),
                    timeout=30000
                )

                current_url = page2.url

                print("Current URL:", current_url)

                # Step 8: Final result
                if current_url.rstrip("/").endswith(city_url.rstrip("/")):

                    print(
                        "PASS: Successfully redirected to City page!"
                    )

                else:

                    print("FAIL: City page redirection failed!")

            else:

                print("FAIL: City URL not found!")

        else:

            print("No city cards found!")

        time.sleep(5)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
