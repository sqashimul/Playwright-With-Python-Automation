import time
import pytest
from playwright.sync_api import sync_playwright, expect

# Step 1: Choose Browser / Supported browser
SUPPORTED_BROWSERS = ["chromium", "firefox", "webkit"]

# Step 2: Define the browser
BROWSER_NAME = "chromium"

# Step 3: URL
URL = "https://www.tutorialspoint.com/selenium/practice/date-picker.php"


# Step 4: Setup + Teardown
@pytest.fixture(scope="class")
def setup(request):
    print(f"Starting {BROWSER_NAME} browser....")

    # Step 5: Start Playwright
    playwright = sync_playwright().start()
    playwright.selectors.set_test_id_attribute("data-test-id")

    # Step 6: Launch the browser
    if BROWSER_NAME == "chromium":
        browser = playwright.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )
    elif BROWSER_NAME == "firefox":
        browser = playwright.firefox.launch(headless=False)
    elif BROWSER_NAME == "webkit":
        browser = playwright.webkit.launch(headless=False)
    else:
        raise ValueError(f"Browser {BROWSER_NAME} is not supported.")

    # Step 7: create browser context
    context = browser.new_context()

    # Step 8: Create a new page
    page = context.new_page()
    # Viewport - Screen Size
    page.set_viewport_size({"width": 1920, "height": 1080})

    # Step 9: Open the URL
    page.goto(URL)

    request.cls.page = page

    # YIELD = Tests Run Here.....
    yield

    # Teardown
    context.close()
    browser.close()
    playwright.stop()


@pytest.mark.usefixtures("setup")
class TestCalender:
    def select_datetime(self, day, month, year, hour, minute, am_pm_value):
        page = self.page
        date_input = page.locator("#datetimepicker1")
        expect(date_input).to_be_visible()
        date_input.click()

        calendar = page.locator(".flatpickr-calendar.open")
        expect(calendar).to_be_visible()

        # Select Year
        year_box = calendar.locator(".numInput.cur-year")
        year_box.click()
        # Playwright's .fill() natively clears the field. Control+A is skipped as it breaks on MacOS.
        year_box.fill(year)
        year_box.press("Enter")  # Forces flatpickr to register the manual change
        time.sleep(2)

        # Select Month
        calendar.locator(".flatpickr-monthDropdown-months").select_option(label=month)
        time.sleep(2)

        # Select Day
        calendar.locator(
            f"""
            .flatpickr-day:not(.prevMonthDay):not(.nextMonthDay) >> text="{day}"
            """
        ).click()
        time.sleep(2)

        # Select Hour
        hour_box = calendar.locator(".flatpickr-hour")
        hour_box.click()
        hour_box.press("Control+A")
        hour_box.fill(hour)
        time.sleep(2)

        # Select Minute
        minute_box = calendar.locator(".flatpickr-minute")
        minute_box.click()
        minute_box.press("Control+A")
        minute_box.fill(minute)
        time.sleep(2)

        # Select AM/PM
        am_pm = calendar.locator(".flatpickr-am-pm")
        current = am_pm.inner_text().strip()
        if current != am_pm_value:
            am_pm.click()
        time.sleep(2)

        # Close
        page.keyboard.press("Escape")
        # expect(date_input).not_to_be_visible()
        value = date_input.input_value()
        print("Selected Value:", value)
        return value

    def test_select_datetime(self, setup):
        value = self.select_datetime(
            day="15", month="February", year="2025", hour="10", minute="30", am_pm_value="PM"
        )
        time.sleep(5)
