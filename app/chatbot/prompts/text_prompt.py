from flask import Flask, session, request, jsonify
import logging
import os
from abc import ABC
import json
from langchain_anthropic import ChatAnthropic
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory, RunnablePassthrough
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_mistralai import ChatMistralAI
from langchain_openai import ChatOpenAI
from langsmith import traceable

app = Flask(__name__)
app.secret_key = 'your_secret_key'

class TextPrompt(ABC):
    def __init__(self, prompts=None):
        self.session_id = "somerandomnum666"
        self.logger = logging.getLogger(__name__)
        self.llm = None
        self.prompts = prompts
        self.character_state = None
        self.store = {}

        self.prompt1_chain = None
        self.prompt2_summarization = None
        self.prompt3_chain = None
        self.prompt6_chain = None

        self.prompt1_template = None
        self.prompt2_template = None
        self.prompt3_template = None
        self.prompt6_template = None

        self.prompt1_parser = None
        self.prompt2_parser = None
        self.prompt3_parser = None
        self.prompt6_parser = None

        # List of prompt instances (individual child classes)
        self.prompt_instances = []

    def initialize_llm(self, model_fam, model_name):
        """Create LLM object according to family and model name"""
        try:
            self.logger.debug(f"Initializing LLM with model {model_fam} {model_name}")
            if model_fam == "OpenAI":
                self.llm = ChatOpenAI(model=model_name)
            elif model_fam == "Anthropic":
                self.llm = ChatAnthropic(model=model_name)
            elif model_fam == "MistralAI":
                self.llm = ChatMistralAI(api_key=os.environ.get('MISTRALAI_API_KEY'), model=model_name)
            elif model_fam == "Llama3.1":
                endpoint = HuggingFaceEndpoint(repo_id="meta-llama/" + model_name)
                self.llm = ChatHuggingFace(llm=endpoint)
            else:
                raise ValueError(f"Not a valid LLM model: {model_fam} {model_name}")

            self.logger.info(f"Initialized LLM with model {model_fam} {model_name}")
        except Exception as e:
            self.logger.error(f"Failed to initialize LLM: {str(e)}", exc_info=True)

    def get_by_session_id(self, session_id: str) -> BaseChatMessageHistory:
        """Get message history by session id"""
        if session_id not in self.store:
            self.store[session_id] = ChatMessageHistory()
        return self.store[session_id]

    def manage_history(self, chain_input, log_size=10):
        """Manage message history: Trim history and summarize"""
        stored_messages = self.get_by_session_id(self.session_id).messages
        if len(stored_messages) <= log_size:
            return None  # Return None if no summarization is needed
        conserved_messages = stored_messages[-log_size:]
        summarized_messages = stored_messages[:-log_size]

        summarization_prompt = ChatPromptTemplate.from_messages(
            [
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "user",
                    "Distill the above chat messages into a single summary message. "
                    "Include as many specific details as you can. Start your response with 'Previous conversation summary'.",
                ),
            ]
        )
        summarization_chain = summarization_prompt | self.llm

        summary_message = summarization_chain.invoke({"chat_history": summarized_messages})

        # Clear old history and replace with summary and last `log_size` messages
        self.store[self.session_id].clear()
        self.store[self.session_id].add_message(summary_message)
        self.store[self.session_id].add_messages(conserved_messages)

        return summary_message.content  # Access the content attribute

    def update_character_state(self, character_params, text_prompt=None):
        """Update character personality with params"""
        try:
            # Update character state
            text_prompt.character_state = self.prompt1_chain.invoke({"psi_theory_parameters": str(character_params)})
            self.logger.debug(f"Updated character state: {self.character_state}")

            text_prompt.prompt1_rationale = text_prompt.character_state.pop("rationale")
            text_prompt.initialize_llm_chains(text_prompt=text_prompt)  # Re-initialize chains based on updated state
        except Exception as e:
            self.logger.error(f"Error updating character: {e}", exc_info=True)

    def initialize_llm_chains(self, text_prompt=None):
        """Initialize LLM chains"""
        self.initialize_llm_templates(text_prompt=text_prompt)

        # Define chains
        self.prompt1_chain = self.prompt1_template | self.llm | self.prompt1_parser
        self.prompt2_chain = self.prompt2_template | self.llm | self.prompt2_parser
        self.prompt3_chain = self.prompt3_template | self.llm | self.prompt3_parser
        self.prompt6_chain = self.prompt6_template | self.llm | self.prompt6_parser

        # Define memory pipeline
        prompt2_memory = RunnableWithMessageHistory(
            self.prompt2_chain,
            self.get_by_session_id,
            input_messages_key="user_message",
            output_messages_key="response",
            history_messages_key="chat_log",
        )

        # Define summarization pipeline
        self.prompt2_summarization = RunnablePassthrough.assign(
            messages_summarized=self.manage_history) | prompt2_memory
        print(f"[INFO] LLM chains Initialized.")

    def initialize_llm_templates(self, text_prompt=None):
        """Call initialize_prompt for each individual child class."""
        for prompt in self.prompt_instances:
            prompt.initialize_prompt(text_prompt=text_prompt)  # Calls each prompt's individual initialize_prompt method.

    def check_initialization(self):
        """Check if all prompts and chains are initialized."""
        attributes = [
            'prompt1_template', 'prompt2_template', 'prompt3_template', 'prompt6_template',
            'prompt1_parser', 'prompt2_parser', 'prompt3_parser', 'prompt6_parser',
            'prompt1_chain', 'prompt2_chain', 'prompt3_chain', 'prompt6_chain',
            'prompt2_summarization'
        ]

        not_initialized = [attr for attr in attributes if getattr(self, attr) is None]

        if not_initialized:
            self.logger.error(f"These attributes are not initialized: {not_initialized}")
            return False
        else:
            self.logger.info("All prompts and chains are properly initialized.")
            return True

    @traceable
    def generate_response(self, user_message, slider_params):
        """Generate various response modes: textual, facial, arm movement"""
        prompt2_answer = None
        animations = None

        # Add user message to history
        self.get_by_session_id(self.session_id).add_message({"role": "user", "content": user_message})

        # Remove any previous system message with the same content
        messages = self.get_by_session_id(self.session_id).messages
        self.get_by_session_id(self.session_id).messages = [
            message for message in messages
            if not (
                    isinstance(message, dict) and  # Ensure it's a dictionary
                    message.get('role') == 'system' and
                    "These are theory parameters and their values for reference" in message.get('content', '')
            )
        ]

        # Add the new system message
        slider_params_message = {
            "role": "system",
            "content": f"These are theory parameters and their values for reference "
                       f"{slider_params}"
                       f"\n\n If you are asked about your psychological parameters and values, "
                       f"Use these given theory parameters and values for your response."
                       f" But if you are asked about theory parameters not given here, "
                       f"reply that you don't use(have) the asked parameters."
        }
        self.get_by_session_id(self.session_id).add_message(slider_params_message)

        # Generate character response using prompt 2
        try:
            # Manage the history and get the summary
            summary_text = self.manage_history(chain_input={"user_message": user_message})

            # Proceed with passing it into prompt2_summarization
            prompt2_answer = self.prompt2_summarization.invoke(
                {
                    "user_message": user_message,
                    "messages_summarized": summary_text if summary_text else "",  # Use the actual summary text
                    "chat_log": self.get_by_session_id(self.session_id).messages,
                    "psi_theory_parameters": str(self.character_state),
                    "formatting_instructions": "Please format your response using correct Markdown. Include headers, lists, and bold text where necessary"
                },
                {
                    "configurable": {
                        "session_id": self.session_id,
                    }
                }
            )
            self.logger.debug(f"Generated response: {prompt2_answer}")
        except Exception as e:
            self.logger.error(f"Failed to generate response: {str(e)}", exc_info=True)

        # Generate animations using prompt 3
        try:
            animations = self.prompt3_chain.invoke(
                {
                    "chat_log": self.get_by_session_id(self.session_id).messages,
                    "facial_poses": self.prompts["facial_poses"],
                    "facial_animations": self.prompts["facial_animations"],
                    "arm_animations": self.prompts["arm_animations"],
                }
            )
            self.logger.debug(f"Generated animations: {animations}")
        except Exception as e:
            self.logger.error(f"Failed to generate animations: {str(e)}", exc_info=True)

        # Add generated response to history
        if prompt2_answer:
            self.get_by_session_id(self.session_id).add_message(
                {"role": "assistant", "content": prompt2_answer["response"]})

        # Check if prompt2_answer and animations were generated successfully
        if prompt2_answer and animations:
            response_data = {
                "response": prompt2_answer["response"],
                "rationale": prompt2_answer["rationale"]
            }
            try:
                # Validate JSON
                json_str = json.dumps(response_data)
                return prompt2_answer["response"], prompt2_answer["rationale"], animations
            except json.JSONDecodeError as e:
                self.logger.error(f"Invalid JSON output: {e}")
                raise ValueError("Failed to generate valid JSON response.")
        else:
            raise ValueError("Failed to generate response or animations.")

    def evaluate_character(self, theory):
        """Evaluate the current character parameters based on the conversation"""
        inferred_params = None

        messages = self.get_by_session_id(self.session_id).messages
        # Remove system messages that are not relevant to the evaluation
        filtered_messages = [
            message for message in messages
            if not (isinstance(message, dict) and
                    message.get('role') == 'system' and
                    message.get('content', '').startswith("These are theory parameters and their values for reference"))
        ]

        if theory == "Dorners Psi Theory":
            inferred_params = self.prompt6_chain.invoke(
                {
                    "chat_log": filtered_messages,
                    "sliding_scale": self.prompts["sliding_scale"],
                    "psi_theory_parameters": str(self.character_state),
                }
            )
        elif theory == "Five Factor Model":
            inferred_params = self.prompt6_chain.invoke(
                {
                    "chat_log": filtered_messages,
                    "sliding_scale": self.prompts["sliding_scale"],
                    "five_factor_model": str(self.character_state),
                }
            )
        elif theory == "Spiral Dynamics":
            inferred_params = self.prompt6_chain.invoke(
                {
                    "chat_log": filtered_messages,
                    "sliding_scale": self.prompts["sliding_scale"],
                    "spiral_dynamics_theory": str(self.character_state),
                    "spiral_dynamics_theory_parameters": str(self.character_state),
                }
            )

        # Ensure the keys match the expected keys in the update_sliders method
        psi_keys = ["emotional_valence", "arousal_level", "selection_threshold", "resolution_level",
                    "goal_directedness", "securing_rate"]
        ffm_keys = ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism"]
        spiral_dynamics_keys = ["survival", "tribalistic", "egocentric", "absolutistic", "multiplistic", "relativistic",
                                "systemic", "holistic"]

        evaluated_params = {}
        if theory == "Dorners Psi Theory":
            evaluated_params = {key: inferred_params.get(key, 4) for key in psi_keys}
        elif theory == "Five Factor Model":
            evaluated_params = {key: inferred_params.get(key, 4) for key in ffm_keys}
        elif theory == "Spiral Dynamics":
            evaluated_params = {key: inferred_params.get(key, 4) for key in spiral_dynamics_keys}

        return evaluated_params

    def initialize_prompt(self):
        """Provide a default or empty implementation for the abstract method."""
        self.logger.info("TextPrompt initialized.")