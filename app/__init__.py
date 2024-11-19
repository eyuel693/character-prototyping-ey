from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv('SECRET_KEY')  # Set secret key from .env file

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
    def home():
        if session.get('authenticated'):
            return redirect(url_for('index'))
        return render_template('passcode.html')

    @app.route('/index')
    def index():
        # Placeholder data for dropdown options
        psychological_theories = ['Dorners Psi Theory', 'Five Factor Model', 'Spiral Dynamics']
        llm_options = [
            'OpenAI gpt-4o', 'OpenAI gpt-4-turbo', 'OpenAI gpt-3.5-turbo',
            'Anthropic claude-3-haiku-20240307', 'Anthropic claude-3-5-sonnet-20240620',
            'Anthropic claude-3-opus-20240229', 'MistralAI open-mistral-7b',
            'MistralAI mistral-large-latest', 'Llama3.1 Meta-Llama-3.1-8B-Instruct',
            'Llama3.1 Meta-Llama-3.1-70B-Instruct', 'Llama3.1 Meta-Llama-3.1-405B-Instruct'
        ]
        subpersonality_options = ['Crazy goth artist', 'Curious nerd', 'Serious business lady']

        return render_template('index.html', psychological_theories=psychological_theories, subpersonality_options=subpersonality_options, llm_options=llm_options)

    @app.route('/authenticate', methods=['POST'])
    def authenticate():
        passcode = request.form.get('passcode')
        if passcode == os.getenv('INITIAL_PASSCODE'):  # Check passcode from .env file
            session['authenticated'] = True
            return redirect(url_for('index'))
        return render_template('passcode.html', error='Invalid passcode')

    @app.route('/initialize', methods=['POST'])
    def initialize():
        return "Chat initialized"

    @app.route('/get_params', methods=['POST'])
    def get_params():
        subpersonality = request.json.get('subpersonality')
        params = subpersonality_params.get(subpersonality, {})
        return jsonify(params)

    return app