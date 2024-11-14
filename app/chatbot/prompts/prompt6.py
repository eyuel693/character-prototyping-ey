from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser

from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt6(TextPrompt):
    class Prompt6Answer(BaseModel):
        emotional_valence: int = Field(description="Value of the emotional valence")
        arousal_level: int = Field(description="Value of the arousal level")
        selection_threshold: int = Field(description="Value of the selection threshold")
        resolution_level: int = Field(description="Value of the resolution level")
        goal_directedness: int = Field(description="Value of the goal-directedness")
        securing_rate: int = Field(description="Value of the securing rate")


    def __init__(self, prompts=None, text_prompt=None):
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class


    def initialize_prompt(self, text_prompt=None):
        text_prompt.prompt6_parser = JsonOutputParser(pydantic_object=Prompt6.Prompt6Answer)

        text_prompt.prompt6_template = ChatPromptTemplate.from_messages(
            [
                MessagesPlaceholder(variable_name="chat_log"),
                HumanMessagePromptTemplate.from_template(
                    self.prompts["prompt6"],
                    partial_variables={
                        "format_instructions": text_prompt.prompt6_parser.get_format_instructions(),
                        "subpersonality": self.prompts["subpersonality"],
                        "five_factor_model": self.prompts["five_factor_model"],
                        "spiral_dynamics_theory": self.prompts["spiral_dynamics_theory"],
                    }
                ),
            ]
        )