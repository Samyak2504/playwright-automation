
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

        # Open Location filter dropdown
        page2.locator(
            "(//*[name()='svg' and contains(@class,'lucide-chevron-down')])[6]"
        ).click()

        print("Open Location filter dropdown")

        page2.wait_for_timeout(3000)

        # Find all available location options
        location_options = page2.locator(
            "a.tc-frow[data-ga-action='Location']"
        )

        # Wait until locations are available
        location_options.first.wait_for(state="visible")

        # Collect location names, excluding All Locations
        available_locations = []

        for i in range(location_options.count()):
            option = location_options.nth(i)
            name = option.locator("span[data-gt]").inner_text().strip()

            if name and name != "All Locations":
                available_locations.append(name)

        if not available_locations:
            print("No locations found!")
            browser.close()
            return

        # Select a random location
        random_location = random.choice(available_locations)

        print(f"Randomly selected location: {random_location}")

        # Click the selected location
        page2.locator(
            "a.tc-frow[data-ga-action='Location']"
        ).filter(
            has=page2.locator(
                f"span[data-gt]"
            )
        ).filter(
            has_text=random_location
        ).first.click()

        print(f"Successfully selected location: {random_location}")

        page2.wait_for_timeout(10000)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
