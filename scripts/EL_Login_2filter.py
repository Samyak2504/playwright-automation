
from playwright.sync_api import sync_playwright
import random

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

        page = context.new_page()

        # Login
        page.goto(
            "https://10times.com/?sender=63085990&hash=BdVO4YaCRIfKZK8w4/CPe9EWpXjZMT3fyHyoH5Q33JE=",
            wait_until="domcontentloaded"
        )

        print("Login page opened successfully!")

        page.wait_for_timeout(10000)

        # Open Events page
        page2 = context.new_page()

        page2.goto(
            "https://10times.com/events",
            wait_until="domcontentloaded"
        )

        print("Event listing page opened successfully!")

        # ==================================
        # 1. RANDOM LOCATION SELECTION
        # ==================================

        print("\nOpening Location filter...")

        page2.locator(
            "(//*[name()='svg' and contains(@class,'lucide-chevron-down')])[6]"
        ).click()

        location_options = page2.locator(
            "a.tc-frow[data-ga-action='Location']"
        )

        location_options.first.wait_for(state="visible")

        available_locations = []

        for i in range(location_options.count()):

            option = location_options.nth(i)

            name = option.locator(
                "span[data-gt]"
            ).inner_text().strip()

            if name and name != "All Locations":
                available_locations.append(name)

        if not available_locations:
            print("No locations found!")
            browser.close()
            return

        random_location = random.choice(available_locations)

        print("Selected Location:", random_location)

        # Click random location
        page2.locator(
            "a.tc-frow[data-ga-action='Location']"
        ).filter(
            has=page2.locator(
                "span[data-gt]"
            )
        ).filter(
            has_text=random_location
        ).first.click()

        print("Location selected successfully!")

        page2.wait_for_timeout(3000)

        # ==================================
        # 2. RANDOM CATEGORY SELECTION
        # ==================================

        print("\nOpening Category filter...")

        page2.locator(
            "(//*[name()='svg' and contains(@class,'lucide-chevron-down')])[7]"
        ).click()

        category_options = page2.locator(
            "a.tc-frow[data-ga-action='Category']"
        )

        category_options.first.wait_for(state="visible")

        available_categories = []

        for i in range(category_options.count()):

            option = category_options.nth(i)

            name = option.locator(
                "span[data-gt]"
            ).inner_text().strip()

            if name and name != "All Categories":
                available_categories.append(name)

        if not available_categories:
            print("No categories found!")
            browser.close()
            return

        random_category = random.choice(available_categories)

        print("Selected Category:", random_category)

        # Click random category
        page2.locator(
            "a.tc-frow[data-ga-action='Category']"
        ).filter(
            has=page2.locator(
                "span[data-gt]"
            )
        ).filter(
            has_text=random_category
        ).first.click()

        print("Category selected successfully!")

        page2.wait_for_timeout(5000)

        # ==================================
        # FINAL RESULT
        # ==================================

        print("\n========== FILTER RESULT ==========")
        print("Random Location :", random_location)
        print("Random Category :", random_category)
        print("===================================")

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
