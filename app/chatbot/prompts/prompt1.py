from pydantic import BaseModel, Field  # Updated import for Pydantic v2
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt1(TextPrompt):
    class Prompt1Answer(BaseModel):
        """
        A Pydantic model representing the answer structure for Prompt1.

        Attributes:
            anger (int): Value of the character's anger parameter.
            sadness (int): Value of the character's sadness parameter.
            joy (int): Value of the character's joy parameter.
            pride (int): Value of the character's pride parameter.
            bliss (int): Value of the character's bliss parameter.
            rationale (str): Rationale explaining the above parameter values, given the provided theory.
        """
        anger: int = Field(description="Value of the character's anger parameter")
        sadness: int = Field(description="Value of the character's sadness parameter")
        joy: int = Field(description="Value of the character's joy parameter")
        pride: int = Field(description="Value of the character's pride parameter")
        bliss: int = Field(description="Value of the character's bliss parameter")
        rationale: str = Field(description="Rationale explaining the above parameter values, given the provided theory.")

    def __init__(self, prompts=None, text_prompt=None):
        """
        Initialize the Prompt1 class, inheriting from TextPrompt.

        Args:
            prompts (dict, optional): A dictionary of prompts used for various operations.
            text_prompt (TextPrompt, optional): An instance of TextPrompt to register this prompt with.
        """
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        """
        Initialize the prompt template and parser for Prompt1.

        Args:
            text_prompt (TextPrompt, optional): An instance of TextPrompt to initialize the prompt for.

        Raises:
            ValueError: If the prompt template or parser is not initialized properly.
        """
        # Initialize the JSON output parser with the Pydantic model
        text_prompt.prompt1_parser = JsonOutputParser(pydantic_object=Prompt1.Prompt1Answer)

        # Define the prompt template
        text_prompt.prompt1_template = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate.from_template(
                    self.prompts["prompt1"],
                    input_variables=["psi_theory_parameters"],
                    partial_variables={
                        "character_description": self.prompts["character_description"],
                        "immediate_goals": self.prompts["immediate_goals"],
                        "long_goals": self.prompts["long_goals"],
                        "sliding_scale": self.prompts["sliding_scale"],
                        "format_instructions": text_prompt.prompt1_parser.get_format_instructions(),
                    },
                )
            ]
        )

        # Ensure that the template and parser are not None
        if text_prompt.prompt1_template is None or text_prompt.prompt1_parser is None:
            raise ValueError("Prompt1 template or parser is not initialized properly.")