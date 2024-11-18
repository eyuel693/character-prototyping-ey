from flask import Flask, render_template

def create_app():
    app = Flask(__name__)

    @app.route('/')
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

    @app.route('/initialize', methods=['POST'])
    def initialize():
        return "Chat initialized"

    return app
