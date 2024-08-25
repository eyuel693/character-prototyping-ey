import os
import logging
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_mistralai.chat_models import ChatMistralAI
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate, MessagesPlaceholder
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.runnables import RunnablePassthrough
from langchain_community.chat_message_histories import ChatMessageHistory


class ChatbotLLM:
  """Handle LLM calls for chatbot"""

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

  def initialize_llm_chains(self):
    """Initialize LLM chains"""
    self.initialize_llm_templates()
    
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
    self.prompt2_summarization = RunnablePassthrough.assign(messages_summarized=self.manage_history) | prompt2_memory
    print(f"[INFO] LLM chains Initialized.")
  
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

  def get_by_session_id(self, session_id: str) -> BaseChatMessageHistory:
    """Get message history by session id"""
    if session_id not in self.store:
      self.store[session_id] = ChatMessageHistory()
    return self.store[session_id]

  def manage_history(self, chain_input, log_size=10):
    """Manage message history:
    Trim history if it exceeds the limit size.
    Add summary of trimmed messages."""

    stored_messages = self.get_by_session_id(self.session_id).messages
    if len(stored_messages) <= log_size:
      return False
    conserved_messages = stored_messages[-log_size:]
    summarized_messages = stored_messages[:-log_size]

    summarization_prompt = ChatPromptTemplate.from_messages(
      [
        MessagesPlaceholder(variable_name="chat_history"),
        (
          "user",
          "Distill the above chat messages into a single summary message. Include as many specific details as you can. Start your response with 'Previous conversation summary'",
        ),
      ]
    )
    summarization_chain = summarization_prompt | self.llm

    summary_message = summarization_chain.invoke({"chat_history": summarized_messages})

    self.store[self.session_id].clear()
    self.store[self.session_id].add_message(summary_message)
    self.store[self.session_id].add_messages(conserved_messages)

    return True


  def initialize_prompt1(self):
    """Initialize prompt 1"""

    # Define the data structure for prompt 1 answers
    class Prompt1Answer(BaseModel):
      anger: int = Field(description="Value of the character's anger parameter")
      sadness: int = Field(description="Value of the character's sadness parameter")
      joy: int = Field(description="Value of the character's joy parameter")
      pride: int = Field(description="Value of the character's pride parameter")
      bliss: int = Field(description="Value of the character's bliss parameter")
      rationale: str = Field(description="Rationale explaining the above parameter values, given the provided theory.")

    self.prompt1_parser = JsonOutputParser(pydantic_object=Prompt1Answer)

    self.prompt1_template = ChatPromptTemplate.from_messages(
      [
        SystemMessagePromptTemplate.from_template(
          self.prompts["prompt1"],
          input_variables=["theory_parameters"],
          partial_variables={
            "sliding_scale": self.prompts["sliding_scale"],
            "psych_theory": self.prompts["psych_theory"],
            "character_description": self.prompts["character_description"],
            "immediate_goals": self.prompts["immediate_goals"],
            "long_goals": self.prompts["long_goals"],
            "format_instructions": self.prompt1_parser.get_format_instructions(),
            "subpersonalities": self.prompts["subpersonalities"],
          },
        )
      ]
    )


  def initialize_prompt2(self):
    """Initialize prompt 2"""

    # Define the data structure for prompt 2 answers
    class Prompt2Answer(BaseModel):
      response: str = Field(description="Response from the LLM")
      rationale: str = Field(description="Rationale of the response, given the current state paremeters of the character, the conversation history and the user prompt.")

    self.prompt2_parser = JsonOutputParser(pydantic_object=Prompt2Answer)

    self.prompt2_template = ChatPromptTemplate.from_messages(
      [
        SystemMessagePromptTemplate.from_template(
          "Theory Parameters: {theory_parameters}\n\n"
        ),
        MessagesPlaceholder(variable_name="chat_log"),
        HumanMessagePromptTemplate.from_template(
          self.prompts["prompt2"],
          partial_variables={
            "character_state": str(self.character_state),
            "sliding_scale": self.prompts["sliding_scale"],
            "psych_theory": self.prompts["psych_theory"],
            "character_description": self.prompts["character_description"],
            "immediate_goals": self.prompts["immediate_goals"],
            "long_goals": self.prompts["long_goals"],
            "format_instructions": self.prompt2_parser.get_format_instructions(),
            "subpersonalities": self.prompts["subpersonalities"],
          },
        ),
      ]
    )

  def initialize_prompt3(self):
    """Initialize prompt 3"""

    # Define the data structure for prompt 3 answers
    class Prompt3Answer(BaseModel):
      facial_pose: str = Field(description="Selected facial pose")
      facial_animation: str = Field(description="Selected facial expression")
      arm_animation: str = Field(description="Selected arm animation")

    self.prompt3_parser = JsonOutputParser(pydantic_object=Prompt3Answer)

    self.prompt3_template = ChatPromptTemplate.from_messages(
      [
        MessagesPlaceholder(variable_name="chat_log"),
        HumanMessagePromptTemplate.from_template(
          self.prompts["prompt3"],
          partial_variables={
            "format_instructions": self.prompt3_parser.get_format_instructions(),
            "character_state": str(self.character_state),
          }
        ),
      ]
    )

  def initialize_prompt6(self):
    """Initialize prompt 6"""

    # Define the data structure for prompt 6 answers
    class Prompt6Answer(BaseModel):
      emotional_valence: int = Field(description="Value of the emotional valence")
      arousal_level: int = Field(description="Value of the arousal level")
      selection_threshold: int = Field(description="Value of the selection threshold")
      resolution_level: int = Field(description="Value of the resolution level")
      goal_directedness: int = Field(description="Value of the goal-directedness")
      securing_rate: int = Field(description="Value of the securing rate")

    self.prompt6_parser = JsonOutputParser(pydantic_object=Prompt6Answer)

    self.prompt6_template = ChatPromptTemplate.from_messages(
      [
        MessagesPlaceholder(variable_name="chat_log"),
        HumanMessagePromptTemplate.from_template(
          self.prompts["prompt6"],
          partial_variables={
            "format_instructions": self.prompt6_parser.get_format_instructions(),
            "subpersonalities": self.prompts["subpersonalities"],
          }
        ),
      ]
    )

  def initialize_llm_templates(self):
    """Define prompt templates"""
    self.initialize_prompt1()
    self.initialize_prompt2()
    self.initialize_prompt3()
    self.initialize_prompt6()

  def initialize_llm(self, model_fam, model_name):
    """Create llm object according to family and model name"""
    try:
      self.logger.debug(f"Initializing LLM with model {model_fam} {model_name}")
      if model_fam == "OpenAI":
        # os.environ["OPENAI_API_KEY"] = userdata.get('OPENAI_API_KEY')
        self.llm = ChatOpenAI(model=model_name)
      elif model_fam == "Anthropic":
        # os.environ['ANTHROPIC_API_KEY'] = userdata.get('ANTHROPIC_API_KEY')
        self.llm = ChatAnthropic(model=model_name)
      elif model_fam == "MistralAI":
        # os.environ['MISTRALAI_API_KEY'] = userdata.get('MISTRALAI_API_KEY')
        self.llm = ChatMistralAI(api_key=os.environ.get('MISTRALAI_API_KEY'), model=model_name)
      elif model_fam == "Llama3.1":
        # os.environ['HUGGINGFACEHUB_API_TOKEN'] = userdata.get('HUGGINGFACEHUB_API_KEY')
        endpoint = HuggingFaceEndpoint(repo_id="meta-llama/"+model_name)
        self.llm = ChatHuggingFace(llm=endpoint)
      else:
        raise ValueError(f"Not a valid LLM model: {model_fam} {model_name}")

      self.logger.info(f"Initialized LLM with model {model_fam} {model_name}")

    except Exception as e:
      self.logger.error(f"Failed to initialize LLM: {str(e)}", exc_info=True)


  def generate_response(self, user_message):
    """Generate various response modes: textual, facial, arm movement"""
    prompt2_answer = None
    animations = None

    # Generate character response using prompt 2
    try:
        prompt2_answer = self.prompt2_summarization.invoke(
            {
                "user_message": user_message,
                "messages_summarized": self.manage_history,
                "chat_log": self.get_by_session_id(self.session_id).messages,
                "theory_parameters": str(self.character_state)  # Ensure theory_parameters are included
            },
            {"configurable": {"session_id": self.session_id}}
        )
        self.logger.debug(f"Generated response: {prompt2_answer}")
    except Exception as e:
        self.logger.error(f"Failed to generate response: {str(e)}", exc_info=True)

    # Generate animations using prompt 3
    try:
        animations = self.prompt3_chain.invoke(
            {"chat_log": self.get_by_session_id(self.session_id).messages}
        )
        self.logger.debug(f"Generated animations: {animations}")
    except Exception as e:
        self.logger.error(f"Failed to generate animations: {str(e)}", exc_info=True)

    # Check if prompt2_answer and animations were generated successfully
    if prompt2_answer and animations:
        return prompt2_answer["response"], prompt2_answer["rationale"], animations
    else:
        raise ValueError("Failed to generate response or animations.")


  def update_character_state(self, character_params):
    """Update character personality with params"""
    try:
      # New character parameter values
      self.character_state = self.prompt1_chain.invoke({"theory_parameters": str(character_params)})
      self.logger.debug(f"Updated character state: {self.character_state}")

      self.prompt1_rationale = self.character_state.pop("rationale") # Separate rationale to avoid it in templates
      self.initialize_llm_chains()  # Update templates and chains with new character state

    except Exception as e:
      print(f"Error updating character: {e}")


  def evaluate_character(self):
    """Evaluate the current character parameters based on the conversation"""
    inferred_params = self.prompt6_chain.invoke(
      {"chat_log": self.get_by_session_id(self.session_id).messages}
    )

    return inferred_params