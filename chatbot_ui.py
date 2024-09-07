import os

import streamlit as st
import streamlit.components.v1 as components
import logging
from chatbot_service import ChatbotLLM  # Assuming this is defined elsewhere
from drive_manager import DriveManager
from file_service import FileManager  # Assuming this is defined elsewhere
from utils import setup_logging  # Assuming this is defined elsewhere
from datetime import datetime


class ChatbotUI:
    def __init__(self):
        # Initialize LLM options
        self.llm_options = [
            'OpenAI gpt-4o', 'OpenAI gpt-4-turbo', 'OpenAI gpt-3.5-turbo',
            'Anthropic claude-3-haiku-20240307', 'Anthropic claude-3-5-sonnet-20240620',
            'Anthropic claude-3-opus-20240229', 'MistralAI open-mistral-7b',
            'MistralAI mistral-large-latest', 'Llama3.1 Meta-Llama-3.1-8B-Instruct',
            'Llama3.1 Meta-Llama-3.1-70B-Instruct', 'Llama3.1 Meta-Llama-3.1-405B-Instruct'
        ]

        # Initialize File Manager and load prompts
        self.file_manager = FileManager()
        credentials_file = os.getenv('GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH')
        self.drive_manager = DriveManager(credentials_file, ['https://www.googleapis.com/auth/drive'])
        setup_logging()
        self.prompts = self.file_manager.load_prompts()

        self.logger = logging.getLogger(__name__)

        # Initialize session state for UI components and Chatbot instance
        if 'chatbot' not in st.session_state:
            self.reset_session_state()

        # Configure Widgets
        self.configure_widgets()

    def reset_session_state(self):
        """Reset all session states to their initial values."""
        st.session_state['chatbot'] = None
        st.session_state['chat_log'] = ''
        st.session_state['rationale'] = ''
        st.session_state['expressions'] = ''
        st.session_state['slider_params'] = {
            "Emotional valence": 4,
            "Arousal level": 4,
            "Selection threshold": 4,
            "Resolution level": 4,
            "Goal directedness": 4,
            "Securing rate": 4
        }
        st.session_state['logs_filename'] = datetime.now().strftime("%d_%m_%Y_%H_%M")
        st.session_state['initialized'] = False
        st.session_state['user_input'] = ''
        st.session_state['llm_selector'] = self.llm_options[0]

    def configure_widgets(self):
        """Setup LLM selector, parameter sliders, buttons, and text areas."""
        st.title("Character Prototyping")

        # Layout configuration
        col1, col2 = st.columns([4, 1])
        with col1:
            st.selectbox('Select LLM', self.llm_options, key='llm_selector', disabled=st.session_state['initialized'])

        # Sliders configuration in a grid layout
        with st.container():
            cols = st.columns(3)
            for idx, (key, value) in enumerate(st.session_state['slider_params'].items()):
                with cols[idx % 3]:
                    st.session_state['slider_params'][key] = st.slider(key, 1, 7, value)

        # Move "Initialize Chat" button here
        st.button("Initialize chat", on_click=self.handle_initialize_button_click,
                  disabled=st.session_state['initialized'])

        # Buttons in a row
        st.markdown("<hr>", unsafe_allow_html=True)  # Separator line
        col1, col2, col3 = st.columns(3)

        # Use inline CSS for consistent button width
        button_style = """
            <style>
                div.stButton > button {
                    width: 100%;
                    font-size: 16px;
                    padding: 10px;
                }
            </style>
        """
        st.markdown(button_style, unsafe_allow_html=True)

        with col1:
            st.button("Restart interface", on_click=self.handle_restart_button_click,
                      disabled=st.session_state['chatbot'] is None)
        with col2:
            st.button("Evaluate Character State", on_click=self.handle_evaluate_character_button_click,
                      disabled=st.session_state['chatbot'] is None)
        with col3:
            st.button("Force Parameters", disabled=True)

        # Text areas for chat log, rationale, and expressions
        st.markdown("<hr>", unsafe_allow_html=True)  # Separator line
        st.text_area("Your Message:", placeholder='Type your message here...', height=100, key='user_input',
                     disabled=st.session_state['chatbot'] is None)
        st.button("Send Message", on_click=self.handle_send_button_click, disabled=st.session_state['chatbot'] is None)

        col1, col2 = st.columns([2, 1])

        with col1:
            st.text_area("Chat Log:", value=st.session_state['chat_log'], height=340, key='chat_log', disabled=True)

            # JavaScript for autoscroll (Only for chat log)
            js = f"""
            <script>
                function scroll_chat_log(){{
                    var chatLog = parent.document.querySelectorAll('textarea[aria-label="Chat Log:"]');
                    for (let index = 0; index < chatLog.length; index++) {{
                        chatLog[index].scrollTop = chatLog[index].scrollHeight;
                    }}
                }}
                scroll_chat_log();
            </script>
            """
            components.html(js, height=0, width=0)

        with col2:
            st.text_area("Expression:", value=st.session_state['expressions'], height=75, key='facial_expressions',
                         disabled=True)
            st.text_area("Rationale:", value=st.session_state['rationale'], height=200, key='rationale_area',
                         disabled=True)

        st.text_input('Logs filename:', value=st.session_state['logs_filename'], key='logs_filename')
        st.button("Save Logs", on_click=self.handle_logs_button_click, disabled=st.session_state['chatbot'] is None)

    def handle_initialize_button_click(self):
        """Handle the Initialize button click event."""
        try:
            llm_model = st.session_state['llm_selector']

            # Reinitialize the ChatbotLLM with the selected model
            st.session_state['chatbot'] = ChatbotLLM(prompts=self.prompts)
            st.session_state['chatbot'].initialize_llm(*llm_model.split())
            st.session_state['chatbot'].initialize_llm_chains()

            if not st.session_state['chatbot'].check_initialization():
                raise RuntimeError("Some prompts or chains are not properly initialized.")

            slider_params = {param.lower().replace(" ", "_"): value for param, value in st.session_state['slider_params'].items()}
            st.session_state['chatbot'].update_character_state(slider_params)
            self.print_character_state()

            st.session_state['initialized'] = True
            st.success("Initialization successful!")

        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            st.error("Failed to initialize!")

    def handle_send_button_click(self):
        """Handle the Send button click event."""
        try:
            user_input = st.session_state['user_input']

            # Update chat log with user input
            st.session_state['chat_log'] += f'User: {user_input}\n'
            st.session_state['expressions'] = "Updating..."
            self.logger.debug(f"Received user input: {user_input}")

            # Get a response from the LLM
            response, rationale, expressions = st.session_state['chatbot'].generate_response(user_input)
            self.logger.debug(f"Generated responses: {expressions}\n{response}\n{rationale}")

            # Update UI after response
            self.update_ui_after_response(response, rationale, expressions)
            st.success("Message sent successfully!")

        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            st.error("Failed to send message!")

    def handle_restart_button_click(self):
        """Restart the entire interface."""
        try:
            self.reset_session_state()
            st.success("Interface restarted successfully!")

        except Exception as e:
            self.logger.error(f"Restart failed: {e}")
            st.error("Failed to restart interface!")

    def handle_evaluate_character_button_click(self):
        """Handle the Evaluate Character State button click event."""
        try:
            evaluated_params = st.session_state['chatbot'].evaluate_character()
            self.logger.info(f"Evaluated character parameters: {evaluated_params}")

            st.session_state['chatbot'].update_character_state(evaluated_params)
            self.print_character_state()
            self.update_sliders(evaluated_params)

            st.success("Character evaluation successful!")

        except Exception as e:
            self.logger.error(f"Failed to evaluate character state: {e}")
            st.error("Failed to evaluate character state!")

    def update_ui_after_response(self, response, rationale, expressions):
        """Update the UI after receiving a response from the LLM."""
        st.session_state['chat_log'] += f'Character: {response}\n\n'
        st.session_state['rationale'] = rationale
        st.session_state['expressions'] = '\n'.join(f"{field}: {expression}" for field, expression in expressions.items())
        st.session_state['user_input'] = ''

    def update_sliders(self, evaluated_params):
        """Update sliders based on evaluated parameters."""
        for param in st.session_state['slider_params']:
            st.session_state['slider_params'][param] = evaluated_params[param.lower().replace(" ", "_")]

    def print_character_state(self):
        """Print character state excluding rationale."""
        char_state = {k: v for k, v in st.session_state['chatbot'].character_state.items() if k != "rationale"}
        st.session_state['chat_log'] += f"\n========================\nUPDATED CHARACTER PARAMS\n========================\n{char_state}\n========================\n"

    def handle_logs_button_click(self):
        """Save logs to a file."""
        try:
            self.drive_manager.save_log_file(st.session_state['chat_log'], st.session_state['logs_filename'], "Character_prompts")
            st.success("Logs saved!")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
            st.error("Failed to save logs!")
