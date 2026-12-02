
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

        # Open Category filter dropdown
        page2.locator(
            "(//*[name()='svg' and contains(@class,'lucide-chevron-down')])[7]"
        ).click()

        print("Open Category filter dropdown")

        page2.wait_for_timeout(3000)

        # Find all available Category options
        category_options = page2.locator(
            "a.tc-frow[data-ga-action='Category']"
        )

        category_options.first.wait_for(state="visible")

        # Collect Category names, excluding All Categories
        available_categories = []

        for i in range(category_options.count()):
            option = category_options.nth(i)

            name = option.locator(
                "span[data-gt]"
            ).inner_text().strip()

            if name and name != "All Categories":
                available_categories.append(name)

        if not available_categories:
            print("No Categories found!")
            browser.close()
            return

        # Select a random Category
        random_category = random.choice(available_categories)

        print(f"Randomly selected Category: {random_category}")

        # Click the selected Category
        page2.locator(
            "a.tc-frow[data-ga-action='Category']"
        ).filter(
            has=page2.locator(
                "span[data-gt]"
            )
        ).filter(
            has_text=random_category
        ).first.click()

        print(f"Successfully selected Category: {random_category}")

        page2.wait_for_timeout(10000)

        browser.close()


if __name__ == "__main__":
    get_temp_email_and_otp()
