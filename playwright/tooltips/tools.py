import time

import pytest
from playwright.sync_api import sync_playwright, expect

#Step 1: Choose Browser / Supported browser
SUPPORTED_BROWSERS = ["chromium", "firefox", "webkit"]

# Step 2: Define the browser
BROWSER_NAME = "chromium"

#Step 3: URL
URL = "https://www.tutorialspoint.com/selenium/practice/tool-tips.php"
URL_2 = "https://automation.ebrahimhossain.com.bd/tool-tips.html"

#Step 4: Setup + Teardown

@pytest.fixture(scope="class")
def setup(request):
    print(f"Starting {BROWSER_NAME} browser....")

    # Step 5: Start Playwright
    playwright = sync_playwright().start()
    playwright.selectors.set_test_id_attribute("data-test-id")

    #Step 6: Launch the browser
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

    #Step 8: Create a new page
    page = context.new_page()
    # Viewport - Screen Size
    page.set_viewport_size({"width": 1920, "height": 1080})

    #Step 9: Open the URL
    page.goto(URL)

    request.cls.page = page

    # YIELD = Tests Run Here.....
    yield

    # Teardown
    context.close()
    browser.close()
    playwright.stop()


@pytest.mark.usefixtures("setup")
class TestToolTips:
    def hover_and_verify(self, button_text):
        page = self.page

        button = page.locator(f"button:has-text('{button_text}')")
        expect(button).to_be_visible()
        button.scroll_into_view_if_needed()
        button.hover()
        time.sleep(3)
        tooltip_box = page.locator(".tooltip-inner")
        if tooltip_box.count() > 0:
            print(f"--> Tooltip text : {tooltip_box.inner_text}")

    def test_tooltip_top(self):
        self.hover_and_verify("Tooltip on top")

    def verify_tooltips(self, tooltip_id, expected_text, element):
        trigger = element
        tooltip = self.page.locator(f"[data-test-id='{tooltip_id}']")

        expect(trigger).to_be_visible()
        trigger.hover()
        time.sleep(1)
        expect(tooltip).to_be_visible()
        actual_text = tooltip.inner_text()
        print(f"actual_text: {actual_text}")
        print(f"expected_text: {expected_text}")
        assert actual_text == expected_text

    def test_tooltips(self):
        self.page.goto(URL_2)
        trigger = self.page.locator(f"[data-test-id='tooltip-top-trigger']")
        self.verify_tooltips( "tooltip-top-content", "Appears on top.", trigger)
        time.sleep(3)
