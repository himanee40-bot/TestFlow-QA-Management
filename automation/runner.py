import time
from selenium import webdriver
from automation.scripts.login_test import run_valid_login_test
from automation.scripts.invalid_login_test import run_invalid_login_test

# Clear Script Registry for automation test mapping
SCRIPT_REGISTRY = {
    "Valid Login Test": run_valid_login_test,
    "Invalid Login Test": run_invalid_login_test,
}

def get_selenium_driver(preferred_browser='Chrome'):
    driver = None
    errors = []

    # Attempt Chrome first
    if preferred_browser.lower() == 'chrome' or not preferred_browser:
        try:
            from selenium.webdriver.chrome.options import Options as ChromeOptions
            options = ChromeOptions()
            options.add_argument('--headless=new')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            driver = webdriver.Chrome(options=options)
        except Exception as e:
            errors.append(f"Chrome error: {e}")

    # Fallback to Edge if Chrome fails or if Edge requested
    if driver is None:
        try:
            from selenium.webdriver.edge.options import Options as EdgeOptions
            options = EdgeOptions()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            driver = webdriver.Edge(options=options)
        except Exception as e:
            errors.append(f"Edge error: {e}")

    if driver is None:
        raise RuntimeError(f"Could not launch Selenium WebDriver (Chrome/Edge). Errors: {'; '.join(errors)}")

    driver.set_page_load_timeout(15)
    driver.implicitly_wait(5)
    return driver


def execute_automation_script(script_name, target_url=None, browser='Chrome'):
    if not target_url:
        target_url = "http://127.0.0.1:5000/demo-login"

    start_time = time.time()
    driver = None

    # Check script registry (Requirement 14)
    if script_name not in SCRIPT_REGISTRY:
        duration = 0.0
        error_msg = f"Configuration Error: Automation script '{script_name}' is not registered in SCRIPT_REGISTRY."
        actual_result = f"Failed to execute unregistered script '{script_name}'. Available scripts: {list(SCRIPT_REGISTRY.keys())}."
        return "Failed", actual_result, duration, error_msg

    try:
        driver = get_selenium_driver(browser)
        test_func = SCRIPT_REGISTRY[script_name]
        return test_func(driver, target_url)

    except Exception as e:
        duration = round(time.time() - start_time, 2)
        error_msg = str(e)
        actual_result = f"Automated test runner failed to execute script '{script_name}': {error_msg}"
        return "Failed", actual_result, duration, error_msg

    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass
