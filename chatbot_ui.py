import os
import streamlit as st
import streamlit.components.v1 as components
import logging
from drive_manager import DriveManager
from prompts.prompt1 import Prompt1
from prompts.prompt2 import Prompt2
from prompts.prompt3 import Prompt3
from prompts.prompt6 import Prompt6
from prompts.text_prompt import TextPrompt
from utils import setup_logging
from datetime import datetime

class ChatbotUI:
    def __init__(self):
        # Initialize LLM options
        self.character_evaluated = False
        self.llm_options = [
            'OpenAI gpt-4o', 'OpenAI gpt-4-turbo', 'OpenAI gpt-3.5-turbo',
            'Anthropic claude-3-haiku-20240307', 'Anthropic claude-3-5-sonnet-20240620',
            'Anthropic claude-3-opus-20240229', 'MistralAI open-mistral-7b',
            'MistralAI mistral-large-latest', 'Llama3.1 Meta-Llama-3.1-8B-Instruct',
            'Llama3.1 Meta-Llama-3.1-70B-Instruct', 'Llama3.1 Meta-Llama-3.1-405B-Instruct'
        ]

        # Initialize Drive Manager and load prompts
        credentials_file = os.getenv('GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH')

        # Show spinner while downloading prompts
        with st.spinner('Downloading prompts...'):
            self.drive_manager = DriveManager(credentials_file, ['https://www.googleapis.com/auth/drive'])

        setup_logging()
        self.prompts = self.drive_manager.load_prompts()
        self.logger = logging.getLogger(__name__)

        # Initialize TextPrompt
        self.text_prompt = TextPrompt(prompts=self.prompts)

        # Initialize session state for UI components and Chatbot instance
        if 'chatbot' not in st.session_state:
            self.reset_session_state()

        # Initialize chat history visibility state
        if 'show_chat_history' not in st.session_state:
            st.session_state['show_chat_history'] = False

        # Configure Widgets
        self.configure_widgets()

    def reset_session_state(self):
        """Reset all session states to their initial values."""
        st.session_state.update({
            'chatbot': None,
            'chat_log': '',  # Initialize chat_log here
            'rationale': '',
            'expressions': '',
            'interaction_log': '',  # Initialize interaction_log here
            'slider_params': {
                "Emotional valence": 4,
                "Arousal level": 4,
                "Selection threshold": 4,
                "Resolution level": 4,
                "Goal directedness": 4,
                "Securing rate": 4
            },
            'logs_filename': datetime.now().strftime("%d_%m_%Y_%H_%M"),  # Initialize logs_filename here
            'initialized': False,
            'user_input': '',
            'llm_selector': self.llm_options[0]
        })

    def configure_widgets(self):
        """Setup LLM selector, parameter sliders, buttons, and text areas."""
        col1, col2, col3 = st.columns([1, 3, 1])

        # Remove the padding from top till content
        st.markdown("""
            <style>
                .block-container { padding-top: 3rem !important; }
            </style>
        """, unsafe_allow_html=True)

        # Column 1: LLM selection and control buttons
        with col1:
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            st.selectbox('Select LLM', self.llm_options, key='llm_selector', disabled=st.session_state['initialized'])

            st.markdown("<hr>", unsafe_allow_html=True)

            slider_keys = list(st.session_state['slider_params'].keys())
            for i in range(0, len(slider_keys), 2):
                cols = st.columns(2)  # Create two columns for sliders in each row
                for col, key in zip(cols, slider_keys[i:i + 2]):  # Display two sliders per row
                    with col:
                        st.session_state['slider_params'][key] = st.slider(
                            key, 1, 7, st.session_state['slider_params'][key], format="%d")

            # Place the Initialize chat button directly below the sliders
            st.button("Initialize chat", on_click=self.handle_initialize_button_click,
                      disabled=st.session_state['initialized'], key="initialize_chat")

        # Column 2: Main UI for chat log and message input
        with col2:
            st.title("Character Prototyping")

            st.text_area("Your Message:", placeholder='Type your message here...', height=100, key='user_input',
                         disabled=st.session_state['chatbot'] is None)
            st.button("Send Message", on_click=self.handle_send_button_click,
                      disabled=st.session_state['chatbot'] is None)

            col21, col22 = st.columns([3, 1])  # Chat log and rationale/expression
            with col21:
                st.text_area("Chat Log:", height=340, key='chat_log', disabled=True)

                # Display chat history toggle button
                if st.button("Toggle Chat History"):
                    st.session_state['show_chat_history'] = not st.session_state['show_chat_history']

                # Conditionally display chat history
                if st.session_state['show_chat_history']:
                    self.display_chat_history()

                # JavaScript for autoscroll in chat log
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

            with col22:
                st.text_area("Expression:", value=st.session_state['expressions'], height=50, key='facial_expressions',
                             disabled=True)
                st.text_area("Rationale:", value=st.session_state['rationale'], height=200, key='rationale_area',
                             disabled=True)

        # Column 3: Log saving and control buttons
        with col3:
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            if 'logs_filename' not in st.session_state:
                st.session_state['logs_filename'] = datetime.now().strftime("%d_%m_%Y_%H_%M")
            st.text_input('Logs filename:', key='logs_filename')
            st.button("Save Logs", on_click=self.handle_logs_button_click,
                      disabled=st.session_state['chatbot'] is None)

            st.markdown("<hr>", unsafe_allow_html=True)

            st.button("Evaluate Character State", on_click=self.handle_evaluate_character_button_click,
                      disabled=st.session_state['chatbot'] is None)
            st.button("Restart interface", on_click=self.handle_restart_button_click,
                      disabled=st.session_state['chatbot'] is None)
            st.button("Force Parameters", disabled=True)

    def display_chat_history(self):
        """Display the chat history with expandable sections."""
        st.header("Chat History")
        if os.path.exists('chat_history.txt'):
            with open('chat_history.txt', 'r') as f:
                chats = f.read().split('\n\n')  # Split chats by empty lines

            for i, chat in enumerate(chats):
                with st.expander(f"Chat Session {i + 1}"):
                    st.text(chat)
        else:
            st.write("No chat history available.")

    def handle_initialize_button_click(self):
        """Handle the Initialize button click event."""
        try:
            text_prompt = self.text_prompt

            # Instantiate each prompt with the same TextPrompt instance
            prompt1 = Prompt1(prompts=self.prompts, text_prompt=text_prompt)
            prompt2 = Prompt2(prompts=self.prompts, text_prompt=text_prompt)
            prompt3 = Prompt3(prompts=self.prompts, text_prompt=text_prompt)
            prompt6 = Prompt6(prompts=self.prompts, text_prompt=text_prompt)

            llm_model = st.session_state['llm_selector']
            st.session_state['chatbot'] = text_prompt
            st.session_state['chatbot'].initialize_llm(*llm_model.split())
            st.session_state['chatbot'].initialize_llm_chains(text_prompt=text_prompt)

            if not st.session_state['chatbot'].check_initialization():
                raise RuntimeError("Some prompts or chains are not properly initialized.")

            slider_params = {param.lower().replace(" ", "_"): value for param, value in
                             st.session_state['slider_params'].items()}
            st.session_state['chatbot'].update_character_state(slider_params, text_prompt=text_prompt)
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
            self.logger.debug(f"Received user input: {user_input}")

            # Get a response from the LLM
            response, rationale, expressions = st.session_state['chatbot'].generate_response(user_input)
            self.logger.debug(f"Generated responses: {expressions}\n{response}\n{rationale}")

            # Update UI after response
            self.update_ui_after_response(response, rationale, expressions)

            # Store rationale and expressions for each interaction
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            char_state = {k: v for k, v in st.session_state['chatbot'].character_state.items() if k != "rationale"}
            interaction_log_entry = (f'TIMESTAMP: {timestamp}\n'
                                     f'USER: {user_input}\n'
                                     f'------------------------\n'
                                     f'CHARACTER: {response}\n'
                                     f'------------------------\n'
                                     f'RATIONALE: {rationale}\n'
                                     f'------------------------\n'
                                     f'EXPRESSIONS: {expressions}\n'
                                     f'------------------------\n'
                                     f'CHARACTER STATE: {char_state}\n')

            # Save chat log to file
            with open('chat_history.txt', 'a') as f:
                f.write(interaction_log_entry + '\n\n')

            # Append to session state interaction log
            st.session_state['interaction_log'] += interaction_log_entry
            if not self.character_evaluated:
                st.session_state['interaction_log'] += (
                    '=====================================\n'
                    '======================================\n')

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

            st.session_state['chatbot'].update_character_state(evaluated_params, text_prompt=self.text_prompt)
            self.print_character_state()
            self.update_sliders(evaluated_params)

            # Log the evaluation event
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.session_state[
                'interaction_log'] += (f'ACTION: Character state evaluated\n'
                                       f'NEW PARAMETERS: {evaluated_params}\n'
                                       f'=====================================\n'
                                       f'======================================\n')
            self.character_evaluated = True

            st.success("Character evaluation successful!")

        except Exception as e:
            self.logger.error(f"Failed to evaluate character state: {e}")
            st.error("Failed to evaluate character state!")

    def update_ui_after_response(self, response, rationale, expressions):
        """Update the UI after receiving a response from the LLM."""
        st.session_state['chat_log'] += f'Character: {response}\n\n'
        st.session_state['rationale'] = rationale
        st.session_state['expressions'] = '\n'.join(
            f"{field}: {expression}" for field, expression in expressions.items())
        st.session_state['user_input'] = ''

    def update_sliders(self, evaluated_params):
        """Update sliders based on evaluated parameters."""
        for param in st.session_state['slider_params']:
            st.session_state['slider_params'][param] = evaluated_params[param.lower().replace(" ", "_")]

    def print_character_state(self):
        """Print character state excluding rationale."""
        char_state = {k: v for k, v in st.session_state['chatbot'].character_state.items() if k != "rationale"}
        st.session_state[
            'chat_log'] += f"\n========================\nUPDATED CHARACTER PARAMS\n========================\n{char_state}\n========================\n"

    def handle_logs_button_click(self):
        """Save logs to a file."""
        try:
            model = st.session_state['llm_selector']
            rationale = st.session_state['rationale']
            expressions = st.session_state['expressions']
            psych_theory = self.prompts['psych_theory'].split('\n', 1)[0].strip()
            self.drive_manager.save_log_file(
                st.session_state['interaction_log'],
                st.session_state['logs_filename'],
                "Character_prompts",
                model,
                rationale,
                expressions,
                psychological_theory=psych_theory
            )
            st.success("Logs saved!")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
            st.error("Failed to save logs!")