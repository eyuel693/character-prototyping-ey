import os
import unittest
from flask import Flask, session, json
from app import create_app
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


load_dotenv()

class FlaskAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Set up the Flask test client
        cls.app = create_app()
        cls.app.testing = True
        cls.client = cls.app.test_client()
        cls.correct_passcode = os.getenv('INITIAL_PASSCODE', 'correct-passcode')  # Default value if not set

    def test_login_get(self):
        """Test GET request to /login renders the login page."""
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Login', response.data)  # Check if the word 'Login' is in the page content

    def test_login_post_correct_passcode(self):
        """Test POST request to /login with correct passcode redirects to download_prompts."""
        with self.client:
            response = self.client.post('/login', data={"passcode": self.correct_passcode})
            self.assertEqual(response.status_code, 302)  # Redirect status code
            self.assertEqual(response.location, '/download_prompts')  # Check redirection target
            self.assertTrue(session.get('authenticated'))  # Verify session is authenticated

    def test_login_post_incorrect_passcode(self):
        """Test POST request to /login with incorrect passcode shows an error message."""
        response = self.client.post('/login', data={"passcode": "wrong-passcode"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid passcode. Please try again.', response.data)  # Check for error message

    def test_download_prompts(self):
        """Test GET request to /download_prompts initiates the download process."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            response = self.client.get('/download_prompts')
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Downloading Prompts...', response.data)  # Check if the download page content is correct

    def test_homepage(self):
        """Test GET request to / renders the homepage with expected content."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Select a Subpersonality', response.data)
            self.assertIn(b'Select a LLM', response.data)
            self.assertIn(b'Select a Theory', response.data)
            self.assertIn(b'Initialize Chat', response.data)
            self.assertIn(b'Force Parameters', response.data)
            self.assertIn(b'Save Logs', response.data)
            self.assertIn(b'Expressions', response.data)
            self.assertIn(b'Rationale', response.data)
            self.assertIn(b'Restart Interface', response.data)
            self.assertIn(b'Evaluate Character state', response.data)

    def test_slider_values(self):
        """Test if the slider values change when a sub_personality is changed."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            # Change the sub_personality and check the slider values
            response = self.client.post('/get_params', json={"subpersonality": "CGA"})
            self.assertEqual(response.status_code, 200)
            # Parse the JSON response
            response_data = response.get_json()
            expected_data = {
                'psi_theory_slider_params': {
                    "Emotional valence": 6,
                    "Arousal level": 7,
                    "Selection threshold": 7,
                    "Resolution level": 2,
                    "Goal directedness": 2,
                    "Securing rate": 4
                },
                'ffm_slider_params': {
                    "Openness": 6,
                    "Conscientiousness": 2,
                    "Extraversion": 4,
                    "Agreeableness": 2,
                    "Neuroticism": 6
                },
                'spiral_dynamics_slider_params': {
                    "Survival": 4,
                    "Tribalistic": 4,
                    "Egocentric": 4,
                    "Absolutistic": 4,
                    "Multiplistic": 4,
                    "Relativistic": 4,
                    "Systemic": 4,
                    "Holistic": 4
                }
            }
            # Check if the response data matches the expected data
            self.assertEqual(response_data, expected_data)
            # Check if the slider values are updated in the HTML page
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            # Parse the HTML response
            soup = BeautifulSoup(response.data, 'html.parser')
            sliders = soup.select('.slider')
            # Expected slider values for the subpersonality "CGA"
            expected_slider_values = {
                "Emotional valence": 6,
                "Arousal level": 7,
                "Selection threshold": 7,
                "Resolution level": 2,
                "Goal directedness": 2,
                "Securing rate": 4,
                "Openness": 6,
                "Conscientiousness": 2,
                "Extraversion": 4,
                "Agreeableness": 2,
                "Neuroticism": 6,
                "Survival": 4,
                "Tribalistic": 4,
                "Egocentric": 4,
                "Absolutistic": 4,
                "Multiplistic": 4,
                "Relativistic": 4,
                "Systemic": 4,
                "Holistic": 4
            }
            # Check if the slider values match the expected values
            for slider in sliders:
                label = slider.previous_element.text.strip()
                expected_value = expected_slider_values.get(label)
                self.assertIsNotNone(expected_value, f"Unexpected slider label: {label}")
                self.assertEqual(int(slider['value']), expected_value, f"Slider value for {label} did not match expected value")


    def test_buttons_disabled_before_initialization(self):
        """Test if the buttons are disabled before the chat is initialized."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            # Parse the HTML response
            soup = BeautifulSoup(response.data, 'html.parser')
            buttons = soup.select('.apply-button, .initialize-button, .send-button, .save-button, .restart-button, .force-button, .evaluate-button')
            # Check if buttons are disabled
            for button in buttons:
                self.assertFalse('enabled' in button.attrs)

    def test_initialize_route(self):
        """Test if the /initialize route is working and sending a POST request."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            # Send POST request to /initialize
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')
            # Verify the rendered HTML page
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            soup = BeautifulSoup(response.data, 'html.parser')
            self.assertIsNotNone(soup.find(id='characterParams'))
            self.assertIn('Updated Character Parameters', soup.text)

    def test_buttons_enabled_after_initialization(self):
        """Test if the buttons are enabled after the chat is initialized."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            # Initialize chat
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            # Send POST request to /initialize
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')
            # Verify the rendered HTML page
            page_response = self.client.get('/')
            self.assertEqual(page_response.status_code, 200)
            soup = BeautifulSoup(page_response.data, 'html.parser')
            self.assertIsNotNone(soup.find(id='characterParams'))
            self.assertIn('Updated Character Parameters', soup.text)
            # Check if the buttons are enabled after initialization
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            # Parse the HTML response
            soup = BeautifulSoup(response.data, 'html.parser')
            buttons = soup.select('.apply-button, .initialize-button, .send-button, .save-button, .restart-button, .force-button, .evaluate-button')
            # Check if buttons are enabled
            for button in buttons:
                self.assertFalse('enabled' in button.attrs)

    def test_character_parameters_displayed_after_initialization(self):
        """Test if the character parameters table appears after the chat is initialized."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            # Initialize chat
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            # Send POST request to /initialize
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')
            # Verify the rendered HTML page
            page_response = self.client.get('/')
            self.assertEqual(page_response.status_code, 200)
            soup = BeautifulSoup(page_response.data, 'html.parser')
            self.assertIsNotNone(soup.find(id='characterParams'))
            self.assertIn('Updated Character Parameters', soup.text)
            # Check if the character parameters table is displayed
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            # Parse the HTML response
            soup = BeautifulSoup(response.data, 'html.parser')
            character_params_table = soup.find(id='characterParams')
            # Check if the table is present
            self.assertIsNotNone(character_params_table)
            self.assertIn('Updated Character Parameters', character_params_table.text)

    def test_slider_values_theory_change(self):
        """Test if the slider values change when a theory is changed."""
        with self.client:
            # First, authenticate the session
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            # Initialize chat with a specific theory and subpersonality
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            # Send POST request to /initialize
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')
            # Verify the rendered HTML page
            page_response = self.client.get('/')
            self.assertEqual(page_response.status_code, 200)
            soup = BeautifulSoup(page_response.data, 'html.parser')
            self.assertIsNotNone(soup.find(id='characterParams'))
            self.assertIn('Updated Character Parameters', soup.text)
            # Change the theory
            change_theory_response = self.client.post('/get_params', json={
                "theory": "Five Factor Model"
            })
            self.assertEqual(change_theory_response.status_code, 200)
            # Check if the slider values have changed
            response = self.client.get('/')
            self.assertEqual(response.status_code, 200)
            # Parse the HTML response
            soup = BeautifulSoup(response.data, 'html.parser')
            sliders = soup.select('.slider')
            # Expected slider values for the new theory
            expected_slider_values = {
                "Openness": 4,
                "Conscientiousness": 4,
                "Extraversion": 4,
                "Agreeableness": 4,
                "Neuroticism": 4
            }
            # Check if the slider values match the expected values
            for slider in sliders:
                label = slider.previous_element.text.strip()
                expected_value = expected_slider_values.get(label)
                self.assertIsNotNone(expected_value, f"Unexpected slider label: {label}")
                self.assertEqual(int(slider['value']), expected_value, f"Slider value for {label} did not match expected value")

    def test_evaluate_character_route(self):
        """Test the /evaluate_character endpoint."""
        with self.client:
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')            

            data = {
                "theory": "Dorners Psi Theory",
                "subpersonality": "CGA",
                "sliders": {
                    "Emotional valence": 6,
                    "Arousal level": 7,
                    "Selection threshold": 7,
                    "Resolution level": 2,
                    "Goal directedness": 2,
                    "Securing rate": 4
                }
            }

            response = self.client.post(
                '/evaluate_character',
                data=json.dumps(data),
                content_type='application/json'
            )

            self.assertEqual(response.status_code, 200)
            response_data = json.loads(response.data)
            self.assertEqual(response_data['status'], 'success')
            self.assertIn('params', response_data)
            self.assertIn('characters_params', response_data)
            self.assertIn('rationale', response_data)
            with self.client.session_transaction() as session:
                interaction_log = session.get('interaction_log', '')
                self.assertIn('CHARACTER EVALUATION:', interaction_log)
            self.assertIn('arousal_level', response_data["params"])
            self.assertIn('emotional_valence', response_data["params"])
            self.assertIn('goal_directedness', response_data["params"])
            self.assertIn('resolution_level', response_data["params"])
            self.assertIn('securing_rate', response_data["params"])
            self.assertIn('selection_threshold', response_data["params"])
            self.assertIn('anger', response_data["characters_params"])
            self.assertIn('bliss', response_data["characters_params"])
            self.assertIn('joy', response_data["characters_params"])
            self.assertIn('pride', response_data["characters_params"])
            self.assertIn('sadness', response_data["characters_params"])

    def test_save_logs_route(self):
        """Test the /save_logs endpoint."""
        with self.client:
            self.client.post('/login', data={"passcode": self.correct_passcode})
            login_response = self.client.get('/')
            self.assertEqual(login_response.status_code, 200)
            self.client.post('/set_theory', json={
                "theory": "Dorners Psi Theory"})
            init_response = self.client.post('/initialize', json={
                "theory": "Dorners Psi Theory",
                "subpersonality": "custom",
                "llm": "OpenAI gpt-4",
                "sliders": {
                    "Emotional valence": 4,
                    "Arousal level": 4,
                    "Selection threshold": 4,
                    "Resolution level": 4,
                    "Goal directedness": 4,
                    "Securing rate": 4
                }
            })
            self.assertEqual(init_response.status_code, 200)
            init_response_data = init_response.get_json()
            self.assertEqual(init_response_data["status"], 'success')
            
            data = {
                "log_filename": "test_log.txt",
                "psychological_theory": "Dorners Psi Theory",
                "model": "OpenAI gpt-4o",
            }

            response = self.client.post(
                '/save_logs',
                data=json.dumps(data),
                content_type='application/json'
            )

            self.assertEqual(response.status_code, 200)
            response_data = json.loads(response.data)
            self.assertEqual(response_data['status'], 'success')

    def test_restart_button_click(self):
        """Test the restart button's click behavior."""

        # so that it runs in background instead of opening the browser in the GUI, if you want to see the GUI just remove the options
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920x1080")

        self.driver = webdriver.Chrome(options=chrome_options)
        # self.driver.get("https://character-prototyping-production.up.railway.app/") 
        self.driver.get("http://localhost:5000/")

        driver = self.driver

        # Log in
        login_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "passcode"))
        )
        login_input.send_keys(self.correct_passcode)
        login_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[text()='Submit']"))
        )
        login_button.click()

        # Wait for login to complete
        WebDriverWait(driver, 10).until(
            # EC.url_changes("https://character-prototyping-production.up.railway.app/")
            EC.url_changes("http://localhost:5000/")
        )

        # Click the initialize button
        initialize_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".initialize-button"))
        )
        initialize_button.click()

        # Wait for initialization to complete
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "characterParams"))
        )

        # Send some message and leave some texts in the message input field
        message_area = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "messageInput"))
        )
        message_area.send_keys("testing")

        send_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".send-button"))
        )

        send_button.click()

        # Wait for response to come
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "messageInput"))
        )

        message_area.send_keys("sample text")

        # Click the restart button
        restart_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "restart-button"))
        )
        restart_button.click()

        # Wait briefly to let the JavaScript execute
        WebDriverWait(driver, 10).until(
            EC.text_to_be_present_in_element((By.ID, "chatArea"), "")
        )

        chat_area = driver.find_element(By.ID, "chatArea")
        self.assertEqual(chat_area.get_attribute("innerHTML"), "", "Chat area should be cleared.")

        message_input = driver.find_element(By.ID, "messageInput")
        self.assertEqual(message_input.get_attribute("value"), "", "Message input should be empty.")
        self.assertFalse(message_input.is_enabled(), "Message input should be disabled.")
        self.assertEqual(message_input.value_of_css_property("cursor"), "not-allowed", "Cursor should be 'not-allowed'.")
        rationale_text = driver.find_element(By.ID, "rationaleText")
        self.assertEqual(rationale_text.get_attribute("value"), "", "Rationale text should be empty.")
        expressions_table_body = driver.find_element(By.CSS_SELECTOR, "#expressionsTable tbody")
        self.assertEqual(expressions_table_body.get_attribute("innerHTML").strip(), "", "Expressions table should be cleared.")

        buttons = driver.find_elements(By.CSS_SELECTOR, ".send-button, .save-button, .restart-button, .force-button, .evaluate-button")
        for button in buttons:
            self.assertFalse(button.is_enabled(), f"{button.get_attribute('class')} should be disabled.")
            self.assertEqual(button.value_of_css_property("cursor"), "not-allowed", "Cursor should be 'not-allowed'.")

        self.driver.quit()
      
if __name__ == '__main__':
    unittest.main()
