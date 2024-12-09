import os
import unittest
from flask import Flask, session
from app import create_app
from dotenv import load_dotenv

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

if __name__ == '__main__':
    unittest.main()
