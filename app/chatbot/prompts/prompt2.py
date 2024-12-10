from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt2(TextPrompt):
    class Prompt2Answer(BaseModel):
        response: str = Field(description="Response from the LLM")
        rationale: str = Field(description="Rationale of the response, given the current Theory Parameters of the character, the conversation history, and the user prompt.")

    def __init__(self, prompts=None, text_prompt=None):
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        """Initialize prompt2_template and parser."""
        text_prompt.prompt2_parser = JsonOutputParser(pydantic_object=Prompt2.Prompt2Answer)

        # Create the prompt2_template using ChatPromptTemplate
        text_prompt.prompt2_template = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate.from_template("""
Psychological Theory Parameters:
{psi_theory_parameters}
                                                          
Character State:
{character_state}

Refer to the above when asked about particular psychological parameters and values.
If you are asked about theory parameters not given here, reply that you don't have a reference for that.
"""
                ),
                MessagesPlaceholder(variable_name="chat_log"),
                HumanMessagePromptTemplate.from_template(
                    self.prompts["prompt2"],
                    partial_variables={
                        "character_state": str(text_prompt.character_state),
                        "sliding_scale": self.prompts["sliding_scale"],
                        "psych_theory": self.prompts["psych_theory"],
                        "character_description": self.prompts["character_description"],
                        "immediate_goals": self.prompts["immediate_goals"],
                        "long_goals": self.prompts["long_goals"],
                        "format_instructions": text_prompt.prompt2_parser.get_format_instructions(),
                        "subpersonality": self.prompts["subpersonality"],
                    },
                ),
            ]
        )