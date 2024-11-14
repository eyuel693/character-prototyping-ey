from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt3(TextPrompt):
    class Prompt3Answer(BaseModel):
        facial_pose: str = Field(description="Selected facial pose")
        facial_animation: str = Field(description="Selected facial expression")
        arm_animation: str = Field(description="Selected arm animation")


    def __init__(self, prompts=None, text_prompt=None):
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        text_prompt.prompt3_parser = JsonOutputParser(pydantic_object=Prompt3.Prompt3Answer)

        text_prompt.prompt3_template = ChatPromptTemplate.from_messages(
            [
                MessagesPlaceholder(variable_name="chat_log"),
                HumanMessagePromptTemplate.from_template(
                    self.prompts["prompt3"],
                    partial_variables={
                        "format_instructions": text_prompt.prompt3_parser.get_format_instructions(),
                        "character_state": str(text_prompt.character_state),
                        "facial_poses": self.prompts['facial_poses'],
                        "facial_animations": self.prompts['facial_animations'],
                        "arm_animations": self.prompts['arm_animations'],
                    }
                ),
            ]
        )