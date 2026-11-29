import pytest
import time
from playwright.sync_api import sync_playwright, expect

# =========================================================
# CONFIGURATION
# =========================================================
BROWSER_NAME = "chromium"

PROGRESS_URL = "https://automation.ebrahimhossain.com.bd/progressbar.html"


# =========================================================
# SETUP FIXTURE
# =========================================================
@pytest.fixture(scope="class")
def setup(request):
    playwright = sync_playwright().start()

    # Launch Browser
    if BROWSER_NAME == "chromium":
        browser = playwright.chromium.launch(
            headless=False,
            slow_mo=300,  # Slowed down slightly to see the progress bars
            args=["--disable-blink-features=AutomationControlled"]
        )

    elif BROWSER_NAME == "firefox":
        browser = playwright.firefox.launch(
            headless=False
        )

    elif BROWSER_NAME == "webkit":
        browser = playwright.webkit.launch(
            headless=False
        )

    else:
        raise ValueError("Unsupported Browser")

    context = browser.new_context()
    page = context.new_page()

    request.cls.page = page
    request.cls.context = context
    request.cls.browser = browser

    yield

    context.close()
    browser.close()
    playwright.stop()


# =========================================================
# TEST CLASS
# =========================================================
@pytest.mark.usefixtures("setup")
class TestProgressBarsLab:

    # =========================================================
    # Determinate (Auto)
    # Click start and wait for the progress bar to reach 100%
    # =========================================================
    def test_determinate_auto(self):
        self.page.goto(PROGRESS_URL)

        start_btn = self.page.locator("#start1")
        progress_bar = self.page.locator("#bar1")
        start_btn.click()
        # The script takes about 5 seconds (100 * 50ms) to complete.
        # We increase the timeout to ensure it doesn't fail prematurely.
        expect(progress_bar).to_have_text("100%", timeout=10000)

    # =========================================================
    # 2. Controllable (Pause/Resume/Reset)
    # Start, pause halfway, verify, then reset
    # =========================================================
    def test_controllable_progress(self):
        self.page.goto(PROGRESS_URL)

        start_btn = self.page.locator("#start2")
        stop_btn = self.page.locator("#stop2")
        reset_btn = self.page.locator("#reset2")
        progress_bar = self.page.locator("#bar2")

        # Start the progress
        start_btn.click()
        # Wait a brief moment, then stop
        time.sleep(1.5)
        stop_btn.click()


    # =========================================================
    # Slider-Driven
    # Move the range input and verify the progress bar updates
    # =========================================================
    def test_slider_driven(self):
        self.page.goto(PROGRESS_URL)
        slider = self.page.locator("#slider4")
        progress_bar = self.page.locator("#bar4")
        # In Playwright, fill() works perfectly for <input type="range">
        slider.fill("85")
        # Verify the progress bar text updated
        expect(progress_bar).to_have_text("85%")
        time.sleep(5)

    # =========================================================
    # Multi-Step Wizard
    # Click next and verify steps activate and progress increases
    # =========================================================
    def test_multi_step_wizard(self):
        self.page.goto(PROGRESS_URL)
        next_btn = self.page.locator("#nextStep")
        wizard_bar = self.page.locator("#wizardBar")
        step_2 = self.page.locator(".step").nth(1)
        # Initial state is 25%
        expect(wizard_bar).to_have_text("25%")
        # Click Next Step
        next_btn.click()
        expect(wizard_bar).to_have_text("50%")
        time.sleep(5)

    # =========================================================
    # 6. Circular Progress
    # Click button and verify the SVG text updates
    # =========================================================
    def test_circular_progress(self):
        self.page.goto(PROGRESS_URL)
        add_btn = self.page.locator("#addCircular")
        circular_text = self.page.locator("#circularText")
        # Click twice to add 40%
        add_btn.click()
        add_btn.click()
        expect(circular_text).to_have_text("40%")

    # =========================================================
    # 9. Success to Error
    # Start the risky upload and wait for it to fail at 80%
    # =========================================================
    def test_error_progress(self):
        self.page.goto(PROGRESS_URL)
        start_btn = self.page.locator("#startError")
        error_bar = self.page.locator("#errorBar")
        start_btn.click()
        # Wait for the failure text to appear
        expect(error_bar).to_have_text("Upload Failed!", timeout=5000)
        # Verify it has the error class applied
        expect(error_bar).to_have_class("progress-fill error")
        # Verify the danger log
        log_entry = self.page.locator("#log-container .log-entry").nth(0)
        expect(log_entry).to_contain_text("Upload failed!")

        # =========================================================
        # Custom Scenario: Stop at Specific Percentage
        # Start the controllable progress bar and stop it dynamically
        # when it reaches exactly 45%
        # =========================================================
    def test_stop_at_specific_range_percentage(self):
            self.page.goto(PROGRESS_URL)
            start_btn = self.page.locator("#start2")
            stop_btn = self.page.locator("#stop2")
            progress_bar = self.page.locator("#bar2")
            # Click start
            start_btn.click()
            # Use wait_for_function to evaluate in the browser context.
            # This is extremely fast and won't miss the 60ms window as
            # it avoids round-trip latency between Python and the Browser.
            self.page.wait_for_function('document.getElementById("bar2").innerText === "45%"')
            # Click stop the moment the condition is met
            stop_btn.click()
            # Verify the state
            final_text = progress_bar.inner_text()
            final_value = int(final_text.replace('%', ''))
            print(f"\nTarget 45%, actually stopped at: {final_text}")
            # Because of network/click latency, it might capture exactly at 45%
            # or slightly overshoot by 1-2 ticks (e.g., 46% or 47%).
            assert 45 <= final_value <= 48
            # Verify the application log registered the stop action accurately
            log_entry = self.page.locator("#log-container .log-entry").nth(0)
            expect(log_entry).to_contain_text(f"Progress paused at {final_value}%")

    def test_stop_at_specific_percentage(self):
        self.page.goto(PROGRESS_URL)

        start_btn = self.page.locator("#start2")
        stop_btn = self.page.locator("#stop2")
        progress_bar = self.page.locator("#bar2")

        # Start the progress
        start_btn.click()

        # Observe the progress bar and click Stop immediately when it reaches 45%
        self.page.evaluate("""
        () => {
            return new Promise(resolve => {
                const progressBar = document.getElementById("bar2");
                const stopButton = document.getElementById("stop2");

                const observer = new MutationObserver(() => {
                    if (progressBar.innerText.trim() === "45%") {
                        stopButton.click();
                        observer.disconnect();
                        resolve();
                    }
                });

                observer.observe(progressBar, {
                    childList: true,
                    characterData: true,
                    subtree: true
                });
            });
        }
        """)

        time.sleep(5)


