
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

        # Step 3: Locate only Topic cards
        topic_locator = page2.locator(
            'section#category div.motion-fade-rise-group.grid > a[data-ga-category="Home"][data-ga-action="Category"]'
        )

        # Step 4: Count Topic cards
        count = topic_locator.count()

        print("Total Topic cards found:", count)

        if count > 0:

            # Step 5: Select random Topic
            random_index = random.randrange(count)

            selected_topic = topic_locator.nth(random_index)

            # Step 6: Extract Topic details
            topic_name = selected_topic.get_attribute("aria-label")
            topic_url = selected_topic.get_attribute("href")

            print("Random Topic Index:", random_index)
            print("Random Topic Selected:", topic_name)
            print("Topic URL:", topic_url)

            # Step 7: Click selected Topic
            selected_topic.click(timeout=30000)

            print("Random Topic clicked successfully!")

            # Step 8: Verify redirection
            if topic_url:

                page2.wait_for_url(
                    lambda url: url.rstrip("/").endswith(
                        topic_url.rstrip("/")
                    ),
                    timeout=30000
                )

                current_url = page2.url

                print("Current URL:", current_url)

                # Step 9: Final result
                if current_url.rstrip("/").endswith(topic_url.rstrip("/")):

                    print(
                        "PASS: Successfully redirected to Topic page!"
                    )

                else:

                    print("FAIL: Topic page redirection failed!")

            else:

                print("FAIL: Topic URL not found!")

        else:

            print("No Topic cards found!")

        time.sleep(5)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
