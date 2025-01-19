from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import markdown
from app.chatbot.drive_manager import DriveManager
import os
from dotenv import load_dotenv
from flask_executor import Executor

from app.chatbot.prompts.prompt1 import Prompt1
from app.chatbot.prompts.prompt2 import Prompt2
from app.chatbot.prompts.prompt3 import Prompt3
from app.chatbot.prompts.prompt6 import Prompt6
from app.chatbot.prompts.text_prompt import TextPrompt
from app.chatbot.utils import setup_logging

load_dotenv()
setup_logging()

download_status = {'complete': False}

credential_file = os.getenv('GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH')
drive_manager = DriveManager(service_account_file=credential_file,
                             scopes=['https://www.googleapis.com/auth/drive'])
prompts = drive_manager.load_prompts()
text_prompt = TextPrompt(prompts=prompts)

def update_subpersonality(prompts, subpersonality):
    """
    Update the subpersonality in prompts dictionary based on selection.
    
    Args:
        prompts (dict): The prompts dictionary to update
        subpersonality (str): The selected subpersonality or "custom"
    """
    if subpersonality == "custom":
        prompts['subpersonality'] = "No specific subpersonality selected. Just use the psychological parameters"
    else:
        subpersonality_short = ''.join(word[0] for word in subpersonality.split())
        prompts['subpersonality'] = prompts[f"{subpersonality_short.lower()}_subpersonality"]

