import time
from selenium.webdriver.common.by import By

def run_invalid_login_test(driver, target_url):
    start_time = time.time()
    try:
        driver.get(target_url)

        # Locate inputs
        username_field = driver.find_element(By.ID, "demo-username")
        password_field = driver.find_element(By.ID, "demo-password")
        submit_btn = driver.find_element(By.ID, "demo-submit-btn")

        # Fill invalid inputs
        username_field.clear()
        username_field.send_keys("demouser")

        password_field.clear()
        password_field.send_keys("invalidpass999")

        # Submit
        submit_btn.click()
        time.sleep(1)

        # Verify expected error outcome
        page_source = driver.page_source
        if "Invalid username or password" in page_source:
            duration = round(time.time() - start_time, 2)
            actual_result = "Selenium submitted invalid credentials (demouser/invalidpass999) and verified expected error message."
            return "Passed", actual_result, duration, None
        else:
            duration = round(time.time() - start_time, 2)
            actual_result = "Selenium submitted invalid credentials but error alert was missing."
            return "Failed", actual_result, duration, "Expected error alert 'Invalid username or password' not found."

    except Exception as e:
        duration = round(time.time() - start_time, 2)
        error_msg = str(e)
        actual_result = f"Selenium script encountered exception during execution: {error_msg}"
        return "Failed", actual_result, duration, error_msg
