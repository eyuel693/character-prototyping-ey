from chatbot_service import ChatbotLLM
from file_service import FileManager
from utils import setup_logging
import streamlit as st

class ChatbotUI:
    def __init__(self):
        # Initialize LLM options
        self.llm_options = [
            'OpenAI gpt-3.5-turbo', 'OpenAI gpt-4o', 'OpenAI gpt-4-turbo',
            'Anthropic claude-3-haiku-20240307', 'Anthropic claude-3-5-sonnet-20240620',
            'Anthropic claude-3-opus-20240229', 'MistralAI open-mistral-7b',
            'MistralAI mistral-large-latest', 'Llama3.1 Meta-Llama-3.1-8B-Instruct',
            'Llama3.1 Meta-Llama-3.1-70B-Instruct', 'Llama3.1 Meta-Llama-3.1-405B-Instruct'
        ]

        # Initialize File Manager and load prompts
        self.file_manager = FileManager()
        setup_logging()
        prompts = self.file_manager.load_prompts()

        # Initialize Chatbot and Logger
        self.chatbot = ChatbotLLM(prompts=prompts)
        self.logger = logging.getLogger(__name__)

        # Streamlit UI components
        self.configure_widgets()
        self.bind_events()

    def configure_widgets(self):
        """Setup LLM selector, parameter sliders, buttons, and text areas."""
        
        # Streamlit UI components
        self.llm_selector = st.selectbox('Select LLM:', self.llm_options)

        # Sliders for character parameters
        self.slider_params = {
            "Emotional valence": 4,
            "Arousal level": 4,
            "Selection threshold": 4,
            "Resolution level": 4,
            "Goal directedness": 4,
            "Securing rate": 4
        }
        
        for key, val in self.slider_params.items():
            st.slider(key, 1, 7, val)

        # Buttons
        self.initialize_button = st.button("Initialize chat")
        self.restart_button = st.button("Restart interface", disabled=True)
        self.send_button = st.button("Send Message", disabled=True)
        self.evaluate_character_button = st.button("Evaluate character state", disabled=True)
        self.logs_button = st.button("Save logs", disabled=True)
        self.logs_filename = st.text_input(
            'Logs filename:', value=datetime.now().strftime("%d_%m_%Y_%H_%M")
        )

        # Text areas for chat log, rationale, and expressions
       
        self.user_input = st.text_area("Your Message:", placeholder='Type your message here...', height=100, disabled=True)
        self.rationale_area = st.text_area("Rationale:", value='', height=100)
        self.facial_expressions = st.text_area("Expression:", value='', height=100)
        self.chat_log = st.text_area("Chat Log:", value='', height=300)

    def handle_logs_button_click(self):
        """Save logs to a file."""
        try:
            self.file_manager.save_logs(self.chat_log, self.logs_filename)
            st.success("Logs saved!")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
            st.error("Failed to save logs!")

    def handle_restart_button_click(self):
        """Restart the entire interface."""
        try:
            # Reset chatbot and logger
            self.chatbot = ChatbotLLM(prompts=self.drive_manager.load_prompts())
            self.logger = logging.getLogger(__name__)

            # Reset UI components
            self.reset_ui()
            st.success("Interface restarted successfully!")

        except Exception as e:
            self.logger.error(f"Restart failed: {e}")
            st.error("Failed to restart interface!")

    def reset_ui(self):
        """Reset all UI components to their initial states."""
        self.user_input = ''
        self.chat_log = ''
        self.rationale_area = ''
        self.facial_expressions = ''
                
        for param in self.slider_params:
            self.slider_params[param] = 4  # Reset slider values to 4

    def handle_send_button_click(self):
        """Handle the Send button click event."""
        try:
            user_input = self.user_input

            # Update chat log with user input
            self.chat_log += f'User: {user_input}\n'
            self.facial_expressions = "Updating..."
            self.logger.debug(f"Received user input: {user_input}")

            # Get a response from the LLM
            response, rationale, expressions = self.chatbot.generate_response(user_input)
            self.logger.debug(f"Generated responses: {expressions}\n{response}\n{rationale}")

            # Update UI after response
            self.update_ui_after_response(response, rationale, expressions)
            st.success("Message sent successfully!")

        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            st.error("Failed to send message!")

    def update_ui_after_response(self, response, rationale, expressions):
        """Update the UI after receiving a response from the LLM."""
        self.chat_log += f'Character: {response}\n\n'
        self.rationale_area = rationale
        self.facial_expressions = '\n'.join(f"{field}: {expression}" for field, expression in expressions.items())
        self.user_input = ''

    def print_character_state(self):
        """Print character state excluding rationale."""
        char_state = {k: v for k, v in self.chatbot.character_state.items() if k != "rationale"}
        self.chat_log += f"\n========================\nUPDATED CHARACTER PARAMS\n========================\n{char_state}\n========================\n"

    def handle_initialize_button_click(self):
        """Handle the Initialize button click event."""
        try:
            if self.chatbot.llm is None:
                llm_model = self.llm_selector
                self.chatbot.initialize_llm(*llm_model.split())
                self.chatbot.initialize_llm_chains()

            slider_params = {param.lower().replace(" ", "_"): value for param, value in self.slider_params.items()}
            self.chatbot.update_character_state(slider_params)
            self.print_character_state()
            self.initialize_button = st.button()

            
            # Buttons
            self.initialize_button = st.button("Initialize chat", disabled=True)
            self.restart_button = st.button("Restart interface")
            self.send_button = st.button("Send Message")
            self.evaluate_character_button = st.button("Evaluate character state")
            self.logs_button = st.button("Save logs")

        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            st.error("Failed to initialize!")

    def handle_evaluate_character_button_click(self):
        """Handle the Evaluate Character State button click event."""
        try:
            evaluated_params = self.chatbot.evaluate_character()
            self.logger.info(f"Evaluated character parameters: {evaluated_params}")

            self.chatbot.update_character_state(evaluated_params)
            self.print_character_state()
            self.update_sliders(evaluated_params)

            st.success("Character evaluation successful!")

        except Exception as e:
            self.logger.error(f"Failed to evaluate character state: {e}")
            st.error("Failed to evaluate character state!")

    def update_sliders(self, evaluated_params):
        """Update sliders based on evaluated parameters."""
        for param in self.slider_params:
            self.slider_params[param] = evaluated_params[param.lower().replace(" ", "_")]

    def bind_events(self):
        """Bind event handlers to UI elements."""
        if self.initialize_button:
            self.handle_initialize_button_click()
        if self.restart_button:
            self.handle_restart_button_click()
        if self.send_button:
            self.handle_send_button_click()
        if self.evaluate_character_button:
            self.handle_evaluate_character_button_click()
        if self.logs_button:
            self.handle_logs_button_click()
