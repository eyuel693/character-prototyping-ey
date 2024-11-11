import os
import markdown
import streamlit as st
from streamlit.components.v1 import html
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

        self.subpersonality_options = [
            'Crazy goth artist', 'Curious nerd', 'Serious business lady'
        ]

        self.psychological_theories = [
            'Dorners Psi Theory', 'Five Factor Model', 'Spiral Dynamics'
        ]

        self.selected_psychological_theory = None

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
        # Call reset_session_state to ensure the session state is initialized first
        if 'chatbot' not in st.session_state:
            self.reset_session_state()

        # Configure Widgets
        self.configure_widgets()

    def reset_session_state(self):
        """Reset all session states to their initial values."""
        st.session_state.update({
            'initialized': 0,
            'chatbot': None,
            'chat_log': '',  # Initialize chat_log here
            'user_message': '',
            'chat_history': '',
            'rationale': '',
            'expressions': '',
            'interaction_log': '',  # Initialize interaction_log here
            'psi_theory_slider_params': {
                "Emotional valence": 4,
                "Arousal level": 4,
                "Selection threshold": 4,
                "Resolution level": 4,
                "Goal directedness": 4,
                "Securing rate": 4
            },
            'ffm_slider_params': {
                "Openness": 4,
                "Conscientiousness": 4,
                "Extraversion": 4,
                "Agreeableness": 4,
                "Neuroticism": 4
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
            },
            'logs_filename': datetime.now().strftime("%d_%m_%Y_%H_%M"),  # Initialize logs_filename here
            'user_input': '',
            'llm_selector': self.llm_options[0],
            'stored_chat_history': []
        })

    def set_subpersonality_params(self, subpersonality):
        if subpersonality == 'CGA':
            st.session_state['psi_theory_slider_params'] = {
                "Emotional valence": 6,
                "Arousal level": 7,
                "Selection threshold": 7,
                "Resolution level": 2,
                "Goal directedness": 2,
                "Securing rate": 4
            }
            st.session_state['ffm_slider_params'] = {
                "Openness": 6,
                "Conscientiousness": 2,
                "Extraversion": 4,
                "Agreeableness": 2,
                "Neuroticism": 6
            }
        elif subpersonality == 'CN':
            st.session_state['psi_theory_slider_params'] = {
                "Emotional valence": 4,
                "Arousal level": 4,
                "Selection threshold": 4,
                "Resolution level": 4,
                "Goal directedness": 4,
                "Securing rate": 4
            }
            st.session_state['ffm_slider_params'] = {
                "Openness": 6,
                "Conscientiousness": 4,
                "Extraversion": 4,
                "Agreeableness": 4,
                "Neuroticism": 6
            }
        elif subpersonality == 'SBL':
            st.session_state['psi_theory_slider_params'] = {
                "Emotional valence": 3,
                "Arousal level": 4,
                "Selection threshold": 6,
                "Resolution level": 6,
                "Goal directedness": 7,
                "Securing rate": 3
            }
            st.session_state['ffm_slider_params'] = {
                "Openness": 6,
                "Conscientiousness": 7,
                "Extraversion": 4,
                "Agreeableness": 2,
                "Neuroticism": 4
            }

    def configure_widgets(self):
        """Setup LLM selector, parameter sliders, buttons, and text areas."""
        colu1, colu2, colu3 = st.columns([1, 3, 1])

        with colu2:
            with st.form(key="spt"):
                column1, column2 = st.columns([5, 1])
                with column1:
                    self.selected_psychological_theory = st.selectbox(
                        'Select Psychological Theory',
                        self.psychological_theories,
                        key='selected_psychological_theory',
                        disabled=False
                    )
                with column2:
                    st.form_submit_button('Apply', on_click=self.handle_apply_button_click)
        st.markdown(
            f"""
            <div style="text-align: center; font-size: 20px;">
                Psychological Theory: {self.selected_psychological_theory}
            </div>
            """,
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns([1, 3, 1])

        # Remove the padding from top till content
        st.markdown("""
            <style>
                .block-container { padding-top: 3rem !important; }
            </style>
        """, unsafe_allow_html=True)

        # Column 1: LLM selection and control buttons
        with col1:
            selected_subpersonality = st.radio(
                "Subpersonality",
                options=["Custom", "CGA", "CN", "SBL"],
                key='selected_subpersonality',
                horizontal=True,
                help="Select a subpersonality: CGA (Crazy Goth Artist), CN (Curious Nerd), SBL (Serious Business Lady)"
            )

            if selected_subpersonality != "None":
                self.set_subpersonality_params(selected_subpersonality)

            sliders_disabled = selected_subpersonality != "Custom"

            with st.form(key='llm_form'):
                st.selectbox('Select LLM', self.llm_options, key='llm_selector',
                             disabled=st.session_state['initialized'] > 0)

                if self.selected_psychological_theory == 'Dorners Psi Theory':
                    slider_keys = list(st.session_state['psi_theory_slider_params'].keys())
                    for i in range(0, len(slider_keys), 2):
                        cols = st.columns(2)
                        for col, key in zip(cols, slider_keys[i:i + 2]):
                            with col:
                                st.session_state['psi_theory_slider_params'][key] = st.slider(
                                    key, 1, 7, st.session_state['psi_theory_slider_params'][key], format="%d",
                                    disabled=sliders_disabled)
                elif self.selected_psychological_theory == 'Five Factor Model':
                    slider_keys = list(st.session_state['ffm_slider_params'].keys())
                    for i in range(0, len(slider_keys), 2):
                        cols = st.columns(2)  # Create two columns for sliders in each row
                        for col, key in zip(cols, slider_keys[i:i + 2]):  # Display two sliders per row
                            with col:
                                st.session_state['ffm_slider_params'][key] = st.slider(
                                    key, 1, 7, st.session_state['ffm_slider_params'][key], format="%d",
                                    disabled=sliders_disabled)

                elif self.selected_psychological_theory == 'Spiral Dynamics':
                    slider_keys = list(st.session_state['spiral_dynamics_slider_params'].keys())
                    for i in range(0, len(slider_keys), 2):
                        cols = st.columns(2)
                        for col, key in zip(cols, slider_keys[i:i + 2]):
                            with col:
                                st.session_state['spiral_dynamics_slider_params'][key] = st.slider(
                                    key, 1, 7, st.session_state['spiral_dynamics_slider_params'][key], format="%d",
                                    disabled=sliders_disabled)

                st.form_submit_button("Initialize chat", on_click=self.handle_initialize_button_click,
                                      disabled=st.session_state['initialized'] > 0)

            if 'character_state' not in st.session_state:
                st.session_state['character_state'] = ''
            st.markdown(st.session_state['character_state'], unsafe_allow_html=True)

        # Column 2: Main UI for chat log and message input
        with col2:
            with st.form(key='chat_form'):
                # Display chat history
                st.session_state['chat_history'] += st.session_state['user_message'] + "\n" + st.session_state[
                    'chat_log'] + "\n"
                st.session_state['user_message'] = ''
                st.session_state['chat_log'] = ''

                # Break the chat history into lines
                lines = st.session_state['chat_history'].strip().split('\n')
                chat_segments = []
                current_segment = []

                # Group lines belonging to the same speaker
                for line in lines:
                    if line.startswith("User:") or line.startswith("Character:"):
                        if current_segment:
                            chat_segments.append(current_segment)
                        current_segment = [line]
                    else:
                        current_segment.append(line)
                if current_segment:
                    chat_segments.append(current_segment)

                # Display the chat segments
                chat_html = '''
                <style>
                    #chat-box::-webkit-scrollbar {
                        width: 10px;
                    }
                    #chat-box::-webkit-scrollbar-track {
                        background: #353935;
                    }
                    #chat-box::-webkit-scrollbar-thumb {
                        background-color: grey;
                        border-radius: 10px;
                        border: 3px solid #353935;
                    }
                </style>
                <div style="display: flex; flex-direction: column; gap:10px; width:100%; height: 350px; overflow-y: auto; padding-right: 10px;" id="chat-box">
                '''

                for segment in chat_segments:
                    speaker_line = segment[0]
                    message_lines = segment[1:]

                    if speaker_line.startswith("User:"):
                        user_message = speaker_line.replace("User:", "").strip() + "\n" + "\n".join(message_lines)
                        chat_html += (f'<div '
                                      f'style="background-color: grey;'
                                      f'text-align: left;'
                                      f'padding: 10px;'
                                      f'border-radius: 10px;'
                                      f'font-size: 17px;'
                                      f'display: inline-block;'
                                      f'float: right;'
                                      f'word-wrap: break-word;'
                                      f'align-self: right;'
                                      f'margin-left: auto;'
                                      f'max-width: 60%;'
                                      f'font-family: Helvetica;'
                                      f'color: #f0f0f0">{user_message}</div>')

                    elif speaker_line.startswith("Character:"):
                        character_message = speaker_line.replace("Character:", "").strip() + "\n" + "\n".join(
                            message_lines)
                        character_message_html_content = markdown.markdown(character_message)
                        chat_html += (f'<div '
                                      f'style="font-size: 17px;'
                                      f'max-width: 500px;'
                                      f'word-wrap: break-word;'
                                      f'background-color: #353935;'
                                      f'padding-left: 15px;'
                                      f'border-radius: 10px;'
                                      f'font-family: Helvetica;'
                                      f'color: #f0f0f0">{character_message_html_content}</div>')

                chat_html += '</div>'

                chat_html += '''
                <script>
                    function scroll_chat_log(){
                        const chatLog = document.getElementById("chat-box");
                        if(chatLog) chatLog.scrollTop = chatLog.scrollHeight;
                    }
                    scroll_chat_log();
                </script>
                '''

                html(chat_html, height=350, scrolling=False)

                st.text_area("Your Message:", placeholder='Type your message here...', height=50, key='user_input',
                             disabled=st.session_state['chatbot'] is None)
                st.form_submit_button("Send Message", on_click=self.handle_send_button_click,
                                      disabled=st.session_state['chatbot'] is None)

        # Column 3: Log saving and control buttons
        with col3:
            with st.form(key='logs_form'):
                if 'logs_filename' not in st.session_state:
                    st.session_state['logs_filename'] = datetime.now().strftime("%d_%m_%Y_%H_%M")
                st.text_input('Logs filename:', key='logs_filename')
                st.form_submit_button("Save Logs", on_click=self.handle_logs_button_click,
                                      disabled=st.session_state['chatbot'] is None)

            st.text_area("Expression:", value=st.session_state['expressions'], height=20, key='facial_expressions',
                         disabled=True)
            st.text_area("Rationale:", value=st.session_state['rationale'], height=200, key='rationale_area',
                         disabled=True)

            st.markdown("<hr>", unsafe_allow_html=True)

            left, middle, right = st.columns(3)
            left.button("Evaluate Character State", on_click=self.handle_evaluate_character_button_click,
                        disabled=st.session_state['chatbot'] is None, use_container_width=True)
            middle.button("Restart interface", on_click=self.handle_restart_button_click,
                          disabled=st.session_state['chatbot'] is None, use_container_width=True)
            right.button("Force Parameters", on_click=self.handle_force_parameters_button_click,
                         disabled=st.session_state['chatbot'] is None, use_container_width=True)

    def handle_apply_button_click(self):
        """ Handle theory change"""
        try:
            # Retrieve stored chat history from session state
            previous_chat_history = st.session_state.get("stored_chat_history", [])

            # Add a special message to indicate the change in theory
            theory_change_message = {
                "role": "system",
                "content": f"The psychological theory has been changed to {st.session_state['selected_psychological_theory']}. If you encounter factual questions that may be conflicting between the chat history and the current theory, please prioritize facts or behaviours in the current thoery."
            }

            # Apply the new theory by calling the initialization with theory change
            self.selected_psychological_theory = st.session_state['selected_psychological_theory']
            self.handle_initialize_button_click(theory_change=True)

            # Add the special message to the chat history
            self.text_prompt.get_by_session_id(self.text_prompt.session_id).add_message(theory_change_message)

            # Restore the chat history back into text_prompt after theory change
            for message in previous_chat_history:
                self.text_prompt.get_by_session_id(self.text_prompt.session_id).add_message(message)

            # Re-store the restored chat history in session state
            st.session_state["stored_chat_history"] = previous_chat_history
            st.toast("Theory changed successfully!", icon="✅")

        except Exception as e:
            self.logger.error(f"Failed to change theory: {e}")
            st.toast("Failed to change theory!", icon="❌")

    def handle_initialize_button_click(self, theory_change=False):
        """Handle the Initialize button click event."""
        st.session_state['initialized'] += 1
        if st.session_state['initialized'] > 1:
            if not theory_change:
                return

        try:
            text_prompt = self.text_prompt

            # Set the selected subpersonality
            selected_subpersonality = st.session_state['selected_subpersonality']
            if selected_subpersonality == "Custom":
                print("here")
                self.prompts['subpersonality'] = "No specific subpersonality selected. Just use the psychological parameters"
            else:
                self.prompts['subpersonality'] = self.prompts[
                    f"{selected_subpersonality.lower().replace(' ', '_')}_subpersonality"]


            # print(self.prompts['subpersonality'])

            slider_params = None
            if self.selected_psychological_theory == 'Dorners Psi Theory':
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                                 st.session_state['psi_theory_slider_params'].items()}
            elif self.selected_psychological_theory == 'Five Factor Model':
                self.prompts['psych_theory'] = self.prompts['five_factor_model']
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                                 st.session_state['ffm_slider_params'].items()}
            elif self.selected_psychological_theory == 'Spiral Dynamics':
                self.prompts['psych_theory'] = self.prompts['spiral_dynamics_theory']
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                                 st.session_state['spiral_dynamics_slider_params'].items()}
            # slider_params = {param.lower().replace(" ", "_"): value for param, value in
            #                  st.session_state['slider_params'].items()}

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


            st.session_state['chatbot'].update_character_state(slider_params, text_prompt=text_prompt)
            self.print_character_state()
            if not theory_change:
                st.toast("Chat is initialized!", icon="🤝")

        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            st.toast("Failed to initialize!", icon="❌")

    def handle_send_button_click(self):
        """Handle the Send button click event."""
        try:
            user_input = st.session_state['user_input']

            if not user_input:
                st.warning("Please enter a message before sending.")
                return

            # Update chat log with user input
            st.session_state['chat_history'] += f"User: {user_input}\n"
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

            # Append to session state interaction log
            st.session_state['interaction_log'] += interaction_log_entry
            if not self.character_evaluated:
                st.session_state['interaction_log'] += (
                    '=====================================\n'
                    '======================================\n')

            st.toast("Message sent successfully!", icon="✅")

        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            st.toast("Failed to send message!", icon="❌")

    def handle_restart_button_click(self):
        """Restart the entire interface."""
        try:
            self.reset_session_state()
            st.toast("Interface restarted successfully!", icon="✅")

        except Exception as e:
            self.logger.error(f"Restart failed: {e}")
            st.toast("Failed to restart interface!", icon="❌")

    def handle_evaluate_character_button_click(self):
        """Handle the Evaluate Character State button click event."""
        try:
            # Check if the chat history is empty
            if not st.session_state['chat_history'].strip():
                st.toast("Please interact with Desi first!", icon="❌")
                return

            evaluated_params = st.session_state['chatbot'].evaluate_character(theory=self.selected_psychological_theory)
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

            st.toast("Character evaluation successful!", icon="✅")

        except Exception as e:
            self.logger.error(f"Failed to evaluate character state: {e}")
            st.toast("Failed to evaluate character state!", icon="❌")

    def update_ui_after_response(self, response, rationale, expressions):
        """Update the UI after receiving a response from the LLM."""
        st.session_state['chat_log'] += f'Character: {response}\n\n'
        st.session_state['rationale'] = rationale
        st.session_state['expressions'] = '\n'.join(
            f"{field}: {expression}" for field, expression in expressions.items())
        st.session_state['user_input'] = ''

    def update_sliders(self, evaluated_params):
        """Update sliders based on evaluated parameters."""
        if self.selected_psychological_theory == 'Dorners Psi Theory':
            for param in st.session_state['psi_theory_slider_params']:
                st.session_state['psi_theory_slider_params'][param] = evaluated_params[param.lower().replace(" ", "_")]
        elif self.selected_psychological_theory == 'Five Factor Model':
            for param in st.session_state['ffm_slider_params']:
                st.session_state['ffm_slider_params'][param] = evaluated_params[param.lower().replace(" ", "_")]
        elif self.selected_psychological_theory == 'Spiral Dynamics':
            for param in st.session_state['spiral_dynamics_slider_params']:
                st.session_state['spiral_dynamics_slider_params'][param] = evaluated_params[
                    param.lower().replace(" ", "_")]

    def print_character_state(self):
        """Update character state excluding rationale with advanced styles and decreased font size."""
        char_state = {k: v for k, v in st.session_state['chatbot'].character_state.items() if k != "rationale"}
        char_state_html = f"""
        <div style="font-size: 16px; border: 2px solid #353935; border-radius: 10px; color: white;">
            <h3 style="margin-top: 0; text-align: center;">  Updated Character Params</h3>
            <table style="width: 100%; border-collapse: collapse; text-align: center;">
                <thead>
                    <tr>
                        <th style="border: 1px solid #444; padding: 10px;">Parameter</th>
                        <th style="border: 1px solid #444; padding: 10px;">Value</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(f'<tr><td style="border: 1px solid #444; padding: 10px;">{k.capitalize()}</td><td style="border: 1px solid #444; padding: 10px;">{v}</td></tr>' for k, v in char_state.items())}
                </tbody>
            </table>
        </div>
        """
        st.session_state['character_state'] = char_state_html

    def handle_logs_button_click(self):
        """Save logs to a file."""
        try:
            model = st.session_state['llm_selector']
            rationale = st.session_state['rationale']
            expressions = st.session_state['expressions']
            psychological_theory = self.prompts['psych_theory'].split('\n', 1)[0].strip()
            self.drive_manager.save_log_file(
                st.session_state['interaction_log'],
                st.session_state['logs_filename'],
                "Character_prompts",
                model,
                rationale,
                expressions,
                psychological_theory=psychological_theory
            )
            st.toast("Logs saved!", icon="✅")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
            st.toast("Failed to save logs!", icon="❌")

    def handle_force_parameters_button_click(self):
        """Handle the Force Parameters button click event."""
        try:
            slider_params = None
            if self.selected_psychological_theory == "Dorners Psi Theory":
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                             st.session_state['psi_theory_slider_params'].items()}
            elif self.selected_psychological_theory == 'Five Factor Model':
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                                 st.session_state['ffm_slider_params'].items()}
            elif self.selected_psychological_theory == 'Spiral Dynamics':
                slider_params = {param.lower().replace(" ", "_"): value for param, value in
                                 st.session_state['spiral_dynamics_slider_params'].items()}
            st.session_state['chatbot'].update_character_state(slider_params, text_prompt=self.text_prompt)
            self.print_character_state()
            st.toast("Character parameters updated successfully!", icon="✅")
        except Exception as e:
            self.logger.error(f"Failed to update character parameters: {e}")
            st.toast("Failed to update character parameters!", icon="❌")