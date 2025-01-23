from pydantic import BaseModel, Field  # Updated import for Pydantic v2
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt3(TextPrompt):
    class Prompt3Answer(BaseModel):
        """
        A Pydantic model representing the answer structure for Prompt3.

        Attributes:
            facial_pose (str): Selected facial pose.
            facial_animation (str): Selected facial expression.
            arm_animation (str): Selected arm animation.
        """
        facial_pose: str = Field(description="Selected facial pose")
        facial_animation: str = Field(description="Selected facial expression")
        arm_animation: str = Field(description="Selected arm animation")

    def __init__(self, prompts=None, text_prompt=None):
        """
        Initialize the Prompt3 class, inheriting from TextPrompt.

        Args:
            prompts (dict, optional): A dictionary of prompts used for various operations.
            text_prompt (TextPrompt, optional): An instance of TextPrompt to register this prompt with.
        """
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        """
        Initialize the prompt template and parser for Prompt3.

        Args:
            text_prompt (TextPrompt, optional): An instance of TextPrompt to initialize the prompt for.
        """
        text_prompt.prompt3_parser = JsonOutputParser(pydantic_object=Prompt3.Prompt3Answer)

        text_prompt.prompt3_template = ChatPromptTemplate.from_messages(
            [
                MessagesPlaceholder(variable_name="chat_log"),
                HumanMessagePromptTemplate.from_template(
                    self.prompts["prompt3"],
                    partial_variables={
                        "format_instructions": text_prompt.prompt3_parser.get_format_instructions(),
                        "facial_poses": self.prompts['facial_poses'],
                        "facial_animations": self.prompts['facial_animations'],
                        "arm_animations": self.prompts['arm_animations'],
                    }
                ),
            ]
        )