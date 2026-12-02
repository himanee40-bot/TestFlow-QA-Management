import time
from selenium.webdriver.common.by import By

def run_valid_login_test(driver, target_url):
    start_time = time.time()
    try:
        driver.get(target_url)

        # Locate inputs
        username_field = driver.find_element(By.ID, "demo-username")
        password_field = driver.find_element(By.ID, "demo-password")
        submit_btn = driver.find_element(By.ID, "demo-submit-btn")

        # Fill inputs
        username_field.clear()
        username_field.send_keys("demouser")

        password_field.clear()
        password_field.send_keys("demopass123")

        # Submit
        submit_btn.click()
        time.sleep(1)

        # Verify outcome
        page_source = driver.page_source
        if "Welcome to Demo Portal! Login Successful." in page_source:
            duration = round(time.time() - start_time, 2)
            actual_result = "Selenium navigated to demo target, submitted valid credentials (demouser/demopass123), and verified success alert."
            return "Passed", actual_result, duration, None
        else:
            duration = round(time.time() - start_time, 2)
            actual_result = "Selenium submitted valid credentials but success alert was not found on response page."
            return "Failed", actual_result, duration, "Success alert text missing in response HTML."

    except Exception as e:
        duration = round(time.time() - start_time, 2)
        error_msg = str(e)
        actual_result = f"Selenium script encountered exception during execution: {error_msg}"
        return "Failed", actual_result, duration, error_msg
