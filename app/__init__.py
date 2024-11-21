from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from app.chatbot.drive_manager import DriveManager
import os
from dotenv import load_dotenv
from flask_executor import Executor

load_dotenv()
download_status = {'complete': False}


def create_app():
    app = Flask(__name__)
    app.secret_key = os.urandom(24)
    executor = Executor(app)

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
                "Resolution level": 4,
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
        if not session.get('authenticated'):
            return redirect(url_for('login'))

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
        if not session.get('authenticated'):
            return redirect(url_for('login'))

        # Start the download in a background task
        executor.submit(download_prompts_task)
        return render_template('download_prompts.html')

    def download_prompts_task():
        credential_file = os.getenv('GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH')
        drive_manager = DriveManager(service_account_file=credential_file,
                                     scopes=['https://www.googleapis.com/auth/drive'])
        drive_manager.download_folder_by_name('Character_prompts', 'Character_prompts')

        # Set the global variable to indicate the download is complete
        download_status['complete'] = True

    @app.route('/check_download_status')
    def check_download_status():
        if download_status['complete']:
            return jsonify({'status': 'complete'})
        return jsonify({'status': 'in_progress'})

    @app.route('/initialize', methods=['POST'])
    def initialize():
        return "Chat initialized"

    @app.route('/get_params', methods=['POST'])
    def get_params():
        subpersonality = request.json.get('subpersonality')
        params = subpersonality_params.get(subpersonality, {})
        return jsonify(params)

    return app
