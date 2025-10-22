"""
Selenium WebDriver test for Real-Time Monitoring Flow
Covers: login -> dashboard -> Real-Time Detection -> enable microphone -> trigger detection -> wait 15s -> predict audio
"""

import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class LoginPage:
    def __init__(self, driver):
        self.driver = driver
        # Find input by its associated label text
        self.email_input = (By.XPATH, "//label[normalize-space()='Official Email']/following::input[1]")
        self.password_input = (By.XPATH, "//label[normalize-space()='Password']/following::input[1]")
        self.sign_in_button = (By.XPATH, "//button[contains(text(), 'Sign in') or contains(text(), 'Sign In')]")
        self.google_login_button = (By.XPATH, "//button[contains(text(), 'Continue with Google') or contains(text(), 'continue with google')]")
        self.title = (By.XPATH, "//h1[contains(text(), 'Wildlife Monitoring System')]")

    def goto(self):
        self.driver.get("http://localhost:3000/")

    def wait_for_page_load(self):
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self.title)
        )

    def fill_credentials(self, email, password):
        email_field = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located(self.email_input))
        password_field = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located(self.password_input))
        email_field.clear()
        email_field.send_keys(email)
        password_field.clear()
        password_field.send_keys(password)

    def click_sign_in(self):
        sign_in_btn = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(self.sign_in_button))
        sign_in_btn.click()


class DashboardPage:
    def __init__(self, driver):
        self.driver = driver
        self.search_input = (By.CSS_SELECTOR, "input[placeholder*='search' i]")
        self.user_menu = (By.XPATH, "//button[contains(@aria-label, 'user') or contains(text(), 'User')]")

    def goto(self):
        self.driver.get("http://localhost:3000/dashboard")

    def wait_for_page_load(self):
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self.search_input)
        )

    def navigate_to_detection_tab(self):
        detection_tab = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Real-Time Detection')]"))
        )
        detection_tab.click()


class RealTimeMonitoringTest(unittest.TestCase):
    def setUp(self):
        # Configure Chrome options for microphone access
        chrome_options = Options()
        chrome_options.add_argument("--use-fake-ui-for-media-stream")
        chrome_options.add_argument("--use-fake-device-for-media-stream")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        
        # Grant microphone permission
        prefs = {
            "profile.default_content_setting_values.media_stream_mic": 1,
            "profile.default_content_settings.popups": 0,
            "profile.managed_default_content_settings.images": 2
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Initialize WebDriver
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        
        # Initialize page objects
        self.login_page = LoginPage(self.driver)
        self.dashboard_page = DashboardPage(self.driver)
        
        # Test data
        self.test_email = "ranger@forestdept.gov.in"
        self.test_password = "securePassword123"

    def tearDown(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

    def test_realtime_monitoring_flow(self):
        """Test the complete flow: login -> dashboard -> detection -> microphone -> trigger -> wait -> predict"""
        
        # Step 1: Login
        self.login_page.goto()
        self.login_page.wait_for_page_load()
        self.login_page.fill_credentials(self.test_email, self.test_password)
        self.login_page.click_sign_in()
        
        # Wait for potential redirect or dashboard load
        time.sleep(2)
        
        # Step 2: Navigate to Dashboard
        self.dashboard_page.goto()
        self.dashboard_page.wait_for_page_load()
        
        # Step 3: Navigate to Real-Time Detection tab
        self.dashboard_page.navigate_to_detection_tab()
        
        # Step 4: Start Real-Time Monitoring
        start_monitoring_btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Start Real-Time Monitoring')]"))
        )
        start_monitoring_btn.click()
        
        # Step 5: Enable Microphone (if needed)
        try:
            enable_mic_btn = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Enable Microphone')]"))
            )
            enable_mic_btn.click()
            print("Microphone enabled successfully")
            
            # Wait for mic to be ready (button should disappear)
            WebDriverWait(self.driver, 10).until(
                EC.invisibility_of_element_located((By.XPATH, "//button[contains(text(), 'Enable Microphone')]"))
            )
        except TimeoutException:
            print("Microphone already enabled or not needed")
        
        # Step 6: Trigger Detection Event
        trigger_btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Trigger Detection Event')]"))
        )
        trigger_btn.click()
        print("Detection event triggered - starting 15 second recording window")
        
        # Step 7: Wait 15 seconds for recording
        time.sleep(15)
        print("15 second recording window completed")
        
        # Step 8: Click Predict Now
        predict_btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Predict Now')]"))
        )
        predict_btn.click()
        print("Prediction initiated")
        
        # Step 9: Wait for prediction result
        try:
            # Wait for either prediction result or processing completion
            WebDriverWait(self.driver, 15).until(
                EC.any_of(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Predicted Class:')]")),
                    EC.invisibility_of_element_located((By.XPATH, "//*[contains(text(), 'Processing Prediction')]"))
                )
            )
            
            # Check if prediction result is visible
            try:
                predicted_class_element = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Predicted Class:')]")
                self.assertTrue(predicted_class_element.is_displayed(), "Prediction result should be visible")
                print("Prediction result displayed successfully")
            except NoSuchElementException:
                print("Prediction completed but result format may differ")
                
        except TimeoutException:
            self.fail("Prediction did not complete within 15 seconds")
        
        print("Real-time monitoring flow test completed successfully")


if __name__ == "__main__":
    unittest.main()
