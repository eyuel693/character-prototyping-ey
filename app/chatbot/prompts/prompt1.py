from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt1(TextPrompt):
    class Prompt1Answer(BaseModel):
        anger: int = Field(description="Value of the character's anger parameter")
        sadness: int = Field(description="Value of the character's sadness parameter")
        joy: int = Field(description="Value of the character's joy parameter")
        pride: int = Field(description="Value of the character's pride parameter")
        bliss: int = Field(description="Value of the character's bliss parameter")
        rationale: str = Field(description="Rationale explaining the above parameter values, given the provided theory.")

    def __init__(self, prompts=None, text_prompt=None):
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        text_prompt.prompt1_parser = JsonOutputParser(pydantic_object=Prompt1.Prompt1Answer)

        text_prompt.prompt1_template = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate.from_template(
                    self.prompts["prompt1"],
                    input_variables=["psi_theory_parameters"],
                    partial_variables={
                        "sliding_scale": self.prompts["sliding_scale"],
                        "psych_theory": self.prompts["psych_theory"],
                        "character_description": self.prompts["character_description"],
                        "immediate_goals": self.prompts["immediate_goals"],
                        "long_goals": self.prompts["long_goals"],
                        "format_instructions": text_prompt.prompt1_parser.get_format_instructions(),
                        "subpersonality": self.prompts["subpersonality"],
                    },
                )
            ]
        )

        # Ensure that the template and parser are not None
        if text_prompt.prompt1_template is None or text_prompt.prompt1_parser is None:
            raise ValueError("Prompt1 template or parser is not initialized properly.")