def create_app():
    """
    Configure and return a new Flask application instance.

    Returns:
        A configured Flask application ready to run.
    """
    app = Flask(__name__)
    app.secret_key = os.urandom(24)
    executor = Executor(app)

    # Store the drive_manager instance in the Flask app configuration
    app.config['drive_manager'] = drive_manager

    # Dictionary to store initial slider values for each subpersonality
    subpersonality_params = {
        'CGA': {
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
        },
        'CN': {
            'psi_theory_slider_params': {
                "Emotional valence": 4,
                "Arousal level": 4,
                "Selection threshold": 4,
                "Resolution level": 3,
                "Goal directedness": 4,
                "Securing rate": 4
            },
            'ffm_slider_params': {
                "Openness": 6,
                "Conscientiousness": 4,
                "Extraversion": 4,
                "Agreeableness": 4,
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
        },
        'SBL': {
            'psi_theory_slider_params': {
                "Emotional valence": 3,
                "Arousal level": 4,
                "Selection threshold": 6,
                "Resolution level": 6,
                "Goal directedness": 7,
                "Securing rate": 3
            },
            'ffm_slider_params': {
                "Openness": 6,
                "Conscientiousness": 7,
                "Extraversion": 4,
                "Agreeableness": 2,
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
            }
        }
    }

    @app.route('/')
    def index():
        """
        Displays the index.html if the user is authenticated.
        
        Returns:
            Redirects to the login if unauthenticated. Otherwise, renders the 'index.html' template with options.
        """
        if not session.get('authenticated'):
            return redirect(url_for('login'))

        session['interaction_log'] = ''

        psychological_theories = ['Dorners Psi Theory', 'Five Factor Model', 'Spiral Dynamics']
        llm_options = [
            'OpenAI gpt-4o', 'OpenAI gpt-4-turbo', 'OpenAI gpt-3.5-turbo',
            'Anthropic claude-3-haiku-20240307', 'Anthropic claude-3-5-sonnet-20240620',
            'Anthropic claude-3-opus-20240229', 'MistralAI open-mistral-7b',
            'MistralAI mistral-large-latest', 'Llama3.1 Meta-Llama-3.1-8B-Instruct',
            'Llama3.1 Meta-Llama-3.1-70B-Instruct', 'Llama3.1 Meta-Llama-3.1-405B-Instruct'
        ]
        subpersonality_options = ['Crazy goth artist', 'Curious nerd', 'Serious business lady']

        return render_template('index.html', psychological_theories=psychological_theories,
                               subpersonality_options=subpersonality_options, llm_options=llm_options)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """
        Handle user authentication using a passcode.
        
        Returns:
            Redirects to 'download_prompts' on success. Renders 'login.html' with an error message on failure.      
        """
        if request.method == 'POST':
            passcode = request.form.get('passcode')
            if passcode == os.getenv('INITIAL_PASSCODE'):
                session['authenticated'] = True
                return redirect(url_for('download_prompts'))
            else:
                flash('Invalid passcode. Please try again.')
        return render_template('login.html')

    @app.route('/download_prompts')
    def download_prompts():
        """
        Start downloading prompts in the background.

        Returns:
            Redirects to login if unauthenticated. Otherwise, renders 'download_prompts.html'.
        """
        if not session.get('authenticated'):
            return redirect(url_for('login'))

        # Start the download in a background task
        executor.submit(download_prompts_task)
        return render_template('download_prompts.html')

    def download_prompts_task():
        """
        Download the 'Character_prompts' folder and set the complete in download_status dictionary to true.
        """
        drive_manager.download_folder_by_name('Character_prompts', 'Character_prompts')

        # Set the global variable to indicate the download is complete
        download_status['complete'] = True

    @app.route('/check_download_status')
    def check_download_status():
        """
        Report the current status of the download process.

        Returns:
            JSON with status indicating 'complete' or 'in_progress'.
        """
        if download_status['complete']:
            return jsonify({'status': 'complete'})
        return jsonify({'status': 'in_progress'})

    @app.route('/initialize', methods=['POST'])
    def initialize():
        """
        Intializes chat based on the selected llm,subpersonality and slider parameter values.
        
        Returns:
           JSON with 'success' and character state on success. JSON with 'error' status on failure.
        """
        try:
            data = request.get_json()
            theory = data.get('theory')
            if theory == 'Five Factor Model':
                prompts['psych_theory'] = prompts['five_factor_model']
            elif theory == 'Spiral Dynamics':
                prompts['psych_theory'] = prompts['spiral_dynamics_theory']

            llm_model = data.get('llm')
            slider_params = data.get('sliders')
            subpersonality = data.get('subpersonality')
            update_subpersonality(prompts, subpersonality)

            # Instantiate each prompt with the same TextPrompt instance
            prompt1 = Prompt1(prompts=prompts, text_prompt=text_prompt)
            prompt2 = Prompt2(prompts=prompts, text_prompt=text_prompt)
            prompt3 = Prompt3(prompts=prompts, text_prompt=text_prompt)
            prompt6 = Prompt6(prompts=prompts, text_prompt=text_prompt)

            text_prompt.initialize_llm(*llm_model.split())
            text_prompt.initialize_llm_chains(text_prompt=text_prompt)

            if not text_prompt.check_initialization():
                raise RuntimeError("Some prompts or chains are not properly initialized.")

            text_prompt.update_character_state(slider_params, text_prompt=text_prompt)

            # Store the initialized TextPrompt instance in the Flask application context
            app.config['text_prompt'] = text_prompt

            return jsonify(
                {
                    'status': 'success',
                    'character_state': text_prompt.character_state,
                }
            )
        except Exception as e:
            print(f"Initialization failed: {e}")
            return jsonify({'status': 'error'})

    @app.route('/get_params', methods=['POST'])
    def get_params():
        """
        Get slider parameters from subpersonality_params dictionary based on the subpersonailty selected.

        Returns:
            JSON with slider parameter values.
        """
        subpersonality = request.json.get('subpersonality')
        params = subpersonality_params.get(subpersonality, {})
        return jsonify(params)

    @app.route('/chat', methods=['POST'])
    def chat():
        """
        Generate a response from the LLM based on the user message and slider parameters.

        Returns:
           JSON with response, rationale, and expressions on success. JSON with error message on failure.
        """
        try:
            data = request.get_json()
            user_message = data['user_message']
            slider_params = data['sliders']

            # Access the stored TextPrompt instance
            text_prompt = app.config.get('text_prompt')
            if not text_prompt:
                raise RuntimeError("TextPrompt instance is not initialized.")

            # Get a response from the LLM
            character_message, rationale, expressions = text_prompt.generate_response(user_message, slider_params)

            response = markdown.markdown(character_message)

            # Store rationale and expressions for each interaction
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            char_state = text_prompt.character_state
            interaction_log_entry = (f'TIMESTAMP: {timestamp}\n'
                                     f'USER: {user_message}\n'
                                     f'------------------------\n'
                                     f'CHARACTER: {character_message}\n'
                                     f'------------------------\n'
                                     f'RATIONALE: {rationale}\n'
                                     f'------------------------\n'
                                     f'EXPRESSIONS: {expressions}\n'
                                     f'------------------------\n'
                                     f'CHARACTER STATE: {char_state}\n')
            # Append to session state interaction log
            session['interaction_log'] += interaction_log_entry
            session['interaction_log'] += (
                '=====================================\n'
                '======================================\n')

            return jsonify({
                'response': response,
                'rationale': rationale,
                'expressions': expressions
            })
        except Exception as e:
            print(f"Chat failed: {e}")
            return jsonify({'response': 'An error occurred. Please try again.'}), 500

    @app.route('/evaluate_character', methods=['POST'])
    def handle_evaluate_character_button():
        """
        Evualuate the character based on the theory selected and update character state.
        
        Returns:
            JSON with status, parameters, character parameters and rationale on success. JSON with error status on failure.
        """
        try:
            data = request.get_json()
            theory = data.get('theory')

            # Access the stored TextPrompt instance
            text_prompt = app.config.get('text_prompt')
            if not text_prompt:
                raise RuntimeError("TextPrompt instance is not initialized.")

            # Evaluate the character
            evaluated_param = text_prompt.evaluate_character(theory)

            text_prompt.update_character_state(evaluated_param, text_prompt=text_prompt)

            # Append evaluation info to interaction log
            evaluation_log = (f'CHARACTER EVALUATION:\n'
                            f'Status: Character state evaluated\n'
                            f'Evaluated Parameters: {evaluated_param}\n'
                            f'Character State: {text_prompt.character_state}\n'
                            f'------------------------\n')
            session['interaction_log'] += evaluation_log
            session['interaction_log'] += (
                '=====================================\n'
                '======================================\n')

            return jsonify({
                'status':'success',
                'params': evaluated_param,
                'characters_params': text_prompt.character_state,
                'rationale': text_prompt.prompt1_rationale
                })
        except Exception as e:
            print(f"Evaluation failed: {e}")
            return jsonify({'status': 'error'})

    @app.route('/force_parameters', methods = ['POST'])
    def force_parameters():
        """
        Update character parameters with specified values.

        Returns:
            JSON with status, message and updated character state on success. JSON with error status and message on failure.
        """
        try:
            data = request.get_json()
            slider_params = data.get('sliders')
            subpersonality = data.get('subpersonality')
            
            # Access the stored TextPrompt instance
            text_prompt = app.config.get('text_prompt')
            if not text_prompt:
                raise RuntimeError("TextPrompt instance is not initialized.")
            
            update_subpersonality(prompts, subpersonality)
            text_prompt.update_character_state(slider_params, text_prompt=text_prompt)

            return jsonify({
                "status": "success",
                "message": "Character parameters updated successfully!",
                'character_state': text_prompt.character_state,
            })
        except Exception as e:
            print(f"Failed to update character parameters: {e}")
            return jsonify({
                "status": "error",
                "message": "Failed to update character parameters!"
            }), 500

    @app.route('/apply_theory', methods=['POST'])
    def apply_theory():
        """
        Change the psychological theory being used.

        Returns:
            JSON with status and a message.
        """
        try:
            data = request.get_json()

            # Retrieve the selected psychological theory
            selected_theory = data.get('selected_theory')

            # Add a message indicating the theory change
            theory_change_message = {
                "role": "user",
                "content": f"The psychological theory has been changed to {selected_theory}. If you encounter factual questions that may be conflicting between the chat history and the current theory, please prioritize facts or behaviours in the current theory."
            }

            # Access the TextPrompt instance stored in the Flask app config
            text_prompt = app.config.get('text_prompt')
            if not text_prompt:
                raise RuntimeError("TextPrompt instance is not initialized.")

            # Add the theory change message to the TextPrompt instance
            try:
                text_prompt.get_by_session_id(text_prompt.session_id).add_message(theory_change_message)
            except Exception as e:
                print(f"Failed to add theory change message: {e}")

            return jsonify({
                "status": "success",
                "message": "Psychological theory changed successfully!",
            })

        except Exception as e:
            print(f"Failed to apply theory: {e}")
            return jsonify({
                "status": "error",
                "message": "Failed to change psychological theory."
            }), 500

    @app.route('/save_logs', methods=['POST'])
    def save_logs():
        """
        Save the current interaction log to the Google Drive.

        Returns:
            JSON with the status value.
        """
        try:
            data = request.get_json()
            model = data.get('model')
            psychological_theory = data.get('psychological_theory')
            log_filename = data.get('log_filename')


            drive_manager.save_log_file(
                session['interaction_log'],
                log_filename,  # Corrected this line
                "Character_prompts",
                model,
                psychological_theory=psychological_theory
            )

            return jsonify({'status': 'success'})
        except Exception as e:
            app.logger.error(f"Failed to save logs: {e}")
            return jsonify({'status': 'error', 'message': str(e)}), 500
        
    @app.route('/check_saved_logs', methods=['POST'])
    def check_logs():
        try:
            data = request.get_json()
            folder_name = data.get('folder_name')
            log_filename = data.get('log_filename')

            log_exists = drive_manager.file_exists(
                folder_name,
                log_filename
            )

            return jsonify({'status': 'success', 'log_exists': log_exists})
        except Exception as e:
            app.logger.error(f"Failed to check saved logs: {e}")
            return jsonify({'status': 'error', 'message': str(e)}), 500
        
    @app.route('/set_theory', methods=['POST'])
    def set_theory():
        """
        Store the selected psychological theory in the session 'selected_theory'.

        Returns:
            JSON with the status value.
        """
        data = request.get_json()
        session['selected_theory'] = data.get('theory')
        return jsonify({'status': 'success'})
    
    return app
